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

BASE_DIR           = 'US_2.10B' 
BALL_BY_BALL_PATH  = os.path.join(BASE_DIR, 'IPL_B2B_Clean.csv')
MATCH_SQUADS_PATH  = os.path.join(BASE_DIR, 'match_team_players_2008_2025.csv')
PRIMARY_ROLES_PATH = os.path.join(BASE_DIR, 'player_season_primary_role_simple.xlsx')
OUTPUT_DIR         = os.path.join(BASE_DIR, 'outputs')

MIN_SUPPORT        = 0.20
MIN_CONFIDENCE     = 0.70
IMPACT_PLAYER_YEAR = 2023
PLAYOFF_STAGES     = ['Qualifier 1', 'Qualifier 2', 'Eliminator', 'Semi Final', 'Final']
ROLE_MAX           = 4   # max realistic count of any single role in a squad

ROLE_NAMES = {
    'BAT_PP':   'Powerplay Batsman',
    'BAT_MO':   'Middle Order Batsman',
    'BAT_FN':   'Finisher',
    'BAT_AN':   'Anchor Batsman',
    'BOWL_PP':  'Powerplay Bowler',
    'BOWL_MO':  'Middle Overs Bowler',
    'BOWL_DTH': 'Death Bowler',
    'AR_BT':    'All-Rounder (Batting)',
    'AR_B':     'All-Rounder (Bowling)',
    'AR_G':     'All-Rounder (Genuine)'
}

# =============================================================================
# DATA LOADING
# =============================================================================

def load_data():
    print(f"Loading data from: {BASE_DIR}")
    for path in [BALL_BY_BALL_PATH, MATCH_SQUADS_PATH, PRIMARY_ROLES_PATH]:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

    df_b2b = pd.read_csv(
        BALL_BY_BALL_PATH,
        engine='python',
        on_bad_lines='skip',
        encoding='utf-8',
        encoding_errors='replace'
    )
    df_match_squads = pd.read_csv(MATCH_SQUADS_PATH)

    ext = os.path.splitext(PRIMARY_ROLES_PATH)[1].lower()
    if ext == '.csv':
        df_roles = pd.read_csv(PRIMARY_ROLES_PATH)
    elif ext in ('.xlsx', '.xls'):
        df_roles = pd.read_excel(PRIMARY_ROLES_PATH)
    else:
        raise ValueError(f"Unsupported roles file format: '{ext}'")

    print(f"  - Ball-by-ball rows : {len(df_b2b):,}")
    print(f"  - Match-squad rows  : {len(df_match_squads):,}")
    print(f"  - Roles rows        : {len(df_roles):,}")
    return df_b2b, df_match_squads, df_roles


# =============================================================================
# SUCCESS LABELS
# =============================================================================

def derive_success_labels(df_b2b):
    print("\nDeriving success labels (Playoff Qualification)...")
    meta = df_b2b[
        ['match_id', 'season', 'date', 'batting_team',
         'batting_team_id', 'match_won_by_team_id', 'stage']
    ].drop_duplicates()

    playoff_map = (
        meta[meta['stage'].isin(PLAYOFF_STAGES)]
        .groupby(['season', 'batting_team']).size()
        .reset_index(name='playoff_games')
    )
    teams = (
        meta.groupby(['season', 'batting_team']).size()
        .reset_index(name='matches_played')
    )
    teams = teams.merge(playoff_map, on=['season', 'batting_team'], how='left')
    teams['is_successful'] = teams['playoff_games'].notna().astype(int)
    teams = teams.rename(columns={'batting_team': 'team_name'})

    print(f"  - Team-seasons   : {len(teams)}")
    print(f"  - Successful     : {teams['is_successful'].sum()}")
    print(f"  - Success rate   : {teams['is_successful'].mean():.1%}")
    return teams[['season', 'team_name', 'is_successful', 'matches_played']]


# =============================================================================
# SQUAD PARSING
# =============================================================================

