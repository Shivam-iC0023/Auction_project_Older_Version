# US-2.13 — Sub-Track A  
# Internal Capability Sufficiency Assessment  
(Primary + Secondary Role Model with Confidence – Step-by-Step Logic Explanation)

---

# 🎯 Goal of This Task

We want to answer one simple question:

👉 Can this role gap be handled internally?  
Or do we really need to buy from auction?

We evaluate internal capability using:

- Primary role performance
- Secondary role flexibility
- Role competence strength
- Depth of eligible players
- Structural stability
- Availability reliability

The final output tells us whether internal squad strength is sufficient.

---

# 🔵 STEP 1 — Filter Only Important Gaps

```python
priority_gaps = gap_df[
    gap_df["adjusted_severity_category"].isin(["Critical", "Important"])
].copy()

priority_gaps.head()
```

## What This Means

We only analyse gaps that are:

- Critical
- Important

We ignore Optional gaps.

## Why We Do This

Because Optional gaps are low-risk and do not require strong intervention.

This step ensures we focus only on roles that may actually require auction action.

---

# 🔵 STEP 2 — Build Role Eligibility (Primary + Secondary)

Players can contribute to a role in two ways:

1. Primary role  
2. Secondary role  

We combine both to create a **complete role eligibility dataset**.

---

## STEP 2A — Primary Role Eligibility

```python
primary_roles = impact_df[[
    "player_id",
    "season",
    "primary_role",
    "rank_pct"
]].rename(columns={
    "primary_role": "role",
    "rank_pct": "impact_percentile"
})

primary_roles["role_type"] = "primary"
primary_roles["confidence"] = "High"
```

### What This Means

Primary role impact comes from the **player impact score dataset**.

Primary roles are treated with **high confidence** because this is the player's main role.

---

## STEP 2B — Secondary Role Eligibility

```python
secondary_roles = secondary_df[[
    "player_id",
    "season",
    "secondary_role",
    "secondary_impact_percentile",
    "confidence"
]].rename(columns={
    "secondary_role": "role",
    "secondary_impact_percentile": "impact_percentile"
})

secondary_roles["role_type"] = "secondary"
```

### What This Means

This dataset provides:

- secondary role
- performance percentile in that role
- confidence in that role classification

This allows us to measure how effective a player is in secondary roles.

---

## STEP 2C — Combine Primary + Secondary Roles

```python
role_eligibility = pd.concat([
    primary_roles,
    secondary_roles
], ignore_index=True)
```

Now each player can appear in multiple roles.

Example:

| player | role | role_type |
|------|------|------|
Player A | Anchor | Primary |
Player A | Finisher | Secondary |

---

# 🔵 STEP 3 — Attach Eligibility to Squad

```python
internal_roles = squad_df.merge(
    role_eligibility,
    on=["season", "player_id"],
    how="left"
)
```

## What This Means

We now keep only players who are part of the **team squad**.

Each internal player now has:

- eligible roles
- role performance percentile
- role confidence

---

# 🔵 STEP 4 — Convert Confidence to Weight

```python
confidence_map = {
    "High": 1.0,
    "Medium": 0.7,
    "Low": 0.4
}

internal_roles["confidence_weight"] = (
    internal_roles["confidence"]
    .map(confidence_map)
    .fillna(1)
)
```

## Why We Do This

Secondary roles may not always be reliable.

Confidence helps adjust how strongly we trust that role.

| Confidence | Weight |
|------|------|
High | 1.0 |
Medium | 0.7 |
Low | 0.4 |

Primary roles automatically get weight = 1.

---

# 🔵 STEP 5 — Compute Weighted Role Competence

```python
internal_roles["weighted_percentile"] = (
    internal_roles["impact_percentile"] *
    internal_roles["confidence_weight"]
)
```

This adjusts secondary role performance by confidence.

---

## Aggregate Role Competence

