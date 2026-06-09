# US-2.08 — Base Price → Final Price Inflation Intelligence
## Technical & Analytical Walkthrough (Sub-Track Wise)


## 1. Objective of US-2.08

The purpose of US-2.08 is to understand **how IPL auction prices inflate from base price to final price** due to **systemic market behavior**, before attempting any player-level price prediction.

This user story focuses on:
- Structural inflation patterns
- Role, nationality, and auction-type effects
- Separating **systemic inflation** from **player-specific noise**

---

## 2. Common Setup (Used Across All Sub-Tracks)

### Input Datasets Used
- **Auction Data**
  - Base price
  - Final auction price
  - Auction type
  - Season
- **US-2.01**
  - Player primary role (season-wise)
- **US-2.06**
  - Player role impact score
- **US-2.07**
  - Role dependency

### Core Derived Metric
**Price Inflation Ratio (PIR)**

```

PIR = Final Auction Price / Base Price

```

This is the foundational metric used across all sub-tracks.

---

# SUB-TRACK A — Inflation Descriptive Analysis (DS-1)

### Goal
Understand **raw inflation behavior** without machine learning.

---

## A1. Data Preparation & Normalization

- Column names normalized to lowercase
- Primary role joined using `player_id + season`
- Rows with missing or low-sample roles removed
- Nationality normalized into:
  - `Indian`
  - `Overseas`

---

## A2. Sold Flag & PIR Calculation

### Logic
- If `final_price > 0` --> player is sold
- Unsold players are assigned `PIR = 0`
- Only rows with `base_price > 0` retained

### Output
A **player-level inflation table** containing:

- player_id
- season
- primary_role
- nationality_type
- auction_type
- base_price
- final_price
- sold_flag
- PIR

This table is the **core output of Sub-Track A** and is reused downstream.

---

## A3. Role-Wise Inflation Benchmarks

Aggregations computed per role:
- Median PIR (typical inflation)
- 75th percentile PIR (upper inflation)
- Standard deviation of PIR (volatility)

These benchmarks answer:
> “Which roles structurally inflate more?”

---

## A4. Role × Nationality Inflation

Inflation behavior analyzed by:
- `primary_role × nationality_type`

This reveals:
- Indian vs Overseas premium
- Structural constraints due to overseas limits

---

## A5. Role × Auction Type Inflation

Inflation analyzed by:
- `primary_role × auction_type`

This shows:
- Mega auction volatility
- Mini auction discipline

---

### ✅ Sub-Track A Output Summary
- Player-level PIR table
- Role-wise inflation benchmarks
- Role × nationality inflation
- Role × auction-type inflation

These outputs establish **baseline market behavior**.

---

# SUB-TRACK B — Feature & Signal Feasibility (DS-2)

### Goal
Validate **which features genuinely influence inflation**, before ML modeling.

---

## B1. Feature Enrichment

The Sub-Track A table is enriched with:
- **Role impact score** (US-2.06)
- **Role dependency / scarcity class** (US-2.07)

This creates a **candidate feature table**.

---

## B2. Correlation Analysis (Numeric Signals)

Correlation computed between:
- base_price
- final_price
- role_impact_score
- PIR

### Key Observation
- Base price correlates with final price
- Base price has weak or negative correlation with PIR

**Conclusion:**
> Base price is an anchor, not the sole driver of inflation.

This explicitly satisfies the US-2.08 requirement:
> “Base price must not be the sole driver.”

---

## B3. Partial Dependence — Model-Free Analysis

Instead of relying only on ML-based PDPs, **transparent data-driven methods** were used.

### Methods Applied

#### 1. Binned Conditional Medians
- Base price binned into slabs
- Median, P25, and P75 PIR computed per bin

Shows how inflation changes **as base price increases**.

---

#### 2. Stratified Role Analysis
For each role:
- P25, Median, P75 PIR plotted

This reveals:
- Role-level inflation spread
- Volatility differences across roles

---

#### 3. Nationality, Auction Type, and Scarcity Stratification
Similar percentile analysis performed for:
- Nationality type
- Auction type
- Role dependency class

These act as **model-free partial dependence checks**.

---

## B4. Approved Feature List

Final approved features for modeling:
- base_price
- primary_role
- nationality_type
- auction_type
- role_impact_score
- role_dependency_class

These features are **cricket-sensible, non-redundant**, and explainable.

---

### Sub-Track B Output Summary
- Correlation matrix
- Partial dependence insights (non-ML)
- Approved feature table for modeling

---

# SUB-TRACK C — ML Modeling (DS-3)

### Goal
Model **expected inflation behavior**, not exact prices.

---

## C1. Target Definition

Target variable:
```

log_PIR = log(PIR)

```

### Why log?
- PIR has extreme right-tail outliers
- Log stabilizes variance
- Improves learning for tree-based models

---

## C2. Feature Encoding

- Categorical features → OneHotEncoding
- Numeric features passed through unchanged
- No scaling required for tree-based models

---

## C3. Baseline Models

### Linear Regression
Purpose:
- Interpretability
- Sanity check
- Coefficient direction validation

---

### Random Forest
Purpose:
- Non-linear baseline
- Robustness check
- Feature interaction learning

Evaluated using **season-aware cross-validation**.

---

## C4. Primary Model — XGBoost

Chosen for:
- Non-linear learning
- Robust handling of mixed features
- Strong performance in tabular data

---

## C5. Season-Aware Cross-Validation

Used:
```

TimeSeriesSplit

```

Why:
- Prevents future leakage
- Mimics real auction forecasting
- Respects auction chronology

---

## C6. Evaluation Metrics

### 1. RMSE
Measures numerical prediction error in log-space.

---

### 2. R²
Used for reference only.
Low R² is expected due to auction unpredictability.

---

### 3. Directional Accuracy (MANDATORY)

Measures:
> Can the model correctly predict **high vs low inflation**?

Logic:
- Median log_PIR computed per test fold
- Predictions classified as above/below median
- Accuracy computed per fold

This captures **qualitative market direction**, which is more important than exact values.

---

## C7. Final Model Training & Versioning

- Model retrained on full dataset
- Serialized using `joblib`
- Versioned artifact created

---

## C8. Feature Importance Report

Extracted from XGBoost model.

### Interpretation
- Role and nationality dominate
- Base price is important but not dominant
- Impact score contributes moderately

### Cricket Sense Validation
- Scarce roles inflate more
- Indian players carry premium
- Mega auctions amplify volatility

This satisfies:
> “Feature importance must make cricket sense.”

---

## C9. Expected Inflation Curves

Model predictions aggregated by:
- primary_role
- nationality_type
- auction_type

Outputs:
- Expected log_PIR
- Expected PIR

These curves represent **structural market expectations** and are consumed by US-2.10.

---

## C10. Residual Analysis (Overpay / Underpay)

Residual defined as:
```

residual = actual_log_PIR − expected_log_PIR

```

Interpretation:
- Positive residual → market overpays
- Negative residual → disciplined bidding

Aggregated by role, nationality, and auction type.

---

### Sub-Track C Output Summary
- Trained & versioned inflation model
- Feature importance report
- Expected inflation curves
- Residual over/underpay zones
- Directional accuracy validation