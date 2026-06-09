# US-2.09 — Identify Overpaid and Underpaid Role Archetypes  
## Sub-Track A: Role Value Efficiency (IPC Analysis)

---

## 1. Scope of US-2.09A

### Objective

The objective of **US-2.09 Sub-Track A** is to identify **role-level value efficiency** in IPL auctions by measuring how much **on-field impact is delivered per crore spent**, independent of individual player names.

This analysis answers:

- Which roles are **systematically overpaid**?
- Which roles deliver **surplus value per crore**?
- Which roles are **volatile**, producing occasional bargains but inconsistent outcomes?

---

### Analytical Scope

- **Sold players only**
- **Role-centric**, not player-centric
- Focus on **value efficiency**, not inflation mechanics
- Extreme outcomes are **retained but explicitly flagged**

---

## 2. Core Metric Definition

### Impact Per Crore (IPC)

\[
\textbf{IPC} = \frac{\text{Role Impact Score}}{\text{Final Auction Price (in Crores)}}
\]

**Interpretation**
- Higher IPC → better value for money
- Lower IPC → poor return on spend

IPC is **never compared across players**, only **aggregated at role level**.

---

## 3. Step-by-Step Analysis and Outputs

---

## Step 1 — IPC Computation & Distribution Sanity

### Output Summary

Count: 656
Median: 18.09
Mean: 57.81
75%: 58.63
Max: 767.10


### Interpretation

- IPC is **strongly right-skewed**
- Median (18.1) is far below mean (57.8)
- Indicates **rare but extreme value events**

> This confirms IPL auctions produce **occasional massive bargains**, which must be retained for analysis.

---

## Step 2 — Extreme IPC Flagging (Retain, Do Not Remove)

### Method

Extreme IPC values are flagged using an **IQR-based rule**:

\[
\text{Extreme if } IPC > Q3 + 1.5 \times IQR
\]

### Output

Non-extreme: 93.13%
Extreme: 6.87%


### Interpretation

- Less than 7% of observations are extreme
- Extremes are **real but not dominant**
- Supports using **median and IQR** instead of mean

> Extreme values are preserved to reflect true auction inefficiencies but flagged to prevent misinterpretation.

---

## Step 3 — Role–Season IPC Distributions

### Sample Output (2014)

| Role     | Median IPC | P25 | P75 | Count |
|----------|------------|-----|-----|-------|
| BAT_FN  | 25.25 | 9.71 | 88.40 | 51 |
| BOWL_MO | 40.73 | 29.78 | 51.67 | 2 |

### Interpretation

- IPC patterns repeat **within roles across seasons**
- No single-season distortion
- Confirms role-level aggregation is valid

---

## Step 4 — Role-Level IPC Summary (Core Deliverable)

### Output Table (Key Columns)

| Role | Median IPC | IQR | Variance | Count | Extreme Rate |
|-----|------------|-----|----------|-------|--------------|
| AR_B | 90.9 | 99.2 | 6358 | 5 | 40% |
| BOWL_MO | 58.8 | 122.1 | 8967 | 15 | 26.6% |
| BAT_PP | 18.9 | 32.3 | 9590 | 112 | 8.0% |
| BAT_FN | 17.9 | 59.8 | 13449 | 354 | 13.5% |
| BAT_MO | 15.1 | 28.7 | 6366 | 114 | 7.9% |
| BAT_AN | 13.2 | 25.6 | 4262 | 37 | 13.5% |
| AR_BT | 12.3 | 7.5 | 5766 | 7 | 14.2% |

---

### Column-Level Meaning

- **Median IPC** → expected value efficiency of the role
- **IQR** → stability vs volatility
- **Variance** → risk of mispricing
- **Extreme IPC Rate** → reliance on rare bargains
- **Count** → reliability of inference

---

## Step 5 — Role-Level Interpretation (1–2 Lines Each)

| Role | Interpretation |
|-----|----------------|
| AR_B | High value but highly volatile; outcomes driven by rare bargains. |
| BOWL_MO | High upside but inconsistent; scarcity-driven bidding volatility. |
| BOWL_PP | Strong upside with volatility; auction-context dependent. |
| BAT_PP | Consistently high value; stable return per crore. |
| BAT_FN | Inconsistent value; frequent overpay with occasional bargains. |
| BAT_MO | Consistently low value; tends to be overpaid. |
| BAT_AN | Consistently low value; limited surplus generation. |
| AR_BT | Low median value with small sample; caution advised. |

---

## Step 6 — Summary Distribution Diagnostics

### Describe Output (Role-Level)

- Median role IPC ≈ **18.4**
- Median IQR ≈ **46**
- Median extreme rate ≈ **13.5%**

### Interpretation

> Most roles cluster around moderate value efficiency, but a few roles show **structural mispricing**, either positive or negative.

---

## Step 7 — Interpretation Category Counts

High value but volatile: 3 roles
Consistently high value: 3 roles
Inconsistent / risky: 2 roles
Consistently low value: 3 roles


### Interpretation

- Only a minority of roles deliver **stable surplus**
- Several roles are **structurally overpaid**
- Volatility is role-dependent, not player-dependent

---

## 8. Final US-2.09A Conclusion

> **US-2.09 Sub-Track A establishes that role-level value efficiency varies systematically across IPL auctions.  
Some roles consistently deliver surplus value per crore, others are structurally overpaid, and some rely on rare extreme bargains.  
Median IPC captures expected value, while IQR and extreme-rate quantify risk, forming a robust quantitative basis for role archetype classification.**


---