```python
role_competence = (
    internal_roles
    .groupby(["season", "team_id", "role"])
    .agg(
        avg_rank_pct=("weighted_percentile", "mean"),
        flexible_player_count=("player_id", "nunique")
    )
    .reset_index()
)
```

### What This Means

For each team and role we calculate:

- average role strength
- number of eligible players

---

## Convert Percentile to Score

```python
role_competence["competence_score"] = (
    role_competence["avg_rank_pct"] / 100
)
```

This converts the percentile scale into a **0–1 score**.

Example:

| Percentile | Competence Score |
|------|------|
70 | 0.70 |
45 | 0.45 |

---

# 🔵 STEP 6 — Merge Competence Back to Gaps

```python
priority_gaps = priority_gaps.merge(
    role_competence[[
        "season",
        "team_id",
        "role",
        "flexible_player_count",
        "competence_score"
    ]],
    on=["season", "team_id", "role"],
    how="left"
)
```

Fill missing values.

```python
priority_gaps["flexible_player_count"] = (
    priority_gaps["flexible_player_count"].fillna(0)
)

priority_gaps["competence_score"] = (
    priority_gaps["competence_score"].fillna(0.3)
)
```

### Why Fill competence_score with 0.3?

If competence data is missing, we assume **below average strength**.

This avoids overestimating internal capability.

---

# 🔵 STEP 7 — Compute Depth Score

```python
priority_gaps["depth_score"] = (
    priority_gaps["flexible_player_count"] /
    priority_gaps["ideal_count"]
).clip(upper=1)
```

### What This Means

This checks if we have enough internal players.

Example:

| Eligible Players | Ideal | Depth Score |
|------|------|------|
1 | 2 | 0.50 |
2 | 2 | 1.00 |
3 | 2 | 1.00 |

Scores above 1 are clipped to 1.

---

# 🔵 STEP 8 — Structural Stability

```python
priority_gaps["structural_stability"] = (
    1 - (
        0.6 * priority_gaps["spof_flag"].astype(int) +
        0.4 * priority_gaps["no_indian_backup_flag"].astype(int)
    )
).clip(lower=0)
```

### What This Means

We penalize if:

- Only one reliable player exists (SPOF)
- No Indian backup exists

SPOF is considered more dangerous.

---

# 🔵 STEP 9 — Availability Score

```python
priority_gaps["availability_score"] = (
    1 - (
        priority_gaps["low_confidence_players"] /
        priority_gaps["reliable_count"].replace(0, 1)
    )
).clip(lower=0)
```

### What This Means

This measures player reliability.

If many players are marked as low-confidence:

Availability score decreases.

---

# 🔵 STEP 10 — Compute Final Sufficiency Score

```python
priority_gaps["sufficiency_score"] = (
    0.4 * priority_gaps["competence_score"] +
    0.3 * priority_gaps["depth_score"] +
    0.2 * priority_gaps["structural_stability"] +
    0.1 * priority_gaps["availability_score"]
)
```

### Why These Weights?

| Factor | Weight |
|------|------|
Competence | 40% |
Depth | 30% |
Structure | 20% |
Availability | 10% |

Performance matters the most.

---

# 🔵 STEP 11 — Classification

```python
def classify(score):
    if score >= 0.70:
        return "Sufficient"
    elif score >= 0.40:
        return "Borderline"
    else:
        return "Insufficient"

priority_gaps["sufficiency_class"] = (
    priority_gaps["sufficiency_score"].apply(classify)
)
```

### What This Means

| Score Range | Class |
|------|------|
0.70 – 1.00 | Sufficient |
0.40 – 0.70 | Borderline |
0.00 – 0.40 | Insufficient |

---

# Final Output

```
auction_season
team_id
role
sufficiency_score
sufficiency_class
```

This output tells us:

👉 Can the role gap be handled internally or should the team buy a player from auction?

---

# End of Updated Sub-Track A Documentation