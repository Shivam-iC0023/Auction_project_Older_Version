# Sub-track A — Structural Role Gap Detection

*(Fully Aligned With Production Code Logic)*

---

## 1. What Is Sub-track A?

Sub-track A answers one foundational question:

> Does the team structurally have enough reliable players in each role before the auction?

It evaluates:

* Total players per role
* Reliable players per role
* Indian vs Overseas distribution
* Structural depth vs ideal requirement
* Structural fragility conditions

It does **NOT** rank urgency or severity.
It only detects structural weaknesses.

---

## 2. Data Inputs

We load three datasets:

* Pre-auction squad snapshot
* Player nationality information
* Role taxonomy definitions

We validate:

* No invalid roles exist
* No duplicate player-role assignments exist
* No missing reliability flags exist

This ensures structural calculations are trustworthy.

---

## 3. Ideal Role Template

We define how many players are ideally required for each role.

Example:

| Role     | Ideal Count |
| -------- | ----------- |
| BAT_PP   | 1           |
| BAT_MO   | 2           |
| BOWL_DTH | 2           |

This template acts as the structural benchmark.

If reliable depth is below this number, the role is structurally weak.

---

## 4. Nationality & Reliability Classification

Each player is classified as:

* Indian or Overseas
* Reliable or Low Confidence

We compute:

* reliable_count
* reliable_indian_count
* reliable_overseas_count

Structural depth is based ONLY on reliable players.

Effective structural depth:

```
effective_available_players = reliable_count
```

Low-confidence players are not counted as usable structural strength.

---

## 5. Building Role Inventory

We group by:

```
season, team_id, role
```

And calculate:

* player_count
* indian_count
* overseas_count
* reliable_count
* reliable_indian_count
* reliable_overseas_count
* effective_available_players

This gives full structural visibility for every team-role combination.

---

## 6. Coverage Status

We compare:

```
effective_available_players
VS
ideal_count
```

Possible outcomes:

| Condition                    | Coverage Status |
| ---------------------------- | --------------- |
| ideal_count = 0              | Not Required    |
| reliable_count = 0           | Missing         |
| reliable_count < ideal_count | Thin            |
| reliable_count = ideal_count | Adequate        |
| reliable_count > ideal_count | Surplus         |

This measures pure structural depth.

---

## 7. Structural Fragility (Composite SPOF Logic)

Sub-track A builds a **composite structural fragility flag (spof_flag)**.

SPOF is triggered if ANY of the following conditions hold:

---

### 1️⃣ Single Reliable Player

Only one reliable player exists for a required role.

If that player becomes unavailable, the role collapses.

---

### 2️⃣ Overseas Dependency

If:

```
reliable_count == 1
AND reliable_overseas_count == 1
AND reliable_indian_count == 0
```

Then:

The sole reliable player is overseas.

This creates structural dependence on overseas slot availability.

---

### 3️⃣ Availability Fragility

If:

```
reliable_count == 0
AND player_count > 0
```

Then:

Players exist, but all are unreliable.

This is hidden structural weakness.

---

### 4️⃣ Critical Role Fragility

If a role is marked critical AND it is:

* Missing
* Thin
* Single-player dependent

Then it is structurally fragile.

Critical roles are strategically important roles such as:

* Powerplay batter
* Finisher
* Middle-overs bowler
* Death bowler
* Genuine all-rounder

---

### Final SPOF Definition

```
spof_flag = True
```

If ANY of the above structural fragility conditions are true.

This is a composite structural risk indicator.

---

## 8. No Indian Backup Flag (IPL Constraint Risk)

Independent of SPOF, we also compute:

If:

```
reliable_indian_count == 0
AND ideal_count > 0
```

Then:

```
no_indian_backup_flag = True
```

### Why this matters

IPL teams can only play **4 overseas players**.

If a role has:

* Only overseas reliable players
* No reliable Indian option

Then the team is structurally exposed to overseas slot constraints.

This is an IPL-specific structural vulnerability.

---

## 9. Gap Reason Label

Each role is assigned structural labels such as:

* Missing
* Thin
* Single Point of Failure
* No Indian Backup

Example:

"Thin, No Indian Backup"

Meaning:

* Depth is below ideal
* Also constrained by IPL nationality rules

---

## 10. Outputs Generated

Sub-track A produces:

1. **team_role_inventory_pre_auction.csv**
   Full structural role inventory per team

2. **team_role_gap_analysis.csv**
   Complete role matrix including all flags

3. **raw_structural_role_gaps.csv**
   All roles with structural weakness

4. **team_role_gap_matrix.csv**
   Clean stakeholder view of coverage status

---

# Final Summary

Sub-track A performs a structural health audit of the squad.

It answers:

> Does the team structurally have enough reliable players per role, considering IPL overseas constraints?

It detects:

* Missing roles
* Thin depth
* Single-point structural risks
* Overseas dependency
* No Indian backup
* Critical role fragility

It does NOT rank urgency.
It does NOT score severity.
It does NOT apply mitigation.

It provides pure structural truth — the foundation for Sub-track B severity scoring.

---

**Think of Sub-track A as a structural engineering inspection of the squad, including IPL-specific constraint risks.**