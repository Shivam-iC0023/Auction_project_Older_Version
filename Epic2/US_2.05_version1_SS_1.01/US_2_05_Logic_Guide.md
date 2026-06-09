# US-2.05 --- Role-Adjusted Performance Metrics

## Logic & Explanation Guide (Non-Technical Friendly)

------------------------------------------------------------------------

## 1. Why This Analysis Exists

Raw cricket numbers are misleading when taken at face value.

-   A finisher cannot score as many runs as an opener.
-   A death bowler will naturally have a worse economy than a
    middle-overs bowler.
-   Anchors are not expected to strike at extreme rates.

This user story ensures that: - Players are compared only with others
doing the **same job** - Performance reflects **responsibility and
context** - Auction decisions are **fair, explainable, and defensible**

------------------------------------------------------------------------

## 2. Core Principle (One-Line Summary)

**A player is evaluated relative to the average performance of players
with the same role in the same season.**

------------------------------------------------------------------------

## 3. Inputs Used

### Role Information (US-2.01)

-   Player ID
-   Player Name
-   Season
-   Primary Role (Opener, Finisher, Death Bowler, etc.)

### Ball-by-Ball Data

-   Runs scored
-   Balls faced
-   Overs bowled
-   Runs conceded
-   Wickets taken
-   Over number (to derive phase)

------------------------------------------------------------------------

## 4. Match Phases

  Phase               Overs
  ------------------- --------
  Powerplay (PP)      1--6
  Middle Overs (MO)   7--15
  Death Overs (DTH)   16--20

Phases indicate **difficulty and responsibility**.

------------------------------------------------------------------------

## 5. Step-by-Step Analytical Logic

### Step 1: Group Players by Role and Season

For each season: - Players are grouped by their **primary role** -
Cross-role comparisons are strictly disallowed

Example: - All Finishers in 2020 are compared only with Finishers in
2020

------------------------------------------------------------------------

### Step 2: Compute Raw Performance Metrics

#### Batting Metrics

-   Runs scored
-   Balls faced
-   Batting average
-   Strike rate

#### Bowling Metrics

-   Overs bowled
-   Economy rate
-   Wickets per over

These are factual but **not yet fair for comparison**.

------------------------------------------------------------------------

### Step 3: Establish Role Baselines

For each role and season: - Calculate average values of key metrics

Examples: - Average strike rate of Finishers in 2020 - Average economy
of Death Bowlers in 2019

These baselines represent **normal performance** for that role.

------------------------------------------------------------------------

### Step 4: Compute Role-Adjusted Metrics

#### Batting Adjustments

Role-Adjusted Strike Rate\
= Player Strike Rate − Role Average Strike Rate

Role-Adjusted Batting Average\
= Player Batting Average − Role Average Batting Average

#### Bowling Adjustments

Role-Adjusted Economy\
= Role Average Economy − Player Economy

Role-Adjusted Wickets per Over\
= Player Wickets per Over − Role Average Wickets per Over

------------------------------------------------------------------------

## 6. Interpretation of Adjusted Metrics

  Value      Interpretation
  ---------- --------------------------
  Positive   Better than role average
  Zero       Exactly average
  Negative   Worse than role average

Example: \> "This finisher scored at 15 strike-rate points above the
league finisher average."

------------------------------------------------------------------------

## 7. Why This Formula Is Used

-   Removes opportunity bias
-   Keeps interpretation intuitive
-   Recomputes cleanly every season
-   Avoids subjective weighting

This is **relative performance**, not raw output.

------------------------------------------------------------------------

## 8. Sample Size Confidence Flags

To prevent misleading conclusions:

  Player Type   Rule
  ------------- ---------------------------------
  Batter        \< 100 balls faced → LOW_SAMPLE
  Bowler        \< 10 overs bowled → LOW_SAMPLE

Low-sample players are **flagged, not removed**.

------------------------------------------------------------------------

## 9. What This Enables

After US-2.05, the system can credibly state:

-   "This death bowler performed better than peers despite bowling the
    hardest overs."
-   "These two players should not be compared despite similar raw
    stats."
-   "This finisher delivered above-average impact in limited
    opportunities."

------------------------------------------------------------------------

## 10. What This Analysis Does NOT Do

-   No auction price modeling
-   No opponent-strength adjustment
-   No future performance prediction

It strictly prepares **fair, role-aware performance metrics**.

------------------------------------------------------------------------

## 11. Downstream Use Cases

-   Auction shortlisting
-   Role-based gap filling
-   Price modeling inputs
-   Confidence-weighted scouting

------------------------------------------------------------------------

## Final Note

This methodology mirrors how professional sports analytics teams
evaluate players:

**Context first. Numbers second.**
