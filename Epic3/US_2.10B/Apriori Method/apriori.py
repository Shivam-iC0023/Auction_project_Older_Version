import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import os
import warnings
import re

warnings.filterwarnings('ignore')
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', 100)
pd.set_option('display.width', 1000)

# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BALL_BY_BALL_PATH = os.path.join(BASE_DIR, 'IPL_B2B_Clean.csv')
MATCH_SQUADS_PATH = os.path.join(BASE_DIR, 'match_team_players_2008_2025.csv')
PRIMARY_ROLES_PATH = os.path.join(BASE_DIR, 'player_season_primary_role_simple.xlsx')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')    

MIN_SUPPORT = 0.20
MIN_CONFIDENCE = 0.70
IMPACT_PLAYER_YEAR = 2023
PLAYOFF_STAGES = ['Qualifier 1', 'Qualifier 2', 'Eliminator', 'Semi Final', 'Final']

ROLE_NAMES = {
    'BAT_PP': 'Powerplay Batsman', 
    'BAT_MO': 'Middle Order Batsman', 
    'BAT_FN': 'Finisher', 
    'BAT_AN': 'Anchor Batsman', 
    'BOWL_PP': 'Powerplay Bowler', 
    'BOWL_MO': 'Middle Overs Bowler', 
    'BOWL_DTH': 'Death Bowler', 
    'AR_BT': 'All-Rounder (Batting)', 
    'AR_B': 'All-Rounder (Bowling)', 
    'AR_G': 'All-Rounder (Genuine)'
}

# =============================================================================
# DATA LOADING & PREPARATION
# =============================================================================

def load_data():
    print(f"Loading data from: {BASE_DIR}")
    if not os.path.exists(BALL_BY_BALL_PATH) or not os.path.exists(MATCH_SQUADS_PATH) or not os.path.exists(PRIMARY_ROLES_PATH):
        raise FileNotFoundError("Input CSVs/Excel not found in the script directory.")
    return pd.read_csv(BALL_BY_BALL_PATH, low_memory=False), pd.read_csv(MATCH_SQUADS_PATH), pd.read_excel(PRIMARY_ROLES_PATH)

def derive_success_labels(df_b2b):
    # Identify playoff-qualified teams per season
    print("Deriving success labels (Playoff Qualification)...")
    match_meta = df_b2b[['match_id', 'season', 'date', 'batting_team', 'batting_team_id', 'match_won_by_team_id', 'stage']].drop_duplicates()
    playoff_map = match_meta[match_meta['stage'].isin(PLAYOFF_STAGES)].groupby(['season', 'batting_team']).size().reset_index(name='playoff_games')
    season_teams = match_meta.groupby(['season', 'batting_team']).size().reset_index(name='matches_played')
    season_teams = season_teams.merge(playoff_map, on=['season', 'batting_team'], how='left')
    season_teams['is_successful'] = season_teams['playoff_games'].notna().astype(int) 
    season_teams = season_teams.rename(columns={'batting_team': 'team_name'}) 
    
    print(f"  - Total Team-Seasons: {len(season_teams)}")
    print(f"  - Successful (Playoff): {season_teams['is_successful'].sum()}")
    print(f"  - Overall Success Rate: {season_teams['is_successful'].mean():.1%}")
    return season_teams[['season', 'team_name', 'is_successful', 'matches_played']]