def parse_match_squad_roles(df_match_squads, df_roles, df_labels):
    print("\n*** Parsing match-level squad compositions ***")

    df_roles['player_name'] = df_roles['player_name'].astype(str).str.strip()
    role_lookup     = df_roles.set_index(['season', 'player_name'])['primary_role'].to_dict()
    success_lookup  = df_labels.set_index(['season', 'team_name'])['is_successful'].to_dict()
    df_match_squads['player'] = df_match_squads['player'].astype(str).str.strip()
    DISCARD = {'Unknown', 'Low_Sample', 'Low Sample', 'Other', 'OTHER'}

    records = []
    for (match_id, season, team), grp in df_match_squads.groupby(
            ['match_id', 'season', 'team']):
        players = grp['player'].unique()
        role_counts = {}
        discarded = 0
        for player in players:
            role = str(role_lookup.get((season, player), 'Unknown')).replace(' ', '_')
            if role in DISCARD:
                discarded += 1
                continue
            role_counts[role] = role_counts.get(role, 0) + 1

        rec = {
            'match_id':          match_id,
            'season':            season,
            'team_name':         team,
            'squad_size':        len(players),
            'discarded_players': discarded,
            'is_successful':     success_lookup.get((season, team), 0)
        }
        for role, cnt in role_counts.items():
            rec[f'role_{role}'] = cnt
        records.append(rec)

    df = pd.DataFrame(records).fillna(0)
    role_cols = [c for c in df.columns if c.startswith('role_')]

    # ── Diagnostic ────────────────────────────────────────────────────────────
    print(f"\n  Role columns found ({len(role_cols)}):")
    for col in sorted(role_cols):
        code = col.replace('role_', '')
        print(f"    {col:22s}  avg={df[col].mean():.2f}  max={int(df[col].max())}  "
              f"{'[KNOWN]' if code in ROLE_NAMES else '[NOT IN ROLE_NAMES - check spelling]'}")

    print(f"\n  ROLE_NAMES keys missing from data:")
    any_missing = False
    for code in ROLE_NAMES:
        if f'role_{code}' not in df.columns:
            print(f"    WARNING: role_{code} not found. "
                  f"Check spelling in your roles CSV for '{ROLE_NAMES[code]}'.")
            any_missing = True
    if not any_missing:
        print("    None — all expected roles present.")

    # ── Cap ───────────────────────────────────────────────────────────────────
    print(f"\n  Role cap (max={ROLE_MAX}):")
    any_capped = False
    for col in role_cols:
        over = int((df[col] > ROLE_MAX).sum())
        if over > 0:
            any_capped = True
            print(f"    WARNING: {col:22s} {over:4d} rows ({100*over/len(df):.1f}%) "
                  f"had count > {ROLE_MAX} — capped. "
                  f"Likely mis-classification in source data.")
        df[col] = df[col].clip(upper=ROLE_MAX)
    if not any_capped:
        print("    All role counts within expected range.")

    total = int(df['squad_size'].sum())
    disc  = int(df['discarded_players'].sum())
    print(f"\n  Squads : {len(df):,}  |  Players : {total:,}  |  "
          f"Discarded : {disc:,} ({100*disc/max(total,1):.1f}%)")
    return df


# =============================================================================
# BLUEPRINT
# =============================================================================

def generate_blueprint(success_df, fail_df, role_cols):
    rows = []
    for col in role_cols:
        role   = col.replace('role_', '')
        s      = success_df[col]
        f      = fail_df[col]
        mean_s = s.mean()
        mean_f = f.mean()

        if mean_s == 0 and mean_f == 0:
            continue   # role absent from data — skip

        p25  = s.quantile(0.25)
        p75  = s.quantile(0.75)
        std  = s.std()
        lift = round(mean_s / (mean_f + 0.01), 2)
        sens = 'High' if std > 1.2 else ('Medium' if std > 0.8 else 'Low')

        rows.append({
            'Role':                    role,
            'Min':                     int(s.min()),
            'Preferred_Range':         f"{int(p25)} - {int(p75)}",
            'Avg_in_Playoff_Teams':    round(mean_s, 2),
            'Avg_in_NonPlayoff_Teams': round(mean_f, 2),
            'Lift':                    lift,
            'Depth_Sensitivity':       sens
        })

    return pd.DataFrame(rows).sort_values('Lift', ascending=False).reset_index(drop=True)


# =============================================================================
# ASSOCIATION RULE MINING
# =============================================================================

def _role_code(item):
    return re.match(r'^(.+)_>=\d+$', item).group(1)

