# US-2.05 Logic Guide: Role-Adjusted Metrics

**Objective:** To calculate how a player performed **compared to the average player** in their specific role (e.g., Finisher, Powerplay Bowler) for that season.

---

## 1. Calculating Raw Metrics
Before comparing, we calculate the standard cricket stats for every player.

### Batting Formulas
*   **Strike Rate (SR):** `(Runs Scored / Balls Faced) * 100`
    *   *Speed of scoring.*
*   **Average:** `Runs Scored / Times Dismissed`
    *   *Reliability/Consistency.*
*   **Boundary %:** `(Runs from Fours & Sixes / Total Runs) * 100`
    *   *Hitting ability.*

### Bowling Formulas
*   **Economy Rate (Econ):** `Runs Conceded / Overs Bowled`
    *   *How expensive they are (Lower is better).*
*   **Wickets Per Over (WPO):** `Wickets Taken / Overs Bowled`
    *   *Wicket-taking frequency (Higher is better).*
*   **Extras Per Over:** `(Wides + NoBalls) / Overs Bowled`
    *   *Discipline (Lower is better).*

---

## 2. Calculating "Role Baselines" (The Average)
We group all players by **Role** and **Season** to find the "Standard" performance.

*   **Example:** We take all **Finishers (BAT_FN)** in **2023**.
*   We calculate the **Mean (Average)** of their stats.
    *   *Baseline SR for Finishers (2023) = 145.0*

---

## 3. Calculating "Adjusted Metrics" (The Final Output)
This is the most important step. We strip away the raw number and look at the **difference** from the average.

### Formula A: "Higher is Better" Stats
*(Used for Strike Rate, Wickets, Average, Boundary %)*

> **`Adjusted Score = Player Value - Role Baseline`**

*   **Scenario:**
    *   Player SR: **200**
    *   Baseline SR: **150**
    *   **Result:** `200 - 150 = +50` (Player is 50 points faster than average).

### Formula B: "Lower is Better" Stats
*(Used for Economy Rate, Extras)*

> **`Adjusted Score = Role Baseline - Player Value`**

*   **Scenario:**
    *   Player Econ: **7.0**
    *   Baseline Econ: **9.0**
    *   **Result:** `9.0 - 7.0 = +2.0` (Player is 2 runs tighter than average).
    *   *Note: If a player is expensive (Econ 11), the result is negative: `9 - 11 = -2.0`.*

---

## 4. Why We Do This?
*   A Strike Rate of 130 is **good** for an Anchor but **bad** for a Finisher.
*   By subtracting the baseline, we can compare them fairly.
    *   Anchor SR 130 vs Baseline 125 = **+5**
    *   Finisher SR 130 vs Baseline 150 = **-20**
    *   *Result: The Anchor played their role better.*
