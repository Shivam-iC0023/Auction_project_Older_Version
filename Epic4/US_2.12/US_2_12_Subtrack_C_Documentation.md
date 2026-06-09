# Sub-Track C — Financial & Structural Feasibility Filtering

## Business Objective

Sub-Track C converts **performance-fit candidates (Sub-Track B)** into a **realistic auction shortlist**.

Many players may be **excellent tactical fits**, but:

* The team may **not be able to afford them**
* The role may be **auction-unstable**
* The squad may **already be full**
* The market risk may be **too high**

Sub-Track C answers:

> **Which players are realistically buyable targets in the auction?**

It applies:

* Financial feasibility
* Auction market risk
* Squad composition rules
* Role price stability
* Auction context

The output becomes the **final pre-auction target shortlist**.

---

# 1 Import Libraries


import pandas as pd
import numpy as np


### What it does

Loads the libraries required for data manipulation.

### Why it exists

Sub-Track C requires:

* dataset merging
* conditional classification
* risk scoring
* filtering

`pandas` enables structured table operations.
`numpy` enables fast conditional calculations.

---

# 2 Auction Governance Assumptions

These parameters simulate **real IPL auction decision constraints**.


MAX_SINGLE_PLAYER_SPEND_RATIO = 0.45
MIN_SLOT_RESERVE_RATIO = 0.15
MAX_SQUAD_ALLOWED = 25
MAX_OVERSEAS_ALLOWED = 8
IMPACTABLE_FIT_CLASSES = ["Ideal Fit", "Strong Fit"]


---

## Maximum Single Player Spend


MAX_SINGLE_PLAYER_SPEND_RATIO = 0.45


### What

A team should **not spend more than 45% of its purse on a single player**.

### Why

Even if affordable, spending too much on one player **damages squad balance**.

Example:

| Purse | Player Expected Price | Ratio | Result                |
| ----- | --------------------- | ----- | --------------------- |
| 80 Cr | 40 Cr                 | 50%   | Strategic Overstretch |

The model flags this as **Strategic Overstretch**.

---

## Slot Reserve Budget


MIN_SLOT_RESERVE_RATIO = 0.15


### What

15% of the purse is **reserved for completing remaining squad slots**.

### Why

A team cannot spend its entire purse on early targets.

Example:

| Purse | Reserve | Usable Budget |
| ----- | ------- | ------------- |
| 80 Cr | 12 Cr   | 68 Cr         |

This ensures **auction sustainability**.

---

## Squad Size Limit


MAX_SQUAD_ALLOWED = 25


### Why

IPL rules restrict squads to **25 players maximum**.

If squad slots are full → new players cannot be purchased.

---

## Overseas Player Limit


MAX_OVERSEAS_ALLOWED = 8


### Why

IPL allows **maximum 8 overseas players in squad**.

Even if a player is affordable, they become **structurally ineligible** if the cap is reached.

---

# 3 Input Data Sources

Sub-Track C integrates **multiple analytical outputs**.

---

## Player Fit Rankings (Sub-Track B)


fit_df = pd.read_csv("./input/gap_player_fit.csv")


Example:

| season | team | role         | player | fit_score | fit_class |
| ------ | ---- | ------------ | ------ | --------- | --------- |
| 2014   | MI   | Death Bowler | P101   | 82        | Ideal Fit |

### Why

This dataset identifies **players who solve team tactical gaps**.

Without this, we cannot determine **strategic suitability**.

---

## Player Price Forecast


price_df = pd.read_csv("./input/US_2_10B_player_price_band_final.csv")


Example:

| player | expected_price_low | expected_price_mid | expected_price_high |
| ------ | ------------------ | ------------------ | ------------------- |
| P101   | 7                  | 8.5                | 10                  |

### Why

Auction feasibility depends on **expected player cost**.

Sub-Track C compares this price with **team budgets**.

---

## Team Auction Purse State


retention_df = pd.read_csv("./input/Team_Full_Purse_Lifecycle.csv")


Example:

| team | season | purse | retained_players | retained_overseas |
| ---- | ------ | ----- | ---------------- | ----------------- |
| MI   | 2014   | 60    | 14               | 4                 |

### Why

Affordability depends on:

* remaining purse
* retained players
* overseas quota

---

## Role Archetype Stability


role_archetype_df


Example:

| role         | stability_level | auction_sensitivity |
| ------------ | --------------- | ------------------- |
| Death Bowler | Low             | Mega-Sensitive      |

### Why

Certain roles have **historically unstable auction pricing**.

This dataset captures **role-level volatility patterns**.

---

## Role Auction Sensitivity


role_sensitivity_df


Example:

| role         | ipc_diff_pct |
| ------------ | ------------ |
| Death Bowler | 22           |

### Why

If a role's price changes dramatically between **mega vs mini auctions**, it indicates **market instability**.

---

# 4 Data Merging

All datasets are merged into a **single analytical table**.

Example merged record:

| team | role         | player | fit_score | expected_price_mid | purse |
| ---- | ------------ | ------ | --------- | ------------------ | ----- |
| MI   | Death Bowler | P101   | 82        | 8.5                | 60    |

### Why

