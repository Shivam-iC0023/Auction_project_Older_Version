# US-2.13 — Sub-Track A  
# Output Column Explanation  
(Internal Capability Sufficiency Assessment)

---

#  What Was Our Task? (2–3 Line Explanation)

Our task was to decide whether a role gap can be managed internally or requires an auction buy.

We measured internal strength using:

- Player performance
- Depth (number of eligible players)
- Structural risk
- Availability reliability

The final output helps us decide:
 Buy or No-Buy for each priority gap.

---

#  Output Columns

Final Output Contains:

- auction_season  
- team_id  
- role  
- sufficiency_score  
- sufficiency_class  

Below is detailed explanation of the two most important columns.

---

# 1️ sufficiency_score

## What Is It?

`sufficiency_score` is a number between 0 and 1.

It tells us:

 How strong our internal squad is for this role.

Higher number = stronger internal coverage.  
Lower number = weaker internal coverage.

---

## How Did We Get This Column?

We calculated it using this formula:

```
sufficiency_score =
0.4 * competence_score
+ 0.3 * depth_score
+ 0.2 * structural_stability
+ 0.1 * availability_score
```

Where:

- competence_score → average performance percentile of eligible players
- depth_score → number of eligible players vs ideal requirement
- structural_stability → penalty for SPOF or no Indian backup
- availability_score → penalty for low-confidence players

So this score is a weighted combination of internal strength factors.

---

## What Do Different Values Mean?

### 🔹 If sufficiency_score = 0.78

Meaning:

- Good performance players
- Enough backups
- No major structural risk
- Reliable availability

 Internal coverage is strong.
 Buying is NOT necessary.

---

### 🔹 If sufficiency_score = 0.45

Meaning:

- Moderate performance
- Limited depth
- Some structural or availability risk

 Internal coverage is risky but manageable.
 Buying depends on budget and strategy.

---

### 🔹 If sufficiency_score = 0.22

Meaning:

- Weak performers
- Very few backups
- Structural fragility
- High risk

 Internal coverage is weak.
 Buying is strongly recommended.

---

## Simple Interpretation Scale

| Score Range | Meaning |
|-------------|----------|
| 0.70 – 1.00 | Strong internal coverage |
| 0.40 – 0.70 | Moderate / risky coverage |
| 0.00 – 0.40 | Weak / unsafe coverage |

---

#  2️ sufficiency_class

## What Is It?

`sufficiency_class` is the category version of sufficiency_score.

Instead of numbers, it gives decision-friendly labels.

---

## How Did We Get This Column?

We applied simple classification rules:

```
If score ≥ 0.70 → "Sufficient"
If 0.40 ≤ score < 0.70 → "Borderline"
If score < 0.40 → "Insufficient"
```

So this column is derived directly from sufficiency_score.

---

## What Do Different Classes Mean?

###  Sufficient

Meaning:

Internal squad is strong enough.

Example:
- 2 good death bowlers
- One backup
- No structural risk

 No urgent need to buy.

---

###  Borderline

Meaning:

Internal coverage exists but is risky.

Example:
- 1 strong player
- 1 average backup
- Some structural concern

 Buying is optional but advisable if good opportunity arises.

---

###  Insufficient

Meaning:

Internal coverage is weak.

Example:
- Only one weak player
- No backup
- High structural risk

 Buying is necessary.

---

#  Simple Real-Life Example

Imagine you need 2 engineers for a project.

If:
- You have 3 skilled engineers → score high → Sufficient
- You have 1 skilled + 1 average → medium → Borderline
- You have 1 weak engineer → low → Insufficient

That is exactly how sufficiency works.

---

#  Final Meaning

- `sufficiency_score` → Numeric strength of internal coverage (0–1 scale)
- `sufficiency_class` → Decision-ready label (Sufficient / Borderline / Insufficient)

These columns help management decide:

 Should we rely on internal squad or go to auction?
