# Sub-Track C – Internal Coverage & Severity Mitigation Engine

---

#  What Is Sub-Track C?

Sub-Track C answers one core strategic question:

> “Do we really need to buy for this role, or can we survive internally?”

Sub-Track A identifies structural weaknesses.
Sub-Track B ranks those weaknesses by match impact and risk.

Sub-Track C then asks:

> “Before we spend auction money, do we already have internal solutions?”

It does **not**:

* Remove structural gaps
* Pretend the squad is complete
* Replace missing players with math

It only:

* Measures internal flexibility
* Adjusts urgency proportionally
* Protects critical roles

---

# Why This Matters Strategically

Without Sub-Track C:

* Teams overpay for manageable gaps
* Teams ignore hidden fragility
* Teams double-invest in roles that already have flexibility

With Sub-Track C:

* Auction capital goes where it truly matters
* Critical roles remain protected
* Internal squad strength is realistically valued

---

# High-Level Logic (Non-Technical View)

For each role:

1. Is it structurally weak?
2. Do reliable players already offer backup?
3. Is that backup realistic under Indian/overseas constraints?
4. How much of the required depth is internally covered?
5. Reduce urgency — but conservatively

---

# Step 1 – Start With Structural Gaps

Input from Sub-Track A + B looks like this:

| Role     | Severity | Thin? | Missing? | Critical? | Ideal Count |
| -------- | -------- | ----- | -------- | --------- | ----------- |
| BOWL_DTH | 0.82     | No    | Yes      | Yes       | 2           |

Meaning:

* Death bowling is missing
* It is critical
* We ideally need 2
* It is highly damaging if unaddressed

Sub-Track C does **not change this fact**.

It only checks:

> “Can someone inside the squad realistically cover this?”

---

# Step 2 – Only Use Reliable Players

We remove players marked as uncertain (injury risk / low trust).

Why?

> Internal mitigation must rely on dependable players.

A fragile backup is not real backup.

---

# Step 3 – Clean Secondary Role Data

Players sometimes declare flexibility.

Example:

| Player | Primary | Secondary |
| ------ | ------- | --------- |
| P1     | BOWL_MO | BOWL_DTH  |

But we remove:

* `no_secondary_role`
* `BAT_TL` (tail batter)

Why remove tail batter?

Because:

> A No.8 batter is not a backup finisher.

We only allow meaningful flexibility.

---

# Step 4 – Measure Strong Internal Cover

We count how many reliable players can genuinely cover a role.

Example:

| Role     | Secondary Support |
| -------- | ----------------- |
| BOWL_DTH | 2                 |

Meaning:

> Two reliable players can bowl at death internally.

This is strong evidence.

---

# Step 5 – Add Transition-Based Flexibility (Soft Evidence)

We also use IPL historical data:

> How often have players shifted from Role A → Role B?

Example:

If many players historically moved from:

Middle Overs → Death

Then it is realistic that some current players might do so.

But:

 Historical movement does NOT guarantee competence.

So we:

* Compress extreme values using log scaling
* Cap total transition influence at 50%
* Treat it as “cushion,” not replacement

---

# Why Log Scaling?

Transition data is heavily skewed:

* Median = 7
* Max = 821

If we used raw counts:

821 would dominate everything.

Log scaling ensures:

* Relative strength preserved
* Outliers controlled
* Ranking fair

---

# Why Cap at 0.5?

Transition is soft evidence.

We do NOT allow:

Historical role shifts
to fully eliminate structural gaps.

Transition can reduce urgency.

It cannot replace real depth.

---

# Step 6 – Apply Cricket Logic Compatibility

Not all role shifts are realistic.

Examples:

* BAT_MO → BAT_FN = realistic
* BAT_FN → BOWL_PP = unrealistic

So we apply compatibility multipliers:

| Transition Type         | Weight          |
| ----------------------- | --------------- |
| Same family             | Full            |
| Into allrounder         | Moderate        |
| Cross batting ↔ bowling | Heavily reduced |

