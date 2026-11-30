import sys
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\user\Desktop\football_transfer_roi")
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROC_DIR = PROJECT_DIR / "data" / "processed"
sys.path.append(str(PROJECT_DIR / "scripts"))
from build_dataset import norm_club

POS_CODES = ["GK", "FB", "CB", "DM", "CM", "AM", "WG", "ST"]
BIG5 = {"GB1": "EPL", "ES1": "La Liga", "L1": "Bundesliga", "IT1": "Serie A", "FR1": "Ligue 1"}

# Managers who had ALREADY won a Big-5 League or UEFA Champions League title BEFORE 2012/13
PRE_2012_CHAMP_MGRS = {
    "Sir Alex Ferguson", "Alex Ferguson", "Arsène Wenger", "José Mourinho", "Carlo Ancelotti",
    "Pep Guardiola", "Rafael Benítez", "Louis van Gaal", "Fabio Capello", "Roberto Mancini",
    "Massimiliano Allegri", "Jürgen Klopp", "Antonio Conte", "Felix Magath", "Laurent Blanc",
    "Claude Puel", "Didier Deschamps", "Jupp Heynckes", "Ottmar Hitzfeld", "Alberto Zaccheroni",
    " Marcello Lippi", "Marcello Lippi", "Sven-Göran Eriksson", "Armin Veh", "Rudi Garcia",
    "René Girard", "Christoph Daum", "Frank Rijkaard", "Bernd Schuster", "Manuel Pellegrini",
}

# Historical Big-Club Managers 2006..2011 for major contenders so 20-year trajectories have full context
HIST_MGRS_06_11 = {
    ("manchesterunited", 2006): "Alex Ferguson", ("manchesterunited", 2007): "Alex Ferguson",
    ("manchesterunited", 2008): "Alex Ferguson", ("manchesterunited", 2009): "Alex Ferguson",
    ("manchesterunited", 2010): "Alex Ferguson", ("manchesterunited", 2011): "Alex Ferguson",
    ("arsenal", 2006): "Arsène Wenger", ("arsenal", 2007): "Arsène Wenger",
    ("arsenal", 2008): "Arsène Wenger", ("arsenal", 2009): "Arsène Wenger",
    ("arsenal", 2010): "Arsène Wenger", ("arsenal", 2011): "Arsène Wenger",
    ("chelsea", 2006): "José Mourinho", ("chelsea", 2007): "Avram Grant",
    ("chelsea", 2008): "Guus Hiddink", ("chelsea", 2009): "Carlo Ancelotti",
    ("chelsea", 2010): "Carlo Ancelotti", ("chelsea", 2011): "Roberto Di Matteo",
    ("liverpool", 2006): "Rafael Benítez", ("liverpool", 2007): "Rafael Benítez",
    ("liverpool", 2008): "Rafael Benítez", ("liverpool", 2009): "Rafael Benítez",
    ("liverpool", 2010): "Kenny Dalglish", ("liverpool", 2011): "Kenny Dalglish",
    ("manchestercity", 2006): "Stuart Pearce", ("manchestercity", 2007): "Sven-Göran Eriksson",
    ("manchestercity", 2008): "Mark Hughes", ("manchestercity", 2009): "Roberto Mancini",
    ("manchestercity", 2010): "Roberto Mancini", ("manchestercity", 2011): "Roberto Mancini",
    ("realmadrid", 2006): "Fabio Capello", ("realmadrid", 2007): "Bernd Schuster",
    ("realmadrid", 2008): "Juande Ramos", ("realmadrid", 2009): "Manuel Pellegrini",
    ("realmadrid", 2010): "José Mourinho", ("realmadrid", 2011): "José Mourinho",
    ("fcbarcelona", 2006): "Frank Rijkaard", ("fcbarcelona", 2007): "Frank Rijkaard",
    ("fcbarcelona", 2008): "Pep Guardiola", ("fcbarcelona", 2009): "Pep Guardiola",
    ("fcbarcelona", 2010): "Pep Guardiola", ("fcbarcelona", 2011): "Pep Guardiola",
    ("atleticomadrid", 2006): "Javier Aguirre", ("atleticomadrid", 2007): "Javier Aguirre",
    ("atleticomadrid", 2008): "Abel Resino", ("atleticomadrid", 2009): "Quique Sánchez Flores",
    ("atleticomadrid", 2010): "Quique Sánchez Flores", ("atleticomadrid", 2011): "Diego Simeone",
    ("bayernmunchen", 2006): "Ottmar Hitzfeld", ("bayernmunchen", 2007): "Ottmar Hitzfeld",
    ("bayernmunchen", 2008): "Jürgen Klinsmann", ("bayernmunchen", 2009): "Louis van Gaal",
    ("bayernmunchen", 2010): "Louis van Gaal", ("bayernmunchen", 2011): "Jupp Heynckes",
    ("borussiadortmund", 2006): "Thomas Doll", ("borussiadortmund", 2007): "Thomas Doll",
    ("borussiadortmund", 2008): "Jürgen Klopp", ("borussiadortmund", 2009): "Jürgen Klopp",
    ("borussiadortmund", 2010): "Jürgen Klopp", ("borussiadortmund", 2011): "Jürgen Klopp",
    ("acmilan", 2006): "Carlo Ancelotti", ("acmilan", 2007): "Carlo Ancelotti",
    ("acmilan", 2008): "Carlo Ancelotti", ("acmilan", 2009): "Leonardo",
    ("acmilan", 2010): "Massimiliano Allegri", ("acmilan", 2011): "Massimiliano Allegri",
    ("intermilan", 2006): "Roberto Mancini", ("intermilan", 2007): "Roberto Mancini",
    ("intermilan", 2008): "José Mourinho", ("intermilan", 2009): "José Mourinho",
    ("intermilan", 2010): "Leonardo", ("intermilan", 2011): "Claudio Ranieri",
    ("juventusfc", 2007): "Claudio Ranieri", ("juventusfc", 2008): "Claudio Ranieri",
    ("juventusfc", 2009): "Alberto Zaccheroni", ("juventusfc", 2010): "Luigi Delneri",
    ("juventusfc", 2011): "Antonio Conte",
    ("parissaintgermain", 2006): "Paul Le Guen", ("parissaintgermain", 2007): "Paul Le Guen",
    ("parissaintgermain", 2008): "Paul Le Guen", ("parissaintgermain", 2009): "Antoine Kombouaré",
    ("parissaintgermain", 2010): "Antoine Kombouaré", ("parissaintgermain", 2011): "Carlo Ancelotti",
}