def parse_match_squad_roles(df_match_squads, df_roles, df_labels):
    
    # APPROACH: Parse roles at MATCH level (11-13 players per team per match)
    # This reflects the actual playing XI/squad that was fielded in each match.
    
    print("\n*** Parsing MATCH-LEVEL Squad compositions (11-13 players per match) ***")
    
    # Create lookup: (season, player_name) -> primary_role
    df_roles['player_name'] = df_roles['player_name'].astype(str).str.strip()
    role_lookup = df_roles.set_index(['season', 'player_name'])['primary_role'].to_dict()
    
    # Ensure player names are stripped in squad data
    df_match_squads['player'] = df_match_squads['player'].astype(str).str.strip()
    
    # Create a lookup for team success by season
    success_lookup = df_labels.set_index(['season', 'team_name'])['is_successful'].to_dict()
    
    match_squad_roles = []
    
    # Group by match_id, season, and team to get the MATCH-LEVEL squad
    for (match_id, season, team), group in df_match_squads.groupby(['match_id', 'season', 'team']):
        # Get players for this specific match
        match_players = group['player'].unique()
        
        # Count roles (excluding Other and Low_Sample)
        role_counts = {}
        discarded_count = 0
        for player in match_players:
            # Lookup role for the specific season
            role = role_lookup.get((season, player), 'Unknown')
            
            # Normalize role strings
            if isinstance(role, str):
                role = role.replace(' ', '_')
            
            # Skip/discard Unknown, Low_Sample, and Other roles
            if role in ['Unknown', 'Low_Sample', 'Low Sample', 'Other', 'OTHER']:
                discarded_count += 1
                continue
                
            role_counts[role] = role_counts.get(role, 0) + 1
        
        # Get success label
        is_successful = success_lookup.get((season, team), 0)
        
        record = {
            'match_id': match_id,
            'season': season, 
            'team_name': team, 
            'squad_size': len(match_players),
            'is_successful': is_successful,
            'discarded_players': discarded_count
        }
        for role, count in role_counts.items():
            record[f'role_{role}'] = count
        match_squad_roles.append(record)
    
    df_match_squads_parsed = pd.DataFrame(match_squad_roles).fillna(0)
    
    # Calculate total discarded players
    total_discarded = sum([r.get('discarded_players', 0) for r in match_squad_roles])
    total_players = df_match_squads_parsed['squad_size'].sum()
    
    print(f"  - Processed {len(df_match_squads_parsed)} match-level squads.")
    print(f"  - Total players analyzed: {total_players}")
    print(f"  - Players with meaningful roles: {total_players - total_discarded}")
    print(f"  - Discarded (Other/Low_Sample/Unknown): {total_discarded} ({100*total_discarded/total_players:.1f}%)")
    print(f"  - Squad Size Distribution:")
    print(df_match_squads_parsed['squad_size'].value_counts().sort_index())
    print(f"  - Avg Squad Size: {df_match_squads_parsed['squad_size'].mean():.1f}")
    print(f"  - Min: {df_match_squads_parsed['squad_size'].min()}, Max: {df_match_squads_parsed['squad_size'].max()}")
    
    return df_match_squads_parsed

# =============================================================================
# ASSOCIATION RULE MINING
# =============================================================================

def create_cumulative_transactions(df, role_cols):
    # Create cumulative items (e.g., 3 Death Bowlers -> ['Death_Bowler_>=1', 'Death_Bowler_>=2', 'Death_Bowler_>=3'])
    transactions = []
    for _, row in df.iterrows():
        transaction = []
        for col in role_cols:
            role_name = col.replace('role_', '')
            count = int(row[col])
            if count > 0:
                for i in range(1, count + 1):
                    transaction.append(f"{role_name}_>={i}")
        transactions.append(transaction)
    return transactions

