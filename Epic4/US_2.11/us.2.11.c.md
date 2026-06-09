# Sub-Track C – Internal Coverage & Severity Mitigation Engine

---

# What Is Sub-Track C?

Sub-Track C answers one core strategic question:

> **“Do we really need to buy for this role, or can the squad survive internally?”**

Pipeline context:

| Sub-Track       | Purpose                                                    |
| --------------- | ---------------------------------------------------------- |
| **Sub-Track A** | Detect structural squad gaps                               |
| **Sub-Track B** | Rank those gaps by match impact and risk                   |
| **Sub-Track C** | Evaluate whether internal flexibility can mitigate the gap |

Sub-Track C **never removes structural weaknesses**.

Instead it asks:

> *“Before spending auction capital, does the squad already contain realistic backup options?”*

---

# Strategic Importance

Without Sub-Track C:

* Teams **overpay for manageable gaps**
* Teams **ignore hidden flexibility**
* Teams **double-invest in roles already covered internally**

With Sub-Track C:

* Auction capital goes **where it truly matters**
* Internal flexibility is **quantified**
* Critical roles remain **protected**

---

# High-Level Logic (Non-Technical)

For each role:

1. Is there a **structural weakness**?
2. Are there **reliable squad players who can cover the role internally**?
3. Is that flexibility **deployable under IPL constraints**?
4. How much of the required depth is internally covered?
5. Reduce urgency **conservatively**

---

# Input Data Sources

Sub-Track C uses outputs from earlier stages.

| Input                                   | Source                      |
| --------------------------------------- | --------------------------- |
| team_role_gap_severity_ranking_v2.csv   | Sub-Track B severity engine |
| team_pre_auction_squad_v1.01.csv        | Squad snapshot              |
| player_season_secondary_role_simple.csv | Player flexibility          |
| role_transition_summary_v1.01.csv       | Historical role transitions |

---

# Step 1 – Load Inputs


severity_df = pd.read_csv("./output/team_role_gap_severity_ranking_v2.csv")

squad_df = pd.read_csv("./input/team_pre_auction_squad_v1.01.csv")

secondary_df = pd.read_csv("./input/player_season_secondary_role_simple.csv")

transition_df = pd.read_csv("./input/role_transition_summary_v1.01.csv")


---

# Structural Gap Definitions (From Sub-Track B)

Before mitigation is evaluated, the system relies on two structural indicators.

| Metric           | Meaning                                |
| ---------------- | -------------------------------------- |
| coverage_penalty | Depth shortage relative to ideal squad |
| structural_risk  | Fragility of existing coverage         |

Sub-Track C **never creates these values**.
They come from Sub-Track B.

---

# Coverage Penalty

Coverage penalty measures **how under-staffed a role is** relative to the ideal squad structure.

### Implementation


coverage_penalty_map = {
    "Missing": 3,
    "Thin": 2,
    "Adequate": 0,
    "Surplus": 0,
    "Not Required": 0
}


### Coverage Levels

| coverage_status | coverage_penalty | Meaning                 |
| --------------- | ---------------- | ----------------------- |
| Missing         | 3                | No players available    |
| Thin            | 2                | Insufficient depth      |
| Adequate        | 0                | Ideal coverage reached  |
| Surplus         | 0                | Extra players available |

Coverage penalty captures **numerical shortage only**.

---

# Structural Risk

Structural risk measures **fragility of existing role coverage**.

### Formula (Sub-Track B)


structural_risk =
(spof_flag * 2) +
(no_indian_backup_flag * 1)


### Interpretation

| Condition        | Effect  |
| ---------------- | ------- |
| SPOF             | +2 risk |
| No Indian backup | +1 risk |

Maximum structural risk = **3**

---

# SPOF Definition (From Sub-Track A)

A role becomes **Single Point of Failure (SPOF)** when squad coverage is structurally fragile.

### Implementation


spof_flag =
single_player_flag |
overseas_dependency_flag |
availability_fragility_flag |
critical_fragility_flag


### SPOF Conditions

| Condition              | Meaning                                     |
| ---------------------- | ------------------------------------------- |
| Single reliable player | Only one dependable option                  |
| Overseas dependency    | Only overseas player available              |
| Availability fragility | Players exist but none reliable             |
| Critical fragility     | Critical role with thin or missing coverage |

Thus SPOF captures **real operational fragility**, not just player count.

---

# Step 2 – Reliable Player Filter

Internal mitigation must rely on **stable players only**.