This makes the engine cricket-aware, not just statistical.

---

# Step 7 – Respect Indian & Overseas Constraints

If:

* No Indian backup exists
* Role depends heavily on overseas slots

Then flexibility is discounted.

Why?

Because overseas slots are limited.

Internal mitigation must be deployable within match rules.

---

# Step 8 – Calculate Cushion Score

We combine:

Strong support (secondary roles)
+
Weak support (transition history)

Example:

| Secondary | Transition | Cushion |
| --------- | ---------- | ------- |
| 2         | 0.3        | 2.3     |

---

# Step 9 – Scale by Required Depth

If ideal_count = 3
And cushion = 2.3

Mitigation strength:

2.3 / 3 = 0.77

Meaning:

> 77% of required depth is internally covered.

---

# Step 10 – Apply Conservative Caps

If role is critical:

We cap mitigation at 40%.

If non-critical:

Cap at 60%.

Why?

Critical roles (death bowling, finisher, etc.)
should never be aggressively downgraded.

---

# Step 11 – Reduce Severity Proportionally

Formula (simplified):

New Severity =
Old Severity × (1 − Cap × MitigationStrength)

Example:

Original Severity = 0.82
MitigationStrength = 0.75
Cap = 0.4

Reduction = 0.30

Adjusted Severity = 0.82 × 0.70 = 0.57

Meaning:

> Still important — but less urgent than before.

---

# Step 12 – Produce Clear Explanation

Each role now includes readable summary:

Examples:

* “2 reliable secondary options”
* “Transition cushion (0.32)”
* “High overseas constraint reduces flexibility”
* “No internal mitigation available”

This ensures transparency in strategy meetings.

---

# Final Output Example

| Role     | Original Severity | Adjusted | Category | Mitigation Summary                      |
| -------- | ----------------- | -------- | -------- | --------------------------------------- |
| BOWL_DTH | 0.82              | 0.57     | Critical | 2 reliable options + transition cushion |

---

# What This Engine Prevents

- Overpaying for manageable gaps
- Ignoring hidden fragility
- Misjudging overseas constraints
- Inflating fake flexibility
- Eliminating structural weaknesses artificially

---

# What This Engine Enables

- Smart auction prioritization
- Transparent decision making
- Protection of match-impact roles
- Conservative yet intelligent mitigation
- Alignment between data team and coaching staff

---

# Simple Strategic Summary

You can explain Sub-Track C to a coach like this:

> “We identify real weaknesses first.
> Then we check whether reliable squad players can realistically cover them.
> If internal coverage exists, we reduce urgency proportionally.
> However, we never downgrade critical roles aggressively.
> The final ranking tells us where auction money must go first.”

---

# One-Line Definition

Sub-Track C is a conservative internal reality check before spending auction capital.














It reflects:

* Removal of `no_secondary_role` and `BAT_TL`
* Removal of `NOT_AVA` and `Other`
* Log-normalized transition weights
* 0.5 conservative ceiling
* Compatibility multiplier
* Structural gating using `coverage_penalty` + `structural_risk`
* Risk calibration
* Coach-readable mitigation summary
* No structural fake coverage

---

# Sub-Track C – FULL TECHNICAL DOCUMENTATION (FINAL ARCHITECTURE)

### Internal Coverage & Severity Mitigation Engine

**(Cricket-Aware, Log-Normalized, Strategy-Compliant)**

---

# OBJECTIVE OF SUB-TRACK C

Sub-Track C answers:

> “Can this structural gap be realistically mitigated internally?”

It does **not**:

* Create structural gaps
* Recalculate impact
* Change role coverage

It only:

* Evaluates internal flexibility
* Applies conservative mitigation
* Adjusts severity accordingly

---

# 1 LOAD INPUT FILES

import pandas as pd
import numpy as np


### Why?

* `pandas` → data manipulation
* `numpy` → vectorized math, clipping, log normalization

---


severity_df = pd.read_csv("./output/team_role_gap_severity_ranking_v2.csv")


### What?

