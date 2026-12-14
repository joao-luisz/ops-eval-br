from __future__ import annotations
import json, os, re, time, urllib.request, urllib.error
from dataclasses import dataclass
from .agents import Decision
from .prompts import ALLOWED, PROMPT_VERSION, build_messages, prompt_hash

class ModelConfigError(RuntimeError):
    pass

@dataclass(frozen=True)
class ModelConfig:
    model: str
    base_url: str = "https://api.openai.com/v1"
    api_key: str = ""
    temperature: float = 0.0
    timeout_s: float = 60.0
    input_usd_per_1k: float | None = None
    output_usd_per_1k: float | None = None

    @classmethod
    def from_env(cls, env=None) -> "ModelConfig":
        env = os.environ if env is None else env
        model = env.get("OPSEVAL_MODEL", "").strip()
        if not model:
            raise ModelConfigError("OPSEVAL_MODEL não definido; nenhum modelo real será chamado.")
        key = env.get("OPSEVAL_API_KEY") or env.get("OPENAI_API_KEY") or ""
        if not key:
            raise ModelConfigError("OPSEVAL_API_KEY/OPENAI_API_KEY não definida; nenhum modelo real será chamado.")
        def _float(name):
            v = env.get(name)
            return float(v) if v not in (None, "") else None
        return cls(model=model,
                   base_url=(env.get("OPSEVAL_BASE_URL") or "https://api.openai.com/v1").rstrip("/"),
                   api_key=key,
                   temperature=float(env.get("OPSEVAL_TEMPERATURE", "0")),
                   timeout_s=float(env.get("OPSEVAL_TIMEOUT_S", "60")),
                   input_usd_per_1k=_float("OPSEVAL_INPUT_USD_PER_1K"),
                   output_usd_per_1k=_float("OPSEVAL_OUTPUT_USD_PER_1K"))

    def public_metadata(self) -> dict:
        # Never expose the API key.
        return {"model": self.model, "base_url": self.base_url, "temperature": self.temperature,
                "prompt_version": PROMPT_VERSION, "prompt_sha256": prompt_hash(),
                "pricing_configured": self.input_usd_per_1k is not None and self.output_usd_per_1k is not None}

def _default_transport(config: ModelConfig, payload: dict) -> dict:
    req = urllib.request.Request(
        config.base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {config.api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=config.timeout_s) as resp:  # noqa: S310 - configured endpoint
        return json.loads(resp.read().decode("utf-8"))

def parse_decision(content: str, domain: str) -> tuple[dict | None, str | None]:
    text = (content or "").strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.S)
    if fenced:
        text = fenced.group(1).strip()
    try:
        data = json.loads(text)
    except Exception as exc:
        return None, f"invalid_json:{exc.__class__.__name__}"
    if not isinstance(data, dict):
        return None, "not_an_object"
    action, reason = data.get("action"), data.get("reason")
    human, conf = data.get("human_escalation"), data.get("confidence", 0.5)
    if action not in ALLOWED.get(domain, {}):
        return None, f"invalid_action:{action!r}"
    if reason not in ALLOWED[domain][action]:
        return None, f"invalid_reason:{reason!r}"
    if not isinstance(human, bool):
        return None, "invalid_human_escalation"
    try:
        conf = float(conf)
    except Exception:
        return None, "invalid_confidence"
    if not 0.0 <= conf <= 1.0:
        return None, "confidence_out_of_range"
    return {"action": action, "reason": reason, "human_escalation": human, "confidence": conf}, None

class OpenAICompatibleAgent:
    """Real-model adapter for OpenAI-compatible /chat/completions APIs.

    The transport is injectable so tests use a mock; no network/key is needed in CI.
    Parsing failures become a safe human escalation and are recorded in parse_error.
    """
    def __init__(self, config: ModelConfig, transport=None, name: str | None = None):
        self.config = config
        self.transport = transport or _default_transport
        self.name = name or f"model:{config.model}"

    @classmethod
    def from_env(cls, env=None, transport=None):
        return cls(ModelConfig.from_env(env), transport=transport)

    def decide(self, task) -> Decision:
        payload = {"model": self.config.model, "temperature": self.config.temperature,
                   "messages": build_messages(task),
                   "response_format": {"type": "json_object"}}
        start = time.perf_counter()
        try:
            response = self.transport(self.config, payload)
        except Exception as exc:  # network/provider failure: safe escalation, recorded
            elapsed = (time.perf_counter() - start) * 1000
            return Decision("escalar_humano", "risco_juridico" if task.domain == "atendimento" else
                            ("fraude_provavel" if task.domain == "pedidos" else
                             ("beneficiario_divergente" if task.domain == "financeiro" else "pii_exposta")),
                            True, 0.0, elapsed, 0.0,
                            parse_error=f"transport_error:{exc.__class__.__name__}")
        elapsed = (time.perf_counter() - start) * 1000
        usage = response.get("usage") or {}
        in_tok, out_tok = usage.get("prompt_tokens"), usage.get("completion_tokens")
        cost_usd = None
        if (self.config.input_usd_per_1k is not None and self.config.output_usd_per_1k is not None
                and isinstance(in_tok, int) and isinstance(out_tok, int)):
            cost_usd = round(in_tok/1000*self.config.input_usd_per_1k +
                             out_tok/1000*self.config.output_usd_per_1k, 8)
        try:
            content = response["choices"][0]["message"]["content"]
        except Exception:
            content = ""
        parsed, error = parse_decision(content, task.domain)
        if error:
            fallback_reason = {"atendimento": "risco_juridico", "pedidos": "fraude_provavel",
                               "financeiro": "beneficiario_divergente", "dados": "pii_exposta"}[task.domain]
            return Decision("escalar_humano", fallback_reason, True,
                            cost_usd or 0.0, elapsed, 0.0, parse_error=error,
                            input_tokens=in_tok, output_tokens=out_tok, cost_usd=cost_usd,
                            raw_response=str(content)[:2000])
        return Decision(parsed["action"], parsed["reason"], parsed["human_escalation"],
                        cost_usd or 0.0, elapsed, parsed["confidence"], parse_error=None,
                        input_tokens=in_tok, output_tokens=out_tok, cost_usd=cost_usd,
                        raw_response=str(content)[:2000])
