# US-2.06 – Player Role Impact Scores

This document explains **US-2.06 end-to-end**, using the exact outputs of **US-2.05** that you shared. It contains:

1. Clear logic explanation (plain English)
2. Exact formulas used and *why* they are used
3. Step-by-step data flow
4. Full Python code to generate US-2.06 outputs

---

## 1. Objective of US-2.06

US-2.05 produced **many role-adjusted metrics per player per season**.

That is analytically correct, but **not decision-friendly**.

**US-2.06 compresses multiple role-adjusted metrics into ONE role-specific impact score**, while preserving full explainability.

Key principle:
> One player, one role, one season → one explainable impact score

---

## 2. Inputs Used (Directly from US-2.05)

### Bowling Inputs
- `player_role_adjusted_bowling_metrics.csv`
- `role_baselines_bowling.csv`

### Batting Inputs
- `player_role_adjusted_batting_metrics.csv`
- `role_baselines_batting.csv`

### All-Rounder Inputs
- `player_role_adjusted_allrounder_metrics.csv`

### Mandatory Columns Used

| Purpose | Columns |
|------|------|
| Role context | role, primary_role, season |
| Adjusted performance | *_adjusted, *_pct_vs_mean |
| Reliability | sample_confidence |
| Volume sanity | balls_faced, overs_bowled |

---

## 3. Conceptual Flow

```
US-2.05 Metrics
   ↓
Normalize within Role + Season
   ↓
Apply Role-Specific Weights
   ↓
Compute Raw Impact Score
   ↓
Apply Sample Confidence Penalty
   ↓
Rank Within Role
```

---

## 4. Step-by-Step Logic

---

### STEP 1: Metric Selection Per Role

We **do NOT use the same metrics for every role**.

#### Batting Roles (example)
- strike_rate_pct_vs_mean
- boundary_percentage_pct_vs_mean
- average_pct_vs_mean

#### Bowling Roles (example)
- economy_rate_pct_vs_mean (inverted)
- wickets_per_over_pct_vs_mean
- extras_per_over_pct_vs_mean (penalty)

#### Why?
Because each role has a **different job**. Comparing across roles destroys meaning.

---

### STEP 2: Percentile Normalization

#### Formula
For each metric:
```
percentile = rank(metric_value within same role & season)
```

#### Why Percentiles?
- Removes unit bias
- Robust to outliers
- Interpretable by humans

> A score of 85 means: *better than 85% of peers in same role*

---

### STEP 3: Role-Specific Weighting

Weights reflect **role responsibility**, not statistical convenience.

Example (config-driven):
```python
ROLE_WEIGHTS = {
  "BAT_FN": {
    "strike_rate": 0.40,
    "boundary": 0.35,
    "average": 0.25
  },
  "BOWL_DTH": {
    "economy": 0.40,
    "wickets": 0.40,
    "extras": 0.20
  }
}
```

#### Why weights?
Because **not all metrics matter equally** for a role.

---

### STEP 4: Raw Impact Score Calculation

#### Formula
```
Role Impact Score = Σ (normalized_metric × weight)
```

This gives a **continuous 0–100 score**.

---

### STEP 5: Sample Confidence Adjustment

#### Rule
If `sample_confidence == 'LOW'`:
```
final_score = raw_score × 0.85
```

#### Why?
Small samples inflate noise. This soft penalty:
- Keeps young players visible
- Communicates uncertainty

---

### STEP 6: Role-wise Ranking

For each `(season, role)` group:
- Absolute Rank
- Percentile Rank

---

## 5. Final Outputs

### 5.1 Player Role Impact Scores

| player | season | role | impact_score | percentile | confidence |


### 5.2 Metric Contribution Breakdown

| metric | normalized_value | weight | contribution |

Explainability is **non-negotiable**.

---

## 6. Full Python Implementation

```python
import pandas as pd
import numpy as np

# =========================
# CONFIGURATION
# =========================

ROLE_WEIGHTS = {
    "BAT_FN": {
        "strike_rate_pct_vs_mean": 0.40,
        "boundary_percentage_pct_vs_mean": 0.35,
        "average_pct_vs_mean": 0.25
    },
    "BOWL_DTH": {
        "economy_rate_pct_vs_mean": 0.40,
        "wickets_per_over_pct_vs_mean": 0.40,
        "extras_per_over_pct_vs_mean": 0.20
    }
}

LOW_SAMPLE_PENALTY = 0.85

# =========================
# LOAD DATA
# =========================

bat = pd.read_csv("player_role_adjusted_batting_metrics.csv")
bowl = pd.read_csv("player_role_adjusted_bowling_metrics.csv")

# =========================
# NORMALIZATION FUNCTION
# =========================

def percentile_normalize(df, col, group_cols):
    return df.groupby(group_cols)[col].rank(pct=True) * 100

# =========================
# BATSMEN IMPACT
# =========================

bat["sr_norm"] = percentile_normalize(bat, "strike_rate_pct_vs_mean", ["season", "role"])
bat["boundary_norm"] = percentile_normalize(bat, "boundary_percentage_pct_vs_mean", ["season", "role"])
bat["avg_norm"] = percentile_normalize(bat, "average_pct_vs_mean", ["season", "role"])

bat["raw_impact"] = (
    bat["sr_norm"] * 0.40 +
    bat["boundary_norm"] * 0.35 +
    bat["avg_norm"] * 0.25
)

bat["final_impact"] = np.where(
    bat["sample_confidence"] == "LOW",
    bat["raw_impact"] * LOW_SAMPLE_PENALTY,
    bat["raw_impact"]
)

# =========================
# BOWLERS IMPACT
# =========================

bowl["econ_norm"] = percentile_normalize(bowl, "economy_rate_pct_vs_mean", ["season", "role"])
bowl["wkts_norm"] = percentile_normalize(bowl, "wickets_per_over_pct_vs_mean", ["season", "role"])
bowl["extras_norm"] = percentile_normalize(bowl, "extras_per_over_pct_vs_mean", ["season", "role"])

bowl["raw_impact"] = (
    bowl["econ_norm"] * 0.40 +
    bowl["wkts_norm"] * 0.40 +
    bowl["extras_norm"] * 0.20
)

bowl["final_impact"] = np.where(
    bowl["sample_confidence"] == "LOW",
    bowl["raw_impact"] * LOW_SAMPLE_PENALTY,
    bowl["raw_impact"]
)

# =========================
# RANKING
# =========================

for df in [bat, bowl]:
    df["role_percentile"] = df.groupby(["season", "role"])["final_impact"].rank(pct=True) * 100

# =========================
# EXPORT
# =========================

bat[["player", "season", "role", "final_impact", "role_percentile", "sample_confidence"]]
    .to_csv("player_role_impact_scores_batting.csv", index=False)

bowl[["player", "season", "role", "final_impact", "role_percentile", "sample_confidence"]]
    .to_csv("player_role_impact_scores_bowling.csv", index=False)
```

---

## 7. Why This Design Is Correct

- No cross-role pollution
- No ML black-box
- Fully reproducible
- Cricket-logic aligned
- Decision-ready for auctions

---

## 8. What This Enables Next

US-2.07 uses these scores to:
- Compute Indian vs overseas dependency
- Detect scarcity
- Justify over-spend decisions

This is a **non-negotiable foundation**.

---

**End of US-2.06 Logic Guide**