def _threshold(item):
    return int(re.search(r'>=(\d+)$', item).group(1))


def create_cumulative_transactions(df, role_cols):
    transactions = []
    for _, row in df.iterrows():
        t = []
        for col in role_cols:
            code  = col.replace('role_', '')
            count = int(row[col])
            for i in range(1, count + 1):
                t.append(f"{code}_>={i}")
        transactions.append(t)
    return transactions


def clean_rules(rules_df):
    """
    Five-pass cleaning pipeline:
    1. Symmetric dedup       — {A}->B and {B}->A  =>  keep highest lift
    2. Partial-tautology     — strip consequent items already implied by antecedent
    3. Consequent-superset   — if A->B and A->B+C exist, keep only A->B
    4. Antecedent-superset   — if A->C and A+B->C exist (with lower/equal lift), keep A->C
    5. Multi-role filter     — rule must span at least 2 distinct role codes
    """
    if rules_df.empty:
        return rules_df

    df = rules_df.copy()

    # Pass 1
    df['_cstr'] = df.apply(
        lambda r: str(sorted(frozenset(r['antecedents']) | frozenset(r['consequents']))),
        axis=1
    )
    df = (df.sort_values('lift', ascending=False)
            .groupby('_cstr', sort=False).first()
            .reset_index(drop=True))
    print(f"    Pass 1 symmetric dedup         : {len(df)} rules")

    # Pass 2 — strip implied consequent items
    def strip_implied(row):
        ante_max = {}
        for item in row['antecedents']:
            rc = _role_code(item)
            ante_max[rc] = max(ante_max.get(rc, 0), _threshold(item))
        return frozenset(
            item for item in row['consequents']
            if not (
                _role_code(item) in ante_max and
                _threshold(item) <= ante_max[_role_code(item)]
            )
        )

    df['consequents'] = df.apply(strip_implied, axis=1)
    before = len(df)
    df = df[df['consequents'].apply(len) > 0].copy()
    print(f"    Pass 2 partial-tautology strip : {len(df)} rules  "
          f"({before - len(df)} fully implied)")

    df['antecedents_str'] = df['antecedents'].apply(lambda x: ', '.join(sorted(x)))
    df['consequents_str'] = df['consequents'].apply(lambda x: ', '.join(sorted(x)))

    # Pass 3 — consequent superset
    # Use boolean mask on positional index to avoid KeyError after reset_index
    rows = df.to_dict('records')
    keep = [True] * len(rows)
    for i in range(len(rows)):
        if not keep[i]: continue
        for j in range(len(rows)):
            if not keep[j] or i == j: continue
            if (rows[j]['antecedents'] == rows[i]['antecedents'] and
                    rows[j]['consequents'] < rows[i]['consequents']):
                keep[i] = False; break
    df = df.iloc[[i for i, k in enumerate(keep) if k]].reset_index(drop=True)
    print(f"    Pass 3 consequent-superset     : {len(df)} rules")

    # Pass 4 — antecedent superset
    rows = df.to_dict('records')
    keep = [True] * len(rows)
    for i in range(len(rows)):
        if not keep[i]: continue
        for j in range(len(rows)):
            if not keep[j] or i == j: continue
            if (rows[j]['consequents'] == rows[i]['consequents'] and
                    rows[j]['antecedents'] < rows[i]['antecedents'] and
                    rows[j]['lift'] >= rows[i]['lift']):
                keep[i] = False; break
    df = df.iloc[[i for i, k in enumerate(keep) if k]].reset_index(drop=True)
    print(f"    Pass 4 antecedent-superset     : {len(df)} rules")

    # Pass 5 — multi-role
    def multi_role(row):
        return len(
            {_role_code(x) for x in row['antecedents']} |
            {_role_code(x) for x in row['consequents']}
        ) >= 2

    before = len(df)
    df = df[df.apply(multi_role, axis=1)].reset_index(drop=True)
    print(f"    Pass 5 multi-role filter       : {len(df)} rules  "
          f"({before - len(df)} single-role dropped)")

    return df.sort_values('lift', ascending=False).reset_index(drop=True)