reliable_squad =
squad_df[squad_df["low_confidence_flag"] == False]


Players flagged as low-confidence are removed because:

> Fragile backups are not real backups.

---

# Step 3 – Clean Secondary Roles


secondary_df = secondary_df[
secondary_df["secondary_roles"].notna()
]


Remove non-flexible labels:


secondary_df = secondary_df[
~secondary_df["secondary_roles"].isin(
["no_secondary_role","BAT_TL"]
)]


Reason:

| Removed           | Reason                               |
| ----------------- | ------------------------------------ |
| no_secondary_role | player has no flexibility            |
| BAT_TL            | tail batter cannot replace top roles |

---

# Step 4 – Enforce Role Taxonomy Alignment


valid_roles = severity_df["role"].unique()

secondary_df =
secondary_df[
secondary_df["secondary_roles"].isin(valid_roles)
]


This prevents **taxonomy mismatch between datasets**.

---

# Step 5 – Secondary Role Support (Strong Evidence)


secondary_support =
reliable_squad
.merge(secondary_df)
.groupby(["season","team_id","secondary_roles"])
["player_id"]
.nunique()


Output:

| role     | secondary_support_count |
| -------- | ----------------------- |
| BOWL_DTH | 2                       |

Meaning:

Two reliable players can **cover the role internally**.

Secondary roles are treated as **strong evidence**.

---

# Step 6 – Transition Support (Weak Evidence)

Some roles historically transition into others.

Example:

Middle overs → Death overs.

Transition history is used as **probabilistic flexibility**, not guaranteed capability.

---

# Log Normalization

Transition counts are highly skewed.

Example:

| Metric  | Value |
| ------- | ----- |
| Median  | ~7    |
| Maximum | ~821  |

Normalization:


base_weight =
log(1 + transition_count) /
log(1 + max_count)


This compresses extreme values.

---

# Conservative Ceiling


base_weight *= 0.5


Transition evidence is capped at **0.5 strength**.

Reason:

> Transition ≠ guaranteed role competence.

---

# Cricket Compatibility Multiplier

Role families:

### Batting

BAT_AN
BAT_MO
BAT_FN
BAT_PP

### Bowling

BOWL_PP
BOWL_MO
BOWL_DTH

### All-Rounders

AR_B
AR_BT
AR_G

### Compatibility Weights

| Transition       | Multiplier |
| ---------------- | ---------- |
| Bat → Bat        | 1.0        |
| Bowl → Bowl      | 1.0        |
| Allrounder → Any | 1.0        |
| Into allrounder  | 0.6        |
| Bat ↔ Bowl       | 0.3        |

This prevents unrealistic transitions.

---

# Step 7 – Merge Support Signals

Severity table receives:

| Field                    | Meaning                   |
| ------------------------ | ------------------------- |
| secondary_support_count  | strong internal coverage  |
| transition_support_score | probabilistic flexibility |

Missing values are filled with **0**.

---

# Step 8 – Structural Gap Gating

Mitigation only applies if a **real gap exists**.


is_real_gap =
coverage_penalty > 0
OR structural_risk > 0


If both are zero:

> Role already structurally stable.

---

# Step 9 – Cushion Computation

Two sources of flexibility:

| Type           | Source             |
| -------------- | ------------------ |
| Strong support | Secondary roles    |
| Weak support   | Transition history |

### Base Cushion


cushion_score =
strong_secondary_support
+
weak_transition_support


---

# Risk Calibration

Weak transition support is adjusted for squad constraints.

### No Indian Backup


weak_support × 0.5


Reason:

Overseas-only flexibility is fragile.

---

### Overseas Constraint

| constraint_risk | Scaling |
| --------------- | ------- |
| 1               | ×0.7    |
| 2               | ×0.4    |

Limited overseas slots reduce deployability.

---

### Structural Fragility

| structural_risk | Multiplier |
| --------------- | ---------- |
| 0               | 1.0        |
| 1               | 0.9        |
| 2               | 0.75       |
| 3               | 0.6        |

Transition flexibility becomes less reliable when the role is already fragile.

---

# Step 10 – Mitigation Strength


mitigation_strength =
cushion_score / ideal_count


Clipped between **0 and 1**.

Example:

| Cushion | Ideal | Strength |
| ------- | ----- | -------- |
| 2.25    | 3     | 0.75     |

Mitigation only applies when `is_real_gap = True`.

---

# Step 11 – Conservative Mitigation Cap

