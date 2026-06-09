# US-2.08 — Base Price → Final Price Inflation Intelligence  
### Logic Guide

---

## 1. Purpose of This User Story

IPL auction prices are not random.

They follow **repeatable market patterns** driven by:
- Role demand
- Nationality constraints
- Auction type (mega vs mini)

This story explains **how prices inflate**, before predicting **who to buy**.

---

## 2. Core Concept: Price Inflation Ratio (PIR)

### Definition
PIR measures **how aggressively the market bid**.

```
PIR = Final Auction Price / Base Price
```

### Why PIR exists
- Absolute prices are misleading
- PIR normalizes bidding behaviour

### Example
| Base | Final | PIR |
|-----|-------|-----|
| 50L | 5 Cr | 10 |

Meaning: Market paid **10×** the base ask.

---

## 3. Special Case Handling (Critical)

### Unsold Players
- Final price = 0
- PIR = 0
- Keep as **separate flag**

Reason:
Unsold ≠ bad player  
Often reflects role saturation or auction timing.

---

### Base Price = 0
- Exclude or flag
- Cannot divide by zero
- Such records distort learning

---

## 4. Sub-Track A — Descriptive Inflation Analysis

### Objective
Understand **raw market behaviour**, no ML.

### Steps

1. Compute PIR for every auctioned player
2. Group PIR by:
   - Role
   - Nationality
   - Auction type
   - Season

### Metrics Produced

| Metric | Meaning |
|------|--------|
| Median PIR | Typical inflation |
| 75th percentile PIR | Aggressive bidding zone |
| Volatility | How unpredictable the role is |

### Output
Role-wise and nationality-wise inflation benchmarks.

---

## 5. Sub-Track B — Feature Feasibility

### Objective
Decide **what actually influences inflation**

### Candidate Features
- Base price
- Role
- Nationality
- Auction type
- Role impact score (US-2.06)
- Role scarcity class (US-2.07)

### Techniques Used

#### Correlation Analysis
Answers:
> Does this feature move with inflation?

#### Partial Dependence
Answers:
> Does inflation change when only this feature changes?

### Outcome
A **clean, approved feature list**  
(no noisy or redundant signals)

---

## 6. Sub-Track C — Modeling Inflation

### Target Variable

```
Target = log(PIR)
```

### Why log(PIR)?
- Auction data is skewed
- Controls superstar outliers
- Stabilizes learning

---

## 7. Models Required

### Baseline Model
- Linear Regression OR Random Forest
- Purpose:
  - Interpretability
  - Sanity benchmark

### Primary Model
- XGBoost or LightGBM
- Purpose:
  - Capture non-linear market behaviour

---

## 8. Training Rules (Non-Negotiable)

### Season-Aware Validation
- Train on past seasons
- Validate on future seasons
- Prevents data leakage

### Metrics

| Metric | Purpose |
|------|--------|
| RMSE (log PIR) | Prediction accuracy |
| Directional accuracy | High vs low inflation |

---

## 9. Mandatory Sanity Checks

- Base price is NOT the only driver
- Role & nationality must matter
- Feature importance must make cricket sense

If not → model is rejected.

---

## 10. Required Outputs

### 1. Trained Inflation Model
- Versioned
- Reproducible

### 2. Feature Importance Report
Explains:
> Why the model behaves as it does

### 3. Inflation Curves
For:
- Role × Nationality × Auction Type

### 4. Residual Analysis
Identifies:
- Where the market overpays
- Where it underpays

---

## 11. How This Feeds Downstream Stories

| Story | Usage |
|-----|------|
| US-2.09 | Identify overpaid roles |
| US-2.10 | Build player price bands |
| Strategy Book | Auction behaviour narratives |

---

## 12. Key Mental Model

> US-2.08 does NOT predict players  
> US-2.08 predicts **the auction market itself**

This is the foundation of rational bidding.