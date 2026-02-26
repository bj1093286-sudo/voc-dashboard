# ═══════════════════════════════════════════════════════════════════
#  VOC 문의유형 분석 대시보드  ·  Google Sheets Edition v3.0
#  - 파일 업로드 제거 → Google Sheets 자동 연동
#  - 누구나 URL로 접속하여 사용 가능
#  - 기타(묶음) 완전 제거
#  - 증감분석: 브랜드별 / 채널별 / 대분류별 탭
# ═══════════════════════════════════════════════════════════════════
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io

# ────────────────────────── PAGE CONFIG ──────────────────────────
st.set_page_config(
    page_title="VOC 문의유형 분석기",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ────────────────────────── GLOBAL CSS ──────────────────────────
st.markdown("""
<style>
.stApp { background: #f0f2f6; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#1a1a2e 0%,#16213e 55%,#0f3460 100%) !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 16px 14px 20px !important; }
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] .stMarkdown p {
    color: #dde3ee !important; font-size: 12px !important;
}
.sb-group-header {
    font-size: 10px !important; font-weight: 700 !important;
    letter-spacing: 1.2px !important; text-transform: uppercase !important;
    color: #7a9cc6 !important; padding: 10px 2px 4px !important;
    margin-bottom: 4px !important; display: block !important;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100% !important; background: rgba(255,255,255,0.05) !important;
    color: #ccd6f0 !important; border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 8px !important; padding: 8px 12px !important;
    margin: 2px 0 !important; text-align: left !important;
    font-size: 12px !important; font-weight: 500 !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(52,152,219,0.30) !important;
    border-color: rgba(52,152,219,0.5) !important; color: #fff !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.10) !important; margin: 8px 0 !important; }
.kpi-card {
    background: #fff; border-radius: 14px; padding: 16px 20px;
    box-shadow: 0 2px 10px rgba(0,0,0,.07); border-left: 5px solid #3498db;
    margin-bottom: 10px;
}
.kpi-label { font-size: 11px; color: #888; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 4px; }
.kpi-value { font-size: 28px; font-weight: 800; color: #1a1a2e; line-height:1.1; }
.kpi-sub   { font-size: 11px; color: #aaa; margin-top: 2px; }
.kpi-delta { font-size: 12px; font-weight: 600; margin-top: 4px; }
.section-header {
    font-size: 15px; font-weight: 800; color: #1a1a2e;
    margin: 20px 0 12px; padding-bottom: 7px; border-bottom: 3px solid #3498db;
}
.alert-c  { background:#fff2f2; border-left:5px solid #e74c3c; border-radius:10px; padding:12px 18px; margin-bottom:8px; }
.alert-w  { background:#fff8f0; border-left:5px solid #e67e22; border-radius:10px; padding:12px 18px; margin-bottom:8px; }
.alert-t  { background:#fffef0; border-left:5px solid #f1c40f; border-radius:10px; padding:12px 18px; margin-bottom:8px; }
.alert-ok { background:#f0fff4; border-left:5px solid #27ae60; border-radius:10px; padding:8px 16px; margin-bottom:6px; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; background: rgba(255,255,255,0.7); border-radius: 10px; padding: 4px; }
.stTabs [data-baseweb="tab"] { border-radius: 8px !important; font-size: 12px !important; font-weight: 600 !important; padding: 6px 14px !important; }
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #f0f2f6; }
::-webkit-scrollbar-thumb { background: #c0c0c0; border-radius: 3px; }
#MainMenu { display: none; }
footer    { display: none; }
</style>
""", unsafe_allow_html=True)

# ────────────────────────── CONSTANTS ──────────────────────────
SHEET_ID = "1nucIZfDMKjYP4Icjj6vhPUORr42Rqj07UXLZHEZloS8"

WEIGHTS = {
    "배송": 0.30, "취소/반품/교환": 0.25, "결제": 0.20,
    "상품/주문": 0.12, "회원/계정": 0.08, "기타": 0.05
}
COLORS = [
    "#3498DB","#27AE60","#E67E22","#E74C3C","#9B59B6",
    "#1ABC9C","#F39C12","#2ECC71","#D35400","#8E44AD",
    "#16A085","#C0392B","#2980B9","#F1C40F","#2C3E50",
    "#6C5CE7","#00B894","#FDCB6E","#E17055","#74B9FF",
]
COL_ALIASES = {
    "일자":   ["일자","날짜","date","Date","상담일자","접수일","등록일","접수 일자"],
    "브랜드": ["브랜드","brand","Brand","브랜드명","brand_name"],
    "채널":   ["채널","channel","Channel","채널명","유형","type"],
    "대분류": ["대분류","대 분류","category1","cat1","1차분류","대","문의유형"],
    "중분류": ["중분류","중 분류","category2","cat2","2차분류","중"],
    "소분류": ["소분류","소 분류","category3","cat3","3차분류","소"],
    "플랫폼": ["플랫폼","platform","Platform","플랫폼명"],
}
MENU_GROUPS = {
    "📊 분석 뷰": [
        ("📊","전체현황"),("📈","비중분석"),("📉","증감분석"),
        ("🌡️","히트맵"),("🔀","교차분석"),
    ],
    "🔬 고급 분석": [("📐","Z-Score"),("🚨","ALERT")],
    "📈 트렌드": [("📅","채널트렌드"),("🏷️","브랜드트렌드"),("🗂️","유형트렌드")],
}
PERIOD_MAP = {"월별":"월명", "주차별":"주차명", "일별":"일자_str"}

# ────────────────────────── DATE PRESET ──────────────────────────
def _cb_set_dates(start, end):
    st.session_state["_ps"] = start
    st.session_state["_pe"] = end
    st.session_state["_dver"] = st.session_state.get("_dver", 0) + 1

# ────────────────────────── DATA LOAD ──────────────────────────
@st.cache_data(ttl=300, show_spinner="📂 Google Sheets 데이터 로딩 중...")
def load_data() -> pd.DataFrame:
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"
    try:
        df = pd.read_csv(url)
    except Exception as e:
        st.error(f"❌ Google Sheets 로드 실패: {e}")
        st.info("💡 시트 공유 설정을 '링크 있는 사람 누구나 - 뷰어'로 변경해 주세요.")
        st.stop()

    rename_map = {}
    for std, aliases in COL_ALIASES.items():
        for col in df.columns:
            if col.strip() in aliases and std not in rename_map.values():
                rename_map[col] = std
                break
    df = df.rename(columns=rename_map)

    required = ["일자","브랜드","채널","대분류","중분류","소분류"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        st.error(f"❌ 필수 컬럼 누락: {missing}")
        st.stop()

    df["일자"] = pd.to_datetime(df["일자"], errors="coerce")
    df = df.dropna(subset=["일자"]).copy()
    df["월명"]    = df["일자"].dt.strftime("%m월")
    df["월순서"]  = df["일자"].dt.month
    df["주차명"]  = df["일자"].apply(lambda d: f"{d.month:02d}월 {(d.day-1)//7+1}주")
    df["일자_str"] = df["일자"].dt.strftime("%Y-%m-%d")

    if "플랫폼" not in df.columns:
        df["플랫폼"] = ""
    df.loc[df["채널"] != "게시판", "플랫폼"] = ""
    df["플랫폼"] = df["플랫폼"].fillna("").astype(str)
    df["대분류"] = df["대분류"].fillna("기타").astype(str)
    df["중분류"] = df["중분류"].fillna("-").astype(str)
    df["소분류"] = df["소분류"].fillna("-").astype(str)
    return df

# ────────────────────────── UTILITIES ──────────────────────────
def filter_df(df, dr, brands, channels):
    m = (df["일자"] >= pd.Timestamp(dr[0])) & (df["일자"] <= pd.Timestamp(dr[1]))
    if brands:   m &= df["브랜드"].isin(brands)
    if channels: m &= df["채널"].isin(channels)
    return df[m].copy()

def calc_z(series):
    if len(series) < 2 or series.std() == 0:
        return pd.Series([0.0]*len(series), index=series.index)
    return (series - series.mean()) / series.std()

def make_color_map(keys):
    return {k: COLORS[i % len(COLORS)] for i, k in enumerate(sorted(set(keys)))}

def kpi_card(label, value, sub="", delta=None, color="#3498db"):
    dh = ""
    if delta is not None:
        a  = "▲" if delta > 0 else "▼"
        dc = "#e74c3c" if delta > 0 else "#27ae60"
        dh = f'<div class="kpi-delta" style="color:{dc}">{a} {abs(delta):.1f}%</div>'
    sh = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:{color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>{sh}{dh}
    </div>""", unsafe_allow_html=True)

def sec(title):
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)

def compact_table(df, height=280):
    st.dataframe(df, use_container_width=True, height=height)

def chart_cfg(fig, h=340):
    fig.update_layout(
        height=h,
        margin=dict(t=10, b=40, l=0, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, font=dict(size=11)),
        font=dict(size=11),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig

def hmap_fig(pivot, scale="Blues", h=480):
    fig = px.imshow(
        pivot, aspect="auto", color_continuous_scale=scale,
        labels={"color":"건수"}, text_auto=True
    )
    fig.update_layout(
        height=h, margin=dict(t=10, b=10, l=0, r=0),
        font=dict(size=10),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def topn_controls(key_prefix, max_n=20, default_n=10):
    real_max = max(max_n, 4)
    real_def = min(default_n, real_max)
    if real_max <= 3:
        st.caption("데이터가 3개 이하라 Top-N 슬라이더를 표시하지 않습니다.")
        return None
    c1, c2 = st.columns([3, 2])
    with c1:
        n = st.slider("Top-N 표시", 3, real_max, real_def, key=f"{key_prefix}_topn")
    with c2:
        show_all = st.checkbox("전체 보기", key=f"{key_prefix}_showall")
    return None if show_all else n

def drilldown(df, pfx):
    c1, c2, c3 = st.columns(3)
    with c1:
        cats = ["전체"] + sorted(df["대분류"].dropna().unique())
        sc = st.selectbox("대분류 필터", cats, key=f"{pfx}_c")
    fdf = df if sc == "전체" else df[df["대분류"] == sc]
    with c2:
        mids = ["전체"] + sorted(fdf["중분류"].dropna().unique())
        sm = st.selectbox("중분류 필터", mids, key=f"{pfx}_m")
    fdf = fdf if sm == "전체" else fdf[fdf["중분류"] == sm]
    with c3:
        subs = ["전체"] + sorted(fdf["소분류"].dropna().unique())
        ss = st.selectbox("소분류 필터", subs, key=f"{pfx}_s")
    fdf = fdf if ss == "전체" else fdf[fdf["소분류"] == ss]
    return fdf

def sort_period_cols(cols, period_col):
    if period_col == "월명":
        try:
            return sorted(cols, key=lambda x: int(x.replace("월", "")))
        except:
            return sorted(cols)
    elif period_col == "주차명":
        def wkey(x):
            try:
                p = x.split("월")
                return (int(p[0]), int(p[1].replace("주", "").strip()))
            except:
                return (0, 0)
        return sorted(cols, key=wkey)
    return sorted(cols)

def calc_change_table(df, row_col, period_col):
    pivot = df.groupby([row_col, period_col]).size().unstack(fill_value=0)
    sorted_cols = sort_period_cols(pivot.columns.tolist(), period_col)
    pivot = pivot[sorted_cols]
    result = pd.DataFrame(index=pivot.index)
    for i, col in enumerate(sorted_cols):
        if i == 0:
            result[col] = pivot[col].astype(str) + " (기준)"
        else:
            prev = pivot[sorted_cols[i-1]]
            curr = pivot[col]
            def fmt(c, p):
                if p == 0 and c > 0: return f"{c} (신규)"
                if p == 0: return str(c)
                diff = c - p
                pct  = diff / p * 100
                sign = "▲" if diff > 0 else "▼"
                return f"{c} ({sign}{abs(pct):.0f}%)"
            result[col] = [fmt(c, p) for c, p in zip(curr, prev)]
    return result

# ────────────────────────── PAGE: 전체현황 ──────────────────────
def page_overview(df):
    st.markdown('<div class="page-title">📊 전체 현황</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">전체 VOC 인입 현황 요약</div>', unsafe_allow_html=True)

    total   = len(df)
    brands  = df["브랜드"].nunique()
    cats    = df["대분류"].nunique()
    channels= df["채널"].nunique()

    c1,c2,c3,c4 = st.columns(4)
    with c1: kpi_card("총 VOC 건수", f"{total:,}건", color="#3498db")
    with c2: kpi_card("브랜드 수",   f"{brands}개",  color="#27ae60")
    with c3: kpi_card("대분류 수",   f"{cats}개",    color="#e67e22")
    with c4: kpi_card("채널 수",     f"{channels}개",color="#9b59b6")

    sec("채널별 / 대분류별 분포")
    c1, c2 = st.columns(2)
    with c1:
        ch = df["채널"].value_counts().reset_index()
        ch.columns = ["채널","건수"]
        cmap = make_color_map(ch["채널"].tolist())
        fig = px.pie(ch, names="채널", values="건수", hole=0.45,
                     color="채널", color_discrete_map=cmap)
        fig = chart_cfg(fig, 320)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        ca = df["대분류"].value_counts().reset_index()
        ca.columns = ["대분류","건수"]
        cmap2 = make_color_map(ca["대분류"].tolist())
        fig2 = px.pie(ca, names="대분류", values="건수", hole=0.45,
                      color="대분류", color_discrete_map=cmap2)
        fig2 = chart_cfg(fig2, 320)
        st.plotly_chart(fig2, use_container_width=True)

    sec("월별 VOC 추이")
    monthly = df.groupby(["월순서","월명","대분류"]).size().reset_index(name="건수")
    monthly = monthly.sort_values("월순서")
    cmap3 = make_color_map(df["대분류"].unique().tolist())
    fig3 = px.bar(monthly, x="월명", y="건수", color="대분류",
                  color_discrete_map=cmap3, barmode="stack")
    fig3 = chart_cfg(fig3, 380)
    st.plotly_chart(fig3, use_container_width=True)

    sec("브랜드별 VOC 건수")
    brand_cnt = df["브랜드"].value_counts().reset_index()
    brand_cnt.columns = ["브랜드","건수"]
    n = topn_controls("ov_brand", len(brand_cnt), 10)
    if n: brand_cnt = brand_cnt.head(n)
    cmap4 = make_color_map(brand_cnt["브랜드"].tolist())
    fig4 = px.bar(brand_cnt, x="브랜드", y="건수",
                  color="브랜드", color_discrete_map=cmap4)
    fig4 = chart_cfg(fig4, 340)
    st.plotly_chart(fig4, use_container_width=True)

    with st.expander("📋 원본 데이터 보기"):
        compact_table(df.drop(columns=["월순서"], errors="ignore"), 400)

# ────────────────────────── PAGE: 비중분석 ──────────────────────
def page_weight(df):
    st.markdown('<div class="page-title">📈 비중 분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">브랜드·채널·플랫폼별 문의유형 구성 비중</div>', unsafe_allow_html=True)

    def stacked_pct(grp_col, title):
        sec(title)
        pivot = df.groupby([grp_col,"대분류"]).size().unstack(fill_value=0)
        pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
        items = pivot_pct.index.tolist()
        n = topn_controls(f"wp_{grp_col}", len(items), 10)
        if n:
            top_items = df[grp_col].value_counts().head(n).index.tolist()
            pivot_pct = pivot_pct.loc[pivot_pct.index.isin(top_items)]
        pivot_pct = pivot_pct.reset_index()
        melted = pivot_pct.melt(id_vars=grp_col, var_name="대분류", value_name="비중(%)")
        cmap = make_color_map(df["대분류"].unique().tolist())
        fig = px.bar(melted, x=grp_col, y="비중(%)", color="대분류",
                     color_discrete_map=cmap, barmode="stack")
        fig = chart_cfg(fig, 360)
        st.plotly_chart(fig, use_container_width=True)

    stacked_pct("브랜드", "브랜드별 문의유형 비중")
    stacked_pct("채널",   "채널별 문의유형 비중")

    if df["플랫폼"].str.strip().ne("").any():
        stacked_pct("플랫폼", "플랫폼별 문의유형 비중")

# ────────────────────────── PAGE: 증감분석 ──────────────────────
def page_change(df):
    st.markdown('<div class="page-title">📉 증감 분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">기간별 VOC 증감 현황</div>', unsafe_allow_html=True)

    period = st.radio("집계 단위", list(PERIOD_MAP.keys()), horizontal=True, key="chg_period")
    pcol   = PERIOD_MAP[period]

    def render_change_tab(row_col, tab_title):
        sec(tab_title)
        pivot = df.groupby([row_col, pcol]).size().unstack(fill_value=0)
        sorted_cols = sort_period_cols(pivot.columns.tolist(), pcol)
        pivot = pivot[sorted_cols]

        items = pivot.index.tolist()
        n = topn_controls(f"chg_{row_col}", len(items), 10)
        if n:
            top_items = df[row_col].value_counts().head(n).index.tolist()
            pivot = pivot.loc[pivot.index.isin(top_items)]

        cmap = make_color_map(pivot.index.tolist())

        # 히트맵
        fig1 = hmap_fig(pivot, "RdYlGn", 400)
        st.plotly_chart(fig1, use_container_width=True)

        # 라인 차트
        melted = pivot.reset_index().melt(id_vars=row_col, var_name=pcol, value_name="건수")
        fig2 = px.line(melted, x=pcol, y="건수", color=row_col,
                       color_discrete_map=cmap, markers=True)
        fig2 = chart_cfg(fig2, 340)
        st.plotly_chart(fig2, use_container_width=True)

        # 증감 테이블
        with st.expander("📋 증감 테이블 보기"):
            tbl = calc_change_table(df[df[row_col].isin(pivot.index)], row_col, pcol)
            compact_table(tbl, 320)

    t1, t2, t3 = st.tabs(["🏷️ 브랜드별", "📡 채널별", "🗂️ 대분류별"])
    with t1: render_change_tab("브랜드", "브랜드별 증감")
    with t2: render_change_tab("채널",   "채널별 증감")
    with t3: render_change_tab("대분류", "대분류별 증감")

# ────────────────────────── PAGE: 히트맵 ──────────────────────
def page_heatmap(df):
    st.markdown('<div class="page-title">🌡️ 히트맵</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">교차 집계 히트맵</div>', unsafe_allow_html=True)

    combos = [
        ("브랜드","대분류","브랜드 × 대분류"),
        ("채널","대분류","채널 × 대분류"),
        ("브랜드","채널","브랜드 × 채널"),
        ("대분류","중분류","대분류 × 중분류"),
    ]
    for r, c, title in combos:
        sec(title)
        pivot = df.groupby([r, c]).size().unstack(fill_value=0)
        st.plotly_chart(hmap_fig(pivot, "Blues", 380), use_container_width=True)

# ────────────────────────── PAGE: 교차분석 ──────────────────────
def page_cross(df):
    st.markdown('<div class="page-title">🔀 교차 분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">드릴다운 교차 피벗 분석</div>', unsafe_allow_html=True)

    fdf = drilldown(df, "cross")
    c1, c2 = st.columns(2)
    with c1:
        rows = st.selectbox("행(Row)", ["브랜드","채널","대분류","중분류","소분류"], key="cross_row")
    with c2:
        cols_opt = [x for x in ["브랜드","채널","대분류","중분류","소분류"] if x != rows]
        cols = st.selectbox("열(Col)", cols_opt, key="cross_col")

    if len(fdf) == 0:
        st.warning("데이터가 없습니다.")
        return

    pivot = fdf.groupby([rows, cols]).size().unstack(fill_value=0)
    sec(f"{rows} × {cols} 히트맵")
    st.plotly_chart(hmap_fig(pivot, "Viridis", 460), use_container_width=True)

    sec(f"{rows} × {cols} 바 차트")
    melted = pivot.reset_index().melt(id_vars=rows, var_name=cols, value_name="건수")
    cmap = make_color_map(fdf[cols].unique().tolist())
    fig = px.bar(melted, x=rows, y="건수", color=cols,
                 color_discrete_map=cmap, barmode="stack")
    fig = chart_cfg(fig, 360)
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("📋 피벗 테이블 보기"):
        compact_table(pivot, 320)

# ────────────────────────── PAGE: Z-Score ──────────────────────
def page_zscore(df):
    st.markdown('<div class="page-title">📐 Z-Score 분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">브랜드·카테고리별 이상치 탐지</div>', unsafe_allow_html=True)

    period = st.radio("집계 단위", list(PERIOD_MAP.keys()), horizontal=True, key="zs_period")
    pcol   = PERIOD_MAP[period]

    for grp, title in [("브랜드","브랜드별"), ("대분류","대분류별")]:
        sec(f"{title} Z-Score 히트맵")
        pivot = df.groupby([grp, pcol]).size().unstack(fill_value=0)
        sorted_cols = sort_period_cols(pivot.columns.tolist(), pcol)
        pivot = pivot[sorted_cols]
        z_pivot = pivot.apply(calc_z, axis=1)
        fig = px.imshow(z_pivot, aspect="auto",
                        color_continuous_scale="RdBu_r",
                        color_continuous_midpoint=0,
                        labels={"color":"Z-Score"}, text_auto=".1f")
        fig.update_layout(height=400, margin=dict(t=10,b=10,l=0,r=0),
                          font=dict(size=10),
                          plot_bgcolor="rgba(0,0,0,0)",
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    sec("CRI (복합 위험 지수) 랭킹")
    brand_scores = []
    for brand, bdf in df.groupby("브랜드"):
        score = 0
        for cat, w in WEIGHTS.items():
            cnt = len(bdf[bdf["대분류"] == cat])
            score += cnt * w
        brand_scores.append({"브랜드": brand, "CRI": round(score, 1), "총건수": len(bdf)})
    cri_df = pd.DataFrame(brand_scores).sort_values("CRI", ascending=False)
    cmap = make_color_map(cri_df["브랜드"].tolist())
    fig = px.bar(cri_df, x="브랜드", y="CRI", color="브랜드",
                 color_discrete_map=cmap)
    fig = chart_cfg(fig, 340)
    st.plotly_chart(fig, use_container_width=True)
    compact_table(cri_df, 280)

# ────────────────────────── PAGE: ALERT ──────────────────────
def page_alert(df):
    st.markdown('<div class="page-title">🚨 ALERT</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">위험 브랜드·카테고리 알림</div>', unsafe_allow_html=True)

    period = st.radio("집계 단위", list(PERIOD_MAP.keys()), horizontal=True, key="al_period")
    pcol   = PERIOD_MAP[period]

    brand_scores = []
    for brand, bdf in df.groupby("브랜드"):
        score = sum(len(bdf[bdf["대분류"] == cat]) * w for cat, w in WEIGHTS.items())
        brand_scores.append({"브랜드": brand, "CRI": round(score, 1), "총건수": len(bdf)})
    cri_df = pd.DataFrame(brand_scores).sort_values("CRI", ascending=False)

    if len(cri_df) == 0:
        st.warning("데이터가 없습니다.")
        return

    q75 = cri_df["CRI"].quantile(0.75)
    q50 = cri_df["CRI"].quantile(0.50)
    q25 = cri_df["CRI"].quantile(0.25)

    c1,c2,c3,c4 = st.columns(4)
    critical = cri_df[cri_df["CRI"] >= q75]
    warning  = cri_df[(cri_df["CRI"] >= q50) & (cri_df["CRI"] < q75)]
    caution  = cri_df[(cri_df["CRI"] >= q25) & (cri_df["CRI"] < q50)]
    safe     = cri_df[cri_df["CRI"] < q25]
    with c1: kpi_card("🔴 위험",  f"{len(critical)}개", color="#e74c3c")
    with c2: kpi_card("🟠 경고",  f"{len(warning)}개",  color="#e67e22")
    with c3: kpi_card("🟡 주의",  f"{len(caution)}개",  color="#f1c40f")
    with c4: kpi_card("🟢 안전",  f"{len(safe)}개",     color="#27ae60")

    sec("CRI 분포")
    dist_data = pd.DataFrame({
        "등급": ["🔴 위험","🟠 경고","🟡 주의","🟢 안전"],
        "건수": [len(critical), len(warning), len(caution), len(safe)],
        "color": ["#e74c3c","#e67e22","#f1c40f","#27ae60"]
    })
    fig = px.bar(dist_data, x="등급", y="건수", color="등급",
                 color_discrete_map={r["등급"]: r["color"] for _, r in dist_data.iterrows()})
    fig = chart_cfg(fig, 280)
    st.plotly_chart(fig, use_container_width=True)

    sec("상세 알림")
    for _, row in cri_df.iterrows():
        cri = row["CRI"]
        name = row["브랜드"]
        total = row["총건수"]
        if cri >= q75:
            cls, lv = "alert-c", "🔴 위험"
        elif cri >= q50:
            cls, lv = "alert-w", "🟠 경고"
        elif cri >= q25:
            cls, lv = "alert-t", "🟡 주의"
        else:
            cls, lv = "alert-ok", "🟢 안전"
        st.markdown(
            f'<div class="{cls}"><b>{lv} {name}</b> &nbsp;|&nbsp; CRI: {cri} &nbsp;|&nbsp; 총 {total:,}건</div>',
            unsafe_allow_html=True
        )

# ────────────────────────── PAGE: 트렌드 공통 ──────────────────
def _trend_page(df, grp_col, title, sub, key_prefix):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-sub">{sub}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([2, 2])
    with c1:
        period = st.radio("집계 단위", list(PERIOD_MAP.keys()), horizontal=True, key=f"{key_prefix}_p")
    with c2:
        metric = st.radio("지표", ["건수","비중(%)"], horizontal=True, key=f"{key_prefix}_m")

    pcol = PERIOD_MAP[period]
    items = df[grp_col].unique().tolist()
    n = topn_controls(key_prefix, len(items), 10)
    if n:
        top_items = df[grp_col].value_counts().head(n).index.tolist()
        plot_df = df[df[grp_col].isin(top_items)]
    else:
        plot_df = df

    pivot = plot_df.groupby([grp_col, pcol]).size().unstack(fill_value=0)
    sorted_cols = sort_period_cols(pivot.columns.tolist(), pcol)
    pivot = pivot[sorted_cols]

    if metric == "비중(%)":
        pivot = pivot.div(pivot.sum(axis=0), axis=1) * 100

    cmap = make_color_map(pivot.index.tolist())
    melted = pivot.reset_index().melt(id_vars=grp_col, var_name=pcol, value_name=metric)

    sec("라인 차트")
    fig1 = px.line(melted, x=pcol, y=metric, color=grp_col,
                   color_discrete_map=cmap, markers=True)
    fig1 = chart_cfg(fig1, 360)
    st.plotly_chart(fig1, use_container_width=True)

    sec("스택 바 차트")
    fig2 = px.bar(melted, x=pcol, y=metric, color=grp_col,
                  color_discrete_map=cmap, barmode="stack")
    fig2 = chart_cfg(fig2, 340)
    st.plotly_chart(fig2, use_container_width=True)

    sec("순위 변화")
    rank_pivot = pivot.rank(axis=0, ascending=False, method="min")
    rank_melted = rank_pivot.reset_index().melt(id_vars=grp_col, var_name=pcol, value_name="순위")
    fig3 = px.line(rank_melted, x=pcol, y="순위", color=grp_col,
                   color_discrete_map=cmap, markers=True)
    fig3.update_yaxes(autorange="reversed")
    fig3 = chart_cfg(fig3, 320)
    st.plotly_chart(fig3, use_container_width=True)

    with st.expander("📋 데이터 테이블"):
        compact_table(pivot, 300)

def page_trend_channel(df):
    _trend_page(df, "채널", "📅 채널 트렌드", "채널별 VOC 추이", "tch")

def page_trend_brand(df):
    _trend_page(df, "브랜드", "🏷️ 브랜드 트렌드", "브랜드별 VOC 추이", "tbr")

def page_trend_type(df):
    _trend_page(df, "대분류", "🗂️ 유형 트렌드", "문의유형별 VOC 추이", "tty")

# ────────────────────────── SIDEBAR ──────────────────────────
def render_sidebar(df):
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:6px 0 10px">
            <span style="font-size:30px">📊</span>
            <div style="font-size:15px;font-weight:800;color:#fff;margin-top:2px">VOC 분석기</div>
            <div style="font-size:10px;color:#7a9cc6;margin-top:1px">문의유형 인입 분석 대시보드</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        # 데이터 새로고침
        st.markdown('<span class="sb-group-header">🔄 데이터</span>', unsafe_allow_html=True)
        if st.button("🔄 데이터 새로고침", key="refresh"):
            st.cache_data.clear()
            st.rerun()
        st.caption(f"⏱ 5분마다 자동 갱신 | 총 {len(df):,}건")
        st.markdown("---")

        # 날짜 필터
        st.markdown('<span class="sb-group-header">📅 날짜 필터</span>', unsafe_allow_html=True)
        min_d = df["일자"].min().date()
        max_d = df["일자"].max().date()
        ver   = st.session_state.get("_dver", 0)
        d_start = st.date_input("시작일",
            value=st.session_state.get("_ps", min_d),
            min_value=min_d, max_value=max_d, key=f"ds_{ver}")
        d_end = st.date_input("종료일",
            value=st.session_state.get("_pe", max_d),
            min_value=min_d, max_value=max_d, key=f"de_{ver}")

        qc1, qc2, qc3 = st.columns(3)
        with qc1:
            st.button("7일",  on_click=_cb_set_dates,
                      args=(max_d - timedelta(days=6),  max_d), key="q7")
        with qc2:
            st.button("30일", on_click=_cb_set_dates,
                      args=(max_d - timedelta(days=29), max_d), key="q30")
        with qc3:
            st.button("전체", on_click=_cb_set_dates,
                      args=(min_d, max_d), key="qall")
        st.markdown("---")

        # 브랜드 필터
        st.markdown('<span class="sb-group-header">🏷️ 브랜드 필터</span>', unsafe_allow_html=True)
        all_b = sorted(df["브랜드"].dropna().unique())
        sel_b = st.multiselect("브랜드 선택", all_b, default=[], key="sb",
                               placeholder="미선택 = 전체")

        # 채널 필터
        st.markdown('<span class="sb-group-header">📡 채널 필터</span>', unsafe_allow_html=True)
        all_c = sorted(df["채널"].dropna().unique())
        sel_c = st.multiselect("채널 선택", all_c, default=[], key="sc",
                               placeholder="미선택 = 전체")
        st.markdown("---")

        # 메뉴
        if "menu" not in st.session_state:
            st.session_state.menu = "전체현황"
        for group_name, items in MENU_GROUPS.items():
            st.markdown(f'<span class="sb-group-header">{group_name}</span>',
                        unsafe_allow_html=True)
            for icon, name in items:
                is_active = st.session_state.menu == name
                label = f"▶ {icon}  {name}" if is_active else f"    {icon}  {name}"
                if st.button(label, key=f"m_{name}"):
                    st.session_state.menu = name
                    st.rerun()

        st.markdown("---")
        st.markdown("""
        <div style="text-align:center">
            <span style="font-size:9px;color:#4a6fa5">VOC Analyzer v3.0 / Google Sheets Edition</span>
        </div>
        """, unsafe_allow_html=True)

    return d_start, d_end, sel_b, sel_c

# ────────────────────────── MAIN ──────────────────────────
PAGE_ROUTER = {
    "전체현황":    page_overview,
    "비중분석":    page_weight,
    "증감분석":    page_change,
    "히트맵":      page_heatmap,
    "교차분석":    page_cross,
    "Z-Score":     page_zscore,
    "ALERT":       page_alert,
    "채널트렌드":  page_trend_channel,
    "브랜드트렌드":page_trend_brand,
    "유형트렌드":  page_trend_type,
}

def main():
    df_raw = load_data()
    d_start, d_end, sel_b, sel_c = render_sidebar(df_raw)
    df = filter_df(df_raw, (d_start, d_end), sel_b, sel_c)

    if df.empty:
        st.warning("⚠️ 선택한 필터 조건에 해당하는 데이터가 없습니다.")
        return

    menu = st.session_state.get("menu", "전체현황")
    PAGE_ROUTER.get(menu, page_overview)(df)

if __name__ == "__main__":
    main()
