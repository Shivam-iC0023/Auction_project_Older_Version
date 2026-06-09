
# US-2.06 – Player Role Impact Scores  
## Beginner-Friendly Logic & Formula Guide (Explain-to-Anyone Version)

---

## 1. What is US-2.06? (In One Sentence)

US-2.06 converts many role-adjusted performance metrics into one simple impact score per player per role per season, so players can be ranked and compared fairly for auction planning.

This score is:
- NOT predictive
- NOT ML-based
- FULLY explainable

---

## 2. Inputs Used (From US-2.05)

### Batting Data
File:
- player_role_adjusted_batting_metrics.csv

Key columns used:
- strike_rate_pct_vs_mean
- average_pct_vs_mean
- boundary_percentage_pct_vs_mean
- weighted_strike_rate
- primary_role
- season
- sample_confidence

---

### Bowling Data
File:
- player_role_adjusted_bowling_metrics.csv

Key columns used:
- economy_rate_pct_vs_mean
- wickets_per_over_pct_vs_mean
- extras_per_over_pct_vs_mean
- weighted_economy
- primary_role
- season
- sample_confidence

---

### All-Rounder Data
File:
- player_role_adjusted_allrounder_metrics.csv

Key columns used:
- strike_rate_pct_vs_mean
- weighted_strike_rate
- economy_rate_pct_vs_mean
- weighted_economy
- sample_confidence_bat
- sample_confidence_bowl
- primary_role
- season

---

## 3. Global Rule Used Everywhere

### Low Sample Penalty

LOW_SAMPLE_PENALTY = 0.85

Meaning:
- If a player has limited data, their score is reduced by 15%
- Player is NOT removed
- This communicates uncertainty without hiding talent

---

## 4. Core Logic Pattern (Used Everywhere)

Role → Season → Normalize → Weight → Penalize → Rank

This ensures:
- No cross-role comparison
- No cross-season comparison
- Fair peer evaluation

---

## 5. Percentile Normalization (Most Important Concept)

Formula:
Percentile Score = Rank of value among peers × 100

Code:
df[column].rank(pct=True) * 100

Why this is used:
- Metrics have different units
- Percentiles put everything on same 0–100 scale
- 80 means better than 80% of peers

---

## 6. Batting Impact Score Logic

Roles Covered:
- BAT_PP
- BAT_ANC
- BAT_MO
- BAT_FN

Steps:
1. Filter players by role
2. Filter players by season
3. Convert each metric to percentile
4. Multiply each metric by its role-specific weight
5. Add all weighted metrics
6. Apply low sample penalty if needed
7. Rank players using percentile

Example formula (Finisher):
Raw Score =
SR_norm × 0.30 +
Boundary_norm × 0.35 +
Weighted_SR_norm × 0.20 +
Average_norm × 0.15

---

## 7. Bowling Impact Score Logic

Roles Covered:
- BOWL_PP
- BOWL_MO
- BOWL_DO

Formula:
Raw Score =
Wickets_norm × weight +
Economy_norm × weight +
Extras_norm × weight +
Weighted_Economy_norm × weight

Low-sample penalty and ranking work exactly the same as batting.

---

## 8. All-Rounder Impact Score Logic

All-rounders are treated in two parts.

### Batting Sub-Score:
Bat Score =
SR_norm × 0.60 +
Weighted_SR_norm × 0.40

### Bowling Sub-Score:
Bowl Score =
Economy_norm × 0.60 +
Weighted_Economy_norm × 0.40

### Combine by Role Type:

ALL_G:
Final Score = Bat × 0.50 + Bowl × 0.50

ALL_BT:
Final Score = Bat × 0.65 + Bowl × 0.35

ALL_B:
Final Score = Bat × 0.35 + Bowl × 0.65

---

## 9. Final Outputs

- player_role_impact_scores_batting.csv
- player_role_impact_scores_bowling.csv
- player_role_impact_scores_allrounders.csv

Each output contains:
- Raw impact score
- Final impact score
- Percentile rank
- Role and season context

---

## 10. One-Line Explanation You Can Say to Anyone

We compare players only against others doing the same job in the same season, convert all metrics to percentiles, apply role-specific importance, penalize small samples, and rank them fairly.

---

## 11. Key Takeaway

US-2.06 is about fair comparison, not prediction.

If you understand:
Normalize → Weight → Penalize → Rank

You understand the entire story.
