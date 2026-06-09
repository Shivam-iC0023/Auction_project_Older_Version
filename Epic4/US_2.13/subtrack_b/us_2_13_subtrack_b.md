# US-2.13 — Sub-Track B

# External Buy Necessity Evaluation

(Full Logic Explanation – Step-by-Step)

---

# Goal of This Sub-Track

After:

* **US-2.11 →** We identified and ranked squad gaps.
* **US-2.12 →** We ranked best external player options.
* **US-2.13A →** We measured internal coverage strength.

Now we answer:

**Is buying from auction strategically justified?**

This prevents:

* Emotional purchases
* Overspending for marginal improvement
* Buying when internal cover is sufficient

Final Output:

```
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

# STEP 1 — Identify External Candidate Quality (Step B1)

## What We Did

From **gap_player_fit.csv**, we selected the **Top 3 external candidates** per gap.

Each gap is defined by:

* auction_season
* team_id
* role

For these Top 3 candidates we computed:

* **best_external_fit_score → highest fit_score**
* **top3_external_fit_mean → average of Top 3 fit_scores**
* **external_candidate_count → number of shortlist candidates**

## Why We Did This

Using only one player can be risky.

The best candidate might:

* Be bought by another team
* Exceed price expectations
* Withdraw from auction

Using **Top 3 candidates** provides a **more stable estimate of external upgrade potential**.

## What Output We Got

For each role gap we now know:

* Best external player quality
* Average shortlist quality
* Market depth

This gives us:

**A realistic estimate of available external talent.**

---

# STEP 2 — Merge External Signals with Internal Sufficiency

## What We Did

We merged:

```
gap_internal_sufficiency.csv
WITH
external candidate metrics
```

Matching keys:

* auction_season
* team_id
* role

## Why We Did This

To evaluate whether buying is justified, we must compare:

Internal capability vs External upgrade.

From this merge we obtain:

* sufficiency_score
* best_external_fit_score
* top3_external_fit_mean

Now we have both **internal strength and external opportunity**.

---

# STEP 3 — Handle Missing External Candidates

Some gaps may have **no viable external candidates**.

This can occur when:

* Role is rare
* Player pool is weak
* Shortlist filtering removed all candidates

To handle this safely:

Missing values are replaced with:

```
best_external_fit_score = 0
top3_external_fit_mean = 0
external_candidate_count = 0
```

We also create:

```
external_market_available
```

Meaning:

```
1 → external options exist
0 → no viable auction options
```

This ensures the system **never recommends buying when the market has no suitable players**.

---

# STEP 4 — Compute Incremental Upgrade Potential

Formula:

```
incremental_gain =
top3_external_fit_mean − sufficiency_score
```

Then we enforce:

```
incremental_gain ≥ 0
```

## Why We Did This

This measures:

**How much stronger the squad becomes if we buy externally.**

Interpretation:

| incremental_gain | Meaning |
| ---------------- | ------- |

> 0.10 | Strong upgrade |
> 0.05–0.10 | Moderate improvement |
> < 0.05 | Marginal improvement |

This answers:

**“Is the external upgrade meaningful?”**

---

# STEP 5 — Identify Best Target Player

Even though we evaluate Top-3 candidates collectively, we still identify:

```
target_player_id
```

This represents:

**The single strongest external candidate for the role gap.**

This player is used to:

* Retrieve price information
* Evaluate market cost
* Estimate bidding implications

---

# STEP 6 — Attach Market Price Signals (Step B2)

We merge the price dataset using:

```
target_player_id
```

From **us_2_10B_player_price_band_final.csv** we obtain:

* expected_price_mid
* role_value_flag
* volatility_flag
* nationality_type

## Why We Did This

Performance alone is not enough.

We must also evaluate:

| Market Signal      | Meaning                                      |
| ------------------ | -------------------------------------------- |
| expected_price_mid | expected auction cost                        |
| role_value_flag    | historically overpriced or underpriced roles |
| volatility_flag    | risk of price inflation                      |

This allows us to assess:

**Is the upgrade worth the expected cost?**

---

# STEP 7 — Handle Missing Price Information

If price information is missing:

1️⃣ Fill using **role median price**

```
median(expected_price_mid)
by season and primary_role
```

2️⃣ If still missing:

```
fill with global price median
```

Additional assumptions:

| Variable        | Missing Value Strategy |
| --------------- | ---------------------- |
| role_value_flag | set to "neutral"       |
| volatility_flag | set to 0               |

Why?

Because we avoid:

* assuming high risk without evidence
* assuming roles are overpriced

---

# STEP 8 — Compute Cost Efficiency

First convert price to **crores**:

```
price_cr = expected_price_mid / 10,000,000
```

Then compute:

```
gain_per_cr =
incremental_gain / price_cr
```

## Why We Did This

A strong upgrade may still be inefficient if the cost is too high.

Example:

| Metric           | Value |
| ---------------- | ----- |
| Incremental Gain | 0.08  |
| Price            | 8 Cr  |
| Gain per Cr      | 0.01  |

This indicates:

**Low value purchase.**

Cost efficiency ensures:

We **avoid paying premium prices for marginal improvement**.

---

# STEP 9 — Risk if Gap Not Addressed

Formula:

```
risk_if_not_buy =
(1 − sufficiency_score) × incremental_gain
```

## Why We Did This

This measures:

**Strategic risk of ignoring the gap.**

High values indicate:

* Weak internal squad
* Strong external upgrade available

Low values indicate:

* Internal cover already strong
* Limited upgrade opportunity

---

# STEP 10 — Buy Decision Logic (Step B3)

The model converts metrics into **three strategic decisions**.

---

## Must Buy

Conditions:

```
external_market_available = 1
AND
sufficiency_class = "Insufficient"
AND
incremental_gain ≥ 0.10
AND
top3_external_fit_mean ≥ 0.60
AND
gain_per_cr ≥ 0.05
```

Meaning:

* Internal squad cannot handle the role.
* External upgrade is strong.
* Cost efficiency is acceptable.

Strategic interpretation:

**Auction purchase is essential.**

---

## Conditional Buy

Conditions:

```
external_market_available = 1
AND
(
  sufficiency_class = "Borderline"
  AND incremental_gain ≥ 0.05
)
OR
role_value_flag = "Underpaid Role"
```

Meaning:

* Internal squad is moderately capable
* Upgrade exists but is not critical

Strategic interpretation:

**Enter bidding but maintain strict price discipline.**

---

## Internal Cover Acceptable

All remaining cases.

Meaning:

* Internal squad is strong enough
* Upgrade is small
* Market opportunity is weak

Strategic interpretation:

**Avoid unnecessary spending.**

---

# STEP 11 — Generate Rationale Notes

Each decision includes a **text explanation**.

Example:

```
Weak internal coverage (0.34).
Strong external upgrade (0.18).
High value opportunity.
```

Why this matters:

Management decisions require **explainability**.

Rationale notes ensure:

* Transparency
* Auditability
* Confidence in analytics outputs

---

# STEP 12 — Auction Focus Flag

We create:

```
auction_focus_flag
```

Definition:

```
1 → Must Buy gap
0 → other gaps
```

This allows strategy teams to quickly identify:

**Auction priorities.**

---

# What This Model Solves for Management

The system answers five critical questions:

1. Are we buying because we truly need to?
2. Is the external player significantly better than internal options?
3. Is the improvement worth the expected price?
4. Is the role overpriced or volatile in the market?
5. What is the strategic justification for buying?

---

# Strategic Value of This Sub-Track

Without this model:

* Teams overbid due to reputation.
* Small upgrades cost excessive money.
* Decisions become emotional.

With this model:

* Buying is justified by measurable improvement.
* Cost efficiency is quantified.
* Risk of overspending is reduced.
* Internal squad development is respected.

---

# Final Output Meaning

For each role gap, the system now reveals:

* Internal squad capability
* External player upgrade potential
* Expected auction cost
* Cost efficiency of the upgrade
* Strategic risk of ignoring the gap

Final Decision Labels:

```
Must Buy
Conditional Buy
Internal Cover Acceptable
```

These outputs allow franchises to move from **intuition-driven auctions** to **data-driven strategy**.