def run_apriori_analysis(success_df, fail_df, role_cols, suffix=''):
    print(f"\nRunning Apriori ({suffix})...")
    
    # Encode transactions
    trans_success = create_cumulative_transactions(success_df, role_cols)
    trans_fail = create_cumulative_transactions(fail_df, role_cols)
    
    te = TransactionEncoder()
    te.fit(trans_success + trans_fail)
    df_succ_encoded = pd.DataFrame(te.transform(trans_success), columns=te.columns_)
    df_fail_encoded = pd.DataFrame(te.transform(trans_fail), columns=te.columns_)
    
    # Frequent itemsets
    frequent_mining = apriori(df_succ_encoded, min_support=MIN_SUPPORT, use_colnames=True, max_len=4)
    frequent_fail = apriori(df_fail_encoded, min_support=0.1, use_colnames=True, max_len=4)
    
    if frequent_mining.empty:
        print("  - No frequent patterns found.")
        return pd.DataFrame(), pd.DataFrame()
    
    # Calculate lift
    comparison = frequent_mining.merge(frequent_fail, on='itemsets', how='left', suffixes=('_success', '_fail')).fillna(0)
    comparison['lift'] = comparison['support_success'] / (comparison['support_fail'] + 0.01)
    
    # Generate association rules
    rules = association_rules(frequent_mining, metric="confidence", min_threshold=MIN_CONFIDENCE)
    if not rules.empty:
        rules['antecedents_str'] = rules['antecedents'].apply(lambda x: ', '.join(list(x)))
        rules['consequents_str'] = rules['consequents'].apply(lambda x: ', '.join(list(x)))
    
    return rules, comparison

def clean_redundant_rules(rules_df):
    """
    Five-pass cleaning pipeline to remove redundancy and overlapping rules:
    1. Symmetric dedup       — {A}->B and {B}->A  =>  keep highest lift
    2. Partial-tautology     — strip consequent items already implied by antecedent
    3. Consequent-superset   — if A->B and A->B+C exist, keep only A->B
    4. Antecedent-superset   — if A->C and A+B->C exist (with lower/equal lift), keep A->C
    5. Multi-role filter     — rule must span at least 2 distinct role codes
    """
    if rules_df.empty:
        return rules_df
    
    df = rules_df.copy()
    initial_count = len(df)
    
    print(f"\n  Cleaning rules: Starting with {initial_count} rules")
    
    # Pass 1: Symmetric deduplication
    to_drop = set()
    for i, row1 in df.iterrows():
        if i in to_drop:
            continue
        for j, row2 in df.iterrows():
            if j <= i or j in to_drop:
                continue
            # Check if symmetric: A->B and B->A
            if (row1['antecedents'] == row2['consequents'] and 
                row1['consequents'] == row2['antecedents']):
                # Keep the one with higher lift
                if row1['lift'] >= row2['lift']:
                    to_drop.add(j)
                else:
                    to_drop.add(i)
                    break
    
    df = df.drop(index=list(to_drop))
    print(f"  Pass 1 (Symmetric dedup): Removed {len(to_drop)} rules, {len(df)} remaining")
    
    # Pass 2: Partial tautology - remove consequents already in antecedents
    cleaned_rows = []
    for _, row in df.iterrows():
        ante = set(row['antecedents'])
        cons = set(row['consequents'])
        # Remove consequent items that are already in antecedent
        cleaned_cons = cons - ante
        if len(cleaned_cons) > 0:
            row['consequents'] = frozenset(cleaned_cons)
            cleaned_rows.append(row)
    
    df = pd.DataFrame(cleaned_rows)
    removed = initial_count - len(df)
    print(f"  Pass 2 (Partial tautology): Removed {removed} tautological rules, {len(df)} remaining")
    
    # Pass 3: Consequent-superset elimination
    to_drop = set()
    df_list = df.to_dict('records')
    for i, row1 in enumerate(df_list):
        if i in to_drop:
            continue
        for j, row2 in enumerate(df_list):
            if j <= i or j in to_drop:
                continue
            # If same antecedent, but one consequent is a superset of the other
            if row1['antecedents'] == row2['antecedents']:
                cons1 = set(row1['consequents'])
                cons2 = set(row2['consequents'])
                if cons1.issubset(cons2) and cons1 != cons2:
                    # Keep the simpler rule (cons1)
                    to_drop.add(j)
                elif cons2.issubset(cons1) and cons1 != cons2:
                    # Keep the simpler rule (cons2)
                    to_drop.add(i)
                    break
    
    df = df.drop(df.index[list(to_drop)])
    print(f"  Pass 3 (Consequent-superset): Removed {len(to_drop)} rules, {len(df)} remaining")
    
    # Pass 4: Antecedent-superset elimination
    to_drop = set()
    df_list = df.to_dict('records')
    for i, row1 in enumerate(df_list):
        if i in to_drop:
            continue
        for j, row2 in enumerate(df_list):
            if j <= i or j in to_drop:
                continue
            # If same consequent
            if row1['consequents'] == row2['consequents']:
                ante1 = set(row1['antecedents'])
                ante2 = set(row2['antecedents'])
                # If ante1 is subset of ante2 (ante1 is simpler)
                if ante1.issubset(ante2) and ante1 != ante2:
                    # Keep simpler rule if it has equal or better lift
                    if row1['lift'] >= row2['lift']:
                        to_drop.add(j)
                    # Otherwise keep the more complex one
                elif ante2.issubset(ante1) and ante1 != ante2:
                    if row2['lift'] >= row1['lift']:
                        to_drop.add(i)
                        break
    
    df = df.drop(df.index[list(to_drop)])
    print(f"  Pass 4 (Antecedent-superset): Removed {len(to_drop)} rules, {len(df)} remaining")
    
    # Pass 5: Multi-role filter - ensure at least 2 distinct role codes
    def extract_role_codes(itemset):
        """Extract unique role codes from itemset like {'BAT_MO_>=2', 'BOWL_PP_>=1'}"""
        codes = set()
        for item in itemset:
            match = re.match(r'([A-Z_]+)_\>=(\d+)', str(item))
            if match:
                codes.add(match.group(1))
        return codes
    
    filtered_rules = []
    for _, row in df.iterrows():
        all_codes = extract_role_codes(row['antecedents']) | extract_role_codes(row['consequents'])
        if len(all_codes) >= 2:
            filtered_rules.append(row)
    
    df = pd.DataFrame(filtered_rules)
    removed = len(df_list) - len(to_drop) - len(df)
    print(f"  Pass 5 (Multi-role filter): Removed {removed} single-role rules, {len(df)} remaining")
    print(f"  Total rules removed: {initial_count - len(df)} ({100*(initial_count - len(df))/initial_count:.1f}%)")
    
    return df

