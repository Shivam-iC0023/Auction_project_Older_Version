# US-2.08 — DS-3 Practical Execution Guide  
## Pseudocode • Notebook Outline • Dummy Data • Mistake Checklist

---

# PART 1 — DS-3 PSEUDO-CODE

This is **logic-first pseudocode**, not framework-specific.
You should be able to translate this to pandas + sklearn / xgboost easily.

---

## Step 0 — Preconditions Check (MANDATORY)

```
IF PIR does not exist:
    STOP

IF approved feature list does not exist:
    STOP

IF season column missing:
    STOP
```

Reason:
DS-3 is not allowed to invent inputs.

---

## Step 1 — Load Clean Auction Dataset

```
LOAD auction_data

KEEP columns:
    base_price
    final_price
    PIR
    role
    nationality
    auction_type
    role_impact_score
    role_dependency_class
    season
```

---

## Step 2 — Handle Unsold & Invalid Rows

```
FOR each row:
    IF final_price == 0:
        mark unsold_flag = 1
    ELSE:
        unsold_flag = 0

REMOVE rows where:
    base_price <= 0

OPTION:
    Either remove unsold players
    OR model sold players only (recommended for US-2.08)
```

Rule:
Never apply log() to PIR = 0.

---

## Step 3 — Define Target Variable

```
FOR each row:
    target = log(PIR)
```

Why:
- Controls outliers
- Stabilizes learning
- Makes residuals interpretable

---

## Step 4 — Encode Categorical Features (NO LEAKAGE)

```
SPLIT data by season (time-based)

FIT encoders ONLY on training seasons

ENCODE:
    role → one-hot / target encoding
    nationality → Indian = 1, Overseas = 0
    auction_type → Mega = 1, Mini = 0

APPLY same encoders to validation seasons
```

---

## Step 5 — Prepare Feature Matrix X and Target y

```
X = [
    base_price,
    role_encoded_columns,
    nationality,
    auction_type,
    role_impact_score,
    role_dependency_class,
    season_index (optional)
]

y = target
```

---

## Step 6 — Baseline Model (SANITY MODEL)

```
TRAIN baseline_model using:
    LinearRegression OR shallow RandomForest

PREDICT y_pred_baseline

CALCULATE RMSE_baseline
```

### Sanity checks
```
IF base_price importance > 80%:
    FLAG issue

IF role / nationality importance ≈ 0:
    FLAG issue
```

---

## Step 7 — Primary ML Model (Market Learning)

```
TRAIN ml_model (XGBoost / LightGBM)
    using season-aware CV

FOR each fold:
    TRAIN on seasons <= N
    VALIDATE on season N+1
```

---

## Step 8 — Evaluate Model

```
CALCULATE:
    RMSE_log_PIR
    Directional_accuracy
```

Directional accuracy logic:
```
DEFINE high_inflation_threshold = 75th percentile of PIR

IF predicted PIR >= threshold AND actual PIR >= threshold:
    correct_high
```

---

## Step 9 — Residual Analysis (MOST IMPORTANT OUTPUT)

```
residual = actual_log_PIR - predicted_log_PIR

GROUP residuals by:
    role
    nationality
    auction_type
```

Interpretation:
- Positive residual → market overpaid
- Negative residual → market disciplined

---

## Step 10 — Save Outputs

```
SAVE model_versioned

SAVE feature_importance_table

SAVE inflation_curves:
    role × nationality × auction_type

SAVE residual_summary
```

DS-3 DONE.

---

# PART 2 — STEP-BY-STEP NOTEBOOK OUTLINE

You can literally name your notebook sections like this.

---

### Notebook 1 — `01_data_load_and_validation.ipynb`
- Load auction data
- Check missing values
- Verify PIR
- Verify seasons

---

### Notebook 2 — `02_target_and_features.ipynb`
- Handle unsold players
- Create log(PIR)
- Encode categorical features
- Build X, y

---