def run_apriori_analysis(success_df, fail_df, role_cols, suffix=''):
    print(f"\n  Running Apriori ({suffix})...")

    ts = create_cumulative_transactions(success_df, role_cols)
    tf = create_cumulative_transactions(fail_df,    role_cols)

    te = TransactionEncoder()
    te.fit(ts + tf)
    enc_s = pd.DataFrame(te.transform(ts), columns=te.columns_)
    enc_f = pd.DataFrame(te.transform(tf), columns=te.columns_)

    freq_s = apriori(enc_s, min_support=MIN_SUPPORT, use_colnames=True, max_len=4)
    freq_f = apriori(enc_f, min_support=0.10,        use_colnames=True, max_len=4)

    if freq_s.empty:
        print("    No frequent itemsets found.")
        return pd.DataFrame(), pd.DataFrame()

    comparison = (
        freq_s.merge(freq_f, on='itemsets', how='left', suffixes=('_success', '_fail'))
        .fillna(0)
        .rename(columns={'support_success': 'support_in_success',
                         'support_fail':    'support_in_fail'})
    )
    comparison['itemset_enrichment'] = (
        comparison['support_in_success'] / (comparison['support_in_fail'] + 0.01)
    )

    rules = association_rules(freq_s, metric='confidence', min_threshold=MIN_CONFIDENCE)
    if rules.empty:
        print("    No rules met the confidence threshold.")
        return pd.DataFrame(), comparison

    rules['antecedents_str'] = rules['antecedents'].apply(lambda x: ', '.join(sorted(x)))
    rules['consequents_str'] = rules['consequents'].apply(lambda x: ', '.join(sorted(x)))

    print(f"    Raw rules before cleaning : {len(rules)}")
    rules = clean_rules(rules)
    return rules, comparison


# =============================================================================
# READABLE RULES
# =============================================================================

def format_readable_rules(rules_df, top_n=20):
    if rules_df.empty:
        return pd.DataFrame()

    def humanise(item):
        m = re.match(r'^(.+)_>=(\d+)$', item.strip())
        if not m: return item
        code, n = m.group(1), int(m.group(2))
        name = ROLE_NAMES.get(code, code)
        if n > 1 and not name.endswith('s'):
            name += 's'
        return f"{n}+ {name}"

    out = []
    for _, row in rules_df.sort_values('lift', ascending=False).head(top_n).iterrows():
        ante = [humanise(x) for x in sorted(row['antecedents'])]
        cons = [humanise(x) for x in sorted(row['consequents'])]
        lv   = row['lift']
        out.append({
            'Rule_Description':     f"{' AND '.join(ante)} -> {' AND '.join(cons)}",
            'Support_%':            f"{row['support']*100:.1f}%",
            'Confidence_%':         f"{row['confidence']*100:.1f}%",
            'Lift_Score (Apriori)': round(lv, 3),
            'Interpretation': (
                'Very strong positive signal' if lv >= 2.0 else
                'Strong positive signal'      if lv >= 1.5 else
                'Moderate positive signal'    if lv >= 1.2 else
                'Weak positive signal'
            )
        })
    return pd.DataFrame(out)


# =============================================================================
# IMPACT PLAYER SENSITIVITY
# =============================================================================