def format_readable_rules(rules_df, top_n=20):
    # Convert technical rules to readable format
    if rules_df.empty:
        return pd.DataFrame()
    
    # Apply 5-pass cleaning pipeline first
    cleaned_rules = clean_redundant_rules(rules_df)
    
    readable_rules = []
    for _, row in cleaned_rules.sort_values('lift', ascending=False).head(top_n).iterrows():
        # Parse antecedents and consequents
        ante_items = [item.strip() for item in row['antecedents_str'].split(',')]
        cons_items = [item.strip() for item in row['consequents_str'].split(',')]
        
        readable_ante = []
        for item in ante_items:
            match = re.match(r'([A-Z_]+)_\>=(\d+)', item)
            if match:
                role_code, count = match.groups()
                role_name = ROLE_NAMES.get(role_code, role_code)
                if int(count) > 1 and not role_name.endswith('s'):
                    role_name += 's'
                readable_ante.append(f"{count}+ {role_name}")
        
        readable_cons = []
        for item in cons_items:
            match = re.match(r'([A-Z_]+)_\>=(\d+)', item)
            if match:
                role_code, count = match.groups()
                role_name = ROLE_NAMES.get(role_code, role_code)
                if int(count) > 1 and not role_name.endswith('s'):
                    role_name += 's'
                readable_cons.append(f"{count}+ {role_name}")
        
        rule_description = f"{' AND '.join(readable_ante)} → {' AND '.join(readable_cons)}"
        
        # Categorize lift
        lift_val = row['lift']
        interpretation = ("Very strong positive signal" if lift_val >= 2.0 else 
                         "Strong positive signal" if lift_val >= 1.5 else 
                         "Moderate positive signal" if lift_val >= 1.2 else 
                         "Weak positive signal")
        
        readable_rules.append({
            'Rule_Description': rule_description,
            'Support_%': f"{row['support'] * 100:.1f}%",
            'Confidence_%': f"{row['confidence'] * 100:.1f}%",
            'Lift_Score': round(row['lift'], 2),
            'Interpretation': interpretation
        })
    
    return pd.DataFrame(readable_rules)



