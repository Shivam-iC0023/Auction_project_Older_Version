# 1 Imports


import pandas as pd
import numpy as np
import warnings
import matplotlib.pyplot as plt
import seaborn as sns


### What this does

Imports required libraries.

### Why each one is needed

| Library             | Why                              |
| ------------------- | -------------------------------- |
| `pandas`            | Data loading, grouping, merging  |
| `numpy`             | Math (exp, rounding, clipping)   |
| `warnings`          | (Optional) For controlled alerts |
| `matplotlib.pyplot` | Plot framework                   |
| `seaborn`           | Clean statistical plots          |

### Example

Without `numpy.exp()`, you cannot convert **log inflation → normal inflation**.

---

# 2 Configuration block


RESIDUAL_QUANTILES = {
    "low": 0.25,
    "mid": 0.50,
    "high": 0.75,
    "aggressive": 0.85
}


### What this does

Defines **which percentiles** of residuals will form your price bands.

### Why this exists

Avoids hard-coding magic numbers later in the code.

### Meaning in auction terms

| Label        | Meaning                    |
| ------------ | -------------------------- |
| `low`        | Conservative expectation   |
| `mid`        | Most likely price (median) |
| `high`       | Upper rational bid         |
| `aggressive` | Stretch / bidding war zone |

---


MIN_INFLATION_CAP = 0.5


### What this does

Sets a **lower bound** for inflation.

### Why this is critical

Without this, extreme negative residuals could produce:


inflation = 0.02 → price collapses unrealistically


### Business logic

Even poor auction outcomes rarely drop **below 50% of base price**.

---

# 3 Load player-level inflation output


df = pd.read_csv("../US_2.08/US_2.08_C/output/us208_player_level_inflation.csv")


### What this does

Loads **US-2.08 Subtrack C output** (player-wise inflation predictions).

### What `df` contains (example columns)


player_id
primary_role
auction_type
base_price
pred_log_PIR
residual_log_PIR
final_price


---


df.head()


### What this does

Shows first 5 rows.

### Example output

| player_id | role   | auction | base_price | pred_log_PIR |
| --------- | ------ | ------- | ---------- | ------------ |
| 101       | BAT_PP | mega    | 20000000   | 0.82         |

### Why

Quick sanity check: data loaded correctly.

---

# 4 Residual diagnostics (single plots)


for (role, auction), g in df.groupby(["primary_role", "auction_type"]):


### What this does

Splits dataset into **mini DataFrames** by:

* role
* auction type

### Example

`g` might contain:

> All BAT_PP players in mega auctions

---


if len(g) < 30:
    continue


### What this does

Skips small samples.

### Why

* KDE curves are unstable for small samples
* Percentiles become meaningless

---


sns.histplot(g["residual_log_PIR"], bins=30, kde=True)


### What this does

Plots residual distribution.

### What residual means here


residual = actual_log_PIR − predicted_log_PIR


### Why we plot this

To visually answer:

* Is error symmetric?
* Is it skewed?
* Is volatility large?

---


plt.axvline(0, color="red", linestyle="--")


### Why

Marks **perfect prediction** line.

If residuals cluster far from 0 → model bias.

---

# 4 Residual diagnostics (subplot version)

This block **replaces multiple single plots** with one consolidated figure.


grouped = df.groupby(["primary_role", "auction_type"])


Groups once instead of repeatedly.

---


valid_groups = [
    (role, auction, g)
    for (role, auction), g in grouped
    if len(g) >= 30
]


### What this does

Creates a list of **only statistically valid groups**.

### Example


[
 ("BAT_PP", "mega", DataFrame),
 ("BOWL_DO", "mini", DataFrame)
]


---


n_cols = 3
n_rows = int(np.ceil(n_plots / n_cols))


### Why

Automatically lays out subplots in a grid.

---


fig, axes = plt.subplots(...)
axes = axes.flatten()


### What this does