def generate_impact_sensitivity_notes(bp_pre, bp_imp):
    print("\nGenerating Impact Player Sensitivity Notes...")

    s = bp_imp.merge(bp_pre, on='Role', suffixes=('_Impact', '_Pre'))
    s.rename(columns={'Lift_Impact': 'Enrichment_Impact',
                       'Lift_Pre':   'Enrichment_Pre'}, inplace=True)

    s['Enrichment_Change'] = s['Enrichment_Impact'] - s['Enrichment_Pre']
    s['Avg_Count_Change']  = (s['Avg_in_Playoff_Teams_Impact'] -
                               s['Avg_in_Playoff_Teams_Pre'])

    def safe_pct(row):
        if row['Enrichment_Pre'] == 0:
            return np.nan if row['Enrichment_Impact'] == 0 else np.inf
        return ((row['Enrichment_Impact'] / row['Enrichment_Pre']) - 1) * 100

    s['Enrichment_Change_Pct'] = s.apply(safe_pct, axis=1)
    s['Role_Name'] = s['Role'].map(ROLE_NAMES).fillna(s['Role'])

    def categorize(row):
        ep, ei = row['Enrichment_Pre'], row['Enrichment_Impact']
        ec, pct = row['Enrichment_Change'], row['Enrichment_Change_Pct']
        if ep < 0.5 and ei < 0.5:
            return 'Negligible (Rare Role)'
        valid_pct = pd.notna(pct) and not np.isinf(pct)
        if ec > 0.3  or (valid_pct and pct >  20): return 'MAJOR BENEFICIARY'
        if ec > 0.1  or (valid_pct and pct >  10): return 'Increased Importance'
        if ec < -0.3 or (valid_pct and pct < -20): return 'MAJOR DECLINE'
        if ec < -0.1 or (valid_pct and pct < -10): return 'Decreased Importance'
        return 'Stable'

    def note(row):
        rn, cat = row['Role_Name'], row['Impact_Category']
        ep, ei  = row['Enrichment_Pre'], row['Enrichment_Impact']
        if 'MAJOR BENEFICIARY' in cat:
            return (f"Impact Player rule significantly increased value of {rn}s. "
                    "Successful teams now prioritise this role. Invest in top talent.")
        if 'Increased Importance' in cat:
            return f"{rn}s gained importance. Squad depth provides tactical flexibility."
        if 'MAJOR DECLINE' in cat:
            return f"{rn}s became less critical. Teams use tactical substitutions instead."
        if 'Decreased Importance' in cat:
            return f"{rn}s show reduced correlation with success."
        if 'Negligible' in cat:
            return f"{rn}s remain rare across both eras. Not a key differentiator."
        if ep > 1.0 and ei > 1.0:
            return f"{rn}s remain consistently valuable. Core component of winning squads."
        return f"{rn}s show stable, minimal impact across both eras."

    s['Impact_Category']       = s.apply(categorize, axis=1)
    s['Strategic_Notes']       = s.apply(note, axis=1)
    s['Abs_Enrichment_Change'] = s['Enrichment_Change'].abs()
    s = s.sort_values('Abs_Enrichment_Change', ascending=False)

    return s[[
        'Role', 'Role_Name',
        'Enrichment_Pre', 'Enrichment_Impact',
        'Enrichment_Change', 'Enrichment_Change_Pct',
        'Avg_in_Playoff_Teams_Pre', 'Avg_in_Playoff_Teams_Impact', 'Avg_Count_Change',
        'Impact_Category', 'Strategic_Notes'
    ]]


# =============================================================================
# MARKDOWN REPORT
# =============================================================================

