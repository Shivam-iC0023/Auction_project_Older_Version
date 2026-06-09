## 1. Common Setup & Imports

import pandas as pd
import numpy as np


**What:**
Imports core libraries for tabular data manipulation and numerical computation.

**Why:**
All downstream analysis, aggregation, and ML preparation is built on DataFrames and NumPy arrays.

**Requirement:**
Mandatory foundation for all sub-tracks.

from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score

**What:**
Imports machine learning models, preprocessing utilities, pipelines, and evaluation metrics.

**Why:**

* Pipeline ensures preprocessing and modeling are applied consistently
* ColumnTransformer handles mixed numeric + categorical data
* Metrics are required by US-2.08 (RMSE, R², Directional Accuracy)

**Requirement:**
US-2.08 Sub-Track C: *Baseline model + ML model + evaluation metrics*


from xgboost import XGBRegressor


**What:**
Imports Gradient Boosted Trees model.

**Why:**
XGBoost is the **primary ML model** specified in US-2.08 for non-linear learning.

**Requirement:**
US-2.08 → “Primary ML model must be Gradient Boosted Trees”


import joblib

**What:**
Utility to serialize trained models.

**Why:**
Required to **version and persist** the trained inflation model.

**Requirement:**
US-2.08 → “Trained inflation model (versioned)”



## 2. Load Sub-Track B Output

df_features_final = pd.read_csv("./input/us2.08_b_final_features.csv")

**What:**
Loads the **approved feature table** produced in Sub-Track B.

**Why:**
Sub-Track C must *only* use features validated in Sub-Track B.

**Requirement:**
US-2.08 execution model → “Sub-Track C starts after Sub-Track B”




df_features_final.head()

**What:**
Quick sanity check of data structure.

**Why:**
Confirms schema consistency before modeling.

**Requirement:**
Data validation (DS-4 support lane).



## 3. Target Definition & Data Filtering


df_ml = df_features_final[df_features_final["PIR"] > 0].copy()


**What:**
Removes unsold players (PIR = 0).

**Why:**
Inflation modeling is only meaningful for sold players.

**Requirement:**
US-2.08 → “Model expected inflation behaviour”




df_ml["log_PIR"] = np.log(df_ml["PIR"]).round(3)


**What:**
Creates log-transformed target variable.

**Why:**

* PIR has extreme outliers
* Log stabilizes variance
* Explicitly mandated by US-2.08

**Requirement:**
US-2.08 → “Target variable = log(PIR) (mandatory)”



## 4. Feature / Target Split


X = df_ml[[ ... ]]
y = df_ml["log_PIR"]


**What:**
Separates input features and target variable.

**Why:**
Clear separation is required for ML pipelines and evaluation.

**Requirement:**
Standard ML practice, required for reproducibility.



## 5. Encoding Strategy

preprocessor = ColumnTransformer(...)


**What:**

* One-hot encodes categorical features
* Passes numeric features unchanged

**Why:**

* Tree models do not require scaling
* Categorical features must be numeric

**Requirement:**
US-2.08 → “Role, nationality, auction type, role dependency class must be encoded”


## 6. Season-Aware Cross-Validation Generator


def season_rolling_cv(...)


**What:**
Custom generator that yields train/test splits by **season**, not rows.

**Why:**
Row-level TimeSeriesSplit causes season leakage when multiple players exist per season.

**Requirement:**
US-2.08 → “Season-aware cross-validation only”

**Guarantee:**

max(train_season) < test_season


## 7. Baseline Model #1 — Linear Regression

### Without CV


linreg_model.fit(X, y)


**What:**
Fits linear regression on full data.

**Why:**
Provides an **interpretability baseline**.

**Requirement:**
US-2.08 → “Baseline model required for interpretability”



### With Season-Aware CV


for tr, te, ... in season_rolling_cv(...):


**What:**
Evaluates linear regression on future seasons only.

**Why:**
Simulates real-world auction forecasting.

**Requirement:**
US-2.08 → “Season-aware validation rules”



## 8. Baseline Model #2 — Random Forest


RandomForestRegressor(...)


**What:**
Non-linear baseline model.

**Why:**
Checks whether simple non-linearities improve over linear baseline.

**Requirement:**
US-2.08 → “At least two models must be built”



## 9. Primary Model — XGBoost


XGBRegressor(...)


**What:**
Primary ML model used for inflation modeling.

**Why:**
Captures complex interactions between role, nationality, role dependency class, and auction type.

