import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="포지션별 스쿼드 투자와 성적 향상 기여도 분석",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
html, body, [class*="css"] {
    font-family: 'Pretendard', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
}
.block-container {
    padding-top: 1.0rem;
    padding-bottom: 1.4rem;
}
.meta-chip {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 6px;
    font-size: 0.76rem;
    font-weight: 600;
    background-color: #1e293b;
    color: #93c5fd;
    border: 1px solid #334155;
    margin-right: 6px;
    margin-bottom: 4px;
}
.kpi-card {
    background: linear-gradient(145deg, #131c31 0%, #0f172a 100%);
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 13px 16px;
    min-height: 118px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    word-break: keep-all;
    overflow-wrap: break-word;
}
.kpi-label {
    font-size: 0.82rem;
    font-weight: 600;
    color: #cbd5e1;
    margin-bottom: 4px;
    line-height: 1.3;
}
.kpi-val {
    font-size: 1.50rem;
    font-weight: 800;
    color: #f8fafc;
    line-height: 1.25;
    margin-bottom: 7px;
}
.kpi-sub {
    display: inline-block;
    font-size: 0.79rem;
    font-weight: 600;
    line-height: 1.38;
    padding: 4px 9px;
    border-radius: 8px;
}
.sub-neutral { background: rgba(51, 65, 85, 0.55); color: #cbd5e1; }
.sub-good    { background: rgba(16, 185, 129, 0.18); color: #34d399; }
.sub-mgr     { background: rgba(56, 189, 248, 0.18); color: #38bdf8; }
.sub-warn    { background: rgba(244, 63, 94, 0.18); color: #fb7185; }
.chart-hdr {
    font-size: 1.02rem;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 0.35rem;
    margin-bottom: 0.1rem;
}
.chart-sub {
    font-size: 0.80rem;
    color: #94a3b8;
    margin-top: 0;
    margin-bottom: 0.35rem;
}
</style>
""", unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parent
PROC_DIR = BASE_DIR / "data" / "processed"

POS_ORDER = ["GK", "FB", "CB", "DM", "CM", "AM", "WG", "ST"]
POS_META = {
    "GK": {"name": "골키퍼 (GK)", "axis": "GK<br>골키퍼", "line": "수비·GK"},
    "FB": {"name": "좌우 풀백 (FB)", "axis": "FB<br>풀백", "line": "수비·GK"},
    "CB": {"name": "센터백 (CB)", "axis": "CB<br>센터백", "line": "수비·GK"},
    "DM": {"name": "수비형 MF (DM)", "axis": "DM<br>수미", "line": "중원"},
    "CM": {"name": "중앙 MF (CM)", "axis": "CM<br>중미", "line": "중원"},
    "AM": {"name": "공격형 MF (AM)", "axis": "AM<br>공미", "line": "중원"},
    "WG": {"name": "좌우 윙어 (WG)", "axis": "WG<br>윙어", "line": "공격"},
    "ST": {"name": "스트라이커 (ST)", "axis": "ST<br>스트라이커", "line": "공격"},
    "MGR": {"name": "감독 (MGR)", "axis": "MGR<br>감독", "line": "감독·전술"},
}

PITCH_SLOTS = [
    ("GK", "GK", 42, 9),
    ("FB", "LB", 12, 27),
    ("CB", "LCB", 31, 24),
    ("CB", "RCB", 53, 24),
    ("FB", "RB", 72, 27),
    ("DM", "LDM", 29, 44),
    ("CM", "RCM", 55, 45),
    ("WG", "LW", 13, 67),
    ("AM", "CAM", 42, 65),
    ("WG", "RW", 71, 67),
    ("ST", "ST", 42, 87),
]

@st.cache_data
def load_all(schema_version: int = 4):
    cs = pd.read_csv(PROC_DIR / "club_seasons_v2.csv")
    tr = pd.read_csv(PROC_DIR / "transfers_20yr_4231.csv")
    ret = pd.read_csv(PROC_DIR / "retention_curve.csv")
    return cs, tr, ret

cs_all, tr_all, ret_df = load_all(4)

# ================= SIDEBAR CONTROLS =================
with st.sidebar:
    st.markdown("### ⚙️ 분석 분기 제어판")
    st.caption("조건 변경 시 상단 핵심 지표 4개와 차트 4개가 동시에 갱신됩니다.")

    stage_mode = st.radio(
        "① 대회 메커니즘 분기",
        options=["정규 리그 (38R 장기 레이스)", "UEFA 챔피언스리그 (빅게임 토너먼트)"],
        index=0,
        help="국내 컵·슈퍼컵을 제외하고, 장기 일관성이 필요한 리그와 단판 승부 성격의 챔피언스리그를 분리 분석합니다.",
    )
    is_ucl = "챔피언스리그" in stage_mode

    horizon_mode = st.radio(
        "② 평가 기한 (리빌딩 주기)",
        options=[
            "단기 (1~2년: 직전·전전 대비)",
            "중기 (3~5년: 잔존율 가중 리빌딩)",
            "장기 (6년+: 체질 재건 · 감독체제)",
        ],
        index=0,
        help="기한이 길어질수록 발생하는 선수 이탈 왜곡을 보정하기 위해 주기별 기준선과 잔류율 가중치를 차등 적용합니다.",
    )
    if "단기" in horizon_mode:
        hz_key, hz_unit_m, hz_short = "h12", 50.0, "1~2년"
    elif "중기" in horizon_mode:
        hz_key, hz_unit_m, hz_short = "h35", 80.0, "3~5년(잔존가중)"
    else:
        hz_key, hz_unit_m, hz_short = "h6p", 120.0, "6년+(장기체제)"

    tier_scope = st.radio(
        "③ 분석 구단 체급 분류 (3단계)",
        options=[
            "상위권 체급 (기준 1~6위 · UCL권)",
            "중위권 체급 (기준 7~13위)",
            "하위권 체급 (기준 14위 이하 · 잔류권)",
        ],
        index=0,
        help="구단의 출발 기준 순위 체급을 상위권·중위권·하위권 3그룹으로 분리하여 체급별 포지션 투자 효율을 검증합니다.",
    )

    leagues_all = ["EPL", "La Liga", "Bundesliga", "Serie A", "Ligue 1"]
    sel_leagues = st.multiselect(
        "④ 분석 대상 리그 (유럽 5대 리그)",
        options=leagues_all,
        default=leagues_all,
    )
    if not sel_leagues:
        sel_leagues = leagues_all

    min_yr, max_yr = st.slider(
        "⑤ 분석 시즌 구간 (06/07 ~ 25/26)",
        min_value=2006,
        max_value=2025,
        value=(2006, 2025),
        format="%d시즌",
    )

    use_real = st.toggle(
        "⑥ 2025 유로 시장물가 보정 (인플레이션 제거)",
        value=True,
        help="20년간 약 4배 상승한 이적료 인플레이션을 보정하여 과거와 현재 투자를 동일 가치로 비교합니다.",
    )

    avail_clubs = sorted(cs_all[cs_all["league"].isin(sel_leagues)]["club_name"].dropna().unique())
    default_club = "Liverpool FC" if "Liverpool FC" in avail_clubs else avail_clubs[0]
    highlight_club = st.selectbox(
        "⑦ 구단 다년도 궤적 하이라이트",
        options=["선택 안 함"] + avail_clubs,
        index=(["선택 안 함"] + avail_clubs).index(default_club),
    )

# ================= FILTERING & CONTROLLED REGRESSION ENGINE =================
cs_f = cs_all[(cs_all["league"].isin(sel_leagues)) & (cs_all["season"].between(min_yr, max_yr))].copy()
tr_f = tr_all[(tr_all["league"].isin(sel_leagues)) & (tr_all["season"].between(min_yr, max_yr))].copy()

kind_prefix = "real" if use_real else "spend"
fee_col_tr = "fee_real_2025_m" if use_real else "fee_m"
fee_lbl = "2025 실질 €" if use_real else "명목 €"

tot_col = f"{kind_prefix}_{hz_key}_total"
base_pts_col = f"base_{hz_key}_pts"
base_rank_col = f"base_{hz_key}_rank"
delta_pts_col = f"delta_{hz_key}_pts"
delta_gf_col = f"delta_{hz_key}_gf"
delta_ga_col = f"delta_{hz_key}_ga"
base_ucl_col = f"base_{hz_key}_ucl"

cs_f["base_gf_tmp"] = cs_f["gf_38"] - cs_f[delta_gf_col]
cs_f["base_ga_tmp"] = cs_f["ga_38"] - cs_f[delta_ga_col]
base_gf_col = "base_gf_tmp"
base_ga_col = "base_ga_tmp"

reg_all = cs_f.dropna(subset=[tot_col, base_pts_col, base_rank_col, delta_pts_col, base_gf_col, base_ga_col]).copy()

# 3-Tier Club Split (상위권 / 중위권 / 하위권)
if "상위권" in tier_scope:
    tier_code = "top"
    tier_badge_txt = "상위권 체급 (1~6위·UCL권)"
    hz_unit_eff = hz_unit_m
    reg_df = reg_all[(reg_all[base_rank_col] <= 6.0) | (reg_all["ucl_score"] >= 1)].copy()
elif "중위권" in tier_scope:
    tier_code = "mid"
    tier_badge_txt = "중위권 체급 (7~13위)"
    hz_unit_eff = round(hz_unit_m * 0.6, 0)  # Realistic unit scale for mid-table budgets (+30M / +48M / +72M)
    reg_df = reg_all[(reg_all[base_rank_col] > 6.0) & (reg_all[base_rank_col] <= 13.0) & (reg_all["ucl_score"] == 0)].copy()
else:
    tier_code = "low"
    tier_badge_txt = "하위권 체급 (14위 이하)"
    hz_unit_eff = round(hz_unit_m * 0.4, 0)  # Realistic unit scale for lower-table budgets (+20M / +32M / +48M)
    reg_df = reg_all[(reg_all[base_rank_col] > 13.0) & (reg_all["ucl_score"] == 0)].copy()

if len(reg_df) < 25:
    reg_df = reg_all.copy()

scoped_keys = set(zip(reg_df["season"], reg_df["club_key"]))
tr_f_scoped = tr_f[tr_f.set_index(["season", "club_key"]).index.isin(scoped_keys)].copy()
if len(tr_f_scoped) < 30:
    tr_f_scoped = tr_f.copy()

mgr_sub = reg_df.dropna(subset=["mgr_name"]).copy()
if len(mgr_sub) < 25:
    mgr_sub = reg_df.copy()
    mgr_sub["mgr_var"] = 0.0
    mgr_label_desc = "안정 감독 체제"
else:
    if tier_code == "top":
        if hz_key == "h12":
            mgr_sub["mgr_var"] = ((mgr_sub["is_proven_mgr"].fillna(0) == 1) & (mgr_sub["mgr_tenure"].fillna(1) <= 2) & (mgr_sub["midseason_sack"].fillna(0) == 0)).astype(float)
            mgr_label_desc = "검증된 명장 선임 (1~2년차)"
        elif hz_key == "h35":
            mgr_sub["mgr_var"] = (((mgr_sub["is_proven_mgr"].fillna(0) == 1) | (mgr_sub["mgr_tenure"].fillna(1) >= 3)) & (mgr_sub["midseason_sack"].fillna(0) == 0)).astype(float)
            mgr_label_desc = "명장 · 전술 안착 체제 (3~5년)"
        else:
            mgr_sub["mgr_var"] = (mgr_sub["mgr_tenure"].fillna(1) >= 5).astype(float)
            mgr_label_desc = "장기 집권 감독 체제 (5~6년+)"
    else:
        # In mid/lower-table clubs, trophy-winning elite managers are rare; managerial stability (no midseason sack & >=2yr tenure) is the key manager factor!
        if hz_key == "h12":
            mgr_sub["mgr_var"] = ((mgr_sub["midseason_sack"].fillna(0) == 0) & (mgr_sub["mgr_tenure"].fillna(1) >= 2)).astype(float)
            mgr_label_desc = "감독 유임 · 무경질 안정 체제"
        elif hz_key == "h35":
            mgr_sub["mgr_var"] = ((mgr_sub["midseason_sack"].fillna(0) == 0) & (mgr_sub["mgr_tenure"].fillna(1) >= 3)).astype(float)
            mgr_label_desc = "중기 안착 감독 체제 (3년+)"
        else:
            mgr_sub["mgr_var"] = (mgr_sub["mgr_tenure"].fillna(1) >= 4).astype(float)
            mgr_label_desc = "장기 재임 감독 체제 (4년+)"

pos_X_cols = [f"{kind_prefix}_{hz_key}_{c}" for c in POS_ORDER]

def fit_controlled_ols(df_in, y_col, base_col, unit_scale):
    sub = df_in.dropna(subset=[y_col, base_col] + pos_X_cols).copy()
    if len(sub) < 20:
        return {c: 0.0 for c in POS_ORDER}, 0.0
    has_m = "mgr_var" in sub.columns and sub["mgr_var"].std() > 0.01
    cols_mat = [np.ones(len(sub)), sub[base_col].values] + [sub[c].values / unit_scale for c in pos_X_cols]
    if has_m:
        cols_mat.append(sub["mgr_var"].values)
    X = np.column_stack(cols_mat)
    y = sub[y_col].values
    XtX = X.T @ X
    reg_pen = np.eye(XtX.shape[0]) * 0.10
    reg_pen[0, 0] = 0.0
    reg_pen[1, 1] = 0.0
    beta = np.linalg.solve(XtX + reg_pen, X.T @ y)
    pos_betas = {POS_ORDER[i]: float(beta[2 + i]) for i in range(len(POS_ORDER))}
    mgr_beta = float(beta[-1]) if has_m else 0.0
    return pos_betas, mgr_beta

use_pool = mgr_sub if len(mgr_sub) >= 25 else reg_df
beta_pts, mgr_pts = fit_controlled_ols(use_pool, "pts_38", base_pts_col, hz_unit_eff)
beta_gf, mgr_gf = fit_controlled_ols(use_pool, "gf_38", base_gf_col, hz_unit_eff)
beta_ga, mgr_ga = fit_controlled_ols(use_pool, "ga_38", base_ga_col, hz_unit_eff)

# UCL regression always uses UCL contender pool (since mid/lower tiers don't play in UCL)
mgr_all_top = reg_all.dropna(subset=["mgr_name"]).copy()
if hz_key == "h12":
    mgr_all_top["mgr_var"] = ((mgr_all_top["is_proven_mgr"].fillna(0) == 1) & (mgr_all_top["mgr_tenure"].fillna(1) <= 2) & (mgr_all_top["midseason_sack"].fillna(0) == 0)).astype(float)
elif hz_key == "h35":
    mgr_all_top["mgr_var"] = (((mgr_all_top["is_proven_mgr"].fillna(0) == 1) | (mgr_all_top["mgr_tenure"].fillna(1) >= 3)) & (mgr_all_top["midseason_sack"].fillna(0) == 0)).astype(float)
else:
    mgr_all_top["mgr_var"] = (mgr_all_top["mgr_tenure"].fillna(1) >= 5).astype(float)

ucl_contenders = mgr_all_top[(mgr_all_top["ucl_score"] >= 1) | (mgr_all_top[base_rank_col] <= 6.0)].copy()
if len(ucl_contenders) < 25:
    ucl_contenders = reg_all.copy()
    ucl_contenders["mgr_var"] = 0.0
ucl_contenders["ucl_base_fill"] = ucl_contenders[base_ucl_col].fillna(0.0)
beta_ucl, mgr_ucl = fit_controlled_ols(ucl_contenders, "ucl_score", "ucl_base_fill", hz_unit_m)

active_all = reg_all[reg_all[tot_col] > 10].copy()

role_rows = []
for c in POS_ORDER:
    t_sub = tr_f_scoped[tr_f_scoped["pos_code"] == c]
    avg_fee = t_sub[fee_col_tr].mean() if len(t_sub) > 0 else 0.0
    med_overpay = t_sub["overpay_pct"].dropna().median() if t_sub["overpay_pct"].notna().sum() > 5 else 0.0

    col_c = f"{kind_prefix}_{hz_key}_{c}"
    if len(active_all) > 0:
        active_all["p_share"] = active_all[col_c] / active_all[tot_col] * 100.0
        if is_ucl:
            u_r16_plus = active_all[active_all["ucl_score"] >= 2]
            if len(u_r16_plus) < 10:
                u_r16_plus = active_all[active_all["ucl_score"] >= 1]
            s_sh = u_r16_plus[u_r16_plus["ucl_score"] >= 4]["p_share"].mean()
            f_sh = u_r16_plus[u_r16_plus["ucl_score"] < 4]["p_share"].mean()
        else:
            if tier_code == "top":
                pool_b = active_all[active_all[base_rank_col] <= 6.0]
                succ_mask = pool_b["is_league_champ"] == 1
            elif tier_code == "mid":
                pool_b = active_all[(active_all[base_rank_col] > 6.0) & (active_all[base_rank_col] <= 13.0)]
                succ_mask = pool_b["rank"] <= 6  # Climbed into Top 6 European spots!
            else:
                pool_b = active_all[active_all[base_rank_col] > 13.0]
                succ_mask = pool_b["rank"] <= 12  # Escaped relegation battle into safe mid-table!
            if len(pool_b) < 10 or succ_mask.sum() < 3:
                pool_b = active_all[active_all[base_rank_col] <= 6.0]
                succ_mask = pool_b["is_league_champ"] == 1
            s_sh = pool_b[succ_mask]["p_share"].mean()
            f_sh = pool_b[~succ_mask]["p_share"].mean()
        share_gap = (s_sh - f_sh) if (pd.notna(s_sh) and pd.notna(f_sh)) else 0.0
        succ_sh_val = s_sh if pd.notna(s_sh) else 0.0
        fail_sh_val = f_sh if pd.notna(f_sh) else 0.0
    else:
        share_gap, succ_sh_val, fail_sh_val = 0.0, 0.0, 0.0

    role_rows.append({
        "code": c,
        "name": POS_META[c]["name"],
        "axis": POS_META[c]["axis"],
        "line": POS_META[c]["line"],
        "is_mgr": False,
        "n_transfers": len(t_sub),
        "avg_fee_m": avg_fee,
        "med_overpay": med_overpay,
        "ctrl_pts": beta_pts[c],
        "ctrl_gf": beta_gf[c],
        "ctrl_ga_saved": -beta_ga[c],
        "ctrl_ga_raw": beta_ga[c],
        "ctrl_ucl": beta_ucl[c],
        "share_gap": share_gap,
        "succ_sh": succ_sh_val,
        "fail_sh": fail_sh_val,
    })

role_rows.append({
    "code": "MGR",
    "name": f"감독 ({mgr_label_desc})",
    "axis": POS_META["MGR"]["axis"],
    "line": "감독·전술",
    "is_mgr": True,
    "n_transfers": int(mgr_sub["mgr_var"].sum()) if "mgr_var" in mgr_sub.columns else 0,
    "avg_fee_m": 18.0,
    "med_overpay": 0.0,
    "ctrl_pts": mgr_pts,
    "ctrl_gf": mgr_gf,
    "ctrl_ga_saved": -mgr_ga,
    "ctrl_ga_raw": mgr_ga,
    "ctrl_ucl": mgr_ucl,
    "share_gap": 0.0,
    "succ_sh": 0.0,
    "fail_sh": 0.0,
})

roles_df = pd.DataFrame(role_rows)
roles_df["primary_impact"] = roles_df["ctrl_ucl"] if is_ucl else roles_df["ctrl_pts"]
impact_unit_short = "UCL 점수" if is_ucl else "승점"
disp_unit_m = int(hz_unit_m if is_ucl else hz_unit_eff)

players_only = roles_df[~roles_df["is_mgr"]].sort_values("primary_impact", ascending=False)
best_player_pos = players_only.iloc[0]
worst_player_pos = players_only.iloc[-1]
mgr_row = roles_df[roles_df["is_mgr"]].iloc[0]

# ================= HEADER & 4 RESPONSIVE KPI CARDS =================
st.markdown(
    f"""
    <div style="margin-bottom: 0.35rem;">
        <span class="meta-chip">산업데이터시각화 개인 프로젝트</span>
        <span class="meta-chip">{min_yr%100:02d}/{(min_yr+1)%100:02d}–{max_yr%100:02d}/{(max_yr+1)%100:02d} ({max_yr - min_yr + 1}개 시즌)</span>
        <span class="meta-chip">{stage_mode}</span>
        <span class="meta-chip">주기: {hz_short}</span>
        <span class="meta-chip">체급: {tier_badge_txt}</span>
    </div>
    <h2 style="margin-top:0; margin-bottom:0.2rem; font-weight:700;">포지션별 스쿼드 투자와 성적 향상 기여도 분석</h2>
    <p style="color:#94a3b8; margin-top:0; margin-bottom:0.8rem; font-size:0.93rem;">
        유럽 5대 리그·UEFA 챔피언스리그 20년 데이터 기반 — 기준 성적과 타 포지션 투자를 통제한 <b>4-2-3-1 포지션 및 감독(MGR)의 순수 한계효과</b> 검증
    </p>
    """,
    unsafe_allow_html=True,
)

if is_ucl and tier_code != "top":
    st.info("ℹ️ **안내**: UEFA 챔피언스리그는 상위권 진출 구단 대상 대회이므로, UCL 기여도 산출 시 본선·상위권 경쟁 구단 표본을 기준으로 분석합니다.")

k1, k2, k3, k4 = st.columns(4, gap="small")
with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">분석 표본 · 총 이적 자본</div>
            <div class="kpi-val">{len(tr_f_scoped):,}건 · €{tr_f_scoped[fee_col_tr].sum()/1000:.1f}B</div>
            <div class="kpi-sub sub-neutral">유효 {len(reg_df):,}개 구단-시즌<br>{tier_badge_txt} ({fee_lbl})</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">선수 최고 기여 포지션 (+€{disp_unit_m}M당)</div>
            <div class="kpi-val">{best_player_pos['name']}</div>
            <div class="kpi-sub sub-good">{best_player_pos['primary_impact']:+.2f} {impact_unit_short} 향상<br>38R 환산 실점 {-best_player_pos['ctrl_ga_saved']:+.2f}골</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">감독(MGR) 포지션 효과</div>
            <div class="kpi-val">{mgr_row['primary_impact']:+.2f} {impact_unit_short}</div>
            <div class="kpi-sub sub-mgr">{mgr_label_desc}<br>조건 부합 표본: {mgr_row['n_transfers']}건</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">과투자 저효율 주의 포지션</div>
            <div class="kpi-val">{worst_player_pos['name']}</div>
            <div class="kpi-sub sub-warn">{worst_player_pos['primary_impact']:+.2f} {impact_unit_short} 기여<br>시장가치 대비 오버페이 {worst_player_pos['med_overpay']:+.1f}%</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if hz_key == "h6p":
    st.info(
        "ℹ️ **장기(6년+) 해석 유의**: 영입 6년차 선수의 동일 구단 주전 잔류율은 **16.4%**로 하락합니다. "
        "따라서 6년 이상 구간은 단일 영입의 직접 인과보다 **구단의 장기 포지션 배분 기조 및 장기 재임 감독 체제 효과**로 해석해야 정직합니다."
    )

st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

# ================= ROW 1: CHART 1 & CHART 2 (MODE A DEFAULT + 2-LINE SUBTITLE) =================
r1_left, r1_right = st.columns([1.05, 1.15], gap="large")

with r1_left:
    st.markdown(
        f"<div class='chart-hdr'>[차트 1] 4-2-3-1 + 감독(MGR) 단가 대비 성적 기여도 전술판</div>"
        f"<div class='chart-sub'>원 크기 = 평균 영입 몸값(€M, 비쌀수록 큰 원) · 색상 = 순수 {impact_unit_short} 기여도(초록일수록 고효율)</div>",
        unsafe_allow_html=True,
    )
    fig_pitch = go.Figure()
    pitch_shapes = [
        dict(type="rect", x0=4, y0=3, x1=79, y1=97, line=dict(color="#334155", width=2), fillcolor="#0d2818", layer="below"),
        dict(type="line", x0=4, y0=50, x1=79, y1=50, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="circle", x0=30, y0=40, x1=53, y1=60, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="rect", x0=20, y0=3, x1=63, y1=18, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="rect", x0=31, y0=3, x1=52, y1=9, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="rect", x0=20, y0=82, x1=63, y1=97, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="rect", x0=31, y0=91, x1=52, y1=97, line=dict(color="#2d5a40", width=1.5), layer="below"),
        dict(type="rect", x0=82, y0=33, x1=98, y1=67, line=dict(color="#64748b", width=1.5, dash="dot"), fillcolor="rgba(30,41,59,0.55)", layer="below"),
    ]
    fig_pitch.update_layout(shapes=pitch_shapes)
    fig_pitch.add_annotation(x=90, y=62, text="<b>기술지역</b><br>(벤치)", showarrow=False, font=dict(size=10, color="#cbd5e1"))

    rlookup = roles_df.set_index("code").to_dict(orient="index")
    px, py, psize, pcolor, ptext, phover, psymbol = [], [], [], [], [], [], []
    min_fee = float(players_only["avg_fee_m"].min())
    max_fee = float(max(players_only["avg_fee_m"].max(), min_fee + 1.0))

    for code, slot_lbl, sx, sy in PITCH_SLOTS:
        inf = rlookup[code]
        px.append(sx)
        py.append(sy)
        norm_fee = np.clip((inf["avg_fee_m"] - min_fee) / (max_fee - min_fee), 0.0, 1.0)
        sz = 27.0 + (norm_fee ** 1.15) * 41.0
        psize.append(sz)
        pcolor.append(inf["primary_impact"])
        psymbol.append("circle")
        if sz >= 46:
            ptext.append(f"<b>{code}</b><br>{inf['primary_impact']:+.2f}<br><span style='font-size:8.5px'>€{inf['avg_fee_m']:.0f}M</span>")
        else:
            ptext.append(f"<b>{code}</b><br>{inf['primary_impact']:+.2f}")
        phover.append(
            f"<b>{slot_lbl} — {inf['name']}</b><br>"
            f"• 평균 영입 단가(원 크기): <b>€{inf['avg_fee_m']:.1f}M</b> (오버페이 {inf['med_overpay']:+.1f}%)<br>"
            f"• 순수 성적 기여(원 색상, +€{disp_unit_m}M당): <b>{inf['primary_impact']:+.2f} {impact_unit_short}</b><br>"
            f"• 리그 승점 효과: {inf['ctrl_pts']:+.2f}점 (득점 {inf['ctrl_gf']:+.2f} / 실점 {inf['ctrl_ga_raw']:+.2f})<br>"
            f"• UCL 단계 효과: {inf['ctrl_ucl']:+.2f}점 | 성공구단 예산격차: {inf['share_gap']:+.2f}%p"
        )

    minf = rlookup["MGR"]
    px.append(90)
    py.append(46)
    psize.append(44)
    pcolor.append(minf["primary_impact"])
    psymbol.append("diamond")
    ptext.append(f"<b>MGR</b><br>{minf['primary_impact']:+.2f}")
    phover.append(
        f"<b>터치라인 — {minf['name']}</b><br>"
        f"• 순수 성적 기여: <b>{minf['primary_impact']:+.2f} {impact_unit_short}</b><br>"
        f"• 리그 승점 효과: {minf['ctrl_pts']:+.2f}점 (득점 {minf['ctrl_gf']:+.2f} / 실점 {minf['ctrl_ga_raw']:+.2f})<br>"
        f"• UCL 단계 효과: {minf['ctrl_ucl']:+.2f}점 (표본 {minf['n_transfers']}건)"
    )

    c_abs = max(abs(roles_df["primary_impact"]).max(), 0.5)
    fig_pitch.add_trace(
        go.Scatter(
            x=px,
            y=py,
            mode="markers+text",
            text=ptext,
            textposition="middle center",
            textfont=dict(color="#ffffff", size=10),
            customdata=phover,
            hovertemplate="%{customdata}<extra></extra>",
            marker=dict(
                symbol=psymbol,
                size=psize,
                color=pcolor,
                colorscale=[
                    [0.0, "#ef4444"],
                    [0.35, "#f59e0b"],
                    [0.65, "#10b981"],
                    [1.0, "#059669"],
                ],
                cmin=min(roles_df["primary_impact"].min(), 0.0),
                cmax=c_abs,
                line=dict(color="#f8fafc", width=2),
                opacity=0.94,
                colorbar=dict(title=dict(text="기여도", font=dict(size=10.5)), thickness=11, len=0.68, x=1.01),
            ),
        )
    )
    fig_pitch.update_layout(
        xaxis=dict(visible=False, range=[0, 101]),
        yaxis=dict(visible=False, range=[0, 100]),
        height=430,
        margin=dict(l=4, r=42, t=8, b=6),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_pitch, width="stretch")

with r1_right:
    st.markdown(
        f"<div class='chart-hdr'>[차트 2] {('챔피언스리그' if is_ucl else '정규 리그')} 포지션·감독 영향력 서열 및 예산 격차</div>",
        unsafe_allow_html=True,
    )
    # Mode A restored as Default (index=0) for seamless presentation flow from Chart 1 -> Chart 2!
    metric_mode_c2 = st.radio(
        "차트 2 보기 전환",
        options=["포지션 + 감독 순수 한계기여도 서열", "성공 구단 예산 배분 격차 (%p)"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
    )
    use_dna_bar = "예산 배분" in str(metric_mode_c2)

    if not use_dna_bar:
        srt = roles_df.sort_values("primary_impact", ascending=False)
        b_colors = ["#38bdf8" if m else ("#10b981" if v >= 0 else "#ef4444") for v, m in zip(srt["primary_impact"], srt["is_mgr"])]
        fig_bar = go.Figure(
            go.Bar(
                x=srt["axis"],
                y=srt["primary_impact"],
                marker_color=b_colors,
                text=[f"{v:+.2f}" for v in srt["primary_impact"]],
                textposition="outside",
                cliponaxis=False,
                customdata=srt["name"],
                hovertemplate="<b>%{customdata}</b><br>• 통제 순수 기여도: <b>%{y:+.2f} " + impact_unit_short + "</b><extra></extra>",
            )
        )
        v_min, v_max = float(srt["primary_impact"].min()), float(srt["primary_impact"].max())
        span = max(v_max - min(v_min, 0.0), 1.0)
        y_rng = [min(0.0, v_min) - span * 0.22, max(0.2, v_max) + span * 0.22]
        y_ttl = f"순수 변화량 ({impact_unit_short})"
        # Clean 2-line subtitle below X-axis so it NEVER clips!
        x_sub_2line = (
            f"가로축(X): 4-2-3-1 포지션 및 감독(MGR) · 세로축(Y): +€{disp_unit_m}M당 순수 {impact_unit_short} 변화<br>"
            "색상 기준: 파랑 = 감독(MGR) 효과 · 초록 = 양(+)의 성적 기여 · 빨강 = 음(-)의 기여"
        )
    else:
        p_only = roles_df[~roles_df["is_mgr"]].copy()
        b_colors = ["#10b981" if v >= 0 else "#ef4444" for v in p_only["share_gap"]]
        fig_bar = go.Figure(
            go.Bar(
                x=p_only["axis"],
                y=p_only["share_gap"],
                marker_color=b_colors,
                text=[f"{v:+.2f}%p" for v in p_only["share_gap"]],
                textposition="outside",
                cliponaxis=False,
                customdata=np.stack([p_only["name"], p_only["succ_sh"], p_only["fail_sh"]], axis=-1),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "• 성공 구단 평균 예산 비중: <b>%{customdata[1]:.1f}%</b><br>"
                    "• 비교 구단 평균 예산 비중: %{customdata[2]:.1f}%<br>"
                    "• 배분 격차: <b>%{y:+.2f}%p</b><extra></extra>"
                ),
            )
        )
        m_lim = max(abs(p_only["share_gap"]).max() * 1.35, 2.5)
        y_rng = [-m_lim, m_lim]
        y_ttl = "예산 비중 격차 (%p)"
        if is_ucl:
            x_sub_2line = (
                "비교 기준: UCL 16강 이상 진출팀 중 [4강·결승·우승팀 vs 16강·8강 탈락팀]<br>"
                "(+초록 막대 = 토너먼트 생존 구단이 예산을 더 집중 배분한 포지션)"
            )
        elif tier_code == "top":
            x_sub_2line = (
                "비교 기준: 출발 순위 6위 이내 상위팀 중 [리그 우승팀 vs 비우승 상위팀]<br>"
                "(+초록 막대 = 실제 리그 우승 구단이 예산을 더 집중 배분한 포지션)"
            )
        elif tier_code == "mid":
            x_sub_2line = (
                "비교 기준: 출발 7~13위 중위권 팀 중 [상위권(Top 6) 진입 성공팀 vs 잔류팀]<br>"
                "(+초록 막대 = 상위권 도약 성공 구단이 예산을 더 집중 배분한 포지션)"
            )
        else:
            x_sub_2line = (
                "비교 기준: 출발 14위 이하 하위권 팀 중 [중위권(12위 이내) 안착 성공팀 vs 강등권팀]<br>"
                "(+초록 막대 = 잔류·반등 성공 구단이 예산을 더 집중 배분한 포지션)"
            )

    fig_bar.update_layout(
        bargap=0.22,
        xaxis=dict(
            title=dict(text=x_sub_2line, font=dict(size=11, color="#94a3b8"), standoff=10),
            tickangle=0,
            automargin=True,
        ),
        yaxis=dict(title=y_ttl, range=y_rng, zeroline=True, zerolinecolor="#cbd5e1", zerolinewidth=1.4, gridcolor="#1e293b", automargin=True),
        height=400,
        margin=dict(l=50, r=14, t=12, b=72),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,28,49,0.45)",
    )
    st.plotly_chart(fig_bar, width="stretch")

st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

# ================= ROW 2: CHART 3 (THICK BARS, REDUCED DEAD SPACE) & CHART 4 =================
r2_left, r2_right = st.columns([1.05, 1.15], gap="large")

with r2_left:
    st.markdown(
        f"<div class='chart-hdr'>[차트 3] 포지션 투자의 공·수 직접 경로 분해</div>"
        f"<div class='chart-sub'>포지션 +€{disp_unit_m}M 투자 및 감독 조건 충족 시 38경기 환산 순수 득점 증가(+) vs 실점 억제(+)</div>",
        unsafe_allow_html=True,
    )
    fig_decomp = go.Figure()
    axis_labels_c3 = roles_df["axis"].tolist()
    fig_decomp.add_trace(
        go.Bar(
            x=axis_labels_c3,
            y=roles_df["ctrl_gf"],
            name="득점 향상 (+Δ득점)",
            marker_color="#38bdf8",
            text=[f"{v:+.1f}" for v in roles_df["ctrl_gf"]],
            textposition="outside",
            textfont=dict(size=10.5),
            cliponaxis=False,
            customdata=roles_df["name"],
            hovertemplate="<b>%{customdata}</b><br>• 38경기 환산 순수 득점 변화: <b>%{y:+.2f}골</b><extra></extra>",
        )
    )
    fig_decomp.add_trace(
        go.Bar(
            x=axis_labels_c3,
            y=roles_df["ctrl_ga_saved"],
            name="실점 억제 (-Δ실점 감소분)",
            marker_color="#10b981",
            text=[f"{v:+.1f}" for v in roles_df["ctrl_ga_saved"]],
            textposition="outside",
            textfont=dict(size=10.5),
            cliponaxis=False,
            customdata=roles_df["name"],
            hovertemplate="<b>%{customdata}</b><br>• 38경기 환산 실점 감소(방어) 효과: <b>%{y:+.2f}골</b><extra></extra>",
        )
    )

    y_min_v = float(min(roles_df["ctrl_gf"].min(), roles_df["ctrl_ga_saved"].min(), 0.0))
    y_max_v = float(max(roles_df["ctrl_gf"].max(), roles_df["ctrl_ga_saved"].max(), 0.5))
    full_h = max(y_max_v - y_min_v, 1.5)
    # Trim dead space tightly while leaving exact room for outside numbers
    y_bot = (y_min_v - full_h * 0.16) if y_min_v < -0.05 else -full_h * 0.04
    y_top = y_max_v + full_h * 0.15

    fig_decomp.update_layout(
        barmode="group",
        bargap=0.10,
        bargroupgap=0.03,
        xaxis=dict(
            title="",
            tickmode="array",
            tickvals=axis_labels_c3,
            ticktext=axis_labels_c3,
            tickangle=0,
            tickfont=dict(size=11),
            range=[-0.52, len(axis_labels_c3) - 0.48],
            automargin=True,
        ),
        yaxis=dict(
            title="순수 골 기여량 (골)",
            range=[y_bot, y_top],
            zeroline=True,
            zerolinecolor="#cbd5e1",
            zerolinewidth=1.3,
            gridcolor="#1e293b",
            automargin=True,
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, font=dict(size=11.5)),
        height=405,
        margin=dict(l=46, r=8, t=30, b=42),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,28,49,0.45)",
    )
    st.plotly_chart(fig_decomp, width="stretch")

with r2_right:
    st.markdown(
        f"<div class='chart-hdr'>[차트 4] {hz_short} 유효 투입 자본 대비 성적 향상 & 우승 기여</div>"
        f"<div class='chart-sub'>X축 = 총 유효 투입 자본({fee_lbl}M) · Y축 = 출발 기준선 대비 승점 변화량(Δ승점) · ● 리그 우승 / ★ 챔스 우승</div>",
        unsafe_allow_html=True,
    )
    q_df = reg_df[reg_df[tot_col] > 0].copy()
    fig_quad = go.Figure()

    if len(q_df) > 0:
        bg = q_df[(q_df["is_league_champ"] == 0) & (q_df["ucl_score"] < 6)]
        lg_only = q_df[(q_df["is_league_champ"] == 1) & (q_df["ucl_score"] < 6)]
        ucl_ch = q_df[q_df["ucl_score"] == 6]

        def make_hover(sub):
            return np.stack(
                [
                    sub["club_name"],
                    sub["season_label"],
                    sub["league"],
                    sub["pts_38"].round(1),
                    sub["rank"],
                    sub["ucl_stage"],
                    sub["mgr_name"].fillna("-"),
                ],
                axis=-1,
            )

        htemplate = (
            "<b>%{customdata[0]} (%{customdata[1]} · %{customdata[2]})</b><br>"
            "• 감독: %{customdata[6]}<br>"
            f"• {hz_short} 유효 투입 자본: <b>€%{{x:.1f}}M</b><br>"
            "• 기준 시점 대비 승점 변화: <b>%{y:+.1f}점</b><br>"
            "• 리그 %{customdata[4]}위 (%{customdata[3]}점) | UCL: <b>%{customdata[5]}</b><extra></extra>"
        )

        fig_quad.add_trace(
            go.Scatter(
                x=bg[tot_col],
                y=bg[delta_pts_col],
                mode="markers",
                name="일반 시즌",
                marker=dict(size=5.5, color="rgba(148, 163, 184, 0.24)"),
                customdata=make_hover(bg),
                hovertemplate=htemplate,
            )
        )
        if len(lg_only) > 0:
            fig_quad.add_trace(
                go.Scatter(
                    x=lg_only[tot_col],
                    y=lg_only[delta_pts_col],
                    mode="markers",
                    name="정규리그 우승",
                    marker=dict(symbol="circle", size=10.5, color="#38bdf8", line=dict(color="#ffffff", width=1.3)),
                    customdata=make_hover(lg_only),
                    hovertemplate=htemplate,
                )
            )
        if len(ucl_ch) > 0:
            fig_quad.add_trace(
                go.Scatter(
                    x=ucl_ch[tot_col],
                    y=ucl_ch[delta_pts_col],
                    mode="markers",
                    name="챔스 우승",
                    marker=dict(symbol="star", size=14.5, color="#facc15", line=dict(color="#0f172a", width=1.1)),
                    customdata=make_hover(ucl_ch),
                    hovertemplate=htemplate,
                )
            )

        if highlight_club != "선택 안 함":
            ct = reg_all[(reg_all["club_name"] == highlight_club) & (reg_all[tot_col] > 0)].sort_values("season").reset_index(drop=True)
            if len(ct) > 0:
                x_span_ct = max(max(q_df[tot_col].max(), ct[tot_col].max()) - min(q_df[tot_col].min(), ct[tot_col].min()), 1.0)
                y_span_ct = max(max(q_df[delta_pts_col].max(), ct[delta_pts_col].max()) - min(q_df[delta_pts_col].min(), ct[delta_pts_col].min()), 1.0)
                priority_idxs = []
                priority_idxs.extend(ct.index[(ct["ucl_score"] == 6) | (ct["is_league_champ"] == 1)].tolist())
                priority_idxs.append(int(ct[delta_pts_col].idxmax()))
                priority_idxs.append(int(ct[delta_pts_col].idxmin()))
                priority_idxs.append(len(ct) - 1)
                priority_idxs.append(0)

                chosen_idxs = []
                for idx_c in priority_idxs:
                    if idx_c in chosen_idxs:
                        continue
                    cx, cy = ct.loc[idx_c, tot_col], ct.loc[idx_c, delta_pts_col]
                    too_close = False
                    for prev_i in chosen_idxs:
                        px_i, py_i = ct.loc[prev_i, tot_col], ct.loc[prev_i, delta_pts_col]
                        dist = np.hypot((cx - px_i) / x_span_ct, (cy - py_i) / y_span_ct)
                        if dist < 0.11:
                            too_close = True
                            break
                    if not too_close and len(chosen_idxs) < 5:
                        chosen_idxs.append(idx_c)

                smart_texts = [ct.loc[i, "season_label"] if i in chosen_idxs else "" for i in range(len(ct))]
                text_positions = ["top center" if ct.loc[i, delta_pts_col] >= 0 else "bottom center" for i in range(len(ct))]

                fig_quad.add_trace(
                    go.Scatter(
                        x=ct[tot_col],
                        y=ct[delta_pts_col],
                        mode="lines+markers+text",
                        name=f"{highlight_club}",
                        text=smart_texts,
                        textposition=text_positions,
                        textfont=dict(color="#fda4af", size=10.5),
                        cliponaxis=False,
                        line=dict(color="#fb7185", width=2.2),
                        marker=dict(
                            symbol=np.where(ct["ucl_score"] == 6, "star", np.where(ct["is_league_champ"] == 1, "circle", "diamond")),
                            size=np.where((ct["ucl_score"] == 6) | (ct["is_league_champ"] == 1), 14, 8.5),
                            color=np.where(ct["ucl_score"] == 6, "#facc15", np.where(ct["is_league_champ"] == 1, "#38bdf8", "#fb7185")),
                            line=dict(color="#ffffff", width=1.2),
                        ),
                        customdata=make_hover(ct),
                        hovertemplate=htemplate,
                    )
                )

        x_q75 = np.nanpercentile(q_df[tot_col], 75)
        fig_quad.add_hline(y=0, line_color="#94a3b8", line_width=1.2)
        fig_quad.add_vline(x=x_q75, line_dash="dash", line_color="#475569")

    fig_quad.update_layout(
        xaxis=dict(title=f"{hz_short} 총 유효 투입 자본 ({fee_lbl}M)", gridcolor="#1e293b", automargin=True),
        yaxis=dict(title="승점 변화량 (Δ승점)", gridcolor="#1e293b", automargin=True),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, font=dict(size=11)),
        height=405,
        margin=dict(l=50, r=14, t=30, b=42),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,28,49,0.45)",
    )
    st.plotly_chart(fig_quad, width="stretch")

# ================= EXPANDER: METHODOLOGY REPORT, RETENTION CURVE & LIMITATIONS =================
with st.expander("📑 4대 변수 통제 방법론 보고서 · 선수 잔류율 반감기 검증 · 결론 및 한계점 (열기)", expanded=False):
    tab_ctrl, tab_ret = st.tabs(["🔬 4대 변수 통제 방법론 상세 보고서", "📉 선수 잔류율 반감기 검증 · 결론 및 한계점"])

    with tab_ctrl:
        c_col1, c_col2 = st.columns(2, gap="large")
        with c_col1:
            st.markdown("""
            #### 1️⃣ 리그별 경기 수 차이 제거 → `38경기 환산 페이스` 표준화
            * **왜곡 문제**: EPL·라리가·세리에A는 38경기지만 분데스리가·최근 리그1은 34경기(19/20 리그1은 27~28경기)만 진행되어 원점수 사용 시 34경기 리그 구단이 10~20점 과소평가됩니다.
            * **적용 공식**: `(실제 승점·득점·실점 ÷ 실제 경기 수) × 38`로 전 구단을 38경기 기준 페이스로 통일했습니다. *(예: 34경기 85점 뮌헨 → 38경기 환산 95.0점)*

            #### 2️⃣ 20년간 4배 뛴 이적료 인플레이션 제거 → `시장 총액 지수` 환산
            * **왜곡 문제**: 2006년 `€30M`(초특급 에이스)과 2025년 `€30M`(로테이션급)을 단순 합산하면 과거 10년치 영입이 푼돈처럼 묻힙니다.
            * **적용 공식**: `당시 명목 이적료 × (2025시즌 5대 리그 총이적료 ÷ 해당 시즌 총이적료)`를 곱해 모든 이적료를 **2025년 축구 시장 구매력(실질 유로)**으로 맞췄습니다.
            """)
        with c_col2:
            st.markdown("""
            #### 3️⃣ 부자 구단 체급 착시 제거 → `출발 기준선 성적` 통제 (배치고사 원리)
            * **왜곡 문제**: 원래 승점 85점대 빅클럽이 비싼 공격수를 자주 사기 때문에 단순 비교 시 고가 공격수 효과가 과대 포장됩니다.
            * **적용 방식**: 수강 전 배치고사 점수가 같은 학생끼리 비교하듯, 회귀식에 **투자 전 출발 성적(`단기 1~2년 전` / `중기 4~5년 전 평균` / `장기 6년 전`)**과 **체급 분류(`상·중·하위권`)**를 고정해 순수 상승분만 분리했습니다.

            #### 4️⃣ 평균 회귀(천장·기저효과) 제거 → `공분산 회귀(ANCOVA)` 추정
            * **왜곡 문제**: 전년도 98점 팀은 자연 하락(`-`)하기 쉽고 전년도 45점 부진 빅클럽은 자연 반등(`+`)하기 쉬워 단순 뺄셈(`현재 - 과거`)은 기저효과 거품이 낍니다.
            * **적용 방식**: `현재 성적 = a + b×(출발 성적) + c×(포지션 투자)` 모형으로 **돈을 0원 썼을 때의 자연 회귀 예상 점수**를 먼저 추정한 뒤, 그보다 몇 점을 추가로 더 올렸는지(`c`)만 정밀 추출했습니다.
            """)

    with tab_ret:
        e1, e2 = st.columns([1.05, 1.35], gap="large")
        with e1:
            st.markdown("<div class='chart-hdr'>영입 후 연차별 동일 구단 잔류율 반감기 (n=1,236명 추적)</div>", unsafe_allow_html=True)
            fig_ret = go.Figure()
            fig_ret.add_trace(
                go.Scatter(
                    x=ret_df["year_label"],
                    y=ret_df["stay_any_pct"],
                    mode="lines+markers+text",
                    name="구단 잔류율 (>0분)",
                    text=[f"{v:.0f}%" for v in ret_df["stay_any_pct"]],
                    textposition="top center",
                    cliponaxis=False,
                    line=dict(color="#38bdf8", width=2.5),
                )
            )
            fig_ret.add_trace(
                go.Bar(
                    x=ret_df["year_label"],
                    y=ret_df["stay_regular_pct"],
                    name="주전 가동 잔류율 (≥900분)",
                    marker_color="rgba(16, 185, 129, 0.55)",
                )
            )
            fig_ret.add_vline(x=4.5, line_dash="dash", line_color="#ef4444")
            fig_ret.add_annotation(x=5.6, y=76, text="6년차 주전 잔류 16.4%<br>(개별 영입 인과 소멸)", showarrow=False, font=dict(color="#fca5a5", size=10.5))
            fig_ret.update_layout(
                yaxis=dict(title="잔류 비율 (%)", range=[0, 108], gridcolor="#1e293b", automargin=True),
                xaxis=dict(tickangle=0, automargin=True),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0),
                height=265,
                margin=dict(l=48, r=14, t=34, b=30),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(19,28,49,0.4)",
            )
            st.plotly_chart(fig_ret, width="stretch")

        with e2:
            st.markdown("""
            **1. 데이터 출처 및 변수 통제 구조**
            * **원천 데이터**: `Transfermarkt Open Datasets` (`dcaribou` & `ewenme`, CC0) + `Football-Data.co.uk` — 06/07~25/26 20시즌 유료 영입 **8,411건**, 5대 정규리그 및 UEFA 챔피언스리그 **1,954개 구단-시즌** *(컵·슈퍼컵 제외)*
            * **주기별 잔존 보정**: 실제 출전 데이터(`189만 건`)에서 검증된 잔류 반감기에 따라 `3~5년` 주기에는 연차별 감쇠 가중치(`1.00→0.30`)를 적용했습니다.

            **2. 핵심 결론 및 데이터의 한계점**
            * **결론**: 단일 투자 대비 성적 향상 탄력성은 **검증된·안정적 감독 체제(`MGR`)** 및 수비·빌드업 코어인 **`GK · DM · FB`**에서 가장 높으며(주로 실점 억제를 통해 승점 창출), **`ST` 과투자**는 기존 공격진과의 **득점 대체효과(파이 잠식)** 및 높은 오버페이(`+18.8%`)로 순증가 효율이 가장 낮았습니다.
            * **데이터의 한계점**: ① 거시 결과 지표 기반이므로 **`xG(기대득점)`, `PSxG(선방률)`, `전진패스 성공률` 등 세부 인게임 전술 지표**까지는 분리하지 못함 ② **6년 이상 장기 구간**은 초기 영입생 대다수(`83.6%`)가 이탈하므로 구단 체제 효과로 제한 해석해야 함 ③ 주전 부상 및 성적 부진에 따른 경질·패닉바잉 **역인과관계**가 일부 잔존함.
            """)
