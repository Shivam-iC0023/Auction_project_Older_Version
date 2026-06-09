# US-2.07 Prerequisite Logic Guide

**Indian vs Overseas Role Dependency – Supporting Derivations**

---

## 1. Purpose of This Document

This document explains **every supporting logic** required before executing **US-2.07: Indian vs Overseas Role Dependency Index**.

It answers, in **plain English**:

* What data is required
* Why each metric is needed
* How each metric is calculated
* Where each metric is used later in US-2.07
* Why this approach is logically and cricket-wise correct

This guide intentionally avoids code and math jargon where possible.
It is written so that **analysts, reviewers, and decision-makers** can all follow it.

---

## 2. Why US-2.07 Needs Additional Derived Data

US-2.07 does **not** just ask:

> “Are overseas players better than Indian players?”

It asks deeper, structural questions:

* Is a role *structurally dependent* on overseas players?
* Is Indian talent in this role **scarce**, **unstable**, or **unreliable**?
* Does a team face **regulatory risk** because of overseas limits?

To answer this honestly, we need **three additional signals** beyond raw impact scores:

1. **How many strong Indian players actually exist in a role**
2. **How consistent Indian performance is in that role**
3. **How much of a role’s workload is truly batting vs bowling (for all-rounders)**

---

## 3. Data Inputs Used

This logic uses **only data already available** in the system:

### Core Inputs

* `player_impact_scores.csv` (US-2.06 output)
* `IPL_Players_Clean.csv` (nationality)
* Ball-by-ball match data
* Team pre-auction squad snapshots

No external assumptions or manual ratings are used.

---

## 4. Logic 1: High-Impact Indian Player Count

### 4.1 What This Measures

This logic answers:

> “How many **reliably strong Indian players** exist in this role in this season?”

A role may look Indian-heavy in count, but still be **Indian-weak in quality**.

---

### 4.2 Why This Is Required

US-2.07 defines Indian scarcity as:

* High overseas dependency **AND**
* Few strong Indian alternatives

Simply counting Indian players is misleading.
We must count **impactful** Indian players.

---

### 4.3 Definition Used

A **High-Impact Indian Player** is defined as:

> An Indian player whose **role impact score** lies in the **top 30%** of players
> within the **same role and season**.

This is a **relative definition**, not an absolute one.

---

### 4.4 Formula (Conceptual)

For each **role + season**:

1. Rank all players by role impact score
2. Convert rank to percentile
3. Select Indian players with percentile ≥ 70
4. Count them

---

### 4.5 Output Produced

**Derived Table:** `indian_high_impact_count`

| season | role | indian_high_impact_count |
| ------ | ---- | ------------------------ |

---

### 4.6 Where This Is Used

Used in **US-2.07 – Step 3 (Indian Scarcity Detection)**

A role is flagged as **Indian-scarce** if:

* RDI is high **and**
* Indian high-impact count is low

---

## 5. Logic 2: Indian Performance Variance

### 5.1 What This Measures

This logic answers:

> “Is Indian performance in this role **stable** or **unpredictable**?”

A role with occasional Indian stars but wild inconsistency is still risky.

---

### 5.2 Why This Is Required

Two roles may both have:

* 3 strong Indian players

But:

* One role may have consistent performance
* Another may swing wildly season to season

US-2.07 must treat these differently.

---

### 5.3 Metrics Used

Two statistical measures are computed **only for Indian players**:

1. **Standard Deviation (STD)**
   → How spread out Indian impact scores are

2. **Coefficient of Variation (CV)**
   → STD divided by mean impact
   → Allows comparison across roles with different score ranges

---

### 5.4 Formula (Conceptual)

For each **role + season (Indian only)**:

* Mean Indian impact
* Standard deviation of Indian impact
* CV = Std / Mean

---

### 5.5 Output Produced

**Derived Table:** `indian_performance_variance`

| season | role | indian_impact_std | indian_impact_cv |

---

### 5.6 Where This Is Used

Used in **US-2.07 – Step 3 (Indian Scarcity Detection)**

High Indian variance means:

* Replacement risk is high
* Bench strength is unreliable

---

## 6. Logic 3: All-Rounder Impact Allocation

### 6.1 The Problem This Solves

All-rounders contribute in **two different roles**:

