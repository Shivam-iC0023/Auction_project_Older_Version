# US-2.12 – Sub-Track B  

---

# 5️⃣ fit_score

## What it means
Composite score (0 to 1 scale) showing how well a player solves a specific gap.

Higher value = better alignment.

---

## Why we use this column

Performance alone is not enough.

We need a score that combines:

1. Role performance strength  
2. Gap severity relevance  
3. Scarcity alignment  
4. Blueprint alignment  
5. Tactical flexibility  

This makes the score strategic, not just statistical.

---

## How it is calculated

All components are normalized between 0 and 1.

### 1. Performance Score

Formula:
```
performance_score = impact_percentile / 100
```

Meaning:
- 1 = top performer in role
- 0.5 = average performer

---

### 2. Severity Alignment

Formula:
```
severity_alignment = adjusted_severity_score / max_severity
```

Meaning:
Higher priority gaps increase the importance of strong players.

---

### 3. Scarcity Score

Logic:
Indian players get higher score when Indian scarcity tier is High.

Example mapping:

```
High scarcity + Indian → 1.0
Moderate + Indian → 0.7
Indian (normal) → 0.5
Overseas → 0.3
```

Meaning:
Scarce Indian roles increase value of Indian candidates.

---

### 4. Blueprint Score

Formula:
```
blueprint_score = Lift / max(Lift)
```

Meaning:
Roles with higher historical winning importance get stronger weight.

---

### 5. Flexibility Score

Currently approximated as performance strength.

Meaning:
Stronger players assumed more tactically usable.

---

## Final Composite Formula

```
fit_score =
0.30 * performance_score
+ 0.20 * severity_alignment
+ 0.20 * scarcity_score
+ 0.15 * blueprint_score
+ 0.15 * flexibility_score
```

All weights sum to 1.

---

## How to Interpret fit_score Values

Example values:

| Score | Meaning |
|-------|---------|
| 0.90+ | Excellent alignment |
| 0.75  | Strong solution |
| 0.60  | Moderate solution |
| 0.50  | Minimum acceptable |
| <0.45 | Weak alignment |


# 6️⃣ fit_class

## What it means
Category assigned based on ranking percentile within each gap.

---

## Why we use it

Management prefers decision categories rather than raw decimals.

It converts numeric ranking into action tiers.

---

## How it is calculated

Players are ranked within:

```
auction_season + team_id + role
```

Then percentile is assigned:

| Percentile Range | Class |
|------------------|--------|
| Top 25%          | Ideal Fit |
| 25–60%           | Strong Fit |
| 60–85%           | Acceptable Fit |
| Bottom 15%       | Poor Fit |

---

## What Each Class Means

### Ideal Fit
Primary auction target.

### Strong Fit
Backup option.

### Acceptable Fit
Budget or fallback option.

### Poor Fit
Not strategically aligned for this gap.

---