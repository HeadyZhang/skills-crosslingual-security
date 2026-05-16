"""
Compute Cohen's kappa between LLM and human annotations on the
50-finding code-level annotation sample.

Inputs (in this directory):
  code_level_annotations.csv   -- LLM rater labels (column: annotator_label)
  code_level_human_labels.csv  -- human rater labels (column: YOUR_LABEL)

Usage: python3 compute_kappa.py
"""

import csv
import sys

def compute_kappa(y1, y2):
    """Compute Cohen's kappa without sklearn dependency."""
    n = len(y1)
    if n == 0:
        return 0.0

    labels = sorted(set(y1) | set(y2))
    # Build confusion matrix
    matrix = {}
    for a in labels:
        for b in labels:
            matrix[(a, b)] = 0
    for a, b in zip(y1, y2):
        matrix[(a, b)] += 1

    # Observed agreement
    po = sum(matrix[(l, l)] for l in labels) / n

    # Expected agreement
    pe = 0
    for l in labels:
        row_sum = sum(matrix[(l, b)] for b in labels) / n
        col_sum = sum(matrix[(a, l)] for a in labels) / n
        pe += row_sum * col_sum

    if pe == 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


# Read LLM-rater annotations
claude = {}
with open("code_level_annotations.csv", encoding='utf-8') as f:
    for i, row in enumerate(csv.DictReader(f)):
        claude[i+1] = row['annotator_label']

# Read human annotations
human = {}
with open("code_level_human_labels.csv", encoding='utf-8') as f:
    for row in csv.DictReader(f):
        idx = int(row['#'])
        label = row['YOUR_LABEL'].strip().upper()
        if label in ('TP', 'FP'):
            human[idx] = label

if not human:
    print("ERROR: No human labels found in code_level_human_labels.csv")
    print("Fill the YOUR_LABEL column with TP or FP first.")
    sys.exit(1)

# Align
indices = sorted(set(claude.keys()) & set(human.keys()))
y_claude = [claude[i] for i in indices]
y_human = [human[i] for i in indices]

kappa = compute_kappa(y_human, y_claude)
agree = sum(1 for a, b in zip(y_human, y_claude) if a == b)

print(f"{'='*50}")
print(f"Cohen's Kappa Analysis")
print(f"{'='*50}")
print(f"Findings compared: {len(indices)}")
print(f"Agreement: {agree}/{len(indices)} = {agree/len(indices)*100:.1f}%")
print(f"Cohen's kappa: {kappa:.3f}")

if kappa >= 0.81:
    interp = "almost perfect"
elif kappa >= 0.61:
    interp = "substantial"
elif kappa >= 0.41:
    interp = "moderate"
elif kappa >= 0.21:
    interp = "fair"
else:
    interp = "slight"
print(f"Interpretation: {interp}")

# Disagreements
disagree = [(i, claude[i], human[i]) for i in indices if claude[i] != human[i]]
if disagree:
    print(f"\nDisagreements ({len(disagree)}):")
    for i, c, h in disagree:
        print(f"  #{i}: Claude={c}, Human={h}")

# Human ground truth stats
human_tp = sum(1 for i in indices if human[i] == 'TP')
human_fp = sum(1 for i in indices if human[i] == 'FP')
print(f"\nHuman ground truth: {human_tp} TP, {human_fp} FP")
if len(indices) > 0:
    print(f"Scanner precision (human GT): {human_tp}/{len(indices)} = {human_tp/len(indices)*100:.1f}%")

# LaTeX output
print(f"\n{'='*50}")
print(f"FOR PAPER:")
print(f"{'='*50}")
print(f"Cohen's $\\kappa = {kappa:.2f}$ ({interp} agreement, $n = {len(indices)}$)")
print(f"Scanner precision on annotated subset: {human_tp}/{len(indices)} ({human_tp/len(indices)*100:.1f}\\%)")