**Requirement:**
US-2.08 → “Primary ML model must be Gradient Boosted Trees”



## 10. Directional Accuracy (MANDATORY)


median_log_pir = yte.median()
actual_dir = (yte > median_log_pir)
pred_dir = (preds > median_log_pir)


**What:**
Evaluates whether the model correctly predicts **high vs low inflation**.

**Why:**
Exact price prediction is unrealistic; direction matters more.

**Requirement:**
US-2.08 → “Directional accuracy (high vs low inflation)”




df_directional_accuracy.to_csv(...)


**What:**
Persists fold-level directional accuracy.

**Why:**
Provides audit-ready validation artifact.

**Requirement:**
US-2.08 → “Required ML outputs”



## 11. Final Model Training & Versioning


joblib.dump(xgb_model, ...)


**What:**
Trains model on all historical data and saves it.

**Why:**
Model must be reusable by downstream stories (US-2.10).

**Requirement:**
US-2.08 → “Trained inflation model (versioned)”



## 12. Feature Importance Report


feature_importances_


**What:**
Extracts contribution of each encoded feature.

**Why:**
Validates that model behaviour makes **cricket sense**.

**Requirement:**
US-2.08 → “Feature importance explanation”


## 13. Expected Inflation Curves


expected_PIR = exp(pred_log_PIR)


**What:**
Converts predictions back to PIR space and aggregates by:

* Role
* Nationality
* Auction type

**Why:**
Produces **structural market benchmarks**, not player predictions.

**Requirement:**
US-2.08 → “Expected inflation curves”



## 14. Residual Analysis (Overpay / Underpay)


residual = actual_PIR − expected_PIR


**What:**
Measures where the market deviates from expectation.

**Why:**
Identifies overpaid and underpaid archetypes.

**Requirement:**
US-2.08 → “Residual analysis: where market overpays / underpays”



## 15. Naive Baseline Comparison


naive_pred = y.mean()


**What:**
Computes error for a naive constant predictor.

**Why:**
Provides a reference point for model difficulty.

**Requirement:**
Model sanity validation.



## 16. Final Observation

> A low R² does not indicate failure. IPL auctions are driven by human behaviour, scarcity shocks, and strategic panic. The model’s purpose is **inflation intelligence**, not exact price prediction.

Below is a **clean .md file** that explains **every parameter** you used in **Random Forest** and **XGBoost**, with **why this value**, **what would happen if changed**, and **why alternatives were not chosen** — written exactly at a **DS-3 / viva / code-review level**.


### Model Parameter Explanation


# US-2.08 — DS-3  
## Random Forest & XGBoost Parameter Explanation (Why These Values)

This document explains **each model parameter line-by-line**, answering:

1. What the parameter controls  
2. Why this value was chosen  
3. Why other common values were *not* used  
4. How this aligns with IPL auction data characteristics  



# 1 RANDOM FOREST REGRESSOR — PARAMETER EXPLANATION


RandomForestRegressor(
    n_estimators=300,
    max_depth=8,
    min_samples_leaf=10,
    random_state=42,
    n_jobs=-1
)



##  n_estimators = 300

**What it does:**
Number of decision trees built in the forest.

**Why 300:**

* Auction data is **noisy & high variance**
* More trees → variance reduction via averaging
* 300 is a **stability threshold** where:

  * performance plateaus
  * variance stabilizes
  * training time remains reasonable

**Why not lower (e.g. 50, 100):**

* Too few trees → unstable predictions
* Sensitive to random sampling
* Poor generalization across seasons

**Why not higher (e.g. 500–1000):**

* Marginal gains only
* Increases training time
* No structural improvement for auction data

 300 balances **robustness vs efficiency**



##  max_depth = 8

**What it does:**
Limits how deep each decision tree can grow.

**Why 8:**

* Controls overfitting
* Forces trees to learn **broad patterns**
* Prevents memorization of:

  * individual players
  * rare bidding wars

**Auction-specific reasoning:**
IPL inflation is driven by:

* role scarcity
* nationality constraints
* auction type

NOT by:

* player-specific micro patterns (deep trees would learn these)

**Why not unlimited depth:**

* Trees memorize historical auctions
* Severe overfitting
* Inflated CV scores (leakage-style behavior)

**Why not too shallow (e.g. depth=3–4):**

* Misses interaction effects
* Underfits role × nationality × auction type

 Depth=8 captures **interaction without memorization**



##  min_samples_leaf = 10

**What it does:**
Minimum number of samples required in a leaf node.