### Notebook 3 — `03_baseline_model.ipynb`
- Train baseline model
- Plot feature importance
- Validate sanity checks

---

### Notebook 4 — `04_ml_model_training.ipynb`
- Season-aware CV
- Train XGBoost / LightGBM
- Hyperparameter tuning (light)

---

### Notebook 5 — `05_evaluation_and_residuals.ipynb`
- RMSE
- Directional accuracy
- Residual plots by role / nationality

---

### Notebook 6 — `06_outputs_for_US_2_10.ipynb`
- Inflation curves
- Residual tables
- Export model + metadata

---

# PART 3 — DUMMY AUCTION DATA (SIMULATION)

### Dummy Input Data

| player | role | nat | auction | base | final | impact |
|------|----|----|--------|------|------|--------|
| P1 | Finisher | Indian | Mega | 0.5 | 6.0 | 78 |
| P2 | Anchor | Overseas | Mega | 1.0 | 2.0 | 55 |
| P3 | Death Bowler | Indian | Mini | 0.5 | 4.5 | 82 |
| P4 | Spinner | Overseas | Mini | 1.0 | 1.2 | 60 |
| P5 | Finisher | Overseas | Mega | 0.5 | 3.5 | 70 |

---

### Compute PIR

| player | PIR |
|------|----|
| P1 | 12.0 |
| P2 | 2.0 |
| P3 | 9.0 |
| P4 | 1.2 |
| P5 | 7.0 |

---

### Compute log(PIR)

| player | log(PIR) |
|------|---------|
| P1 | 2.48 |
| P2 | 0.69 |
| P3 | 2.20 |
| P4 | 0.18 |
| P5 | 1.95 |

---

### Example Model Output

| player | actual log(PIR) | predicted log(PIR) | residual |
|------|------------------|--------------------|----------|
| P1 | 2.48 | 2.10 | +0.38 |
| P2 | 0.69 | 0.90 | -0.21 |
| P3 | 2.20 | 1.95 | +0.25 |
| P4 | 0.18 | 0.30 | -0.12 |
| P5 | 1.95 | 1.80 | +0.15 |

Interpretation:
- Finishers → consistently underpredicted → market overpays
- Overseas anchors → overpredicted → disciplined bidding

---

# PART 4 — COMMON ML MISTAKES IN AUCTION MODELING

This checklist will save you weeks.

---

## ❌ Mistake 1 — Random Train/Test Split
**Why wrong:**  
Future auction info leaks into past.

✔ Fix: Season-aware splits only

---

## ❌ Mistake 2 — Predicting Final Price Directly
**Why wrong:**  
Base price dominates learning.

✔ Fix: Predict log(PIR)

---

## ❌ Mistake 3 — Ignoring Unsold Players
**Why wrong:**  
Market rejection is a signal.

✔ Fix: Flag or model separately

---

## ❌ Mistake 4 — No Baseline Model
**Why wrong:**  
You don’t know if ML adds value.

✔ Fix: Always train baseline

---

## ❌ Mistake 5 — Feature Explosion
**Why wrong:**  
Auction data is small + noisy.

✔ Fix: Minimal, approved feature list

---

## ❌ Mistake 6 — Blind Trust in Feature Importance
**Why wrong:**  
Statistical importance ≠ cricket sense.

✔ Fix: Sanity-check with SMEs

---

## ❌ Mistake 7 — Treating All Roles the Same
**Why wrong:**  
Market behavior differs by role.

✔ Fix: Analyze residuals by role

---

## ❌ Mistake 8 — Overfitting Mega Auctions
**Why wrong:**  
Mega auctions are volatile and rare.

✔ Fix: Validate separately for mega/mini

---

# FINAL MENTAL MODEL

> DS-3 is NOT predicting players  
> DS-3 is modeling **market psychology under constraints**

If this is solid:
- US-2.09 becomes obvious
- US-2.10 becomes defensible
- Auction strategy becomes calm, not emotional

---

**DS-3 is complete only when this file can be defended line-by-line.**
