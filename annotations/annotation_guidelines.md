# Annotation guidelines

## Code-level findings (50-sample)

Each finding is labeled **TP** (True Positive) or **FP** (False Positive).

### TP criteria

- The finding corresponds to a real security vulnerability per its CWE definition.
- A malicious Skill author could exploit this pattern to cause harm.

### FP criteria

- The finding incorrectly identifies the code pattern (e.g., documentation discussing credentials vs. containing them).
- The flagged value is a placeholder (e.g., `your_api_key_here`).
- The context is test/example code explicitly marked as non-production.

## Behavioral findings (20 EN + 20 JA samples)

Each flagged Skill is assessed for **description clarity**.

### Clear description (FP)

- The description contains >=1 sentence describing the Skill's functionality in the Skill's primary language.
- A translation tool may be used to verify non-English descriptions.

### Vague description (TP)

- The description is genuinely uninformative (e.g., single word "build", no functional description).
- The description is intentionally misleading (e.g., impersonating a trusted entity).

## Agreement reporting

We report Cohen's kappa for the code-level annotations between an LLM rater and a human rater on the same 50-finding sample. See `compute_kappa.py`.