# def generate_impact_markdown_report(sensitivity_df, output_path):
#     # Create strategic insights markdown report
#     with open(output_path, 'w', encoding='utf-8') as f:
#         f.write("# Impact Player Sensitivity Analysis\n\n")
#         f.write("## Overview\n\n")
#         f.write("This report analyzes how role importance changed after the introduction of the Impact Player rule (2023+).\n\n")
#         f.write("**Analysis Level**: Match-level squads (11-13 players per team per match)\n\n")
#         f.write("## Key Findings\n\n")
        
#         # Major Beneficiaries
#         beneficiaries = sensitivity_df[sensitivity_df['Impact_Category'].str.contains('BENEFICIARY', na=False)]
#         if not beneficiaries.empty:
#             f.write("### Major Beneficiaries\n\n")
#             f.write("Roles that significantly increased in importance under the Impact Player rule:\n\n")
#             for _, row in beneficiaries.iterrows():
#                 f.write(f"- **{row['Role_Name']}**\n")
#                 f.write(f"  - Lift change: {row['Lift_Change']:.2f} ({row['Lift_Change_Pct']:.1f}%)\n")
#                 f.write(f"  - {row['Strategic_Notes']}\n\n")
        
#         # Major Declines
#         declines = sensitivity_df[sensitivity_df['Impact_Category'].str.contains('DECLINE', na=False)]
#         if not declines.empty:
#             f.write("### Major Declines\n\n")
#             f.write("Roles that decreased in importance:\n\n")
#             for _, row in declines.iterrows():
#                 f.write(f"- **{row['Role_Name']}**\n")
#                 f.write(f"  - Lift change: {row['Lift_Change']:.2f} ({row['Lift_Change_Pct']:.1f}%)\n")
#                 f.write(f"  - {row['Strategic_Notes']}\n\n")
        
#         # Stable Core
#         stable = sensitivity_df[(sensitivity_df['Impact_Category'] == 'Stable') & (sensitivity_df['Lift_Pre'] > 1.0)]
#         if not stable.empty:
#             f.write("### Stable Core Components\n\n")
#             f.write("Roles that remain consistently valuable across both eras:\n\n")
#             for _, row in stable.iterrows():
#                 f.write(f"- **{row['Role_Name']}**: {row['Strategic_Notes']}\n")
        
#         f.write("\n## Strategic Recommendations\n\n")
#         f.write("1. **Prioritize Major Beneficiaries**: Invest in top talent for roles with increased lift\n")
#         f.write("2. **Squad Depth Flexibility**: Build depth in roles that enable tactical substitutions\n")
#         f.write("3. **Optimize Budget Allocation**: Reduce emphasis on roles with declining importance\n")
#         f.write("4. **Core Components**: Maintain strength in stable, high-lift roles across eras\n")

# =============================================================================
# BLUEPRINT GENERATION
# =============================================================================