def main():
    cs = pd.read_csv(PROC_DIR / "club_seasons_20yr.csv")
    games = pd.read_csv(RAW_DIR / "games.csv.gz", low_memory=False)
    transfers = pd.read_csv(RAW_DIR / "transfers.csv.gz")
    apps = pd.read_csv(RAW_DIR / "appearances.csv.gz", usecols=["game_id", "player_id", "player_club_id", "minutes_played"])

    # 1. Save Empirical Retention Curve CSV
    g_s = games[["game_id", "season"]]
    app_s = apps.merge(g_s, on="game_id", how="inner")
    p_min = app_s.groupby(["player_id", "player_club_id", "season"])["minutes_played"].sum().reset_index()

    def s_int(s):
        if isinstance(s, str) and "/" in s and s.split("/")[0].isdigit():
            y = int(s.split("/")[0])
            return 2000 + y if y < 70 else None
        return None

    transfers["season_int"] = transfers["transfer_season"].apply(s_int)
    big5_cids = set(games[games["competition_id"].isin(BIG5.keys())]["home_club_id"].unique())
    cohort = transfers[
        (transfers["season_int"].between(2012, 2019))
        & (transfers["transfer_fee"].fillna(0) >= 5e6)
        & (transfers["to_club_id"].isin(big5_cids))
    ].drop_duplicates(subset=["player_id", "to_club_id", "season_int"]).copy()

    ret_rows = []
    model_weights = [1.00, 0.80, 0.60, 0.45, 0.30, 0.16, 0.12, 0.08]
    for yr_off in range(8):
        chk = cohort[["player_id", "to_club_id", "season_int"]].copy()
        chk["chk_season"] = chk["season_int"] + yr_off
        m = chk.merge(p_min, left_on=["player_id", "to_club_id", "chk_season"], right_on=["player_id", "player_club_id", "season"], how="left")
        ret_rows.append({
            "year_num": yr_off + 1,
            "year_label": f"{yr_off + 1}년차",
            "stay_any_pct": round((m["minutes_played"].fillna(0) > 0).mean() * 100, 1),
            "stay_regular_pct": round((m["minutes_played"].fillna(0) >= 900).mean() * 100, 1),
            "applied_weight": model_weights[yr_off],
        })
    ret_df = pd.DataFrame(ret_rows)
    ret_df.to_csv(PROC_DIR / "retention_curve.csv", index=False, encoding="utf-8-sig")

    # 2. Extract Managers (2012-2025 full match logs + 2006-2011 major club history)
    g5 = games[(games["competition_id"].isin(BIG5.keys())) & (games["season"].between(2012, 2025))].copy()
    hm = g5[["season", "date", "home_club_name", "home_club_manager_name"]].rename(columns={"home_club_name": "club_raw", "home_club_manager_name": "mgr"})
    am = g5[["season", "date", "away_club_name", "away_club_manager_name"]].rename(columns={"away_club_name": "club_raw", "away_club_manager_name": "mgr"})
    gm = pd.concat([hm, am], ignore_index=True).dropna(subset=["mgr"]).sort_values("date")
    gm["club_key"] = gm["club_raw"].apply(norm_club)

    mgr_s = gm.groupby(["season", "club_key"]).agg(
        mgr_name=("mgr", lambda s: s.value_counts().index[0]),
        n_mgrs=("mgr", "nunique"),
    ).reset_index()
    mgr_s["midseason_sack"] = (mgr_s["n_mgrs"] > 1).astype(int)

    cs = cs.merge(mgr_s[["season", "club_key", "mgr_name", "midseason_sack"]], on=["season", "club_key"], how="left")
    for idx, r in cs.iterrows():
        if pd.isna(r["mgr_name"]) and (r["club_key"], int(r["season"])) in HIST_MGRS_06_11:
            cs.at[idx, "mgr_name"] = HIST_MGRS_06_11[(r["club_key"], int(r["season"]))]
            cs.at[idx, "midseason_sack"] = 0

    # Sort chronologically per club to compute tenure & strictly no-look-ahead Proven Trophy Manager status!
    cs = cs.sort_values(["season", "club_key"]).reset_index(drop=True)
    known_champ_mgrs = set(PRE_2012_CHAMP_MGRS)
    proven_flags = []
    for season_yr, grp in cs.groupby("season", sort=True):
        for idx, r in grp.iterrows():
            mname = r["mgr_name"]
            is_prov = 1 if (isinstance(mname, str) and mname in known_champ_mgrs) else 0
            proven_flags.append((idx, is_prov))
        # After season ends, add this season's League & UCL winning managers to known_champ_mgrs for FUTURE seasons!
        winners_this_yr = grp[(grp["is_league_champ"] == 1) | (grp["ucl_score"] == 6)]["mgr_name"].dropna().unique()
        known_champ_mgrs.update(winners_this_yr)

    for idx, val in proven_flags:
        cs.at[idx, "is_proven_mgr"] = val

    cs = cs.sort_values(["club_key", "season"]).reset_index(drop=True)
    tenures, new_mgr_flags = [], []
    prev_ck, prev_m, prev_yr, cur_t = None, None, None, 0
    for _, r in cs.iterrows():
        mname = r["mgr_name"]
        if pd.isna(mname):
            tenures.append(np.nan)
            new_mgr_flags.append(np.nan)
            prev_ck, prev_m, prev_yr, cur_t = r["club_key"], None, r["season"], 0
            continue
        if r["club_key"] == prev_ck and mname == prev_m and (r["season"] - prev_yr == 1):
            cur_t += 1
            is_new = 0
        else:
            cur_t = 1
            is_new = 1 if (r["club_key"] == prev_ck and (r["season"] - prev_yr == 1) and prev_m is not None) else 0
        tenures.append(cur_t)
        new_mgr_flags.append(is_new)
        prev_ck, prev_m, prev_yr = r["club_key"], mname, r["season"]

    cs["mgr_tenure"] = tenures
    cs["mgr_new_appoint"] = new_mgr_flags

    # 3. Standardize GF, GA, GD to 38-match season
    cs["gf_38"] = cs["gf"] / cs["matches"] * 38.0
    cs["ga_38"] = cs["ga"] / cs["matches"] * 38.0
    cs["gd_38"] = cs["gf_38"] - cs["ga_38"]

    # League offensive & defensive rank in season (for Weakest-Link vs Redundant Luxury control)
    cs["gf_rank"] = cs.groupby(["season", "league"])["gf_38"].rank(ascending=False)
    cs["ga_rank"] = cs.groupby(["season", "league"])["ga_38"].rank(ascending=True)

    # 4. Build Exact Multi-Horizon Metrics per Club:
    #    - Horizon A (1~2Y Short-Term): Input = t + t-1 spend; Baseline = t-2 (or t-1 if 2nd yr)
    #    - Horizon B (3~5Y Mid-Term Retention-Weighted): Input = 1.0*t + 0.8*(t-1) + 0.6*(t-2) + 0.45*(t-3); Baseline = avg(t-4, t-5) or t-4
    #    - Horizon C (6Y+ Long-Term Regime): Input = 6Y sum (t..t-5); Baseline = t-6
    grp = cs.groupby("club_key")

    def consec_lag(series, k):
        s_shift = grp["season"].shift(k)
        val_shift = grp[series].shift(k)
        return np.where((cs["season"] - s_shift) == k, val_shift, np.nan)

    # Pre-extract lags 0..6 for spend (real & nominal) and outcomes
    for kind in ["real", "spend"]:
        for c in POS_CODES:
            col0 = f"{kind}_1y_{c}"
            l0 = cs[col0].values
            l1 = np.nan_to_num(consec_lag(col0, 1), nan=0.0)
            l2 = np.nan_to_num(consec_lag(col0, 2), nan=0.0)
            l3 = np.nan_to_num(consec_lag(col0, 3), nan=0.0)
            l4 = np.nan_to_num(consec_lag(col0, 4), nan=0.0)
            l5 = np.nan_to_num(consec_lag(col0, 5), nan=0.0)

            # Validity masks (club stayed in top-flight across window)
            ok_1_2y = ~np.isnan(consec_lag("pts_38", 1))
            ok_3_5y = ~np.isnan(consec_lag("pts_38", 3))
            ok_6y = ~np.isnan(consec_lag("pts_38", 5))

            cs[f"{kind}_h12_{c}"] = np.where(ok_1_2y, l0 + l1, np.nan)
            cs[f"{kind}_h35_{c}"] = np.where(ok_3_5y, 1.00*l0 + 0.80*l1 + 0.60*l2 + 0.45*l3 + 0.30*l4, np.nan)
            cs[f"{kind}_h6p_{c}"] = np.where(ok_6y, l0 + l1 + l2 + l3 + l4 + l5, np.nan)

        for hz in ["h12", "h35", "h6p"]:
            cs[f"{kind}_{hz}_total"] = cs[[f"{kind}_{hz}_{c}" for c in POS_CODES]].sum(axis=1, min_count=8)

    # Baselines & Deltas for each horizon!
    # Horizon 1~2Y: Baseline = t-2 if available in top-flight, else t-1
    b12_pts = np.where(~np.isnan(consec_lag("pts_38", 2)), consec_lag("pts_38", 2), consec_lag("pts_38", 1))
    b12_rk = np.where(~np.isnan(consec_lag("rank", 2)), consec_lag("rank", 2), consec_lag("rank", 1))
    b12_gf = np.where(~np.isnan(consec_lag("gf_38", 2)), consec_lag("gf_38", 2), consec_lag("gf_38", 1))
    b12_ga = np.where(~np.isnan(consec_lag("ga_38", 2)), consec_lag("ga_38", 2), consec_lag("ga_38", 1))
    b12_ucl = np.where(~np.isnan(consec_lag("ucl_score", 2)), consec_lag("ucl_score", 2), consec_lag("ucl_score", 1))
    b12_gfrank = np.where(~np.isnan(consec_lag("gf_rank", 1)), consec_lag("gf_rank", 1), np.nan)
    b12_garank = np.where(~np.isnan(consec_lag("ga_rank", 1)), consec_lag("ga_rank", 1), np.nan)

    cs["base_h12_pts"] = b12_pts
    cs["base_h12_rank"] = b12_rk
    cs["delta_h12_pts"] = cs["pts_38"] - b12_pts
    cs["delta_h12_gf"] = cs["gf_38"] - b12_gf
    cs["delta_h12_ga"] = cs["ga_38"] - b12_ga
    cs["base_h12_ucl"] = b12_ucl
    cs["prev_gf_rank"] = b12_gfrank
    cs["prev_ga_rank"] = b12_garank

    # Horizon 3~5Y: Baseline = average of t-4 and t-5 (fallback to t-4 or t-3 if 4th yr)
    p4, p5, p3 = consec_lag("pts_38", 4), consec_lag("pts_38", 5), consec_lag("pts_38", 3)
    rk4, rk5, rk3 = consec_lag("rank", 4), consec_lag("rank", 5), consec_lag("rank", 3)
    gf4, gf5, gf3 = consec_lag("gf_38", 4), consec_lag("gf_38", 5), consec_lag("gf_38", 3)
    ga4, ga5, ga3 = consec_lag("ga_38", 4), consec_lag("ga_38", 5), consec_lag("ga_38", 3)
    u4, u3 = consec_lag("ucl_score", 4), consec_lag("ucl_score", 3)

    b35_pts = np.where(~np.isnan(p4) & ~np.isnan(p5), 0.5*(p4 + p5), np.where(~np.isnan(p4), p4, p3))
    b35_rk = np.where(~np.isnan(rk4) & ~np.isnan(rk5), 0.5*(rk4 + rk5), np.where(~np.isnan(rk4), rk4, rk3))
    b35_gf = np.where(~np.isnan(gf4) & ~np.isnan(gf5), 0.5*(gf4 + gf5), np.where(~np.isnan(gf4), gf4, gf3))
    b35_ga = np.where(~np.isnan(ga4) & ~np.isnan(ga5), 0.5*(ga4 + ga5), np.where(~np.isnan(ga4), ga4, ga3))
    b35_ucl = np.where(~np.isnan(u4), u4, u3)

    cs["base_h35_pts"] = b35_pts
    cs["base_h35_rank"] = b35_rk
    cs["delta_h35_pts"] = cs["pts_38"] - b35_pts
    cs["delta_h35_gf"] = cs["gf_38"] - b35_gf
    cs["delta_h35_ga"] = cs["ga_38"] - b35_ga
    cs["base_h35_ucl"] = b35_ucl

    # Horizon 6Y+: Baseline = t-6 (fallback t-5)
    p6 = consec_lag("pts_38", 6)
    rk6, rk5_f = consec_lag("rank", 6), consec_lag("rank", 5)
    gf6 = consec_lag("gf_38", 6)
    ga6 = consec_lag("ga_38", 6)
    u6 = consec_lag("ucl_score", 6)

    b6p_pts = np.where(~np.isnan(p6), p6, p5)
    b6p_rk = np.where(~np.isnan(rk6), rk6, rk5_f)
    b6p_gf = np.where(~np.isnan(gf6), gf6, gf5)
    b6p_ga = np.where(~np.isnan(ga6), ga6, ga5)
    b6p_ucl = np.where(~np.isnan(u6), u6, consec_lag("ucl_score", 5))

    cs["base_h6p_pts"] = b6p_pts
    cs["base_h6p_rank"] = b6p_rk
    cs["delta_h6p_pts"] = cs["pts_38"] - b6p_pts
    cs["delta_h6p_gf"] = cs["gf_38"] - b6p_gf
    cs["delta_h6p_ga"] = cs["ga_38"] - b6p_ga
    cs["base_h6p_ucl"] = b6p_ucl

    cs.to_csv(PROC_DIR / "club_seasons_v2.csv", index=False, encoding="utf-8-sig")
    print(f"[SAVED] club_seasons_v2.csv ({len(cs):,} rows, {len(cs.columns)} cols)")
    print("Valid rows per horizon -> h12:", cs["delta_h12_pts"].notna().sum(), "| h35:", cs["delta_h35_pts"].notna().sum(), "| h6p:", cs["delta_h6p_pts"].notna().sum())
    print("Proven Trophy Managers sample count:", (cs["is_proven_mgr"] == 1).sum(), "| Tenure >= 5Y count:", (cs["mgr_tenure"] >= 5).sum())

if __name__ == "__main__":
    main()
