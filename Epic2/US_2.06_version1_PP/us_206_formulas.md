# US-2.06: Formulas Used with Code Lines Reference

This document lists all formulas used in the `us_206.ipynb` notebook along with their respective code line numbers.

---

## Overview

The US-2.06 notebook creates **Role-Specific Impact Scores** by:
1. Loading role-adjusted metrics from US-2.05
2. Normalizing metrics to a 0-100 percentile scale
3. Applying role-specific weights to compute weighted scores
4. Adjusting scores based on sample confidence
5. Ranking players within their role-season cohorts

---

## 1. Percentile Normalization

### 1.1 Percentile Rank Formula
**Lines 77-85**

All metrics are normalized to a 0-100 scale using percentile ranking:

```python
def normalize_series(series: pd.Series) -> pd.Series:
    """
    Normalize a series to 0-100 scale using Percentile Rank.
    Using 'average' method to handle ties.
    """
    if len(series) < 2:
        return pd.Series([50.0] * len(series), index=series.index)
        
    return series.rank(pct=True, method='average') * 100
```

**Formula:**
```
Normalized Score = (Rank / Total Players) × 100
```

**Where:**
- `rank(pct=True)` returns the percentile rank (0.0 to 1.0)
- Multiplying by 100 scales it to 0-100
- `method='average'`: For tied values, assigns the average of their ranks
- If only 1 player: defaults to 50.0 (middle of scale)

---

## 2. Weighted Impact Score Calculation

### 2.1 Raw Score Computation
**Lines 170-187**

For each player in a role-season cohort:

```python
# Initialize score
group_scored['raw_score_sum'] = 0.0

# For each metric in the role's configuration
for metric, weight in config.items():
    # Get metric values
    metric_values = group[metric].fillna(col_min)
    
    # Normalize to 0-100 scale
    normalized = normalize_series(metric_values)
    
    # Weighted Contribution
    contribution = normalized * weight
    group_scored['raw_score_sum'] += contribution
```

**Formula:**
```
Raw Score = Σ(Normalized_Metric_i × Weight_i)
```

**Where:**
- `Normalized_Metric_i` = Percentile rank of metric (0-100)
- `Weight_i` = Role-specific weight for that metric (from config file)
- Σ = Sum across all metrics defined for the role

**Example for BAT_FN (Finisher):**
```
Raw Score = (Strike_Rate_Normalized × 0.30) + 
            (Average_Normalized × 0.25) + 
            (Boundary_%_Normalized × 0.20) + 
            (Weighted_SR_Normalized × 0.25)
```

---

## 3. Sample Confidence Adjustment

### 3.1 Confidence Flag Resolution
**Lines 112-123**

Determines overall confidence based on both batting and bowling confidence:

```python
def resolve_confidence(row):
    conf_bat = row.get('sample_confidence_bat', 0)
    conf_bowl = row.get('sample_confidence_bowl', 0)
    
    if pd.isna(conf_bat): conf_bat = 'High'
    if pd.isna(conf_bowl): conf_bowl = 'High'
    
    # Low Sample if EITHER discipline is low
    if conf_bat == 'Low Sample' or conf_bowl == 'Low Sample':
        return 'Low Sample'
    return 'High'
```

**Logic:**
- If **either** batting or bowling has low sample → Overall = 'Low Sample'
- Missing values default to 'High' (benefit of doubt for non-applicable discipline)
- All-rounders must have high sample in **both** disciplines to be marked 'High'

### 3.2 Confidence Penalty Application
**Lines 204-209, 38**

Low sample scores are penalized by 15%:

```python
CONFIDENCE_PENALTY_FACTOR = 0.85  # Reduce score by 15% if low sample

group_scored['final_score'] = group_scored.apply(
    lambda x: x['raw_score_sum'] * CONFIDENCE_PENALTY_FACTOR 
              if x['final_confidence_flag'] == 'Low Sample' 
              else x['raw_score_sum'], 
    axis=1
)
```

**Formula:**
```
Final Score = Raw Score × Penalty Factor    (if Low Sample)
Final Score = Raw Score                     (if High Sample)
```

**Where:**
- `Penalty Factor = 0.85` (retains 85% of raw score)
- This means a **15% reduction** for low sample sizes

---

## 4. Ranking Formulas

### 4.1 Absolute Rank
**Line 212**

Rank within role-season group (1 = best):

```python
group_scored['rank_abs'] = group_scored['final_score'].rank(ascending=False, method='min')
```

**Formula:**
```
Rank (Absolute) = Position when sorted by Final Score (descending)
```

**Where:**
- `ascending=False`: Highest score gets rank 1
- `method='min'`: For ties, all get the minimum (best) rank
  - E.g., if two players tie for 3rd place, both get rank 3, next player gets rank 5

### 4.2 Percentile Rank
**Line 213**

Percentile rank within role-season group:

```python
group_scored['rank_pct'] = group_scored['final_score'].rank(pct=True, method='min') * 100
```

**Formula:**
```
Rank (Percentile) = (Rank Position / Total Players) × 100
```