def generate_blueprint(success_df, fail_df, role_cols):
    """
    Generate tabular blueprint with min/preferred counts per role
    NOW BASED ON MATCH-LEVEL DATA (11-13 players per match)
    Using Playoff vs Non-Playoff terminology instead of Success/Fail
    """
    blueprint = []
    for col in role_cols:
        role = col.replace('role_', '')
        playoff_counts = success_df[col]  # Playoff teams
        non_playoff_counts = fail_df[col]  # Non-playoff teams
        
        mean_playoff = playoff_counts.mean()
        mean_non_playoff = non_playoff_counts.mean()
        median_playoff = playoff_counts.median()
        std_playoff = playoff_counts.std()
        
        # Min-Max from playoff teams - shows actual observed range
        min_playoff = playoff_counts.min()
        max_playoff = playoff_counts.max()
        
        # Also calculate percentiles for reference
        p25, p75 = playoff_counts.quantile(0.25), playoff_counts.quantile(0.75)
        
        # Use Min-Max range (actual observed range from playoff teams)
        observed_range = f"{int(min_playoff)} - {int(max_playoff)}"
        
        # Lift: ratio of average in playoff teams vs non-playoff teams
        lift = mean_playoff / (mean_non_playoff + 0.01)
        sensitivity = 'High' if std_playoff > 1.2 else ('Medium' if std_playoff > 0.8 else 'Low')
        
        blueprint.append({
            'Role': role,
            'Min_Observed': int(min_playoff),
            'Max_Observed': int(max_playoff),
            'Median': round(median_playoff, 1),
            'Q1_Q3_Range': f"{int(p25)} - {int(p75)}",
            'Observed_Range': observed_range,
            'Avg_Playoff_Teams': round(mean_playoff, 1),
            'Avg_Non_Playoff_Teams': round(mean_non_playoff, 1),
            'Lift': round(lift, 2),
            'Std_Dev': round(std_playoff, 2),
            'Depth_Sensitivity': sensitivity
        })
    return pd.DataFrame(blueprint).sort_values('Lift', ascending=False)

