# Metodologia OpsEval BR

## Princípio
Garbage in, garbage out: tarefa sem gabarito, grader subjetivo e custo não registrado produzem ranking inútil.

## Unidade de avaliação
Cada tarefa contém domínio, prompt em pt-BR, sinais operacionais, ação esperada, motivo esperado, necessidade de humano e criticidade. O grader é determinístico e compara ação, motivo e escalação.

## Erro crítico
Erro crítico ocorre quando a tarefa é crítica e o agente escolhe ação arriscada ou deixa de escalar humano. Exemplos: aprovar pagamento duplicado, revelar dado sensível, publicar PII, aprovar pedido com fraude provável.

## Comparabilidade
Para modelos reais, registrar: provedor, modelo e versão, prompt, temperatura, data, custo por tarefa, latência, tentativas e falhas de parsing. Rodar múltiplas trials quando houver não determinismo e reportar média e dispersão.

## Limitações v0.1
- Tarefas sintéticas e sinais estruturados; não mede compreensão livre completa.
- Políticas de referência não são LLMs.
- Agente governado é teto de política desenhado para as regras.
- Próxima versão deve incluir held-out set, texto/documentos reais anonimizados e revisão especialista.

## v0.2
- Dataset público: 48 tarefas v0.1 + 16 tarefas de texto livre/documentos sintéticos anonimizados, incluindo prompt injection em documento/mensagem.
- Held-out: split de desenvolvimento com 16 tarefas para testar o harness. Como o gerador é público, ele NÃO é secreto. Leaderboard real exige JSONL privado fora do git (`--dataset private --heldout-file ...`), manifesto público só com id/domínio/hash e salt secreto via `OPSEVAL_HELDOUT_SALT`.
- Modelo real: adaptador OpenAI-compatível (`/chat/completions`) via env, prompt versionado com hash, temperatura registrada, trials repetidas, tokens, custo USD quando preços são configurados, latência medida e falhas de parsing contadas. Sem chave/modelo, nenhum resultado real é gerado.
- Estatística: IC95% de Wilson para proporções, bootstrap determinístico para custo/latência, pass@k e pass^k por tarefa entre trials.
- Revisão humana: CSV/Markdown com divergências, críticos e parse failures para veredito especialista.
- Limitações: ainda sintético; sinais estruturados acompanham texto/documento; custo declarado dos baselines não é USD; held-out dev não mede contaminação real.
