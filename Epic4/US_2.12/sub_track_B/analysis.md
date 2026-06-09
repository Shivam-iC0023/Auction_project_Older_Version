# US-2.12 — Sub-Track B  
# Player–Gap Fit Scoring Documentation

---

# 1️⃣ What Sub-Track B Wants

After US-2.11, we already know:

- Which gaps are Critical / Important / Optional
- Which roles must be prioritized in auction

Sub-Track B answers the next question:

> Among eligible players, who best solves each prioritized gap?

This sub-track must:

- Score each player relative to a specific gap
- Use multi-factor logic (performance + strategy + constraints)
- Produce a ranked shortlist
- Classify players into:
  - Ideal Fit
  - Strong Fit
  - Acceptable Fit
  - Poor Fit

Final required output (as per documentation):

```
auction_season | team_id | role | player_id | fit_score | fit_class
```

---

# STEP 3 — MERGE GAP CONTEXT

##  Why We Do This

Performance alone is not enough.

A high-impact player may not be required for an Optional gap,
but is essential for a Critical gap.

Therefore, we must align player evaluation with:

- Gap severity
- Gap priority ranking
- Strategic importance

Without this step, ranking becomes generic instead of team-specific.

---

##     How We Do This

We merge the gap priority output (from US-2.11) into the candidate pool.

We attach:

- `adjusted_severity_score`
- `adjusted_severity_category`

```python
gap_context = gap_df[[
    "season",
    "team_id",
    "role",
    "adjusted_severity_score",
    "adjusted_severity_category"
]].rename(columns={"season": "auction_season"})

fit_df = candidate_df.merge(
    gap_context,
    on=["auction_season", "team_id", "role"],
    how="left"
)
```

---

##  Output Meaning

Each row now represents:

```
One player eligible for one specific gap
+ the strategic severity of that gap
```

This allows fit scoring to become context-aware.

---

# STEP 4 — DEFINE FIT DIMENSIONS

According to documentation, we must compute fit across:

1. Role Impact Score (performance)
2. Match Influence Relevance
3. Scarcity Alignment
4. Winning Squad Blueprint Alignment
5. Flexibility / Multi-role Value

Each dimension is normalized to a 0–1 scale.

---

# 4.1 Role Impact Score (Performance Strength)

##   Why

We must reward players who perform strongly in the specific role.

High role impact → stronger solution to the gap.

---

##     Formula

```
performance_score = impact_percentile / 100
```

```python
fit_df["performance_score"] = fit_df["impact_percentile"] / 100
```

---

##    Output Meaning

- 1.0 → Top performer in role
- 0.5 → Mid performer
- 0.3 → Minimum eligibility threshold

This ensures high-impact players score higher.

---

# 4.2 Match Influence Relevance (Severity Alignment)

##   Why

A Critical gap requires stronger solution than Optional.

We must weight player strength relative to gap severity.

---

##     Formula

Normalize severity score:

```
severity_alignment = adjusted_severity_score / max_severity
```

```python
max_sev = fit_df["adjusted_severity_score"].max()

fit_df["severity_alignment"] = (
    fit_df["adjusted_severity_score"] / max_sev
)
```

---

##    Output Meaning

- High severity gap → closer to 1
- Lower severity gap → smaller value

This increases urgency-sensitive scoring.

---

# 4.3 Scarcity Alignment

##   Why

If a role has high Indian scarcity:

- Indian players are more valuable
- Overseas players reduce flexibility

This aligns fit with market reality.

---

##     Logic

```
Base Overseas → 0.3
Indian → 0.5
Moderate Scarcity Indian → 0.7
High Scarcity Indian → 1.0
```

```python
fit_df["scarcity_score"] = 0.3

fit_df.loc[
    fit_df["nationality_type"] == "Indian",
    "scarcity_score"
] = 0.5

fit_df.loc[
    (fit_df["indian_scarcity_tier"] == "Moderate") &
    (fit_df["nationality_type"] == "Indian"),
    "scarcity_score"
] = 0.7

fit_df.loc[
    (fit_df["indian_scarcity_tier"] == "High") &
    (fit_df["nationality_type"] == "Indian"),
    "scarcity_score"
] = 1.0
```

---

##    Output Meaning

- Scarce Indian role + Indian player → highest alignment
- Overseas player → lower alignment

This prevents strategic mistakes in auction planning.

---

# 4.4 Winning Squad Blueprint Alignment

##   Why

Some roles historically have higher impact on winning teams.

Blueprint `Lift` measures that importance.

---

##     Formula

Normalize Lift:

```
blueprint_score = Lift / max(Lift)
```

```python
fit_df["blueprint_score"] = (
    fit_df["Lift"] / fit_df["Lift"].max()
)
```

---

##    Output Meaning

Higher Lift role → stronger strategic weight.

Ensures shortlists align with winning structure.

---

# 4.5 Flexibility / Multi-Role Value

##   Why

Players covering multiple tactical needs are valuable.

In absence of explicit usage %,
we approximate flexibility using performance strength.

---

##     Logic

```
flexibility_score = performance_score
```

```python
fit_df["flexibility_score"] = fit_df["performance_score"]
```

---

##    Output Meaning

Stronger players are assumed more tactically usable.

---

# STEP 5 — COMPOSITE FIT SCORE

##   Why

We must combine all dimensions into a single comparable score.

---

##     Weighted Formula

```
fit_score =
0.30 * performance_score
+ 0.20 * severity_alignment
+ 0.20 * scarcity_score
+ 0.15 * blueprint_score
+ 0.15 * flexibility_score
```

```python
fit_df["fit_score"] = (
    0.30 * fit_df["performance_score"] +
    0.20 * fit_df["severity_alignment"] +
    0.20 * fit_df["scarcity_score"] +
    0.15 * fit_df["blueprint_score"] +
    0.15 * fit_df["flexibility_score"]
)
```

---

##    Output Meaning

Higher fit_score = better solution for that specific gap.

This score is:

- Gap-specific
- Team-specific
- Market-aware
- Blueprint-aligned

---

# STEP 6 — FIT CLASSIFICATION

##   Why

Executives prefer categories over raw numbers.

We classify players within each gap.

---

##     Gap-wise Percentile Ranking

```python
fit_df["fit_pct"] = (
    fit_df
    .groupby(["auction_season", "team_id", "role"])["fit_score"]
    .rank(pct=True, ascending=False)
)
```

---

##     Classification Logic

```
Top 25% → Ideal Fit
25–60% → Strong Fit
60–85% → Acceptable Fit
Bottom 15% → Poor Fit
```

```python
def classify(p):
    if p <= 0.25:
        return "Ideal Fit"
    elif p <= 0.60:
        return "Strong Fit"
    elif p <= 0.85:
        return "Acceptable Fit"
    else:
        return "Poor Fit"

fit_df["fit_class"] = fit_df["fit_pct"].apply(classify)
```

---

##    Output Meaning

- Ideal Fit → Primary auction target
- Strong Fit → Backup target
- Acceptable Fit → Budget alternative
- Poor Fit → Avoid unless forced

---

# STEP 7 — FINAL OUTPUT (Strict Documentation Format)

```
gap_id | player_id | fit_score | fit_class
```

---


# END OF SUB-TRACK B DOCUMENTATION