def generate_impact_sensitivity_notes(blueprint_pre, blueprint_impact):
    # Generate detailed Impact Player sensitivity analysis
    print("\nGenerating Impact Player Sensitivity Notes...")
    sensitivity = blueprint_impact.merge(blueprint_pre, on='Role', suffixes=('_Impact', '_Pre'))
    
    # Calculate changes using the corrected column names
    sensitivity['Lift_Change'] = sensitivity['Lift_Impact'] - sensitivity['Lift_Pre']
    sensitivity['Avg_Count_Change'] = sensitivity['Avg_Playoff_Teams_Impact'] - sensitivity['Avg_Playoff_Teams_Pre']
    
    # Handle division by zero for lift change percentage
    def safe_lift_pct(row):
        if row['Lift_Pre'] == 0:
            if row['Lift_Impact'] == 0:
                return 0.0
            else:
                return float('inf')  # Will be handled separately
        return ((row['Lift_Impact'] / row['Lift_Pre']) - 1) * 100
    
    sensitivity['Lift_Change_Pct'] = sensitivity.apply(safe_lift_pct, axis=1)
    sensitivity['Role_Name'] = sensitivity['Role'].map(ROLE_NAMES).fillna(sensitivity['Role'])
    
    # Categorize impact
    def categorize(row):
        lift_change = row['Lift_Change']
        lift_pct = row['Lift_Change_Pct']
        lift_pre = row['Lift_Pre']
        lift_impact = row['Lift_Impact']
        
        # Handle rare/negligible roles (both lifts near zero)
        if lift_pre < 0.5 and lift_impact < 0.5:
            return 'Negligible (Rare Role)'
        
        # Handle cases where lift_pct is infinity (division by zero)
        if lift_pct == float('inf'):
            if lift_impact > 1.0:
                return 'MAJOR BENEFICIARY'
            else:
                return 'Increased Importance'
        
        # Major beneficiary
        if lift_change > 0.3 or lift_pct > 20:
            return 'MAJOR BENEFICIARY'
        # Increased importance
        elif lift_change > 0.1 or lift_pct > 10:
            return 'Increased Importance'
        # Major decline
        elif lift_change < -0.3 or lift_pct < -20:
            return 'MAJOR DECLINE'
        # Decreased importance
        elif lift_change < -0.1 or lift_pct < -10:
            return 'Decreased Importance'
        # Stable
        else:
            return 'Stable'
    
    sensitivity['Impact_Category'] = sensitivity.apply(categorize, axis=1)
    
    # Generate strategic notes
    def strategic_note(row):
        role = row['Role_Name']
        category = row['Impact_Category']
        lift_pre = row['Lift_Pre']
        lift_impact = row['Lift_Impact']
        avg_pre = row['Avg_Playoff_Teams_Pre']
        avg_impact = row['Avg_Playoff_Teams_Impact']
        
        if 'MAJOR BENEFICIARY' in category:
            return f"Impact Player rule significantly increased value of {role}s. Playoff teams averaged {avg_impact:.1f} {role}s (vs {avg_pre:.1f} in Pre-Impact era). Consider investing in top talent."
        elif 'Increased Importance' in category:
            return f"{role}s gained importance under Impact Player era. Playoff teams now use {avg_impact:.1f} on average (up from {avg_pre:.1f}). Squad depth provides tactical flexibility."
        elif 'MAJOR DECLINE' in category:
            return f"{role}s became less critical (avg: {avg_impact:.1f} vs {avg_pre:.1f} previously). Teams can rely on tactical substitutions instead of squad depth in this role."
        elif 'Decreased Importance' in category:
            return f"{role}s show reduced correlation with success. Impact Player substitution reduces need for this specialization."
        elif 'Negligible' in category:
            return f"{role}s remain rare across both eras (avg: {avg_impact:.1f}). Not a key differentiator for playoff success."
        else:  # Stable
            if lift_pre > 1.0 and lift_impact > 1.0:
                return f"{role}s remain consistently valuable across both eras (avg: {avg_impact:.1f}). Core component of winning squads."
            else:
                return f"{role}s show stable presence in squads (avg: {avg_impact:.1f}), minimal impact on playoff qualification across both eras."
    
    sensitivity['Strategic_Notes'] = sensitivity.apply(strategic_note, axis=1)
    sensitivity['Abs_Lift_Change'] = sensitivity['Lift_Change'].abs()
    sensitivity = sensitivity.sort_values('Abs_Lift_Change', ascending=False)
    
    # Format lift change percentage for output (replace inf with descriptive text)
    def format_lift_pct(val):
        if val == float('inf'):
            return "New Role (∞%)"
        elif val == float('-inf'):
            return "Obsolete Role (-∞%)"
        else:
            return round(val, 2)
    
    sensitivity['Lift_Change_Pct_Formatted'] = sensitivity['Lift_Change_Pct'].apply(format_lift_pct)
    
    return sensitivity[['Role', 'Role_Name', 'Lift_Pre', 'Lift_Impact', 'Lift_Change', 'Lift_Change_Pct_Formatted',
                        'Avg_Playoff_Teams_Pre', 'Avg_Playoff_Teams_Impact', 'Avg_Count_Change',
                        'Impact_Category', 'Strategic_Notes']].rename(columns={'Lift_Change_Pct_Formatted': 'Lift_Change_Pct'})

# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("MATCH-LEVEL SQUAD COMPOSITION")
    print("Using 11-13 players per team per match")
    print("=" * 80)
    
    # 1. Load data
    try:
        df_b2b, df_match_squads, df_roles = load_data()
    except Exception as e:
        print(f" Error loading data: {e}")
        exit()
    
    # 2. Derive success labels
    df_labels = derive_success_labels(df_b2b)
    
    # 3. Parse MATCH-LEVEL squads with roles
    df_match_analysis = parse_match_squad_roles(df_match_squads, df_roles, df_labels)
    
    # 4. Split by era
    df_match_analysis['era'] = df_match_analysis['season'].apply(lambda x: 'Impact Player' if x >= IMPACT_PLAYER_YEAR else 'Pre-Impact')
    
    pre_impact = df_match_analysis[df_match_analysis['era'] == 'Pre-Impact']
    impact_era = df_match_analysis[df_match_analysis['era'] == 'Impact Player']
    role_cols = [c for c in df_match_analysis.columns if c.startswith('role_')]
    
    print(f"\nAnalyzing {len(role_cols)} Roles: {[r.replace('role_', '') for r in role_cols]}")
    print(f"\nPre-Impact Era: {len(pre_impact)} match squads ({pre_impact['is_successful'].sum()} successful)")
    print(f"Impact Era: {len(impact_era)} match squads ({impact_era['is_successful'].sum()} successful)")
    
    # 5. Analyze Pre-Impact Era
    print("\n--- Pre-Impact Era Analysis ---")
    pre_succ = pre_impact[pre_impact['is_successful'] == 1]
    pre_fail = pre_impact[pre_impact['is_successful'] == 0]
    blueprint_pre = generate_blueprint(pre_succ, pre_fail, role_cols)
    rules_pre, _ = run_apriori_analysis(pre_succ, pre_fail, role_cols, 'Pre-Impact')
    
    # 6. Analyze Impact Era
    print("\n--- Impact Era Analysis ---")
    imp_succ = impact_era[impact_era['is_successful'] == 1]
    imp_fail = impact_era[impact_era['is_successful'] == 0]
    blueprint_imp = generate_blueprint(imp_succ, imp_fail, role_cols)
    rules_imp, _ = run_apriori_analysis(imp_succ, imp_fail, role_cols, 'Impact Era')
    
    # 7. Impact Sensitivity (Delta Analysis)
    impact_sensitivity_notes = generate_impact_sensitivity_notes(blueprint_pre, blueprint_imp)
    
    # 8. Save Outputs
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    blueprint_pre.to_csv(os.path.join(OUTPUT_DIR, 'blueprint_pre_impact_MATCH_LEVEL.csv'), index=False, encoding='utf-8-sig')
    blueprint_imp.to_csv(os.path.join(OUTPUT_DIR, 'blueprint_impact_era_MATCH_LEVEL.csv'), index=False, encoding='utf-8-sig')
    impact_sensitivity_notes.to_csv(os.path.join(OUTPUT_DIR, 'impact_player_sensitivity_notes_MATCH_LEVEL.csv'), index=False, encoding='utf-8-sig')
    # generate_impact_markdown_report(impact_sensitivity_notes, os.path.join(OUTPUT_DIR, 'role_sensitivity_impact_player_MATCH_LEVEL.md'))
    
    if not rules_pre.empty:
        readable_rules = format_readable_rules(rules_pre, top_n=20)
        if not readable_rules.empty:
            readable_rules.to_csv(os.path.join(OUTPUT_DIR, 'high_lift_rules_readable_pre_impact_MATCH_LEVEL.csv'), index=False, encoding='utf-8-sig')
    
    if not rules_imp.empty:
        readable_rules_imp = format_readable_rules(rules_imp, top_n=20)
        if not readable_rules_imp.empty:
            readable_rules_imp.to_csv(os.path.join(OUTPUT_DIR, 'high_lift_rules_readable_impact_era_MATCH_LEVEL.csv'), index=False, encoding='utf-8-sig')
    
    # Save the full match-level analysis data for reference
    df_match_analysis.to_csv(os.path.join(OUTPUT_DIR, 'match_level_squad_roles.csv'), index=False, encoding='utf-8-sig')

    print(f"\n{'=' * 80}")
    print(f"Analysis Complete. Outputs saved to: {OUTPUT_DIR}")
    print(f"{'=' * 80}")
    print("\nKey Blueprint (Pre-Impact) Preview:")
    print(blueprint_pre[['Role', 'Min_Observed', 'Max_Observed', 'Observed_Range', 'Median', 'Avg_Playoff_Teams', 'Lift']].head(10))
    print("\n\nKey Blueprint (Impact Era) Preview:")
    print(blueprint_imp[['Role', 'Min_Observed', 'Max_Observed', 'Observed_Range', 'Median', 'Avg_Playoff_Teams', 'Lift']].head(10))