Sub-Track C requires **combined information**:

* tactical fit
* price expectations
* budget capacity
* role stability
* auction context

Without merging, feasibility cannot be evaluated.

---

# 5 Squad Slot Calculations


available_squad_slots = MAX_SQUAD_ALLOWED - retained_players
available_overseas_slots = MAX_OVERSEAS_ALLOWED - retained_overseas


### Example

| Retained | Max Squad | Available Slots |
| -------- | --------- | --------------- |
| 18       | 25        | 7               |

### Why

A team cannot purchase players if **no squad slots remain**.

---

# 6 Usable Auction Budget


usable_budget = pre_auction_purse * (1 - MIN_SLOT_RESERVE_RATIO)


### Example

| Purse | Reserve | Usable Budget |
| ----- | ------- | ------------- |
| 60    | 9       | 51            |

### Why

Teams must preserve funds for **filling the entire squad**.

---

# 7 Budget Per Slot


avg_budget_per_slot = pre_auction_purse / available_squad_slots


### Example

| Purse | Slots | Avg Slot Budget |
| ----- | ----- | --------------- |
| 60    | 10    | 6               |

### Why

If a player costs significantly more than the average slot budget, the purchase creates **squad construction pressure**.

---

# 8 Affordability Classification

The model determines if a team can realistically buy the player.

### Strategic Overstretch


expected_price_mid / purse > 45%


Even if affordable, spending too much on one player is strategically risky.

---

### Affordable


usable_budget ≥ expected_price_high


Team can comfortably afford the player even if the auction price reaches the upper band.

---

### Stretch


usable_budget ≥ expected_price_mid


Team can afford the player, but must allocate significant budget.

---

### Stretch-LowBand


usable_budget ≥ expected_price_low


Player is affordable only if the auction remains soft.

---

### Unlikely


usable_budget < expected_price_low


The player is financially unrealistic.

---

# 9 Hard Constraints

Certain rules make players **structurally ineligible**.

### Squad Full


available_squad_slots <= 0


The team cannot add players.

---

### Overseas Cap Reached


player nationality = Overseas
AND available_overseas_slots <= 0


IPL rules prevent additional overseas players.

---

# 10 Market Risk Model

Each player receives a **risk score**.

Risk score range:


- 2  → Value opportunity
8   → Extreme risk


Risk signals include:

---

## Player Price Volatility


High Volatility → +2


Some players have historically unstable auction prices.

---

## Upper Band Risk


is_high_risk_upper_bound → +2


Upper band forecasts may be inflated.

---

## Model Confidence


Low confidence → +1


Low prediction reliability increases risk.

---

## Role Market Bias


Overpaid Role → +2
Volatile Role → +1
Underpaid Role → -1


Certain roles are systematically overbid or underbid.

---

## Auction Type Sensitivity

Roles may behave differently in **Mega vs Mini auctions**.


Mega auction + Mega-sensitive role → +1
Mini auction + Mini-sensitive role → +1


---

# 11 IPC Distortion Risk

IPC measures **price distortion between auction types**.

Instead of fixed thresholds, the model uses **distribution quantiles**.

### Moderate Distortion


≥ 75th percentile → +1


### Extreme Distortion


≥ 90th percentile → +2


### Why

This captures **relative instability within each role market**.

---

# 12 Role Stability Penalty


Low stability role → +1


### Why

Some roles historically show **high auction unpredictability**.

---

# 13 Slot Budget Pressure


expected_price_mid > 2 × avg_budget_per_slot


### Risk


+2


### Why

Buying such a player severely restricts squad building.

---

# 14 Risk-Based Feasibility Adjustment

After computing risk score, feasibility is adjusted.

---

### Extreme Risk


risk ≥ 6 → Unlikely


The market risk is too high.

---

### Moderate Risk


risk ≥ 4


Affordable → Stretch
Stretch → Stretch

Meaning financial buffer becomes unreliable.

---

### Value Opportunity


risk ≤ -1
AND value opportunity flag


Stretch → Affordable

Market undervaluation may allow easier acquisition.

---

# 15 Final Shortlist Flag

A player becomes a **final auction target** only if all conditions pass.


Operational season
AND fit_class in ["Ideal Fit","Strong Fit"]
AND feasibility in ["Affordable","Stretch"]
AND no hard constraint
AND risk_score ≤ 5


### Why

This ensures shortlist players are:

* strategically valuable
* financially realistic
* structurally valid
* market-stable

---

# 16 Final Output

Output file:


US_2_12_Subtrack_C_Final_PreAuctionBased.csv


Sorted by:


team → role → highest fit_score


Example:

| team | role         | player | fit_score | feasibility | risk | shortlist |
| ---- | ------------ | ------ | --------- | ----------- | ---- | --------- |
| MI   | Death Bowler | P101   | 82        | Stretch     | 3    | Yes       |

---

# Final Business Outcome

Sub-Track C converts **strategic fit candidates** into **auction-realistic targets**.

The system:

1. Evaluates tactical fit
2. Checks financial feasibility
3. Applies squad rules
4. Accounts for auction market instability
5. Penalizes structural budget pressure
6. Produces a shortlist of **realistic auction targets**