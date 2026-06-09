# US-2.11 — Sub-Track C: Internal Mitigation & Severity Downgrades

This document explains **Sub-Track C** in **simple, non-technical language**.

It is written for:
- Owners
- Coaches
- Strategy leads
- Review / viva panels

You do **not** need programming or analytics knowledge to understand this.

---

## 1. What Sub-Track C Is Trying to Answer

Sub-Track A told us:
> **Which roles are missing, thin, or structurally risky**

Sub-Track B told us:
> **How dangerous each role gap is if left unfilled**

Sub-Track C answers the final structural question:

> **“Can the current squad internally absorb this gap, at least partially?”**

In simple terms:
- Is this gap **absolutely external** (must buy)?
- Or is it **partially manageable** using the existing squad?

---

## 2. What Sub-Track C Does (and Does NOT Do)

### ✅ What it DOES
- Looks for **internal role coverage signals**
- Applies **controlled severity downgrades**
- Adds **clear mitigation notes**

### ❌ What it DOES NOT do
- Add new players
- Recommend player names
- Increase severity
- Recalculate match impact or scarcity

Sub-Track C is **conservative by design**.

---

## 3. Inputs Used (Plain English)

### A. Severity Ranking (from Sub-Track B)
This tells us:
- Original severity score
- Severity category (Critical / Important / Optional)
- Whether the role is a SPOF

---

### B. Team Role Inventory (from Sub-Track A)
This tells us:
- Which roles already exist in the squad
- At team and season level

We do **not** use player-level flexibility guesses.

---

## 4. Key Concepts Used in Sub-Track C

---

### 4.1 What Is Internal Mitigation?

Internal mitigation means:
> *The team can temporarily manage the gap without immediately buying a specialist.*

Examples:
- Middle-order batter covering finishing duties
- Middle-overs bowler bowling some death overs
- Bowling all-rounder covering a genuine all-rounder slot

---

### 4.2 What Sub-Track C Assumes

Because `secondary_role` is not available:
- We rely only on **structural signals**
- No player-level guessing
- No subjective judgments

This keeps results **auditable and defensible**.

---

## 5. Mitigation Rules (Explained Simply)

Sub-Track C uses **four clear rules**, applied in order.

---

## RULE C1 — SPOF Guard (No Mitigation)

### Logic
If a role is a **Single Point of Failure (SPOF)**:
- It cannot be safely mitigated

### Why
Losing the only qualified player breaks the team.

### Code
```python
if row["spof_flag"] == 1:
    return "None"
```

---

## RULE C2 — Structural Depth (Strong Mitigation)

### Logic
If the role has:
- Adequate or Surplus coverage

Then the gap is **structurally manageable**.

### Why
Multiple players already exist.

### Code
```python
if row["coverage_status"] in ["Adequate", "Surplus"]:
    return "Strong"
```

---

## RULE C3 — Adjacent Role Coverage (Partial Mitigation)

### Logic
If the team has players in **closely related roles**, mitigation is possible.

### Adjacent Role Examples
| Target Role | Adjacent Role |
|------------|---------------|
| BOWL_DTH | BOWL_MO |
| BAT_FN | BAT_MO |
| AR_G | AR_B / AR_BT |

### Code
```python
adj_roles = adjacent_role_map.get(role, [])
if any(adj in team_roles for adj in adj_roles):
    return "Partial"
```

---

## RULE C4 — Non-Critical Thin Role (Weak Mitigation)

### Logic
If a role is:
- Thin
- Non-critical

Then a **small downgrade** is allowed.

### Why
Risk exists, but damage is limited.

### Code
```python
if role not in critical_roles and row["coverage_status"] == "Thin":
    return "Weak"
```

---

## RULE C5 — No Mitigation

If none of the above apply:
- The gap is externally binding

```python
return "None"
```

---

## 6. Severity Downgrade Logic

### Downgrade Mapping

| Mitigation Level | Score Reduction |
|----------------|----------------|
| Strong | −3 |
| Partial | −2 |
| Weak | −1 |
| None | 0 |

---

### Safety Rules
- Severity score **never goes below 1**
- Severity category can improve by **only one level**

---

### Code
```python
adjusted_score = (severity_score - mitigation_reduction).clip(lower=1)
```

---

## 7. Severity Category Adjustment

### Category Guard

| Original | Can Become |
|--------|------------|
| Critical | Important |
| Important | Optional |
| Optional | Optional |

No jump from Critical → Optional is allowed.

---

### Code
```python
if original == "Critical" and new_score < 10:
    return "Important"
```

---

## 8. Mitigation Notes (Human-Readable Output)

Each role gets a clear note:

- **“Gap partially manageable via internal role coverage”**
- **“No reliable internal mitigation”**

This helps non-technical readers understand *why* severity changed.

---

## 9. Example Output

| Team | Role | Original Severity | Mitigation | Final Severity | Final Category |
|----|----|----|----|----|----|
| CSK | BOWL_DTH | 14 | Partial | 12 | Critical |
| CSK | BAT_MO | 7 | Strong | 4 | Optional |

---

## 10. What Sub-Track C Produces

### Output File
`team_role_gap_final_priorities.csv`

### Contains
- Original severity
- Mitigation level
- Severity reduction
- Final severity
- Final category
- Mitigation notes

This is the **direct input to US-2.12 (Player Shortlisting)**.

---

## 11. One-Line Summary for Non-Technical Readers

> **Sub-Track C checks whether squad gaps can be partially handled internally and safely reduces priority only where real backup exists.**

---

## 12. Why This Is Trustworthy

- Conservative rules
- No assumptions about player versatility
- Clear downgrade limits
- Fully auditable

This prevents hiding real weaknesses.

---

**End of Sub-Track C Explanation**

