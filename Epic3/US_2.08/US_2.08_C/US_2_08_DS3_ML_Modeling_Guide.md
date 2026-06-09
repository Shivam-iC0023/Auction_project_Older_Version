# US-2.08 — DS-3 Deep Dive  
## ML Modeling for Auction Price Inflation


## 1. Who is DS-3 and Why This Role Exists

DS-3 is responsible for **turning auction behaviour into a learnable model**.

Important:
- DS-3 does **NOT** invent features
- DS-3 does **NOT** interpret cricket logic
- DS-3 does **NOT** decide strategy

DS-3 answers exactly one question:

> “Given historical IPL auctions, how does the market usually inflate prices under different conditions?”

---

## 2. What DS-3 Receives as Input (Hard Contract)

DS-3 **cannot start** until the following exist:

### From Sub-Track A (DS-1)
- Price Inflation Ratio (PIR)
- Clean handling of:
  - Unsold players
  - Zero base price cases

### From Sub-Track B (DS-2)
- Approved feature list
- Removed noisy / useless features

### Mandatory Columns Available
| Column | Source |
|------|-------|
| base_price | Auction data |
| final_price | Auction data |
| PIR | DS-1 |
| role | Epic 1 |
| nationality | Player master |
| auction_type | Auction metadata |
| role_impact_score | US-2.06 (can be provisional) |
| role_dependency_class | US-2.07 (can be provisional) |
| season | Auction year |

If any of these are missing → **STOP**

---

## 3. Target Variable (Critical Design Choice)

### Target = log(PIR)

#### Why PIR is not modeled directly
- PIR has extreme outliers
- Example: 1.1 vs 40
- Models break and overfit

#### Why log(PIR) works
- Compresses extremes
- Preserves relative differences
- Makes loss functions stable

#### Mathematical definition
```
target = log(PIR)
```

Note:
- Unsold players (PIR = 0) must be:
  - Excluded OR
  - Modeled separately with a flag

Never silently include PIR = 0 in log.

---

## 4. Feature Engineering (DS-3 Responsibility)

DS-3 **does not create new concepts**, but must prepare features correctly.

### 4.1 Encoding Categorical Variables

| Feature | Encoding |
|------|---------|
| role | One-hot or target encoding |
| nationality | Binary (Indian / Overseas) |
| auction_type | Binary (Mega / Mini) |

Rules:
- Encoding must be **fit only on training seasons**
- Apply same encoder to validation seasons

---

### 4.2 Numeric Feature Handling

| Feature | Treatment |
|------|----------|
| base_price | log(base_price) optional |
| role_impact_score | Use as is |
| season_index | Ordinal (e.g., 2014 → 1) |

Do **not** normalize across seasons blindly.

---

## 5. Model 1 — Baseline Model (Mandatory)

### Purpose
This model exists to answer:
> “Does ML even make sense here?”

### Allowed Models
- Linear Regression
- Random Forest (shallow)

### Why Baseline is Non-Negotiable
- Detects leakage
- Detects dominance of base price
- Provides interpretability anchor

### What to Check
- Coefficients / feature importance
- If base_price dominates → warning
- If role / nationality show zero effect → problem

Baseline failure means:
> Your feature set is broken

---

## 6. Model 2 — Primary ML Model

### Recommended Choices
- XGBoost
- LightGBM

### Why Tree-Based Models
- Handle non-linear relationships
- Handle interaction effects naturally
- Robust to skewed distributions

### What the model is learning
NOT:
- Player skill

YES:
- Market behaviour patterns such as:
  - “Indian finisher in mega auction inflates more”
  - “Low base price increases volatility”

---

## 7. Training & Validation Strategy (Very Important)

### 7.1 Season-Aware Cross Validation

This is **not optional**.

#### Correct approach
- Train on seasons ≤ N
- Validate on season N+1

#### Example
| Fold | Train | Validate |
|----|------|----------|
| 1 | 2013–2017 | 2018 |
| 2 | 2013–2018 | 2019 |
| 3 | 2013–2019 | 2020 |

#### Why this matters
- Prevents future leakage
- Matches real auction forecasting

Random CV is **invalid** here.

---

## 8. Evaluation Metrics (What DS-3 Must Report)

### 8.1 RMSE on log(PIR)
Measures:
- Average prediction error
- Model stability

Lower is better.

---

### 8.2 Directional Accuracy

Convert predictions into:
- High inflation
- Low inflation

Example:
```
High inflation = PIR ≥ 75th percentile
```

This answers:
> “Can the model correctly identify bidding wars?”

---

## 9. Mandatory Sanity Checks (DS-3 Accountability)

Before signing off, DS-3 must confirm:

### Check 1 — Base Price Dominance
- Base price must NOT explain >80% importance
- If it does → model is trivial and useless

---

### Check 2 — Cricket Sense
Feature importance must align with reality:
- Role matters
- Nationality matters
- Auction type matters

If model says:
> “Nationality has zero impact”

That is a red flag.

---

### Check 3 — Residual Patterns
Inspect:
```
Residual = Actual log(PIR) – Predicted log(PIR)
```

Look for:
- Roles consistently underpredicted → market overpays
- Roles consistently overpredicted → market disciplined

This output is **strategically valuable**

---

## 10. Required Outputs from DS-3

DS-3 must produce all of the following:

### 1. Trained Inflation Model
- Saved with version
- Reproducible
- Feature schema locked

---

### 2. Feature Importance Report
Include:
- Global importance
- Direction of influence

Readable by:
- Analysts
- Non-technical stakeholders

---

### 3. Inflation Expectation Curves

For combinations:
```
Role × Nationality × Auction Type
```

Example insight:
> “Indian death bowlers inflate 1.4× more in mega auctions than mini auctions”

---

### 4. Residual Analysis Report

Explicitly list:
- Overpaid zones
- Underpaid zones
- Volatile zones

This feeds US-2.09 and US-2.10.

---

## 11. What DS-3 Does NOT Decide

To be very clear:

DS-3 does NOT:
- Set price bands
- Decide bid limits
- Rank players
- Define scarcity

DS-3 only models **inflation behaviour**.

---

## 12. Mental Model Summary

> DS-3 builds a “market behaviour engine”

It answers:
- How wild will bidding be?
- Where does the market panic?
- Where is it disciplined?

Without DS-3:
- Price bands become guesses
- Strategy becomes emotional

With DS-3:
- Auction decisions are grounded in data reality

---

## 13. Completion Checklist (DS-3)

✔ Season-aware validation used  
✔ Baseline model built  
✔ ML model built  
✔ Feature importance validated  
✔ Residual analysis done  
✔ Outputs handed to US-2.10