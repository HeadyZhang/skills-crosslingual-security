"""Reproduce Figure 1 (cross-lingual finding rates) from the paper."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cisco-stats", required=True, help="cisco_crosslingual_stats.json")
    parser.add_argument("--output", required=True, help="Output PDF path")
    args = parser.parse_args()

    stats = json.load(open(args.cisco_stats))
    order = ["EN", "ZH", "KO", "JA", "ES", "PT"]
    security = [stats["lang_stats"][lang]["security_rate"] for lang in order]
    behavioral = [stats["lang_stats"][lang]["behavioral_rate"] for lang in order]

    x = np.arange(len(order))
    width = 0.4

    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.bar(x - width / 2, security, width, color="#3a6ea5", label="Security findings")
    ax.bar(
        x + width / 2,
        behavioral,
        width,
        color="#d97a7a",
        hatch="//",
        edgecolor="black",
        label="Behavioral flags",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(order)
    ax.set_ylabel("Rate (%)")
    ax.set_ylim(0, 38)
    ax.legend(loc="upper left", fontsize=8)

    for i, (s, b) in enumerate(zip(security, behavioral)):
        ax.text(i - width / 2, s + 0.4, f"{s:.1f}", ha="center", fontsize=7, rotation=45)
        ax.text(i + width / 2, b + 0.4, f"{b:.1f}", ha="center", fontsize=7, rotation=45)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