Loads Sub-Track A + B output.

### Example Input

| season | team_id | role     | severity_score | coverage_penalty | structural_risk | critical_flag | ideal_count |
| ------ | ------- | -------- | -------------- | ---------------- | --------------- | ------------- | ----------- |
| 2025   | MI      | BOWL_DTH | 0.82           | 3                | 2               | 1             | 2           |

### Meaning:

This role is structurally weak and already scored.

Sub-Track C will adjust it.

---


squad_df = pd.read_csv(...)[["season","player_id","team_id","role","low_confidence_flag"]]


### Why only these columns?

* Prevents leakage
* Memory efficient
* Only flexibility-related data needed

---


secondary_df = pd.read_csv(...)[["season","player_id","secondary_roles"]]


### Purpose:

Declared role flexibility per player.

---


transition_df = pd.read_csv(...)[["prev_role","primary_role","transition_count"]]


### Purpose:

Empirical role movement frequency across IPL history.

---

# 2 RELIABLE PLAYER FILTER


reliable_squad = squad_df[squad_df["low_confidence_flag"] == False].copy()


### Why?

Mitigation must rely only on stable players.

Business rule:

> “We do not rely on uncertain or injury-risk players for internal cover.”

---

# 3 CLEAN SECONDARY ROLES


secondary_df = secondary_df[secondary_df["secondary_roles"].notna()]


Prevents null errors.

---


secondary_df = secondary_df[
    ~secondary_df["secondary_roles"].isin(["no_secondary_role", "BAT_TL"])
]


### Why remove these?

* `no_secondary_role` → non-flexible player
* `BAT_TL` → tail batter (not meaningful batting mitigation)

Example:

Tail batter ≠ Middle order backup

We remove structural noise.

---


valid_roles = severity_df["role"].unique()
secondary_df = secondary_df[
    secondary_df["secondary_roles"].isin(valid_roles)
]


### Why?

Enforces taxonomy alignment.

Prevents mismatch between role systems.

---

# 4 SECONDARY SUPPORT (STRONG EVIDENCE)


secondary_support =
    reliable_squad
    .merge(...)
    .query("role != secondary_roles")
    .groupby(["season","team_id","secondary_roles"])["player_id"]
    .nunique()


### What happens?

Counts how many reliable players can cover each role.

---

### Example

Reliable squad:

| player | primary | secondary |
| ------ | ------- | --------- |
| P1     | BOWL_MO | BOWL_DTH  |
| P2     | AR_B    | BOWL_DTH  |

Output:

| role     | secondary_support_count |
| -------- | ----------------------- |
| BOWL_DTH | 2                       |

Meaning:

> Two reliable players can internally cover death bowling.

This is **hard evidence**.

---

# 5 TRANSITION SUPPORT (LOG-NORMALIZED)

## Remove Invalid Roles


invalid_roles = ["NOT_AVA", "Other"]


Why?
These are taxonomy artifacts.

---

## Log Normalization


transition_df["base_weight"] =
    log(1 + transition_count) / log(1 + max_count)


### Why log?

Distribution is highly skewed:

| Metric | Value |
| ------ | ----- |
| Median | 7     |
| Max    | 821   |

Log compression:

* Preserves ranking
* Prevents extreme domination
* Handles skew properly

---

## Conservative Ceiling


transition_df["base_weight"] *= 0.5


### Why 0.5?

Transition history ≠ guaranteed usability.

Transition is:
Soft evidence.

Secondary role is:
Hard evidence.

Transition must never fully close structural gaps.

---

# 5A️ COMPATIBILITY MULTIPLIER

We define role families:

### Batting

BAT_AN, BAT_MO, BAT_FN, BAT_PP

### Bowling

BOWL_PP, BOWL_MO, BOWL_DTH

### Allrounder

AR_B, AR_BT, AR_G

---

### Compatibility Logic

| Case         | Multiplier |
| ------------ | ---------- |
| Intra-family | 1.0        |
| AR → Any     | 1.0        |
| Into AR      | 0.6        |
| Cross-family | 0.3        |