Critical roles are protected.

| Role Type    | Cap |
| ------------ | --- |
| Critical     | 0.4 |
| Non-critical | 0.6 |

Example:

Death bowling cannot be heavily downgraded.

---

# Step 12 – Adjust Severity


adjusted_severity =
severity_score *
(1 − mitigation_cap × mitigation_strength)


Example:

Severity = 0.82
Mitigation strength = 0.75
Cap = 0.4

Reduction = 0.30

Adjusted severity:


0.82 × 0.70 = 0.57


The gap remains important but less urgent.

---

# Step 13 – Coach-Readable Explanation

Each role produces a transparent summary.

Examples:

* **2 reliable secondary option(s)**
* **Transition cushion (0.32)**
* **No Indian backup reduces flexibility**
* **Extreme overseas constraint**
* **No internal mitigation available**

This ensures **decision transparency during strategy meetings**.

---

# Step 14 – Re-Rank Roles

After mitigation, roles are re-ranked within each team.


rank(method="dense")
rank(pct=True)


This produces a clean **priority ordering**.

---

# Step 15 – Final Priority Category

| Percentile | Category  |
| ---------- | --------- |
| ≤ 25%      | Critical  |
| 25-75%     | Important |

> 75% | Optional |

---

# Final Output

File produced:


team_role_gap_final_priorities_subtrack_c_final.csv


Contains:

* adjusted severity score
* mitigation strength
* internal cushion
* readable explanation
* final priority category

---

# What This Engine Prevents

* Overpaying for manageable gaps
* Ignoring structural fragility
* Misjudging overseas constraints
* Inflating fake flexibility
* Eliminating structural weaknesses artificially

---

# What This Engine Enables

* Smart auction prioritization
* Transparent decision making
* Conservative mitigation
* Protection of critical roles
* Alignment between analytics and coaching staff

---

# Simple Strategic Explanation

You can explain Sub-Track C to coaches like this:

> “First we identify structural weaknesses.
> Then we check whether reliable squad players can realistically cover those roles internally.
> If internal cover exists, we reduce urgency proportionally.
> However, we never aggressively downgrade critical roles.
> The final ranking tells us where auction capital must be spent first.”

---

# One-Line Definition

**Sub-Track C is a conservative internal reality check before spending auction capital.**











# Sub-Track C – Internal Coverage & Severity Mitigation Engine

---

# What Is Sub-Track C?

Sub-Track C answers one core strategic question:

> **“Do we really need to buy for this role, or can we survive internally?”**

Sub-Track A identifies **structural weaknesses**.
Sub-Track B ranks those weaknesses by **match impact and risk**.

Sub-Track C then asks:

> **“Before we spend auction money, do we already have internal solutions?”**

It does **not**:

* Remove structural gaps
* Pretend the squad is complete
* Replace missing players with math

It only:

* Measures **internal flexibility**
* Adjusts **urgency proportionally**
* Protects **critical roles**

---

# Why This Matters Strategically

Without Sub-Track C:

* Teams **overpay for manageable gaps**
* Teams **ignore hidden fragility**
* Teams **double-invest in roles already internally flexible**

With Sub-Track C:

* Auction capital goes **where it truly matters**
* Critical roles remain **protected**
* Internal squad strength is **realistically valued**

---

# High-Level Logic (Non-Technical View)

For each role:

1. Is the role **structurally weak**?
2. Do **reliable squad players** provide internal cover?
3. Is that cover **deployable within match constraints**?
4. How much of the **required depth** is internally covered?
5. Reduce urgency **conservatively**

---

# Step 1 – Start With Structural Gaps

Input from Sub-Track A + B:

| Role     | Severity | Thin? | Missing? | Critical? | Ideal Count |
| -------- | -------- | ----- | -------- | --------- | ----------- |
| BOWL_DTH | 0.82     | No    | Yes      | Yes       | 2           |

Meaning:

* Death bowling is missing
* It is a **critical role**
* Ideal squad depth = **2**
* High **match impact risk**

Sub-Track C **does not change this fact**.

It only checks:

> **“Can the current squad realistically cover this internally?”**

---

# Step 2 – Load Inputs


severity_df = pd.read_csv("./output/team_role_gap_severity_ranking_v2.csv")
squad_df = pd.read_csv("./input/team_pre_auction_squad_v1.01.csv")
secondary_df = pd.read_csv("./input/player_season_secondary_role_simple.csv")
transition_df = pd.read_csv("./input/role_transition_summary_v1.01.csv")


