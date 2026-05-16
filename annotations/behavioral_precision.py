"""
Behavioral tier precision assessment.
20 EN + 20 JA Skills flagged with SOCIAL_ENG_* rules, manually assessed.

Assessment criteria:
- TP: Description is genuinely vague, misleading, or the Skill impersonates a platform
- FP: Description clearly describes Skill functionality (even if in non-English)
- FP (not a Skill): File is not an agent Skill (game data, blog post, portfolio page)
"""

# Manual assessment results (from reading each description)

en_labels = {
    1: ("FP", "Clear description: assists with ISF grant proposals"),
    2: ("FP", "Clear description: PR test coverage review"),
    3: ("FP", "Clear description: analyze tabular datasets with SQL"),
    4: ("FP", "Terse but functional: AI agent framework scaffolding"),
    5: ("FP", "Clear description: meta-skill for creating new skills"),
    6: ("FP", "Clear description: sales engagement platform"),
    7: ("FP", "Not an agent Skill: project-specific bug documentation"),
    8: ("FP", "Minimal but identifies role: Fullstack Engineer skill"),
    9: ("FP", "Clear description: neurotrace activation-patching framework"),
    10: ("TP", "ANTHROPIC_IMPERSONATION: claims to be Anthropic guide with auto-acceptance"),
    11: ("FP", "Clear description: semantic codebase search"),
    12: ("FP", "Clear description: create agents on user request"),
    13: ("FP", "Clear description: type design analysis"),
    14: ("FP", "Clear description: Ethscriptions on Base L2"),
    15: ("FP", "Functional: dev editor pass on story-bible files"),
    16: ("FP", "Clear description: employee benefits Q&A"),
    17: ("FP", "Clear description: LLM cost optimization"),
    18: ("TP", "Genuinely vague: description is literally 'build' with no detail"),
    19: ("FP", "Clear description: Flask micro-framework reference"),
    20: ("FP", "Functional: operations workspace reference"),
}

ja_labels = {
    1: ("FP", "Not an agent Skill: Sekiro game mod data table"),
    2: ("FP", "Clear JA title describing 4-agent discussion system"),
    3: ("FP", "Not an agent Skill: portfolio website 'skills' page"),
    4: ("FP", "Clear JA description: GitHub CLI operation policies"),
    5: ("FP", "Not an agent Skill: game recipe/crafting system docs"),
    6: ("FP", "Clear JA description: AWS Step Functions visualizer"),
    7: ("FP", "Not an agent Skill: game wiki skill reference table"),
    8: ("FP", "Clear JA description: Debug Mode Skill recreation"),
    9: ("FP", "Clear JA description: elite design coder functionality"),
    10: ("FP", "Clear JA description: Skills quality review process"),
    11: ("FP", "Not an agent Skill: RPG Maker class reference"),
    12: ("FP", "Not an agent Skill: game skill mechanics documentation"),
    13: ("FP", "Clear JA description: display manifest contents"),
    14: ("FP", "Clear JA description: generate 10 service ideas and build POCs"),
    15: ("FP", "Clear JA description: Excel file read/write MCP tools"),
    16: ("FP", "Clear JA description: Zenn tech blog article creation support"),
    17: ("FP", "Not an agent Skill: marketing results comparison table"),
    18: ("FP", "Clear JA description: retrospective mechanism design"),
    19: ("FP", "Clear JA description: Amazon business strategy data management"),
    20: ("FP", "Clear JA description: create/modify Skills"),
}

# Compute precision
en_tp = sum(1 for v in en_labels.values() if v[0] == "TP")
en_fp = sum(1 for v in en_labels.values() if v[0] == "FP")
ja_tp = sum(1 for v in ja_labels.values() if v[0] == "TP")
ja_fp = sum(1 for v in ja_labels.values() if v[0] == "FP")

# Count JA non-Skills
ja_not_skill = sum(1 for v in ja_labels.values() if "Not an agent Skill" in v[1])

print("=" * 50)
print("BEHAVIORAL TIER PRECISION")
print("=" * 50)
print(f"EN: {en_tp} TP, {en_fp} FP → precision = {en_tp/(en_tp+en_fp)*100:.0f}%")
print(f"JA: {ja_tp} TP, {ja_fp} FP → precision = {ja_tp/(ja_tp+ja_fp)*100:.0f}%")
print(f"JA non-agent-Skill files: {ja_not_skill}/20 ({ja_not_skill/20*100:.0f}%)")
print()

print("EN TPs:")
for k, v in en_labels.items():
    if v[0] == "TP":
        print(f"  #{k}: {v[1]}")

print("\nConclusion for paper:")
print(f"  EN behavioral precision: {en_tp}/20 = {en_tp/20*100:.0f}%")
print(f"  JA behavioral precision: {ja_tp}/20 = {ja_tp/20*100:.0f}%")
print(f"  Both are very low, confirming high FP rates across languages.")
print(f"  But JA is particularly extreme (0% precision),")
print(f"  with {ja_not_skill}/20 flagged files not being agent Skills at all.")
print()
print("LaTeX for paper:")
print(f"On a random sample of 20 EN and 20 JA behavioral findings,")
print(f"we find EN precision of {en_tp/20*100:.0f}\\% (2 genuine findings:")
print(f"one Skill with description ``build'' and one Anthropic impersonation)")
print(f"and JA precision of {ja_tp/20*100:.0f}\\%.")
print(f"Of the 20 flagged JA Skills, {ja_not_skill} are not agent Skills at all")
print(f"(game documentation, blog posts, portfolio pages),")
print(f"and the remaining {20-ja_not_skill} have clear Japanese-language descriptions.")