**Why 10:**

* Prevents splits based on very small groups
* Smooths predictions
* Essential for **small-season test folds**

**Auction data reality:**
Some seasons have:

* 20–30 sold players
* rare roles
* extreme inflation outliers

Without this constraint:

* one player can dominate a leaf
* model becomes unstable

**Why not smaller (1–5):**

* High variance
* Overfitting to specific seasons

**Why not larger (20–50):**

* Over-smoothing
* Loss of signal for rare roles

 10 is a **regularization sweet spot**



##  random_state = 42

**What it does:**
Controls randomness in:

* bootstrap sampling
* feature selection

**Why fixed:**

* Ensures reproducibility
* Required for auditability
* Essential for review & debugging

**Why not leave unset:**

* Results change on every run
* Impossible to compare models
* Fails DS-4 validation expectations



##  n_jobs = -1

**What it does:**
Uses all available CPU cores.

**Why:**

* Random Forest is embarrassingly parallel
* Faster training
* No downside



### Why Random Forest is used in US-2.08

* Strong **non-linear baseline**
* Robust to noise
* Minimal preprocessing assumptions
* Interpretable feature importance

But it **cannot extrapolate trends across seasons**, hence not the primary model.



# 2 XGBOOST REGRESSOR — PARAMETER EXPLANATION


XGBRegressor(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)


##  n_estimators = 300

**What it does:**
Number of boosting rounds (trees).

**Why 300:**

* Boosting builds trees sequentially
* Needs more trees than RF to converge
* 300 allows:

  * gradual correction of residuals
  * stable learning without overfitting

**Why not fewer (50–100):**

* Underfitting
* Model stops before learning structure

**Why not more (500+):**

* Risk of overfitting
* No signal improvement (auction noise dominates)



##  max_depth = 4

**What it does:**
Maximum depth of each boosting tree.

**Why smaller than Random Forest:**

* Boosting accumulates complexity across trees
* Shallow trees are **best practice**
* Encourages learning **additive patterns**

**Auction interpretation:**
XGBoost should learn:

* “Finishers inflate more”
* “Overseas caps limit inflation”
  NOT:
* “This specific player in 2019 got overpaid”

**Why not deeper (6–8):**

* Learns player-level quirks
* Overfits past auctions
* Degrades future performance

 Depth=4 ensures **generalizable inflation logic**

##  learning_rate = 0.05

**What it does:**
Controls how much each tree contributes.

**Why 0.05:**

* Slow, controlled learning
* Reduces sensitivity to noise
* Essential for volatile auction data

**Why not higher (0.1–0.3):**

* Fast learning → overshoots
* Model reacts too strongly to anomalies
* Unstable across seasons

**Why not lower (0.01):**

* Requires 1000+ trees
* Slow training
* Marginal benefit

0.05 is a **stability-first choice**



##  subsample = 0.8

**What it does:**
Fraction of rows used per tree.

**Why 0.8:**

* Injects randomness
* Prevents overfitting
* Improves generalization

**Why not 1.0:**

* Every tree sees same data
* Overfits historical quirks

**Why not too low (0.5):**

* Loses signal
* High bias



## colsample_bytree = 0.8

**What it does:**
Fraction of features used per tree.

**Why 0.8:**

* Prevents dominance of base_price
* Encourages role & nationality learning
* Reduces correlation between trees

**Why not 1.0:**

* Base price can overpower other signals

**Why not lower (0.5):**

* Weakens structured learning



##  random_state = 42

Same rationale as Random Forest:

* reproducibility
* audit safety



# 3 Why THESE models are NOT over-tuned

###  Why no GridSearch / Hyperparameter tuning

* Small dataset
* Strong temporal regime shifts
* Tuning would:

  * overfit past seasons
  * violate US-2.08 intent

###  Why no very deep trees

* Auction inflation is **structural**, not granular
* Deep trees learn noise, not market behavior



# 4 Model Philosophy for US-2.08 (Key Insight)

| Goal                   | Approach        |
| - |  |
| Exact price prediction |  Not attempted |
| Inflation behavior     | ✅ Modeled       |
| Structural benchmarks  | ✅ Output        |
| Over/under-pay signals | ✅ Residuals     |
| Interpretability       | ✅ Required      |



# 5 One-line justification

> *Random Forest is used as a robust non-linear baseline, while XGBoost with shallow trees and conservative learning rate is chosen to capture stable inflation patterns without overfitting volatile, human-driven auction noise.*