### Purpose

| File          | Purpose                                   |
| ------------- | ----------------------------------------- |
| severity_df   | Structural gap ranking from Sub-Track A+B |
| squad_df      | Current team roster                       |
| secondary_df  | Player flexibility (declared roles)       |
| transition_df | Historical role movement                  |

---

# Step 3 – Reliable Player Filter


reliable_squad = squad_df[
    squad_df["low_confidence_flag"] == False
].copy()


### Why?

Internal mitigation must rely on **dependable players only**.

Players flagged as:

* injury risk
* low confidence
* unstable selection

are excluded.

**Business rule**

> Internal mitigation cannot rely on uncertain players.

---

# Step 4 – Clean Secondary Role Data


secondary_df = secondary_df[
    secondary_df["secondary_roles"].notna()
]

secondary_df = secondary_df[
    ~secondary_df["secondary_roles"].isin(
        ["no_secondary_role", "BAT_TL"]
    )
]


### Why remove these?

| Removed Role      | Reason                                             |
| ----------------- | -------------------------------------------------- |
| no_secondary_role | player has no flexibility                          |
| BAT_TL            | tail batter does not provide real batting coverage |

Example:

A **No.8 batter** cannot replace a **finisher**.

---

### Enforce Role Taxonomy Alignment


valid_roles = severity_df["role"].unique()

secondary_df = secondary_df[
    secondary_df["secondary_roles"].isin(valid_roles)
]


This ensures the **flexibility data uses the same role system** as the structural gap engine.

---

# Step 5 – Measure Strong Internal Support


secondary_support =
    reliable_squad
    .merge(...)
    .query("role != secondary_roles")
    .groupby(["season","team_id","secondary_roles"])
    ["player_id"].nunique()


### What it measures

How many **reliable players can cover a role internally**.

Example:

| Player | Primary | Secondary |
| ------ | ------- | --------- |
| P1     | BOWL_MO | BOWL_DTH  |
| P2     | AR_B    | BOWL_DTH  |

Output:

| Role     | Secondary Support |
| -------- | ----------------- |
| BOWL_DTH | 2                 |

Meaning:

> Two reliable players can bowl at death internally.

This is **hard evidence**.

---

# Step 6 – Transition Support (Weak Evidence)

Some players **historically move between roles**.

Example:

Middle overs → Death overs.

But:

> Historical movement does not guarantee competence.

So we treat it as **weak evidence**.

---

# Step 6A – Remove Invalid Role Artifacts


invalid_roles = ["NOT_AVA", "Other"]


These represent **taxonomy placeholders**, not real cricket roles.

---

# Step 6B – Log Normalization


transition_df["base_weight"] =
log(1 + transition_count) /
log(1 + max_count)


### Why?

Transition distribution is highly skewed.

| Metric | Value |
| ------ | ----- |
| Median | ~7    |
| Max    | ~821  |

Log scaling:

* preserves ranking
* compresses outliers
* prevents domination by extreme transitions

---

# Step 6C – Conservative Ceiling


transition_df["base_weight"] *= 0.5


Transition evidence can **never exceed 0.5 strength**.

Why?

> Secondary roles = real flexibility
> Transitions = probabilistic flexibility

Transitions cannot fully eliminate structural gaps.

---

# Step 6D – Cricket Compatibility Logic

Roles are grouped into families.

### Batting

BAT_AN, BAT_MO, BAT_FN, BAT_PP

### Bowling

BOWL_PP, BOWL_MO, BOWL_DTH

### Allrounders

AR_B, AR_BT, AR_G

---

### Compatibility Rules

| Transition       | Multiplier |
| ---------------- | ---------- |
| Bat → Bat        | 1.0        |
| Bowl → Bowl      | 1.0        |
| Allrounder → Any | 1.0        |
| Any → Allrounder | 0.6        |
| Bat ↔ Bowl       | 0.3        |

Example:

BAT_MO → BAT_FN = realistic
BAT_FN → BOWL_PP = unrealistic

This prevents **statistical nonsense transitions**.

---

# Step 6E – Aggregate Transition Cushion

Transition weights are summed per team-role:


.groupby(["season","team_id","primary_role"])
["transition_weight"].sum()


Final value is **capped to 0.5**.

---

# Step 7 – Merge Support Signals

Severity table receives:

| Field                    | Meaning                     |
| ------------------------ | --------------------------- |
| secondary_support_count  | strong internal coverage    |
| transition_support_score | weak probabilistic coverage |

