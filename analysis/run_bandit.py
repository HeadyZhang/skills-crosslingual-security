"""Run Bandit v1.8.0 on Python code blocks extracted from each SKILL.md."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import urllib.request


RAW_URL = "https://raw.githubusercontent.com/{repo}/HEAD/{path}"
PY_BLOCK_RE = re.compile(r"```(?:python|py)\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def fetch(repo: str, path: str) -> str | None:
    url = RAW_URL.format(repo=repo, path=path)
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception:
        return None


def extract_python_blocks(skill_text: str) -> list[str]:
    return [m.group(1) for m in PY_BLOCK_RE.finditer(skill_text)]


def bandit_scan(blocks: list[str]) -> list[dict]:
    if not blocks:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "extracted.py"
        path.write_text("\n\n".join(blocks), encoding="utf-8")
        proc = subprocess.run(
            ["bandit", "-r", str(path), "-f", "json", "--severity-level", "medium"],
            capture_output=True,
            text=True,
        )
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            return []
        return [
            {
                "test_id": r["test_id"],
                "severity": r["issue_severity"],
                "confidence": r["issue_confidence"],
                "text": r["issue_text"],
            }
            for r in data.get("results", [])
        ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    metadata = json.load(open(args.input))
    if args.limit:
        metadata = metadata[: args.limit]

    out = []
    for i, m in enumerate(metadata):
        text = fetch(m["repo"], m["path"])
        if text is None:
            out.append({
                "skill": m["file"],
                "language": m.get("language", ""),
                "error": "fetch_failed",
                "findings": [],
            })
            continue
        blocks = extract_python_blocks(text)
        findings = bandit_scan(blocks)
        out.append({
            "skill": m["file"],
            "language": m.get("language", ""),
            "n_python_blocks": len(blocks),
            "findings": findings,
        })
        if (i + 1) % 100 == 0:
            print(f"[{i + 1}/{len(metadata)}] processed")

    with open(args.output, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote {len(out)} entries to {args.output}")


if __name__ == "__main__":
    main()
