# Do Agent Skills Speak Safety in Every Language?

Dataset and analysis artifacts for the paper *Do Agent Skills Speak Safety in Every Language? A Cross-Lingual Security Analysis of the Skills Ecosystem*, accepted at the First Workshop on Agent Skills (Agent Skills '26), May 26, 2026, San Jose, CA.

## Overview

This repository contains the dataset, analysis scripts, and annotations for our cross-lingual security analysis of 3,656 real-world Agent Skills across 8 languages.

**Key findings:**

- Code-level security findings (command injection, hardcoded secrets, prompt injection) affect 2.3% of Skills with **no significant cross-lingual difference**.
- Behavioral flags are **3--5x higher** for non-English Skills (p < 0.001, Bonferroni-corrected), driven by scanner heuristics calibrated for English documentation.
- Manual precision assessment: EN behavioral precision 10%, JA behavioral precision 0% --- confirming a **multilingual calibration gap** in Skills security tooling.

## Repository structure

```
data/               Skills metadata (3,656 Skills, 8 languages, 1,380 repos)
analysis/           Scanning and statistical analysis scripts
annotations/        Ground truth annotations (code-level + behavioral)
results/            Scanner outputs and statistical test results
paper/              Camera-ready PDF (optional)
```

## Reproducing the analysis

### Requirements

```bash
pip install -r analysis/requirements.txt
pip install cisco-ai-skill-scanner==2.0.9
pip install bandit==1.8.0
```

### Run analysis

```bash
# Step 1: Run Cisco Skill Scanner on the dataset
python analysis/run_cisco_scanner.py --input data/skills_metadata.json --output results/cisco_scanner_results.json

# Step 2: Run Bandit baseline
python analysis/run_bandit.py --input data/skills_metadata.json --output results/bandit_results.json

# Step 3: Cross-lingual statistical analysis
python analysis/cross_lingual_analysis.py --results results/cisco_scanner_results.json --output results/cross_lingual_stats.json

# Step 4: Annotation agreement
python annotations/compute_kappa.py
```

## Dataset

The dataset contains metadata for 3,656 real-world Skills collected from three sources:

- Community-curated registries (1,414 Skills)
- Platform-official repositories from major agent platforms (208 Skills)
- GitHub code search for public `SKILL.md` files (2,034 Skills)

| Language | Skills | Repos |
|----------|--------|-------|
| English  | 2,734  | 737 |
| Chinese  | 330    | 257 |
| Japanese | 227    | 175 |
| Spanish  | 163    | 87 |
| Korean   | 113    | 89 |
| Portuguese | 51   | --- |
| German   | 26     | --- |
| French   | 12     | --- |

The dataset contains metadata only (file paths, language labels, source, repo info, SHA-256 hashes). Original `SKILL.md` files are not redistributed; use the `repo` and `path` fields to retrieve them from their public origins.

## Known limitations

- 23% of Japanese entries lack YAML frontmatter and may be non-Skill files (game documentation, portfolio pages) that reuse the `SKILL.md` filename.
- Portuguese and German samples are small (n=51 and n=26).
- Collection source and language are partially confounded for Portuguese (75% from one registry).

## Citation

```bibtex
@inproceedings{zhang2026skills,
  title={Do Agent Skills Speak Safety in Every Language? A Cross-Lingual Security Analysis of the Skills Ecosystem},
  author={Zhang, Haiyue and Yuan, Aojie and Nian, Yi and Zhao, Yue},
  booktitle={The First Workshop on Agent Skills (Agent Skills '26)},
  year={2026}
}
```

## License

This work is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