Missing values become zero.

---

# Step 8 – Structural Gap Gating


is_real_gap =
    coverage_penalty > 0
    OR structural_risk > 0


Meaning:

Mitigation only applies when a **real structural weakness exists**.

Otherwise:

> severity remains unchanged.

---

# Step 9 – Cushion Computation With Risk Calibration

Two components:

| Type           | Meaning             |
| -------------- | ------------------- |
| Strong support | secondary roles     |
| Weak support   | transition evidence |

---

## Constraint & Risk Scaling

Weak transition support is reduced under certain conditions.

### No Indian Backup


weak_support *= 0.5


Reason:

Overseas-only flexibility is fragile due to **overseas player limits**.

---

### Overseas Constraint

| constraint_risk | Scaling |
| --------------- | ------- |
| 1               | ×0.7    |
| 2               | ×0.4    |

High overseas dependency reduces deployability.

---

### Structural Fragility

| structural_risk | Multiplier |
| --------------- | ---------- |
| 0               | 1.0        |
| 1               | 0.9        |
| 2               | 0.75       |
| 3               | 0.6        |

If a role is already structurally fragile, transition flexibility becomes less reliable.

---

### Final Cushion


cushion_score =
    strong_secondary_support
    + weak_transition_support


Example:

| Secondary | Transition | Cushion |
| --------- | ---------- | ------- |
| 2         | 0.25       | 2.25    |

---

# Step 10 – Mitigation Strength


mitigation_strength =
    cushion_score / ideal_count


Clipped between **0 and 1**.

Example:

| Cushion | Ideal | Strength |
| ------- | ----- | -------- |
| 2.25    | 3     | 0.75     |

Mitigation only applies if **is_real_gap = True**.

---

# Step 11 – Conservative Cap


if critical_flag:
    cap = 0.4
else:
    cap = 0.6


Critical roles are protected from aggressive downgrading.

Examples:

* Death bowling
* Finisher
* Powerplay bowling

---

# Step 12 – Adjust Severity


adjusted_severity =
severity_score *
(1 - cap × mitigation_strength)


Example:

Severity = 0.82
Mitigation strength = 0.75
Cap = 0.4

Reduction = 0.30

Adjusted severity:

0.82 × 0.70 = **0.57**

Meaning:

> Internal cover reduces urgency — but does not eliminate the gap.

---

# Step 13 – Coach-Readable Explanation

Each role generates a summary:

Examples:

* **"2 reliable secondary option(s)"**
* **"Transition cushion (0.32)"**
* **"No Indian backup reduces flexibility"**
* **"Extreme overseas constraint"**
* **"No internal mitigation available"**

This enables **transparent strategy discussions**.

---

# Step 14 – Re-Rank Roles Within Each Team

Roles are ranked again after mitigation.


rank(method="dense")
rank(pct=True)


This produces:

* severity ranking
* percentile score

---

# Step 15 – Final Priority Category

| Percentile | Category  |
| ---------- | --------- |
| ≤25%       | Critical  |
| 25–75%     | Important |

> 75% | Optional |

This creates **clear auction priorities**.

---

# Final Output Example

| Role     | Original Severity | Adjusted | Category | Mitigation Summary                      |
| -------- | ----------------- | -------- | -------- | --------------------------------------- |
| BOWL_DTH | 0.82              | 0.57     | Critical | 2 reliable options + transition cushion |

---

# Final Output File


./output/team_role_gap_final_priorities_subtrack_c_final.csv


Contains:

* adjusted severity
* mitigation strength
* internal cushion
* readable explanation
* final priority category

---

# What This Engine Prevents

* Overpaying for manageable gaps
* Ignoring structural fragility
* Inflating fake flexibility
* Misjudging overseas constraints
* Eliminating structural weaknesses artificially

---

# What This Engine Enables

* Smart auction prioritization
* Transparent decision making
* Protection of match-impact roles
* Conservative but intelligent mitigation
* Alignment between **data team and coaching staff**

---

# Simple Strategic Explanation (For Coaches)

> “We first identify structural weaknesses.
> Then we check whether reliable squad players can realistically cover those roles.
> If internal cover exists, we reduce urgency proportionally.
> However, we never aggressively downgrade critical roles.
> The final ranking tells us where auction money must go first.”

---

# One-Line Definition

**Sub-Track C is a conservative internal reality check before spending auction capital.**