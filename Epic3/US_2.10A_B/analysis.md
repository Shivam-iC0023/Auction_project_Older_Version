## Sub-Track B: Role Economics & Market Adjustment

---

## 1. Scope of US-2.10 Sub-Track B

### Objective

The objective of **US-2.10 Sub-Track B** is to convert **raw player price expectation bands** into **decision-ready auction guidance** by layering:

• Role-level market inefficiencies  
• Auction-type volatility behavior  
• Role scarcity / dependency signals  

This sub-track **does NOT change or predict prices**.  
It **contextualizes** price bands so auction teams know:

• When the market is likely overpaying  
• When a price band represents value  
• How confident the band should be treated  
  

It only **adds interpretability and risk context**.

---

## 2. Input Tables Used and Why They Are Required

---

### 2.1 Player Price Band Table  
`us_2_10A_player_price_band.csv`

**Purpose:**  
This is the **anchor dataset** containing raw player-level price bands generated in Sub-Track A.

**Key columns used:**

• `player_id` – unique player reference  
• `season` – season-specific context  
• `primary_role` – join key to role economics  
• `nationality_type` – context for scarcity  
• `auction_type` – mega vs mini behavior  
• `base_price` – auction anchor  
• `expected_price_low` – lower bound  
• `expected_price_high` – upper bound  

This table is **never modified numerically** in Sub-Track B.

---

### 2.2 Role IPC Summary  
`role_ipc_summary.csv` (US-2.09A)

**Purpose:**  
Provides **role-level value efficiency** learned from historical auctions.

**Key columns used:**

• `median_ipc` – typical value per crore  
• `iqr_ipc` – stability vs volatility  
• `role_interpretation` – qualitative role behavior  

Used to determine whether a role is:
• Overpaid  
• Underpaid  
• Structurally volatile  

---

### 2.3 Inflation Behavior Summary  
`expected_inflation_curves_us208.csv`

**Purpose:**  
Provides expected **market inflation behavior** by role, nationality, and auction type.

**Key column used:**

• `expected_PIR` – expected inflation ratio  

Used to validate:
• Inflation realism  
• Auction-type volatility patterns  

---

### 2.4 Role Dependency Index  
`US_2_07_role_dependency_index.csv`

**Purpose:**  
Adds **structural scarcity context**.

**Key column used:**

• `RDI_classification` – Balanced / Indian Dominated / Overseas Dominated  

Used for interpretability, not price math.

---

## 3. Step-by-Step Execution and Outputs

---

## Step 1 — Derive Role Value Flag  
**(Overpaid / Underpaid / Volatile)**

### What We Did

Used **median IPC** and **IQR** from US-2.09A to classify roles:

• High IPC + low IQR → Underpaid Role  
• Low IPC + low IQR → Overpaid Role  
• Anything else → Volatile Role  

### Why This Step Exists

Auction inefficiencies repeat at the **role level**, not player level.  
This step converts numeric IPC metrics into **auction language**.

### Output

Volatile Role 416
Overpaid Role 158
Underpaid Role 112


### Interpretation

• Majority of players belong to **volatile roles**  
• Smaller but meaningful sets of systematically:
  – Overpaid roles  
  – Underpaid roles  

---

## Step 2 — Add Auction Inflation Context (US-2.08)

### What We Did

Merged expected inflation ratio (`expected_PIR`) by:
• Role  
• Nationality  
• Auction type  

### Why This Step Exists

Ensures price bands are interpreted in **realistic market conditions**.

### Output Summary

Mean PIR ≈ 2.86
Median PIR ≈ 2.91
Range 1.27 → 5.36


### Interpretation

• Inflation expectations align with known IPL behavior  
• Confirms raw price bands are not mechanically inflated  

---

## Step 3 — Auction Context Flag  
**(Mega vs Mini Auctions)**

### What We Did

Assigned auction behavior tags:

• Mega → “Mega Auction Volatility”  
• Mini → “Mini Auction Discipline”

### Why This Step Exists

Auction format directly affects:
• Bidding aggression  
• Band width reliability  

### Output

Mega Auction Volatility 421
Mini Auction Discipline 265



### Interpretation

• Majority of players sit in **high-volatility environments**  
• Mini auctions offer more pricing discipline  

---

## Step 4 — Add Role Dependency / Scarcity (US-2.07)

### What We Did

Merged `RDI_classification` by season and role.

### Why This Step Exists

Scarce roles justify:
• Higher bidding pressure  
• Wider price tolerance  

### Output

Balanced 529
Indian Dominated 141
Overseas Dominated 16


### Interpretation

• Most roles are balanced  
• Indian-dominated roles carry scarcity premium  
• Overseas scarcity is rare but extreme  

---

## Step 5 — Compute Final Confidence Level

### What We Did

Combined:
• Role value signal  
• Auction type behavior  

### Confidence Logic

• Underpaid + Mini → High confidence  
• Overpaid + Mega → Low confidence  
• Else → Medium confidence  

### Output

Medium 562
Low 92
High 32


### Interpretation

• Most price bands require caution  
• Only a small subset are high-confidence value opportunities  

---

## Step 6 — Human-Readable Context Notes

### What We Did

Generated 1-line summaries combining:

• Role value behavior  
• Auction volatility  
• Role scarcity  

### Example Output Columns

| Column | Meaning |
|------|--------|
| `expected_price_low` | Rational entry point |
| `expected_price_high` | Walk-away threshold |
| `confidence_level` | Trustworthiness of band |
| `context_notes` | Why the band looks this way |

---

## 4. Final Output Columns Explained

---

### `expected_price_low`
Lower bound of rational bidding range.

### `expected_price_high`
Upper bound beyond which overpay risk increases.

### `role_value_flag`
Indicates whether the role is:
• Underpaid  
• Overpaid  
• Volatile  

### `auction_context_flag`
Captures auction-type behavior:
• Mega volatility  
• Mini discipline  

### `RDI_classification`
Role scarcity context:
• Balanced  
• Indian dominated  
• Overseas dominated  

### `confidence_level`
How confidently the band should be trusted:
• High / Medium / Low  

### `context_notes`
Human-readable explanation combining all signals.

---

## 5. Final US-2.10B Conclusion

> **US-2.10 Sub-Track B transforms raw player price bands into decision-ready auction guidance by layering role inefficiencies, auction-type volatility, and scarcity signals.  
No prices are changed; only interpretability and risk awareness are added.**

---
