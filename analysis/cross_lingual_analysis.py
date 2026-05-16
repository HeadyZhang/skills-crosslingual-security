"""Cross-lingual statistical analysis for the Agent Skills security paper.

Reads Cisco Skill Scanner per-Skill results and computes:
  * Fisher's exact tests (EN vs each other language) per finding tier
  * Bonferroni-corrected significance thresholds
  * Wilson 95% confidence intervals for behavioral rates
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import proportion_confint


TIERS = ("security", "behavioral", "policy")

CATEGORY_TIER = {
    # security tier
    "command_injection": "security",
    "prompt_injection": "security",
    "hardcoded_secrets": "security",
    "obfuscation": "security",
    "supply_chain": "security",
    # behavioral tier
    "social_engineering": "behavioral",
    "autonomy_abuse": "behavioral",
    "tool_chaining_abuse": "behavioral",
    # policy tier
    "policy_violation": "policy",
}


def classify(category: str) -> str:
    return CATEGORY_TIER.get(category, "policy")


def compute_wilson_ci(x: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    lo, hi = proportion_confint(x, n, alpha=alpha, method="wilson")
    return lo * 100, hi * 100


def per_language_tier_counts(results: list[dict]) -> tuple[dict, Counter]:
    lang_tier_counts: dict = defaultdict(lambda: defaultdict(int))
    lang_totals: Counter = Counter()
    for entry in results:
        lang = entry.get("language", "EN")
        lang_totals[lang] += 1
        seen_tiers: set = set()
        for finding in entry.get("findings", []):
            tier = classify(finding.get("category", ""))
            seen_tiers.add(tier)
        for tier in seen_tiers:
            lang_tier_counts[lang][tier] += 1
    return lang_tier_counts, lang_totals


def run_analysis(results_path: str, output_path: str) -> None:
    results = json.load(open(results_path))
    lang_tier_counts, lang_totals = per_language_tier_counts(results)

    languages = [
        lang for lang in lang_totals
        if lang_totals[lang] >= 20 and lang != "EN"
    ]
    n_tests = len(languages) * len(TIERS)
    alpha_corrected = 0.05 / n_tests if n_tests else 0.05

    tests = []
    for lang in languages:
        for tier in TIERS:
            en_pos = lang_tier_counts["EN"][tier]
            en_neg = lang_totals["EN"] - en_pos
            other_pos = lang_tier_counts[lang][tier]
            other_neg = lang_totals[lang] - other_pos
            table = np.array([[en_pos, en_neg], [other_pos, other_neg]])
            _, p = fisher_exact(table)
            tests.append({
                "comparison": f"EN vs {lang}",
                "tier": tier,
                "en_rate": en_pos / lang_totals["EN"] * 100,
                "other_rate": other_pos / lang_totals[lang] * 100,
                "p_value": p,
                "significant": p < alpha_corrected,
            })

    cis = {}
    for lang in lang_totals:
        x = lang_tier_counts[lang]["behavioral"]
        n = lang_totals[lang]
        lo, hi = compute_wilson_ci(x, n)
        cis[lang] = {"rate": x / n * 100, "ci_lo": lo, "ci_hi": hi, "n": n}

    output = {
        "n_skills": sum(lang_totals.values()),
        "n_languages": len(lang_totals),
        "alpha_corrected": alpha_corrected,
        "n_tests": n_tests,
        "tests": tests,
        "wilson_cis": cis,
    }
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)

    print("=== Cross-Lingual Analysis ===")
    print(f"Skills: {output['n_skills']}, Languages: {output['n_languages']}")
    print(f"Bonferroni-corrected alpha: {alpha_corrected:.4f}")
    print("\nSignificant tests:")
    for t in tests:
        if t["significant"]:
            print(
                f"  {t['comparison']} ({t['tier']}): "
                f"{t['en_rate']:.1f}% vs {t['other_rate']:.1f}%, p={t['p_value']:.6f}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True, help="Cisco scanner results JSON")
    parser.add_argument("--output", required=True, help="Output stats JSON")
    args = parser.parse_args()
    run_analysis(args.results, args.output)