* Batting
* Bowling

If we assign **100% of their impact to one role**, we distort reality.

---

### 6.2 Why This Is Required

US-2.07 validation explicitly states:

> “All-rounders must be proportionally allocated.”

Without this:

* Bowling roles look stronger than they are
* Batting roles get under-credited
* Nationality dependency becomes incorrect

---

### 6.3 How Allocation Is Done

Allocation is based on **actual on-field usage**, not labels.

For each player-season:

1. Count valid balls **batted**
2. Count valid balls **bowled**
3. Compute contribution weights

---

### 6.4 Formula (Conceptual)

```
Batting Weight = Batting Balls / (Batting Balls + Bowling Balls)
Bowling Weight = Bowling Balls / (Batting Balls + Bowling Balls)
```

Impact is split using these weights.

---

### 6.5 Output Produced

**Derived Table:** `allrounder_impact_split`

| player | season | bat_weight | bowl_weight | batting_impact | bowling_impact |

---

### 6.6 Where This Is Used

Used in **US-2.07 – Step 1 (Aggregate Role Impact by Nationality)**

Ensures:

* Role impact totals are accurate
* Overseas dependency is not overstated or understated

---

## 7. Logic 4: Role-Season Nationality Impact Split

### 7.1 What This Measures

This logic answers:

> “Who actually carries this role — Indians or overseas players?”

---

### 7.2 Why This Is Required

This is the **foundation** of the Role Dependency Index (RDI).

Without correct aggregation:

* RDI is meaningless
* Scarcity conclusions are wrong

---

### 7.3 How It Is Computed

For each **role + season**:

1. Sum impact scores of Indian players
2. Sum impact scores of overseas players
3. Compute total role impact

---

### 7.4 Formula (Conceptual)

```
Total Role Impact = Indian Impact + Overseas Impact
Overseas Impact % = Overseas Impact / Total Role Impact
```

---

### 7.5 Output Produced

**Derived Table:** `role_nationality_impact`

| season | role | indian_impact | overseas_impact | total_impact |

---

### 7.6 Where This Is Used

Used directly in **US-2.07 – Step 2 (RDI Calculation)**

---

## 8. Logic 5: Team-Role Nationality Dependency Snapshot

### 8.1 What This Measures

This logic answers:

> “Does this team have Indian backups for this role **right now**, before the auction?”

---

### 8.2 Why This Is Required

League-wide dependency does not equal **team-level safety**.

A role may have many Indian players league-wide, but:

* A specific team may have **none**

---

### 8.3 How It Is Computed

Using pre-auction squad snapshots:

For each **team + role + season**:

* Count Indian players
* Count overseas players

---

### 8.4 Output Produced

**Derived Table:** `team_role_nationality_counts`

| season | team | role | nationality | player_count |

---

### 8.5 Where This Is Used

Used in **US-2.07 – Step 4 (Team-Level Dependency)**

---

## 9. Logic 6: Overseas Slot Pressure Baseline

### 9.1 What This Measures

This logic answers:

> “How often does this role consume overseas slots historically?”

---

### 9.2 Why This Is Required

Two roles may both be overseas-dominated, but:

* One role typically needs **1 overseas player**
* Another often needs **2**

Risk exposure is different.

---

### 9.3 How It Is Derived

From historical team data:

* Count overseas players per role per team
* Compute averages and maximums

---

### 9.4 Output Produced

**Derived Table:** `role_overseas_pressure_baseline`

| role | avg_overseas_players | max_overseas_players |

---

### 9.5 Where This Is Used

Used in **US-2.07 – Step 5 (Team Role Risk Index)**

---

## 10. What Is Intentionally NOT Derived from Data

### Role Criticality

Role criticality is **strategic**, not statistical.

Example:

* Tail-enders may have impact
* But are not auction-critical

Therefore:

* Role criticality must be **config-driven**
* Approved by cricket SMEs
* Stored separately

This is **intentional design**, not a gap.

---

## 11. Final Readiness Summary

After applying this logic:

US-2.07 can safely and credibly:

* Compute Role Dependency Index
* Identify Indian-scarce roles
* Flag team-level nationality risk
* Support auction decision-making

No logical shortcuts.
No hidden assumptions.
Fully auditable.

---

**End of Document**