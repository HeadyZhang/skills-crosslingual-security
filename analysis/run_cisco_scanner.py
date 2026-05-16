"""Run Cisco Skill Scanner v2.0.9 over a metadata-indexed Skills corpus.

Expects each metadata entry to provide `repo` (`owner/name`) and `path`
to a public `SKILL.md`. Skill files are fetched on demand from the
GitHub raw endpoint, scanned, and the structured findings are written
to the output JSON.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

import urllib.request


RAW_URL = "https://raw.githubusercontent.com/{repo}/HEAD/{path}"


def fetch(repo: str, path: str) -> str | None:
    url = RAW_URL.format(repo=repo, path=path)
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception:
        return None


def scan_skill(skill_text: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        skill_path = Path(tmp) / "SKILL.md"
        skill_path.write_text(skill_text, encoding="utf-8")
        proc = subprocess.run(
            ["cisco-skill-scanner", "scan", str(skill_path), "--json"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError:
            return {"error": "parse_failure", "raw": proc.stdout[:500]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Skills metadata JSON")
    parser.add_argument("--output", required=True, help="Results JSON")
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
                "source": m.get("source", ""),
                "repo": m["repo"],
                "error": "fetch_failed",
                "findings": [],
            })
            continue
        scan = scan_skill(text)
        out.append({
            "skill": m["file"],
            "language": m.get("language", ""),
            "source": m.get("source", ""),
            "repo": m["repo"],
            "is_safe": scan.get("is_safe"),
            "max_severity": scan.get("max_severity"),
            "finding_count": len(scan.get("findings", [])),
            "findings": scan.get("findings", []),
        })
        if (i + 1) % 50 == 0:
            print(f"[{i + 1}/{len(metadata)}] scanned")

    with open(args.output, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote {len(out)} entries to {args.output}")


if __name__ == "__main__":
    main()
