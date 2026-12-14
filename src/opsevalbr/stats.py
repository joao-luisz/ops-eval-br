from __future__ import annotations
import math, random, statistics

def wilson_ci(successes: int, n: int, z: float = 1.96) -> dict:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        return {"estimate": None, "low": None, "high": None, "n": 0, "method": "wilson_95"}
    p = successes / n
    denom = 1 + z*z/n
    centre = (p + z*z/(2*n)) / denom
    half = (z * math.sqrt((p*(1-p) + z*z/(4*n)) / n)) / denom
    return {"estimate": round(p, 4), "low": round(max(0.0, centre-half), 4),
            "high": round(min(1.0, centre+half), 4), "n": n, "method": "wilson_95"}

def bootstrap_mean_ci(values, seed: int = 7, samples: int = 2000) -> dict:
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return {"mean": None, "low": None, "high": None, "n": 0, "method": "bootstrap_mean_95"}
    mean = statistics.fmean(vals)
    if len(vals) == 1:
        return {"mean": round(mean, 6), "low": round(mean, 6), "high": round(mean, 6),
                "n": 1, "method": "bootstrap_mean_95"}
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choice(vals) for _ in vals) for _ in range(samples))
    lo = means[int(0.025 * (samples - 1))]
    hi = means[int(0.975 * (samples - 1))]
    return {"mean": round(mean, 6), "low": round(lo, 6), "high": round(hi, 6),
            "n": len(vals), "method": "bootstrap_mean_95", "seed": seed}