def generate_impact_markdown_report(sensitivity_df, output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Impact Player Sensitivity Analysis\n\n")
        f.write("Analyses how role importance changed after the Impact Player rule (2023+).\n\n")
        f.write("**Level**: Match-level squads (11-13 players per team per match)\n\n")
        f.write("## Key Findings\n\n")

        for filt, heading in [
            ('BENEFICIARY', '### Major Beneficiaries\n\n'),
            ('DECLINE',     '### Major Declines\n\n'),
        ]:
            sub = sensitivity_df[sensitivity_df['Impact_Category'].str.contains(filt, na=False)]
            if not sub.empty:
                f.write(heading)
                for _, row in sub.iterrows():
                    pct = row['Enrichment_Change_Pct']
                    ps  = f"{pct:.1f}%" if pd.notna(pct) and not np.isinf(pct) else "N/A"
                    f.write(f"- **{row['Role_Name']}**\n")
                    f.write(f"  - Change: {row['Enrichment_Change']:.2f} ({ps})\n")
                    f.write(f"  - {row['Strategic_Notes']}\n\n")

        stable = sensitivity_df[
            (sensitivity_df['Impact_Category'] == 'Stable') &
            (sensitivity_df['Enrichment_Pre'] > 1.0)
        ]
        if not stable.empty:
            f.write("### Stable Core\n\n")
            for _, row in stable.iterrows():
                f.write(f"- **{row['Role_Name']}**: {row['Strategic_Notes']}\n")

        f.write("\n## Recommendations\n\n")
        f.write("1. Prioritise Major Beneficiaries\n")
        f.write("2. Build squad depth in tactically flexible roles\n")
        f.write("3. Reduce budget on declining roles\n")
        f.write("4. Protect stable, high-enrichment core roles\n")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    print('=' * 80)
    print('MATCH-LEVEL SQUAD COMPOSITION ANALYSIS')
    print('=' * 80)

    try:
        df_b2b, df_match_squads, df_roles = load_data()
    except Exception as e:
        print(f"Error loading data: {e}")
        raise

    df_labels = derive_success_labels(df_b2b)
    df_match  = parse_match_squad_roles(df_match_squads, df_roles, df_labels)

    df_match['era'] = df_match['season'].apply(
        lambda x: 'Impact Player' if x >= IMPACT_PLAYER_YEAR else 'Pre-Impact'
    )
    pre    = df_match[df_match['era'] == 'Pre-Impact']
    impact = df_match[df_match['era'] == 'Impact Player']
    rcols  = [c for c in df_match.columns if c.startswith('role_')]

    print(f"\nPre-Impact : {len(pre):,} squads ({int(pre['is_successful'].sum())} successful)")
    print(f"Impact Era : {len(impact):,} squads ({int(impact['is_successful'].sum())} successful)")

    print("\n--- Pre-Impact Era ---")
    pre_s = pre[pre['is_successful'] == 1]
    pre_f = pre[pre['is_successful'] == 0]
    bp_pre    = generate_blueprint(pre_s, pre_f, rcols)
    rules_pre, cmp_pre = run_apriori_analysis(pre_s, pre_f, rcols, 'Pre-Impact')

    print("\n--- Impact Era ---")
    imp_s = impact[impact['is_successful'] == 1]
    imp_f = impact[impact['is_successful'] == 0]
    bp_imp    = generate_blueprint(imp_s, imp_f, rcols)
    rules_imp, cmp_imp = run_apriori_analysis(imp_s, imp_f, rcols, 'Impact Era')

    sensitivity = generate_impact_sensitivity_notes(bp_pre, bp_imp)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    bp_pre.to_csv(os.path.join(OUTPUT_DIR, 'blueprint_pre_impact_MATCH_LEVEL.csv'),   index=False)
    bp_imp.to_csv(os.path.join(OUTPUT_DIR, 'blueprint_impact_era_MATCH_LEVEL.csv'),   index=False)
    sensitivity.to_csv(
        os.path.join(OUTPUT_DIR, 'impact_player_sensitivity_notes_MATCH_LEVEL.csv'),  index=False)
    generate_impact_markdown_report(
        sensitivity,
        os.path.join(OUTPUT_DIR, 'role_sensitivity_impact_player_MATCH_LEVEL.md'))

    if not rules_pre.empty:
        rr = format_readable_rules(rules_pre, top_n=20)
        if not rr.empty:
            rr.to_csv(os.path.join(OUTPUT_DIR,
                'high_lift_rules_readable_pre_impact_MATCH_LEVEL.csv'), index=False)

    if not rules_imp.empty:
        rr = format_readable_rules(rules_imp, top_n=20)
        if not rr.empty:
            rr.to_csv(os.path.join(OUTPUT_DIR,
                'high_lift_rules_readable_impact_era_MATCH_LEVEL.csv'), index=False)

    if not cmp_pre.empty:
        cmp_pre.to_csv(os.path.join(OUTPUT_DIR, 'itemset_enrichment_pre_impact.csv'),  index=False)
    if not cmp_imp.empty:
        cmp_imp.to_csv(os.path.join(OUTPUT_DIR, 'itemset_enrichment_impact_era.csv'), index=False)

    df_match.to_csv(os.path.join(OUTPUT_DIR, 'match_level_squad_roles.csv'), index=False)

    print(f"\n{'='*80}")
    print(f"Done. Outputs saved to: {OUTPUT_DIR}")
    print(f"{'='*80}")

    print("\nBlueprint (Pre-Impact):")
    print(bp_pre.to_string(index=False))
    print("\nBlueprint (Impact Era):")
    print(bp_imp.to_string(index=False))
    print("\nImpact Sensitivity (top 5):")
    print(sensitivity[[
        'Role_Name', 'Enrichment_Pre', 'Enrichment_Impact',
        'Enrichment_Change', 'Enrichment_Change_Pct', 'Impact_Category'
    ]].head(5).to_string(index=False))