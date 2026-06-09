# US-2.13 — Sub-Track B

# External Buy Necessity Evaluation

---

# Goal of This Sub-Track

After:

* **US-2.11 →** Identified prioritized squad gaps
* **US-2.12 →** Ranked external player options
* **US-2.13A →** Measured internal sufficiency

We answer:

- **Should this gap be filled internally or via the auction?**

---

## Why This Matters

This ensures:

* Auction spending is **intentional and justified**
* No **overspending for marginal upgrades**
* Internal squad strength is **properly utilized**

---

# Final Output

```id="out_final"
auction_season  
team_id  
role  
sufficiency_score  
best_external_fit_score  
incremental_gain  
expected_price_mid  
buy_decision  
rationale_note
```

---

# STEP 0 — Data Inputs

## WHAT we use

* `gap_internal_sufficiency_v3.csv`
* `gap_player_fit.csv`
* `us_2_10B_player_price_band_final.csv`

---

## WHY

These datasets provide:

* Internal capability → sufficiency_score
* External quality → fit_score
* Market signals → price + risk

---

# STEP 1 — Identify Best External Candidate (Step B1)

## WHAT we do

From `gap_player_fit.csv`:

For each:

* auction_season
* team_id
* role

We select:

```id="s1"
highest fit_score player
```

---

## WHY we do this

We compare internal strength against:

- **Best possible external upgrade**

This represents:

* Maximum achievable improvement
* Ideal auction outcome

---

## OUTPUT

* player_id
* best_external_fit_score

---

# STEP 2 — Merge External with Internal Sufficiency

## WHAT we do

Merge:

```id="s2"
internal_df
+
best_external
```

Using:

* auction_season
* team_id
* role

---

## WHY we do this

We need both:

* Internal strength → sufficiency_score
* External strength → best_external_fit_score

- Without merging, comparison is impossible

---

# STEP 3 — Compute Incremental Gain

## WHAT we do

```id="s3"
incremental_gain =
best_external_fit_score − sufficiency_score
```

Then:

```id="s4"
fillna(0)
```

---

## WHY we do this

This measures:

- **Net improvement if we buy externally**

---

## Important Assumption

* If no external candidate exists → values become NaN
* We convert this to:

```id="s5"
incremental_gain = 0
```

- Meaning:

**No available upgrade → no buying recommendation**

---

## Interpretation

| Gain      | Meaning               |
| --------- | --------------------- |
| < 0.10    | No meaningful upgrade |
| 0.10–0.34 | Moderate improvement  |
| ≥ 0.34    | Strong upgrade        |

---

# STEP 4 — Attach Price & Market Signals (Step B2)

## WHAT we do

Merge price dataset using:

```id="s6"
player_id
```

We bring:

* expected_price_mid
* role_value_flag
* volatility_flag

---

## WHY we do this

This connects:

- **Performance → Cost → Market Risk**

Without this:

* Decisions would ignore auction dynamics

---

# STEP 5 — Handle Missing Price Values

## WHAT we do

### Step 5.1 — Compute role-season median

```id="s7"
groupby(["season", "primary_role"]).median()
```

---

### Step 5.2 — Merge into main dataset

Mapping:

```id="s8"
auction_season → season
role → primary_role
```

---

### Step 5.3 — Fill missing prices

```id="s9"
expected_price_mid =
fillna(role_season_median_price)
```

---

## WHY we do this

We assume:

- “If player price is unknown, use typical price for that role in that season”

This preserves:

* Role-based pricing
* Seasonal inflation
* Auction realism

---

## Critical Dependency

- This requires:

```id="s10"
role naming consistency across datasets
```

If roles mismatch:

* Median will not merge
* Missing values will remain

---

## Other Missing Values

| Variable        | Fill Strategy | Reason           |
| --------------- | ------------- | ---------------- |
| role_value_flag | "neutral"     | avoid bias       |
| volatility_flag | "Unknown"     | avoid false risk |

---

# STEP 6 — Compute Cost Efficiency

## WHAT we do

```id="s11"
gain_per_cr =
incremental_gain / expected_price_mid
```

---

## WHY we do this

Measures:

- **Value per unit cost**

---

## Important Note

```id="s12"
gain_per_cr is computed for analysis
but NOT directly used in decision logic
```

---

# STEP 7 — Data Validation (Critical Step)

## WHAT we do

We inspect distributions:

* incremental_gain
* sufficiency_class
* role_value_flag
* volatility_flag

---

## WHY we do this

- Ensures thresholds are **data-driven**, not arbitrary

Example:

* Median gain ≈ 0.34
* Used as Must Buy threshold

---

# STEP 8 — Decision Logic (Step B3)

---

## 1. Hard Reject

### WHAT

```id="s13"
incremental_gain < 0.10
→ Internal Cover Acceptable
```

---

### WHY

Very small improvements:

* Not worth cost
* Not worth auction effort

---

## 2. Must Buy

### WHAT

* sufficiency_class = "Insufficient"
* incremental_gain ≥ 0.34
* role_value_flag ≠ "Overpaid Role"
* volatility_flag ≠ "High Volatility"

---

### WHY

This means:

* Internal squad is weak
* Upgrade is strong
* Market is stable

- **Buying is necessary**

---

## 3. Conditional Buy

### WHAT

```id="s14"
(
  Borderline AND gain ≥ 0.20
)
OR
(
  Underpaid Role AND gain ≥ 0.15
)
OR
(
  High Volatility AND gain ≥ 0.40
)
```

---

### WHY

Captures:

* Moderate upgrades
* Favorable market opportunities
* High-risk high-reward scenarios

- **Buy with caution**

---

## 4. Internal Cover Acceptable

### WHAT

All remaining cases

---

### WHY

* Internal squad is adequate
* Upgrade is small
* Market inefficient

- Avoid unnecessary spending

---

# STEP 9 — Generate Rationale Notes

## WHAT we do

Attach explanation per decision

---

## WHY we do this

Ensures:

* Explainability
* Transparency
* Stakeholder trust

---

# Pipeline Summary

```id="flow"
Internal Sufficiency
        ↓
Best External Candidate
        ↓
Incremental Gain
        ↓
Price + Market Signals
        ↓
Risk-Aware Decision Logic
        ↓
Explainable Output
```

---

# What This Model Solves

1. Do we actually need to buy?
2. Is the upgrade meaningful?
3. Is it worth the price?
4. Is the market risky?
5. What is the justification?

---

# Strategic Value

Without this model:

* Emotional buying
* Overspending
* Ignoring internal talent

With this model:

* Data-driven decisions
* Cost-aware strategy
* Controlled risk
* Better squad planning

---

# Final Decision Labels

```id="labels"
Must Buy
Conditional Buy
Internal Cover Acceptable
```

---

# Final Insight

This sub-track transforms auction strategy from:

**Intuition-driven → Explainable, data-driven decision system**