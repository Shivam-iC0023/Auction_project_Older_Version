# US-2.11 — Sub-Track B: Gap Impact & Risk Scoring

This document explains **Sub-Track B** in **simple, non-technical language**.

It is designed for:
- Owners
- Coaches
- Strategy heads
- Review / viva panels

You do **not** need programming knowledge to understand this.

---

## 1. What Sub-Track B Is Trying to Answer

Sub-Track A told us:
> **“Which roles are missing, thin, or fragile?”**

Sub-Track B answers the next question:

> **“If this role gap is NOT fixed, how badly can it hurt the team?”**

So this step **ranks role gaps by danger**, not by intuition.

---

## 2. What Sub-Track B Does (and Does NOT Do)

### ✅ What it DOES
- Measures **match impact** of each role
- Penalizes **missing or thin coverage**
- Adds risk for:
  - Single Point of Failure (SPOF)
  - Indian scarcity
  - Overseas dependency
- Produces **one severity score per role gap**

### ❌ What it does NOT do
- Pick player names
- Use auction prices
- Suggest budgets
- Consider internal mitigation (that is Sub-Track C)

Think of Sub-Track B as a **risk thermometer**.

---

## 3. Inputs Used (Explained Simply)

### A. Structural Gaps (from Sub-Track A)
This tells us:
- Which roles are missing / thin
- Which roles are SPOFs

Important columns:
- `coverage_status` (Missing / Thin / Adequate)
- `spof_flag`
- `overseas_only_flag`

---

### B. Historical Role Impact (Epic 2)
This tells us:
> *Historically, how much does this role influence winning matches?*

We do **not** use player names — only **role-level behavior**.

---

### C. Indian Scarcity (US-2.07)
Flags roles where:
- Very few Indian players exist
- Replacement risk is high

---

### D. Overseas Dependency Risk (US-2.07)
Flags roles where:
- The team is overly dependent on overseas players
- Playing XI flexibility can break

---

## 4. Step-by-Step Logic Explanation

---

## STEP B1 — Match Impact Weight

### Question Answered
> *If this role underperforms, does it usually decide matches?*

---

### How It Is Calculated

1. For each role and season:
   - Take historical impact scores
2. Convert them into **percentile ranks**
3. Bucket them into three levels

---

### Impact Buckets

| Historical Rank | Match Impact | Weight |
|---------------|-------------|--------|
| Top 25% | High | 3 |
| Middle 50% | Medium | 2 |
| Bottom 25% | Low | 1 |

---

### Why Buckets Are Used
- Avoids overfitting
- Easy to explain to coaches
- Stable across seasons

---

### Example

| Role | Avg Impact Rank | Weight |
|----|----|----|
| BOWL_DTH | 0.82 | 3 |
| BAT_MO | 0.55 | 2 |
| BAT_TL | 0.12 | 1 |

Interpretation:
- Death bowling strongly affects match outcomes
- Tail batting usually does not

---

## STEP B2 — Coverage Penalty

### Question Answered
> *How badly are we exposed right now?*

---

### Coverage Penalty Rules

| Coverage Status | Penalty |
|---------------|--------|
| Missing | 3 |
| Thin | 2 |
| Adequate / Surplus | 0 |

---

### Example

| Role | Coverage | Penalty |
|----|----|----|
| BAT_FN | Missing | 3 |
| BOWL_DTH | Thin | 2 |

---

## STEP B3 — Structural Risk

### What Is Structural Risk?

Risk caused by **how the squad is built**, not performance.

---

### Structural Risk Components

| Condition | Risk Added |
|--------|-----------|
| Single Point of Failure (SPOF) | +2 |
| Overseas-only role | +1 |

---

### Example

| Role | SPOF | Overseas-only | Structural Risk |
|----|----|----|----|
| BOWL_DTH | Yes | Yes | 3 |

---

## STEP B4 — Indian Scarcity Risk

### Question Answered
> *If this role breaks, can we easily replace it with an Indian player?*

---

### Scarcity Logic

| Scarcity Tier | Risk |
|-------------|------|
| Moderate | +1 |
| High | +2 |
| Severe | +3 |
| None | 0 |

---

### Example

| Role | Scarcity | Risk |
|----|----|----|
| BOWL_DTH | Moderate | 1 |
| BAT_AN | None | 0 |

---

## STEP B5 — Overseas Constraint Risk

### Question Answered
> *Does this role cause playing-XI selection problems?*

---

### Risk Levels

| Risk Flag | Risk |
|---------|------|
| High Risk | 2 |
| Medium Risk | 1 |
| Low Risk | 0.5 |
| None | 0 |

---

### Example

| Role | Dependency Risk | Score |
|----|----|----|
| AR_G | High Risk | 2 |

---

## STEP B6 — Final Severity Score

### Formula Used

```text
Severity Score =
(Match Impact Weight × Coverage Penalty)
+ Structural Risk
+ Scarcity Risk
+ Constraint Risk
```

---

### Why Multiplication Is Used
- A missing **high-impact role** is far worse than a missing low-impact role

---

### Example Calculation

For a missing death bowler:

- Match Impact = 3
- Coverage Penalty = 3
- Structural Risk = 3
- Scarcity Risk = 1
- Constraint Risk = 1

```text
Severity = (3 × 3) + 3 + 1 + 1 = 14
```

---

## STEP B7 — Severity Categories

### Why Categories Exist
Numbers help analysts.
Categories help decision-makers.

---

### Category Rules

| Score | Category |
|----|----|
| ≥ 10 | Critical |
| 6–9 | Important |
| ≤ 5 | Optional |

---

### Example Output

| Team | Role | Severity | Category |
|----|----|----|----|
| CSK | BOWL_DTH | 14 | Critical |
| CSK | BAT_MO | 7 | Important |
| CSK | BAT_TL | 2 | Optional |

---

## 5. Why Some Roles Default to LOW Impact

Some roles do not have reliable historical data.

Instead of guessing, the system:
- Assigns **LOW impact (1)**
- Relies on structural and scarcity signals

This avoids false confidence.

---

## 6. What Sub-Track B Produces

### Output File
`team_role_gap_severity_ranking.csv`

### Contains
- Team
- Role
- Severity score
- Severity category

This is the **direct input to Sub-Track C**.

---

## 7. One-Line Explanation for Non-Technical Readers

> **Sub-Track B measures how dangerous each squad gap is by combining match importance, lack of coverage, and risk constraints into a single priority score.**

---

## 8. Why This Is Trustworthy

- Uses historical evidence
- Uses explicit rules
- Avoids player bias
- Conservative defaults

This makes it **auditable and defensible**.

---

**End of Sub-Track B Explanation**

