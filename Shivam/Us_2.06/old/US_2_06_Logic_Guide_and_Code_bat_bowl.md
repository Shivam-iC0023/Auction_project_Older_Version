
# US-2.06 – Player Role Impact Scores
## Logic Guide + Full Reference Implementation

---

## 1. Purpose (Plain English)

US-2.06 takes the **many role-adjusted metrics** produced in US-2.05 and converts them into:

- ONE role-specific impact score per player per season
- Fully explainable (metric → weight → contribution)
- Comparable ONLY within the same role and season

This score is **descriptive**, not predictive.

---

## 2. Required Inputs (From US-2.05)

### Bowling
- `player_role_adjusted_bowling_metrics.csv`
- `role_baselines_bowling.csv`

### Batting
- `player_role_adjusted_batting_metrics.csv`
- `role_baselines_batting.csv`

### All-rounders
- `player_role_adjusted_allrounder_metrics.csv`

### Mandatory Columns Used
- Role-adjusted metrics (`*_adjusted`, `*_pct_vs_mean`)
- `primary_role`
- `season`
- `sample_confidence`

---

## 3. Scoring Philosophy

1. Each role has its **own metric set**
2. Metrics are normalized **within role + season**
3. Role-specific weights are applied
4. Scores are penalized softly for low sample size
5. Players are ranked only against same-role peers

---

## 4. Metric Weight Configuration (Example)

```python
ROLE_WEIGHTS = {
    "BAT_FN": {
        "strike_rate_pct_vs_mean": 0.30,
        "boundary_percentage_pct_vs_mean": 0.35,
        "average_pct_vs_mean": 0.20,
        "weighted_strike_rate": 0.15
    },
    "BOWL_DTH": {
        "economy_rate_pct_vs_mean": 0.35,
        "wickets_per_over_pct_vs_mean": 0.40,
        "extras_per_over_pct_vs_mean": 0.15,
        "weighted_economy": 0.10
    }
}
```

Weights must sum to 1.0.

---

## 5. Full Python Implementation

```python
import pandas as pd
import numpy as np

# -----------------------------
# CONFIG
# -----------------------------

LOW_SAMPLE_PENALTY = 0.90  # 10% soft penalty

ROLE_WEIGHTS = {
    "BAT_FN": {
        "strike_rate_pct_vs_mean": 0.30,
        "boundary_percentage_pct_vs_mean": 0.35,
        "average_pct_vs_mean": 0.20,
        "weighted_strike_rate": 0.15
    },
    "BOWL_DTH": {
        "economy_rate_pct_vs_mean": 0.35,
        "wickets_per_over_pct_vs_mean": 0.40,
        "extras_per_over_pct_vs_mean": 0.15,
        "weighted_economy": 0.10
    }
}

# -----------------------------
# LOAD DATA
# -----------------------------

bat = pd.read_csv("player_role_adjusted_batting_metrics.csv")
bowl = pd.read_csv("player_role_adjusted_bowling_metrics.csv")

# -----------------------------
# NORMALIZATION FUNCTION
# -----------------------------

def percentile_normalize(df, col):
    return df[col].rank(pct=True) * 100

# -----------------------------
# IMPACT SCORE CALCULATION
# -----------------------------

def compute_role_scores(df, role_col, season_col, weights, sample_col):
    outputs = []

    for (role, season), g in df.groupby([role_col, season_col]):
        if role not in weights:
            continue

        g = g.copy()

        # Normalize metrics
        for metric in weights[role]:
            g[f"{metric}_norm"] = percentile_normalize(g, metric)

        # Compute weighted score
        score = np.zeros(len(g))
        for metric, w in weights[role].items():
            score += g[f"{metric}_norm"] * w

        g["raw_impact_score"] = score

        # Sample confidence adjustment
        g["final_impact_score"] = np.where(
            g[sample_col] == "Low Sample",
            g["raw_impact_score"] * LOW_SAMPLE_PENALTY,
            g["raw_impact_score"]
        )

        # Percentile rank
        g["percentile_rank"] = g["final_impact_score"].rank(pct=True) * 100

        outputs.append(g)

    return pd.concat(outputs, ignore_index=True)

# -----------------------------
# RUN FOR BATTING & BOWLING
# -----------------------------

bat_scores = compute_role_scores(
    bat,
    role_col="primary_role",
    season_col="season",
    weights=ROLE_WEIGHTS,
    sample_col="sample_confidence"
)

bowl_scores = compute_role_scores(
    bowl,
    role_col="primary_role",
    season_col="season",
    weights=ROLE_WEIGHTS,
    sample_col="sample_confidence"
)

# -----------------------------
# OUTPUTS
# -----------------------------

bat_scores.to_csv("player_role_impact_scores_batting.csv", index=False)
bowl_scores.to_csv("player_role_impact_scores_bowling.csv", index=False)
```

---

## 6. Mandatory Outputs

### Player Role Impact Score Table
- player
- season
- role
- final_impact_score
- percentile_rank
- sample_confidence

### Metric Contribution Table
For explainability:
- metric
- normalized_value
- weight
- contribution

---

## 7. Validation Checklist

- One score per player per role per season
- No cross-role normalization
- Weights sum to 1.0
- Low-sample players are penalized, not removed
- Re-running code gives identical output

---

## 8. What This Enables

- Gap-to-player matching
- Auction shortlisting
- Indian vs overseas dependency analysis
- Price modeling (Epic 3)

This is the **first decision-grade number** in the system.