**Where:**
- `pct=True`: Returns fractional rank (0.0 to 1.0)
- Multiplied by 100 to get 0-100 scale
- Higher percentile = better performance
- 100th percentile = top player in role-season

---

## 5. Metric Contribution Breakdown

### 5.1 Individual Metric Contribution
**Lines 189-201**

For transparency and debugging, each metric's contribution is tracked:

```python
for idx, val in contribution.items():
    breakdown_list.append({
        'player': player_id,
        'season': season,
        'role': role,
        'metric': metric,
        'raw_value': group.loc[idx, metric],        # Original metric value
        'normalized_score': normalized[idx],         # Percentile (0-100)
        'weight': weight,                            # Role-specific weight
        'contribution': val                          # normalized × weight
    })
```

**Formulas per row:**
```
Contribution = Normalized Score × Weight
```

**Example breakdown for a BAT_FN player:**
| Metric | Raw Value | Normalized | Weight | Contribution |
|--------|-----------|------------|--------|--------------|
| strike_rate | 165.0 | 85.0 | 0.30 | 25.5 |
| average | 35.2 | 72.0 | 0.25 | 18.0 |
| boundary_percentage | 48.0 | 90.0 | 0.20 | 18.0 |
| weighted_strike_rate | 180.0 | 88.0 | 0.25 | 22.0 |
| **Total Raw Score** | | | | **83.5** |

---

## 6. Missing Data Handling

### 6.1 Missing Metric Values
**Lines 176-180**

When a player is missing a metric value:

```python
# Fill NaNs with min for the group (penalize missing data)
col_min = group[metric].min()
if pd.isna(col_min): col_min = 0 

metric_values = group[metric].fillna(col_min)
```

**Logic:**
- Missing values are replaced with the **minimum value** in the role-season group
- This penalizes players with incomplete data
- If entire group is missing the metric → defaults to 0

### 6.2 Missing Metric in Configuration
**Lines 173-174**

If a metric is expected but not in the data:

```python
if metric not in group.columns:
    group_scored[metric] = 0
```

**Logic:**
- Creates column with value 0
- Player gets 0 contribution for that metric
- Ensures no crashes from config mismatches

---

## 7. Data Merging Logic

### 7.1 Outer Merge of Batting and Bowling
**Lines 101-107**

Combines all players regardless of discipline:

```python
merged_df = pd.merge(
    bat_df, 
    bowl_df, 
    on=['player', 'season', 'primary_role'], 
    how='outer',
    suffixes=('_bat', '_bowl')
)
```

**Logic:**
- `how='outer'`: Includes all players (batters-only, bowlers-only, all-rounders)
- `suffixes=('_bat', '_bowl')`: Distinguishes overlapping column names
- All-rounders have both batting and bowling stats
- Pure batters have NaN for bowling columns (and vice versa)

### 7.2 Player Name Coalescing
**Line 110**

Resolves player name from either source:

```python
merged_df['player_name'] = merged_df['player_name_bat'].combine_first(merged_df['player_name_bowl'])
```

**Formula:**
```
player_name = player_name_bat if not null, else player_name_bowl
```

---

## 8. Configuration-Based Weighting

### 8.1 Role Configuration Structure
**Lines 40-52, 167**

Weights are loaded from external JSON file:

```python
# Load configuration
config = role_config[role]['metrics']

# Example structure:
{
    "BAT_FN": {
        "metrics": {
            "strike_rate_adjusted": 0.30,
            "average_adjusted": 0.25,
            "boundary_percentage": 0.20,
            "weighted_strike_rate": 0.25
        }
    }
}
```

**Requirements:**
- Weights for each role are in `role_impact_config.json`
- Each role has a `metrics` dictionary
- Keys = metric column names
- Values = weight (should sum to 1.0 for normalized scoring)

---

## 9. Grouping and Processing

### 9.1 Season-Role Cohorts
**Lines 161-165**

Processing is done within season-role groups:

```python
grouped = df.groupby(['season', 'primary_role'])

for (season, role), group in grouped:
    if role not in role_config:
        continue
```

**Logic:**
- Each cohort is independent (e.g., 2023 BAT_FN, 2022 BAT_PP)
- Normalization and ranking are **within cohort**
- Prevents cross-season or cross-role comparisons
- Skips roles not defined in configuration

---

## 10. Constants and Configuration

### 10.1 Confidence Penalty Factor
**Line 38**

```python
CONFIDENCE_PENALTY_FACTOR = 0.85  # Reduce score by 15% if low sample
```

**Purpose:**
- Applied when `final_confidence_flag == 'Low Sample'`
- Downweights scores of players with insufficient balls faced / overs bowled
- Prevents small-sample flukes from dominating rankings

---

## 11. Output Files

### 11.1 Player Impact Scores
**Lines 306-307**

Primary output with final rankings:

```python
scores_df.to_csv('player_impact_scores.csv', index=False)
```