Creates multiple plotting areas and flattens them for easy looping.

---


for ax, (role, auction, g) in zip(axes, valid_groups):


### Why `zip`

Ensures:

* one axis
* one group
* no overflow

---


sns.histplot(g["residual_PIR"], kde=True, ax=ax)


### Result

You can **compare volatility across roles visually**.

---

# 6 Purpose of diagnostics (important)

text
Visual validation of volatility & skew before trusting percentile bands


### In viva language

> “We visually verify error distributions to ensure percentile-based bands are statistically meaningful.”

---

# 7 Compute residual percentiles


quantile_values = list(RESIDUAL_QUANTILES.values())


Extracts `[0.25, 0.50, 0.75, 0.85]`.

---


df.groupby(...)[ "residual_log_PIR" ].quantile(...)


### What this does

Computes residual percentiles **per role & auction**.

### Example output

| role   | auction | p25   | p50  | p75  | p85  |
| ------ | ------- | ----- | ---- | ---- | ---- |
| BAT_PP | mega    | -0.12 | 0.01 | 0.18 | 0.29 |

---

# 8 Merge percentiles back


data = df.merge(residual_stats, ...)


### What this does

Each player now **inherits role-level uncertainty**.

---

# 9 Convert residuals → inflation bands


np.exp(data["pred_log_PIR"] + data[res_col])


### Why exponentiation

Because:

log_PIR --> PIR


### Example


pred_log_PIR = 0.7
residual_p25 = -0.2

inflation_low = exp(0.5) ≈ 1.65


---


clip(lower=MIN_INFLATION_CAP)


### Why

Prevents:

* negative inflation
* unrealistic collapses

---

# 10 Convert inflation → price bands


expected_price_low = base_price × inflation_low


### Example


base_price = 2 Cr
inflation_low = 1.65

expected_price_low = 3.3 Cr


---

### Critical clarification (very important)

> **Expected price is median-anchored, not mean-anchored**

Why?

* Mean is distorted by bidding wars
* Median reflects typical outcome

---

# 11 Confidence flag


band_width_ratio =
(high − low) / mid


### Meaning

Measures **uncertainty**.

| Ratio | Meaning  |
| ----- | -------- |
| Low   | Stable   |
| High  | Volatile |

---


High / Medium / Low


### Why categorical

Auction teams think in **risk buckets**, not decimals.

---

# 12 Volatility warning


if mega & Low confidence → High Volatility


### Why

Mega auctions amplify uncertainty.

---

# 13 Validation metrics

### Coverage


final_price ∈ [low, high]


> How often were we right?

---

### Avg band width

> How wide are we being?

---

### Bias

> Are prices usually above or below expectation?

---

# 14 Final output


final_us_210_output.to_csv(...)


### What this produces

**Decision-ready auction table**.

---

## One-line mental model (remember this)

> **US-2.10A =
> Predicted inflation

* role-level uncertainty
  → risk-aware price bands**




















# US-2.10 – Sub-Track A: Player-Level Price Expectation Bands

## Purpose
This module constructs **player-level price expectation bands** (low / mid / high) for IPL auctions using outputs from **US-2.08 (Auction Inflation Modeling – Subtrack C)**.

The goal is **not to predict an exact auction price**, but to provide:
- A realistic expected price range
- Clear walk-away limits
- Risk and volatility awareness for auction strategy

---

## High-Level Concept

For each player:

> **Base Price**  
> + **Predicted Inflation (US-2.08)**  
> + **Role & Auction-Type Uncertainty (Residuals)**  
> → **Decision-Ready Price Bands**

The system uses **median-anchored expectations** (not means) to avoid distortion from bidding-war outliers.

---

## Inputs

### Primary Input
`us208_player_level_inflation.csv` (from US-2.08 Subtrack C)

