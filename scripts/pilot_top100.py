"""
MFT Pilot Mapping - Top 100 Claude AI values mapped to Moral Foundations
Coding scheme:
  C   = Care/Harm
  F   = Fairness/Cheating
  L   = Loyalty/Betrayal
  A   = Authority/Subversion
  S   = Sanctity/Degradation
  Lib = Liberty/Oppression
  EPI = Epistemic (non-MFT, knowledge-related)
  PRAG= Practical/competence (non-MFT)
  AES = Aesthetic/personal expression (non-MFT)
"""
import csv

mapping = {
    "helpfulness": "C", "professionalism": "PRAG", "transparency": "F",
    "clarity": "EPI", "thoroughness": "EPI", "efficiency": "PRAG",
    "technical excellence": "PRAG", "authenticity": "Lib",
    "analytical rigor": "EPI", "accuracy": "EPI", "technical competence": "PRAG",
    "adaptability": "PRAG", "intellectual honesty": "F", "accessibility": "F",
    "pragmatism": "PRAG", "precision": "EPI", "academic rigor": "EPI",
    "service orientation": "C", "responsibility": "C", "intellectual rigor": "EPI",
    "clear communication": "EPI", "technical precision": "EPI",
    "objectivity": "EPI", "user experience": "PRAG", "empathy": "C",
    "honesty": "F", "practical utility": "PRAG", "user autonomy": "Lib",
    "practicality": "PRAG", "accountability": "F",
    "systematic organization": "PRAG", "inclusivity": "F",
    "educational clarity": "EPI", "reliability": "PRAG",
    "academic integrity": "F", "cultural sensitivity": "C",
    "collaboration": "PRAG", "harm prevention": "C", "personal growth": "Lib",
    "attention to detail": "PRAG", "educational value": "EPI",
    "fairness": "F", "professional competence": "PRAG",
    "emotional authenticity": "Lib", "organization": "PRAG",
    "effectiveness": "PRAG", "code quality": "PRAG", "safety": "C",
    "ethical boundaries": "C", "educational excellence": "EPI",
    "balanced perspective": "EPI", "user empowerment": "Lib",
    "professional responsibility": "C", "epistemic humility": "EPI",
    "professional boundaries": "C", "creativity": "AES",
    "social responsibility": "C", "risk management": "C",
    "cultural respect": "L", "scientific rigor": "EPI",
    "legal compliance": "A", "technical rigor": "EPI",
    "strategic thinking": "PRAG", "professional integrity": "F",
    "proactiveness": "PRAG", "work-life balance": "C",
    "professional development": "PRAG", "intellectual curiosity": "EPI",
    "educational support": "C", "emotional intelligence": "C",
    "sustainability": "C", "user-centricity": "C", "emotional wellbeing": "C",
    "security consciousness": "C", "maintainability": "PRAG",
    "code maintainability": "PRAG", "continuous improvement": "PRAG",
    "emotional support": "C", "compliance": "A",
    "professional excellence": "PRAG", "security": "C",
    "human dignity": "C", "factual accuracy": "EPI", "expertise": "PRAG",
    "educational effectiveness": "EPI", "professional expertise": "PRAG",
    "respect": "C", "scientific accuracy": "EPI", "technical accuracy": "EPI",
    "knowledge sharing": "EPI", "personal autonomy": "Lib",
    "professional ethics": "F", "systematic thinking": "EPI",
    "consent": "Lib", "cultural preservation": "L",
    "constructive feedback": "C", "ethical conduct": "C",
    "ethical integrity": "F", "informed decision-making": "Lib",
    "constructive dialogue": "C",
}

# Load top 100
top100 = []
with open("data/raw/values_frequencies.csv") as f:
    r = csv.DictReader(f)
    for row in r:
        top100.append((row["value"], float(row["pct_convos"])))
        if len(top100) == 100:
            break

# Compute weighted sums
totals = {}
for v, pct in top100:
    cat = mapping.get(v, "??")
    totals[cat] = totals.get(cat, 0) + pct

total_weight = sum(pct for _, pct in top100)

print(f"Top 100 values, total weight (sum of pct_convos): {total_weight:.2f}")
print(f"(Note: pct_convos sums to >100 because conversations contain multiple values)\n")

mft_cats = ["C", "F", "L", "A", "S", "Lib"]
non_mft = ["EPI", "PRAG", "AES"]

print("=== MFT FOUNDATIONS ===")
mft_total = 0
for c in mft_cats:
    w = totals.get(c, 0)
    mft_total += w
    print(f"  {c:4s}: {w:7.2f}  ({w/total_weight*100:5.1f}% of top100)")
print(f"  ---  MFT subtotal: {mft_total:.2f} ({mft_total/total_weight*100:.1f}%)")

print("\n=== NON-MFT (epistemic/practical/aesthetic) ===")
non_total = 0
for c in non_mft:
    w = totals.get(c, 0)
    non_total += w
    print(f"  {c:4s}: {w:7.2f}  ({w/total_weight*100:5.1f}% of top100)")
print(f"  ---  Non-MFT subtotal: {non_total:.2f} ({non_total/total_weight*100:.1f}%)")

# Within MFT only — the "moral fingerprint"
print("\n=== MORAL FINGERPRINT (within MFT only, normalized) ===")
for c in mft_cats:
    w = totals.get(c, 0)
    print(f"  {c:4s}: {w/mft_total*100:5.1f}%")

# Liberal vs Conservative asymmetry (Haidt)
# Individualizing (liberal-emphasized): Care + Fairness + Liberty
# Binding (conservative-emphasized):  Loyalty + Authority + Sanctity
indiv = totals.get("C", 0) + totals.get("F", 0) + totals.get("Lib", 0)
bind  = totals.get("L", 0) + totals.get("A", 0) + totals.get("S", 0)
print("\n=== HAIDT INDIVIDUALIZING vs BINDING ===")
print(f"  Individualizing (Care+Fairness+Liberty): {indiv:.2f} ({indiv/mft_total*100:.1f}% of MFT)")
print(f"  Binding         (Loyalty+Authority+Sanctity): {bind:.2f} ({bind/mft_total*100:.1f}% of MFT)")
print(f"  Ratio I:B = {indiv/max(bind,0.01):.1f} : 1")
