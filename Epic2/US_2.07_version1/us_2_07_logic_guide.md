# US‑2.07 Logic Guide

**Establish Indian vs Overseas Role Dependency Index**

This document explains *every logical component* of **US‑2.07** in plain English.
It is written for **analysts, reviewers, and future maintainers** so that the logic is transparent, reproducible, and defensible.

---

## 1. Purpose of US‑2.07 (Why this logic exists)

IPL auctions operate under **structural constraints**, not just player quality:

- Only **4 overseas players** can play in a XI
- Indian players provide **continuity, backups, and stability**
- Some roles are historically **overseas‑heavy** (e.g., death bowling, PP hitting)

**US‑2.07 answers:**

- Which roles *structurally depend* on overseas players?
- Where is Indian talent **thin or unreliable**?
- Which teams enter auctions with **nationality‑driven risk**?

This logic deliberately avoids prices, predictions, or XI optimization.

---

## 2. Inputs Used (What data is required)

US‑2.07 does **not** operate on raw ball‑by‑ball data directly. It consumes **derived, validated inputs** from earlier stories.

### Mandatory Inputs

| Input File | Comes From | Why Needed |
|-----------|----------|-----------|
| `derived_role_nationality_impact.csv` | Epic 2 | Core impact split by nationality |
| `derived_indian_high_impact_count.csv` | Epic 2 | Indian bench strength |
| `derived_indian_performance_variance.csv` | Epic 2 | Indian reliability |
| `derived_team_role_nationality_counts.csv` | Epic 1 | Team‑level exposure |
| `derived_role_overseas_pressure_baseline.csv` | Epic 1 | Historical overseas usage |

> **Important:** All‑rounder impact is already proportionally allocated *before* US‑2.07 runs.

---

## 3. Core Concept: Role Dependency Index (RDI)

### What is RDI?

**Role Dependency Index (RDI)** measures *how much of a role’s total impact comes from overseas players*.

It is **not** about headcount.
It is **not** about star power.
It is about **who actually carries the role’s on‑field responsibility**.

---

### Formula

```
RDI = Overseas Role Impact / Total Role Impact
```

Where:

- **Overseas Role Impact** = sum of impact scores from overseas players in that role
- **Total Role Impact** = Indian impact + Overseas impact

---

### Why impact (not player count)?

Counting players would treat:
- a fringe backup
- and a match‑winner

as equal.

Impact‑based RDI reflects **true dependence**.

---

### RDI Classification Thresholds

| RDI Range | Classification | Meaning |
|---------|---------------|--------|
| ≥ 0.65 | Overseas Dominated | Role structurally depends on overseas talent |
| ≤ 0.35 | Indian Dominated | Strong Indian core exists |
| 0.35–0.65 | Balanced | No structural nationality risk |

These thresholds are **configurable but frozen per analysis run**.

---

## 4. Why All‑Rounders Are Split (Critical Validation Rule)

All‑rounders perform **two different jobs**:

- Batting responsibility
- Bowling responsibility

If their impact were counted as a separate role (`ALL_*`):
- RDI would be distorted
- Overseas dependency would be overstated
- Functional roles would be polluted

### Correct Treatment

All‑rounder impact is **proportionally allocated** based on actual usage:

```
Batting Weight = Batting Balls / (Batting Balls + Bowling Balls)
Bowling Weight = Bowling Balls / (Batting Balls + Bowling Balls)
```

```
Batting Impact = Final Score × Batting Weight
Bowling Impact = Final Score × Bowling Weight
```

After this step:
- `ALL_*` roles disappear
- Only functional roles remain

US‑2.07 assumes this is already done.

---

## 5. Indian Scarcity: Why RDI Alone Is Not Enough

A role can be overseas‑dominated **and still not be risky** if:

- India has many strong backups
- Indian performance is consistent

Therefore, Indian scarcity is **multi‑signal**, not binary.

---

## 6. Indian Scarcity Signals (What is measured)

US‑2.07 uses **three independent signals**:

### Signal 1: Overseas Dominance

```
RDI ≥ 0.65
```

Meaning: Overseas players carry most impact.

---

### Signal 2: Indian Bench Strength

Measured by:

```
Indian High‑Impact Count
```

**High‑impact Indian** definition:
- Indian player
- ≥ 70th percentile impact **within role‑season**

Logic:
- ≤ 2 such players ⇒ weak bench

---

### Signal 3: Indian Performance Volatility

Measured using **Coefficient of Variation (CV)**:

```
CV = Standard Deviation / Mean
```

Why CV?
- Normalizes variance across seasons
- Makes roles comparable

Threshold used:
```
CV ≥ 0.45  → unreliable Indian output
```

---

## 7. Scarcity Scoring (Why tiered, not boolean)

Using a strict AND condition would imply:

> “No Indian player exists at all”

This is **not how IPL scarcity works**.

Scarcity is about **risk**, not absence.

---

### Scarcity Score Formula

Each signal contributes **1 point**:

| Signal | Condition | Score |
|------|----------|------|
| Overseas dominated | RDI ≥ 0.65 | +1 |
| Weak Indian bench | High‑impact Indians ≤ 2 | +1 |
| Indian volatility | CV ≥ 0.45 | +1 |

```
Scarcity Score ∈ {0, 1, 2, 3}
```

---

### Scarcity Tier Mapping

| Score | Tier | Interpretation |
|------|-----|---------------|
| 3 | Severe | Auction‑critical Indian scarcity |
| 2 | Moderate | Real replacement risk |
| 1 | Mild | Monitor but manageable |
| 0 | None | No nationality concern |

Only **Moderate** and **Severe** tiers are reported as Indian‑scarce roles.

---

## 8. Team‑Level Role Dependency (Pre‑Auction)

Role‑level insights are incomplete without **team context**.

For each team and role:

```
Overseas Ratio = Overseas Players / Total Players
```

This measures **backup availability**, not performance.

---

## 9. Team Role Risk Flag (Decision‑Friendly Output)

Risk is **qualitative**, not numeric, by design.

### Inputs Used

- Role RDI (league‑level)
- Team overseas ratio (squad‑level)
- Historical overseas pressure

---

### Risk Logic

| Condition | Risk Flag |
|---------|----------|
| RDI ≥ 0.65 AND Overseas Ratio ≥ 0.80 | High Risk |
| RDI ≥ 0.50 | Medium Risk |
| Else | Low Risk |

This answers:

> “If this role breaks, how badly does the team suffer due to nationality constraints?”

---

## 10. Validation Checks (Why results are trustworthy)

The system enforces:

- Indian % + Overseas % = 100%
- No `ALL_*` roles remain
- Scarcity tiers are non‑empty but rare
- Results align with known IPL patterns

---

## 11. What US‑2.07 Enables Downstream

After this logic, the system can **credibly justify**:

- Indian over‑spending decisions
- Retention vs buy‑back calls
- Gap severity escalation
- Auction risk narratives

US‑2.07 outputs directly feed:

- **US‑2.11 (Gap Severity Ranking)**
- **US‑2.08 / 2.10 (Price Intelligence)**
- Strategy book explanations

---

## 12. Key Takeaway

**US‑2.07 is not about counting foreigners.**

It is about:

> *Structural dependency under constraints.*

That is why the logic is:
- Impact‑weighted
- Multi‑signal
- Tiered
- Decision‑friendly

---

**End of Logic Guide**