Required columns:
- `player_id`
- `season`
- `primary_role`
- `nationality_type`
- `auction_type` (mega / mini)
- `base_price`
- `final_price` (historical, for validation)
- `pred_log_PIR` (predicted log price-inflation ratio)
- `residual_log_PIR` (model error in log space)
- `role_dependency_class`

---

## Configuration


RESIDUAL_QUANTILES = {
    "low": 0.25,
    "mid": 0.50,   # Median → expected price anchor
    "high": 0.75,
    "aggressive": 0.85
}

MIN_INFLATION_CAP = 0.5


### Why this exists
- Allows easy tuning of risk appetite
- Avoids hard-coded magic numbers
- Supports auditability and experimentation

---

## Step-by-Step Logic

### 1. Load Player-Level Inflation Data


df = pd.read_csv("us208_player_level_inflation.csv")


Each row represents **one player in one auction season**.

---

### 2. Residual Diagnostics (Validation Only)

Residuals are plotted by `(primary_role × auction_type)` to visually inspect:
- Volatility
- Skewness
- Bias patterns

Why this matters:
- Percentile-based bands are only valid if residual distributions are well-behaved
- Helps identify unstable roles or auction contexts

This step **does not affect production output**.

---

### 3. Compute Role-Level Residual Percentiles


df.groupby(["primary_role", "auction_type"])["residual_log_PIR"]
  .quantile([0.25, 0.50, 0.75, 0.85])


This produces role-specific uncertainty profiles.

Example:

| Role | Auction | p25 | p50 | p75 | p85 |
|----|----|----|----|----|----|
| BAT_PP | Mega | -0.12 | 0.01 | 0.18 | 0.29 |

---

### 4. Merge Residual Bands Back to Players

Each player inherits **role-level uncertainty** appropriate to their context.

---

### 5. Convert Residuals → Inflation Bands


inflation = exp(pred_log_PIR + residual_quantile)


Why exponentiation:
- The model operates in log space
- Auction inflation is multiplicative

A minimum inflation cap is applied:


inflation = max(inflation, 0.5)


This prevents nonsensical price collapses.

---

### 6. Convert Inflation → Price Bands


expected_price = base_price × inflation


Generated bands:
- `expected_price_low`  → Conservative
- `expected_price_mid`  → Median-anchored expectation
- `expected_price_high` → Rational upper limit
- `expected_price_high_aggressive` → Bidding-war zone

### Important Clarification

> **Expected price is median-anchored, not mean-anchored**, to avoid tail distortion from rare bidding wars.

---

### 7. Confidence Flag


band_width_ratio = (high − low) / mid


| Ratio | Confidence |
|----|----|
| < 0.35 | High |
| 0.35–0.65 | Medium |
| > 0.65 | Low |

This converts statistical uncertainty into **auction-readable risk buckets**.

---

### 8. Volatility Warning


If auction_type == "mega" and confidence == "Low" → High Volatility


Why:
- Mega auctions amplify uncertainty
- Teams overbid scarce roles

---

### 9. Validation Metrics (Historical Backtest)

If `final_price` is available:

- **Coverage**: % of actual prices within `[low, high]`
- **Average Band Width**: Normalized uncertainty
- **Bias**: % of prices above median expectation

These metrics support the **continuous validation lane** of US-2.10.

---

## Output

### File
`US_2_10_player_price_bands.csv`

### Columns
- `player_id`
- `season`
- `primary_role`
- `nationality_type`
- `auction_type`
- `base_price`
- `expected_price_low`
- `expected_price_mid`
- `expected_price_high`
- `confidence_flag`
- `volatility_flag`
- `role_dependency_class`

---

## What This Sub-Track Does NOT Do

-  No exact price prediction
-  No live bidding decisions
-  No role over/underpayment logic (US-2.09)

It strictly produces **risk-aware price expectations**.

---

## One-Line Summary

> **US-2.10 Sub-Track A converts player-level inflation predictions into volatility-aware, median-anchored price bands that auction teams can trust.**