---

### Why?

Example:

BAT_MO → BAT_FN = realistic
BAT_FN → BOWL_PP = unrealistic

We dampen unrealistic transitions.

This makes system cricket-aware.

---

After compatibility:


transition_weight = base_weight (capped to 0.5) * compat_mult


Then capped to 0.5 total per role.

---

# 6 MERGE SUPPORT INTO SEVERITY

Adds:

* `secondary_support_count`
* `transition_support_score`

---

Example:

| role     | secondary | transition |
| -------- | --------- | ---------- |
| BOWL_DTH | 2         | 0.35       |

---

# 7 STRUCTURAL GAP GATING


is_real_gap =
    coverage_penalty > 0
    OR structural_risk > 0


Given:

* Thin → penalty = 2
* Missing → penalty = 3
* SPOF → structural_risk ≥ 2

This cleanly captures real weaknesses.

---

# 8 CUSHION COMPUTATION


cushion_score =
    strong_secondary_support +
    adjusted_transition_support


---

## Risk Calibration

### No Indian Backup

If `no_indian_backup_flag`:

transition × 0.5

Why?

Overseas-only flexibility is fragile.

---

### Overseas Constraint

If constraint_risk high:

transition × 0.7 or × 0.4

Why?

Limited overseas slots reduce actual deployability.

---

### Structural Fragility

Higher structural_risk → lower transition usability.

---

Example:

| secondary | transition | after scaling |
| --------- | ---------- | ------------- |
| 2         | 0.4        | 0.25          |

Final cushion = 2.25

---

# 9 MITIGATION STRENGTH


mitigation_strength =
    cushion_score / ideal_count


Example:

| cushion | ideal | mitigation |
| ------- | ----- | ---------- |
| 2.25    | 3     | 0.75       |

Clip between 0–1.

Applied only if `is_real_gap == True`.

---

# 10 CONSERVATIVE CAP


if critical_flag:
    cap = 0.4
else:
    cap = 0.6


Why?

Critical roles must never be heavily downgraded.

---

# 11 ADJUSTED SEVERITY


adjusted =
    severity_score *
    (1 - cap * mitigation_strength)


---

### Example

Severity = 0.82
Mitigation = 0.75
Cap = 0.4

Reduction factor = 0.4 × 0.75 = 0.30

Adjusted severity = 0.82 × 0.70 = 0.574

Meaning:
Internal cover reduces urgency,
but does not eliminate it.

---

# 12 COACH-READABLE SUMMARY

Produces text like:

* "2 reliable secondary option(s)"
* "Transition cushion (0.32)"
* "High overseas constraint"

This ensures:

Transparency in strategy meetings.

---

# 13 RE-RANK WITHIN TEAM


.rank(method="dense")
.rank(pct=True)


Ensures:

* Clean ranking
* Percentile categorization

---

# 14 FINAL CATEGORY

| Percentile | Category  |
| ---------- | --------- |
| ≤25%       | Critical  |
| 25–75%     | Important |
| >75%       | Optional  |

---

# FINAL SYSTEM LOGIC

For each role:


If structural weakness exists:
    Measure reliable secondary cover
    Add empirically realistic transition cushion
    Adjust for constraint & fragility
    Scale by required depth
    Apply conservative cap
    Reduce severity proportionally
Else:
    Leave severity unchanged


---

# WHAT THIS ENGINE ACHIEVES

- Prevents over-prioritizing manageable gaps
- Prevents ignoring structural fragility
- Respects Indian scarcity
- Respects overseas constraints
- Uses statistical rigor (log normalization)
- Enforces cricket realism (compatibility logic)
- Produces coach-ready explanations
- Feeds cleanly into US-2.12

---

# How To Explain To Non-Technical Stakeholders

> “We identify structural weaknesses first.
> Then we test whether current squad players can realistically cover those roles.
> If internal cover exists, we reduce urgency proportionally — but never aggressively for critical roles.
> The final ranking tells us where auction capital must be concentrated.”