**Columns:**
- `player`: Player ID
- `player_name`: Player name
- `season`: IPL season
- `primary_role`: Role (e.g., BAT_FN, BOWL_PP)
- `final_score`: Impact score (0-100 scale after penalty)
- `rank_abs`: Absolute rank (1 = best in cohort)
- `rank_pct`: Percentile rank (0-100)
- `final_confidence_flag`: 'High' or 'Low Sample'

### 11.2 Impact Score Breakdown
**Lines 309-310**

Detailed metric-level contributions:

```python
breakdown_df.to_csv('impact_score_breakdown.csv', index=False)
```

**Columns:**
- `player`: Player ID
- `season`: IPL season
- `role`: Primary role
- `metric`: Metric name
- `raw_value`: Original metric value
- `normalized_score`: Percentile score (0-100)
- `weight`: Role-specific weight
- `contribution`: Weighted contribution to final score

---

## Summary Table: Key Formulas

| **Component** | **Formula** | **Line(s)** |
|---------------|-------------|-------------|
| Percentile Normalization | `(rank / total) × 100` | 85 |
| Metric Contribution | `normalized × weight` | 186 |
| Raw Score | `Σ(contribution_i)` | 187 |
| Confidence Penalty | `raw_score × 0.85` (if low sample) | 204-209 |
| Final Score | `raw_score` or `raw_score × penalty` | 204-209 |
| Absolute Rank | `rank(desc, method='min')` | 212 |
| Percentile Rank | `(rank / total) × 100` | 213 |
| Confidence Resolution | `'Low' if either discipline is low` | 112-123 |
| Missing Value Fill | `fillna(group_min)` | 180 |

---

## Calculation Flow Example

For a **BAT_FN player in 2023** with 50 peers:

### Step 1: Load Adjusted Metrics (from US-2.05)
```
strike_rate_adjusted = 15.2
average_adjusted = 8.5
boundary_percentage = 45.0
weighted_strike_rate = 175.0
sample_confidence = 'High'
```

### Step 2: Normalize within 2023 BAT_FN cohort
```
strike_rate_adjusted: Rank 42/50 → 84.0%
average_adjusted: Rank 35/50 → 70.0%
boundary_percentage: Rank 45/50 → 90.0%
weighted_strike_rate: Rank 44/50 → 88.0%
```

### Step 3: Apply Role Weights (from config)
```
Contribution from SR: 84.0 × 0.30 = 25.2
Contribution from Avg: 70.0 × 0.25 = 17.5
Contribution from Boundary: 90.0 × 0.20 = 18.0
Contribution from Weighted SR: 88.0 × 0.25 = 22.0
Raw Score = 82.7
```

### Step 4: Apply Confidence Penalty
```
Confidence = 'High' → No penalty
Final Score = 82.7
```

### Step 5: Rank
```
Sorted scores in cohort: [95.2, 89.1, 85.3, 82.7, ...]
Absolute Rank = 4
Percentile Rank = (4/50) × 100 = 8.0%  (Top 8%)
```

---

## Configuration File Reference

The notebook relies on `role_impact_config.json` for role-specific metric weights.

**Example structure:**
```json
{
    "BAT_FN": {
        "metrics": {
            "strike_rate_adjusted": 0.30,
            "average_adjusted": 0.25,
            "boundary_percentage": 0.20,
            "weighted_strike_rate": 0.25
        }
    },
    "BOWL_DO": {
        "metrics": {
            "economy_rate_adjusted": 0.40,
            "wickets_per_over": 0.35,
            "extras_per_over": 0.15,
            "weighted_economy": 0.10
        }
    }
}
```

**Weights must:**
- Be between 0.0 and 1.0
- Ideally sum to 1.0 per role (for interpretable scores)
- Match actual column names from US-2.05 outputs

---

## Key Differences from US-2.05

| Aspect | US-2.05 | US-2.06 |
|--------|---------|---------|
| **Purpose** | Calculate role-adjusted metrics | Combine metrics into single score |
| **Normalization** | Relative to role baselines | Percentile within role-season |
| **Output** | Multiple metrics per player | Single impact score per player |
| **Weighting** | Phase responsibility weights | Metric importance weights |
| **Ranking** | Not computed | Absolute and percentile ranks |

---

## Validation Example (from Output)

**Top 5 Finishers (BAT_FN) in 2023:**

| Player | Final Score | Rank | Confidence |
|--------|-------------|------|------------|
| N Pooran | 92.79 | 1 | High |
| M Shahrukh Khan | 87.91 | 2 | High |
| AD Russell | 84.19 | 3 | High |
| Rashid Khan | 82.83 | 4 | Low Sample |
| SO Hetmyer | 82.33 | 5 | High |

**Interpretation:**
- Pooran is the top finisher with a score of 92.79
- Rashid Khan's score is penalized (would be ~97.4 without penalty)
- Scores are normalized to 0-100 scale within the cohort

---

**Document Generated:** 2026-01-21  
**Source Notebook:** `us_206.ipynb`  
**Purpose:** Formula reference for US-2.06 Role-Specific Impact Score Generation
