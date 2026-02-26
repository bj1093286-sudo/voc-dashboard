# ═══════════════════════════════════════════════════════════════════
#  VOC 문의유형 분석 대시보드  /  Enhanced Edition v2.5
#  Fix: 기타(묶음) 완전 제거 / 증감분석 1월 표시 / 채널별 증감 추가
# ═══════════════════════════════════════════════════════════════════
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io

st.set_page_config(
    page_title="VOC 문의유형 분석기",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.stApp { background: #f0f2f6; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#1a1a2e 0%,#16213e 55%,#0f3460 100%) !important;
}
[data-testid="stSidebar"] > div:first-child { padding:16px 14px 20px !important; }
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] .stMarkdown p { color:#dde3ee !important; font-size:12px !important; }
.sb-group-header {
    font-size:10px !important; font-weight:700 !important;
    letter-spacing:1.2px !important; text-transform:uppercase !important;
    color:#7a9cc6 !important; padding:10px 2px 4px !important;
    margin-bottom:4px !important; display:block !important;
}
[data-testid="stSidebar"] .stButton > button {
    width:100% !important; background:rgba(255,255,255,0.05) !important;
    color:#ccd6f0 !important; border:1px solid rgba(255,255,255,0.08) !important;
    border-radius:8px !important; padding:8px 12px !important; margin:2px 0 !important;
    text-align:left !important; font-size:12px !important; font-weight:500 !important;
    transition:all 0.18s ease !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background:rgba(52,152,219,0.30) !important;
    border-color:rgba(52,152,219,0.5) !important; color:#fff !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background:rgba(255,255,255,0.04) !important;
    border:1px dashed rgba(255,255,255,0.20) !important;
    border-radius:10px !important; padding:6px 8px !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div {
    background:rgba(255,255,255,0.08) !important;
    border-color:rgba(255,255,255,0.18) !important;
    border-radius:8px !important; font-size:12px !important;
}
[data-testid="stSidebar"] input[type="text"] {
    background:rgba(255,255,255,0.08) !important;
    border-color:rgba(255,255,255,0.18) !important;
    color:#dde3ee !important; border-radius:8px !important; font-size:12px !important;
}
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,0.10) !important; margin:8px 0 !important; }
.kpi-card {
    background:#fff; border-radius:14px; padding:16px 20px;
    box-shadow:0 2px 10px rgba(0,0,0,.07); border-left:5px solid #3498db;
    margin-bottom:10px; transition:box-shadow 0.2s;
}
.kpi-card:hover { box-shadow:0 4px 18px rgba(0,0,0,.12); }
.kpi-label { font-size:11px; color:#888; font-weight:600; letter-spacing:0.5px; text-transform:uppercase; margin-bottom:4px; }
.kpi-value { font-size:28px; font-weight:800; color:#1a1a2e; line-height:1.1; }
.kpi-sub   { font-size:11px; color:#aaa; margin-top:2px; }
.kpi-delta { font-size:12px; font-weight:600; margin-top:4px; }
.section-header {
    font-size:15px; font-weight:800; color:#1a1a2e;
    margin:20px 0 12px; padding-bottom:7px; border-bottom:3px solid #3498db;
}
.page-title { font-size:22px; font-weight:900; color:#1a1a2e; margin-bottom:4px; }
.page-sub   { font-size:12px; color:#888; margin-bottom:18px; }
.alert-c { background:#fff2f2; border-left:5px solid #e74c3c; border-radius:10px; padding:12px 18px; margin-bottom:8px; box-shadow:0 1px 6px rgba(231,76,60,.12); }
.alert-w { background:#fff8f0; border-left:5px solid #e67e22; border-radius:10px; padding:12px 18px; margin-bottom:8px; box-shadow:0 1px 6px rgba(230,126,34,.12); }
.alert-t { background:#fffef0; border-left:5px solid #f1c40f; border-radius:10px; padding:12px 18px; margin-bottom:8px; box-shadow:0 1px 6px rgba(241,196,15,.12); }
.alert-ok { background:#f0fff4; border-left:5px solid #27ae60; border-radius:10px; padding:8px 16px; margin-bottom:6px; }
.info-banner {
    background:linear-gradient(135deg,#1a1a2e,#0f3460); border-radius:16px;
    padding:40px 48px; text-align:center; color:#fff; margin:60px auto; max-width:560px;
}
.info-banner h2 { color:#fff; margin-bottom:8px; font-size:22px; }
.info-banner p  { color:#aac4e8; font-size:14px; margin:4px 0; }
.stTabs [data-baseweb="tab-list"] {
    gap:4px; background:rgba(255,255,255,0.7); border-radius:10px; padding:4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius:8px !important; font-size:12px !important;
    font-weight:600 !important; padding:6px 14px !important;
}
::-webkit-scrollbar { width:5px; height:5px; }
::-webkit-scrollbar-track { background:#f0f2f6; }
::-webkit-scrollbar-thumb { background:#c0c0c0; border-radius:3px; }
#MainMenu { display:none; }
footer    { display:none; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
WEIGHTS = {
    "배송":0.30,"취소/반품/교환":0.25,"결제":0.20,
    "상품/주문":0.12,"회원/계정":0.08,"기타":0.05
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
    "📈 트렌드": [
        ("📅","채널트렌드"),("🏷️","브랜드트렌드"),("🗂️","유형트렌드"),
    ],
}
PERIOD_MAP = {"월별":"월명","주차별":"주차명","일별":"일자_str"}


# ─────────────────────────────────────────────
# 날짜 프리셋 콜백
# ─────────────────────────────────────────────
def _cb_set_dates(start, end):
    st.session_state["_ps"] = start
    st.session_state["_pe"] = end
    st.session_state["_date_ver"] = st.session_state.get("_date_ver", 0) + 1


# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────
@st.cache_data(show_spinner="📂 데이터 로딩 중...")
def load_data(file_bytes: bytes) -> pd.DataFrame:
    df = pd.read_excel(io.BytesIO(file_bytes))
    rename_map = {}
    for std, aliases in COL_ALIASES.items():
        for col in df.columns:
            if col.strip() in aliases and std not in rename_map.values():
                rename_map[col] = std; break
    df = df.rename(columns=rename_map)
    required = ["일자","브랜드","채널","대분류","중분류","소분류"]
    missing  = [c for c in required if c not in df.columns]
    if missing:
        st.error(f"❌ 필수 컬럼 누락: {missing}"); st.stop()
    df["일자"]     = pd.to_datetime(df["일자"], errors="coerce")
    df             = df.dropna(subset=["일자"])
    df["월명"]     = df["일자"].dt.strftime("%m월")
    df["월순서"]   = df["일자"].dt.month
    df["주차명"]   = df["일자"].apply(lambda d: f"{d.month:02d}월 {(d.day-1)//7+1}주")
    df["일자_str"] = df["일자"].dt.strftime("%Y-%m-%d")
    if "플랫폼" not in df.columns: df["플랫폼"] = ""
    df.loc[df["채널"]!="게시판","플랫폼"] = ""
    df["플랫폼"] = df["플랫폼"].fillna("").astype(str)
    df["대분류"] = df["대분류"].fillna("기타").astype(str)
    df["중분류"] = df["중분류"].fillna("-").astype(str)
    df["소분류"] = df["소분류"].fillna("-").astype(str)
    return df


# ─────────────────────────────────────────────
# UTILITIES
# ─────────────────────────────────────────────
def filter_df(df, dr, brands, channels):
    m = (df["일자"]>=pd.Timestamp(dr[0]))&(df["일자"]<=pd.Timestamp(dr[1]))
    if brands:   m &= df["브랜드"].isin(brands)
    if channels: m &= df["채널"].isin(channels)
    return df[m].copy()

def calc_z(series):
    if len(series)<2 or series.std()==0:
        return pd.Series([0.0]*len(series), index=series.index)
    return (series-series.mean())/series.std()

def make_color_map(keys):
    return {k: COLORS[i%len(COLORS)] for i,k in enumerate(sorted(keys))}

def kpi_card(label, value, sub="", delta=None, color="#3498db"):
    dh=""
    if delta is not None:
        a="▲" if delta>0 else "▼"; dc="#e74c3c" if delta>0 else "#27ae60"
        dh=f'<div class="kpi-delta" style="color:{dc}">{a} {abs(delta):.1f}%</div>'
    sh=f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:{color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>{sh}{dh}
    </div>""", unsafe_allow_html=True)

def sec(title):
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)

def compact_table(data, height=280):
    st.dataframe(data, use_container_width=True, height=height)

def chart_cfg(fig, h=340):
    fig.update_layout(
        height=h, margin=dict(t=10,b=40,l=0,r=10),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,
                    xanchor="right",x=1,font=dict(size=11)),
        font=dict(size=11),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig

def hmap_fig(pivot, scale, h=480):
    fig = px.imshow(pivot, aspect="auto", color_continuous_scale=scale,
                    labels={"color":"건수"}, text_auto=True)
    fig.update_layout(height=h, margin=dict(t=10,b=10,l=0,r=0),
                      font=dict(size=10),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def topn_controls(key_prefix, max_n=20, default_n=10):
    """
    max_n <= 3 이면 슬라이더 없이 전체 반환.
    슬라이더 min=3, max=safe_max(최소 4), value 안전 보장.
    """
    if max_n <= 3:
        st.caption(f"항목 수({max_n}개) — 전체 표시")
        return None
    safe_max     = max(4, min(max_n, 50))
    safe_default = max(3, min(default_n, safe_max))
    c1, c2 = st.columns([3,2])
    with c1:
        n = st.slider("Top-N 표시", 3, safe_max, safe_default,
                      key=f"{key_prefix}_topn")
    with c2:
        show_all = st.checkbox("전체 보기", key=f"{key_prefix}_showall")
    return None if show_all else n

def drilldown(df, pfx):
    c1,c2,c3 = st.columns(3)
    with c1:
        cats = ["전체"]+sorted(df["대분류"].dropna().unique())
        sc   = st.selectbox("대분류 필터", cats, key=f"{pfx}_c")
    fdf = df if sc=="전체" else df[df["대분류"]==sc]
    with c2:
        mids = ["전체"]+sorted(fdf["중분류"].dropna().unique())
        sm   = st.selectbox("중분류 필터", mids, key=f"{pfx}_m")
    fdf = fdf if sm=="전체" else fdf[fdf["중분류"]==sm]
    with c3:
        subs = ["전체"]+sorted(fdf["소분류"].dropna().unique())
        ss   = st.selectbox("소분류 필터", subs, key=f"{pfx}_s")
    fdf = fdf if ss=="전체" else fdf[fdf["소분류"]==ss]
    return fdf

def sort_month_cols(cols):
    try:    return sorted(cols, key=lambda x: int(x.replace("월","")))
    except: return sorted(cols)

def sort_week_idx(idx):
    def key(x):
        try:
            p=x.split("월")
            return (int(p[0]), int(p[1].replace("주","").strip()))
        except: return (0,0)
    return sorted(idx, key=key)

# ─────────────────────────────────────────────
# ★ 핵심 수정: 증감 계산 — pct_change 대신 직접 계산
#   첫 컬럼 NaN 문제 근본 해결
#   실수치(건수)도 함께 반환
# ─────────────────────────────────────────────
def calc_change_table(pivot: pd.DataFrame):
    """
    pivot: 행=분류, 열=기간(월/주/일), 값=건수

    반환:
      pct_df  : 증감율(%) — 첫 컬럼은 "-"(비교대상 없음)
      abs_df  : 증감 건수 — 첫 컬럼은 0
      raw_df  : 원본 건수
    """
    cols = pivot.columns.tolist()
    raw_df = pivot.copy()

    abs_df = pd.DataFrame(index=pivot.index, columns=cols, dtype=float)
    pct_df = pd.DataFrame(index=pivot.index, columns=cols, dtype=object)

    for i, col in enumerate(cols):
        if i == 0:
            # 첫 기간: 비교 대상 없음 → 원본 건수 그대로 / 증감율 "-"
            abs_df[col] = 0.0
            pct_df[col] = "-"
        else:
            prev = pivot[cols[i-1]]
            curr = pivot[col]
            diff = curr - prev
            abs_df[col] = diff

            # 증감율: 이전값 0이면 "신규" 표기
            def safe_pct(d, p):
                if p == 0:
                    return "신규" if d > 0 else "-"
                return round(d / p * 100, 1)

            pct_df[col] = [safe_pct(diff.iloc[r], prev.iloc[r])
                           for r in range(len(diff))]

    return pct_df, abs_df, raw_df


def make_change_heatmap(pivot: pd.DataFrame, title: str):
    """
    증감 히트맵: 원본 건수를 색상으로, 증감율을 텍스트로 표시
    ★ 첫 컬럼은 원본 건수 + "기준" 텍스트
    """
    pct_df, abs_df, raw_df = calc_change_table(pivot)
    cols = pivot.columns.tolist()

    # 히트맵용 수치 매트릭스 (첫 컬럼=0, 나머지=증감건수)
    heat_vals = abs_df.copy()
    heat_vals[cols[0]] = raw_df[cols[0]]   # 첫 컬럼은 원본 건수로 채워 색상 표현

    # 텍스트 매트릭스
    text_mat = []
    for row_idx in pivot.index:
        row_txt = []
        for i, col in enumerate(cols):
            raw_v = int(raw_df.loc[row_idx, col])
            if i == 0:
                row_txt.append(f"{raw_v}건<br>(기준)")
            else:
                pct_v = pct_df.loc[row_idx, col]
                abs_v = int(abs_df.loc[row_idx, col])
                sign  = "+" if abs_v > 0 else ""
                if pct_v == "-":
                    row_txt.append(f"{raw_v}건<br>({sign}{abs_v})")
                elif pct_v == "신규":
                    row_txt.append(f"{raw_v}건<br>(신규)")
                else:
                    row_txt.append(f"{raw_v}건<br>({sign}{pct_v}%)")
        text_mat.append(row_txt)

    fig = go.Figure(go.Heatmap(
        z=heat_vals.values.astype(float),
        x=cols,
        y=pivot.index.tolist(),
        text=text_mat,
        texttemplate="%{text}",
        textfont=dict(size=9),
        colorscale="Blues",
        showscale=True,
        colorbar=dict(title="건수"),
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=13)),
        height=max(300, len(pivot)*38+80),
        margin=dict(t=40,b=10,l=0,r=0),
        font=dict(size=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(side="top"),
    )
    return fig, pct_df, abs_df, raw_df


def make_safe_pct_line(grp: pd.DataFrame, metric: str):
    """트렌드 라인용 — 비중/Z-Score/건수 변환, 0나누기 방지"""
    if metric == "비중(%)":
        col_sum = grp.sum(axis=0).replace(0, np.nan)
        return (grp.div(col_sum)*100).round(1).fillna(0), "비중(%)"
    elif metric == "Z-Score":
        return grp.apply(calc_z, axis=1), "Z-Score"
    return grp, "건수"


# ─────────────────────────────────────────────
# PAGE 1 — 전체현황
# ─────────────────────────────────────────────
def page_overview(df):
    st.markdown('<div class="page-title">📊 전체현황</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">필터 적용 기간 내 VOC 데이터 전체 요약</div>',
                unsafe_allow_html=True)

    c1,c2,c3,c4 = st.columns(4)
    bp = df[df["채널"]=="게시판"]["플랫폼"].replace("",pd.NA).dropna().nunique()
    with c1: kpi_card("총 VOC 건수",  f"{len(df):,}건",
                      sub=f"브랜드 {df['브랜드'].nunique()}개 합산", color="#3498db")
    with c2: kpi_card("브랜드 수",    f"{df['브랜드'].nunique()}개",
                      sub="활성 브랜드", color="#27ae60")
    with c3: kpi_card("채널 수",      f"{df['채널'].nunique()}개",
                      sub="인입 채널 유형", color="#e67e22")
    with c4: kpi_card("게시판 플랫폼",f"{bp}개",
                      sub="게시판 채널 한정", color="#9b59b6")

    st.markdown("<br>", unsafe_allow_html=True)
    ca, cb = st.columns(2)
    with ca:
        sec("채널별 비중")
        d = (df.groupby("채널").size().reset_index(name="건수")
               .sort_values("건수", ascending=False))
        fig = px.pie(d, names="채널", values="건수", hole=0.55,
                     color_discrete_sequence=COLORS)
        fig.update_traces(textposition="inside", textinfo="percent+label",
                          textfont_size=11)
        fig.update_layout(height=280, margin=dict(t=0,b=0,l=0,r=0),
                          legend=dict(font=dict(size=10),orientation="v",x=1))
        st.plotly_chart(fig, use_container_width=True)

    with cb:
        sec("대분류별 비중")
        # ★ 기타(묶음) 없음 — Top-N만 잘라서 표시
        n_cat = topn_controls("ov_cat", max_n=df["대분류"].nunique(), default_n=8)
        d2 = df.groupby("대분류").size().sort_values(ascending=False)
        if n_cat:
            d2 = d2.head(n_cat)          # 나머지는 조용히 버림
        d2 = d2.reset_index(); d2.columns = ["대분류","건수"]
        fig2 = px.pie(d2, names="대분류", values="건수", hole=0.55,
                      color_discrete_sequence=COLORS)
        fig2.update_traces(textposition="inside", textinfo="percent+label",
                           textfont_size=10)
        fig2.update_layout(height=280, margin=dict(t=0,b=0,l=0,r=0),
                           legend=dict(font=dict(size=10),orientation="v",x=1))
        st.plotly_chart(fig2, use_container_width=True)

    sec("월별 VOC 추이")
    month_order = df.groupby("월명")["월순서"].first().sort_values().index.tolist()
    tr  = df.groupby(["월명","대분류"]).size().reset_index(name="건수")
    fig3 = px.bar(tr, x="월명", y="건수", color="대분류",
                  barmode="stack",
                  color_discrete_map=make_color_map(df["대분류"].unique()),
                  category_orders={"월명": month_order})
    chart_cfg(fig3, h=320)
    st.plotly_chart(fig3, use_container_width=True)

    sec("브랜드별 인입량")
    n_br = topn_controls("ov_br", max_n=df["브랜드"].nunique(), default_n=15)
    bd   = (df.groupby("브랜드").size().reset_index(name="건수")
              .sort_values("건수", ascending=False))
    if n_br: bd = bd.head(n_br)
    fig4 = px.bar(bd, x="브랜드", y="건수", color="브랜드",
                  color_discrete_sequence=COLORS, text="건수")
    fig4.update_traces(textposition="outside", textfont_size=10)
    chart_cfg(fig4, h=300)
    fig4.update_layout(showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

    with st.expander("📋 브랜드별 요약 테이블", expanded=False):
        bd_f = (df.groupby("브랜드").size().reset_index(name="건수")
                  .sort_values("건수", ascending=False))
        bd_f["비중(%)"] = (bd_f["건수"]/bd_f["건수"].sum()*100).round(1)
        compact_table(bd_f, height=300)


# ─────────────────────────────────────────────
# PAGE 2 — 비중분석
# ─────────────────────────────────────────────
def page_weight(df):
    st.markdown('<div class="page-title">📈 비중분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">브랜드·채널·플랫폼별 문의유형 비중 분포</div>',
                unsafe_allow_html=True)

    t1, t2, t3 = st.tabs(["🏷️ 브랜드별","📡 채널별","🌐 플랫폼별"])

    def stacked_pct(df_in, row_col, key_pfx, h=380):
        n = topn_controls(key_pfx, max_n=df_in[row_col].nunique(), default_n=12)
        p = df_in.groupby([row_col,"대분류"]).size().unstack(fill_value=0)
        p = p.loc[p.sum(axis=1).sort_values(ascending=False).index]
        if n: p = p.head(n)
        pp  = (p.div(p.sum(axis=1),axis=0)*100).round(1)
        mlt = pp.reset_index().melt(id_vars=row_col, var_name="대분류", value_name="비중")
        fig = px.bar(
            mlt, x=row_col, y="비중", color="대분류", barmode="stack",
            color_discrete_map=make_color_map(df_in["대분류"].unique()),
            labels={"비중":"%"},
            text=mlt["비중"].apply(lambda v: f"{v:.0f}" if v>=5 else ""),
        )
        fig.update_traces(textposition="inside", textfont_size=9)
        chart_cfg(fig, h=h)
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("📋 수치 테이블", expanded=False):
            compact_table(pp, height=260)

    with t1: stacked_pct(df, "브랜드", "wt_br", h=380)
    with t2: stacked_pct(df, "채널",   "wt_ch", h=300)
    with t3:
        bd = df[df["채널"]=="게시판"]
        if bd.empty: st.info("📭 게시판 채널 데이터가 없습니다.")
        else:        stacked_pct(bd, "플랫폼", "wt_pl", h=320)


# ─────────────────────────────────────────────
# PAGE 3 — 증감분석  ★ 완전 재작성
# ─────────────────────────────────────────────
def page_change(df):
    st.markdown('<div class="page-title">📉 증감분석</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-sub">'
        '기간별 VOC 증감 — 건수(색상) + 전기대비 증감율(텍스트) 동시 표시'
        '</div>', unsafe_allow_html=True)

    period = st.radio("기간 단위", list(PERIOD_MAP.keys()),
                      horizontal=True, key="chp")
    pc = PERIOD_MAP[period]

    # ── 탭 3개: 브랜드 / 채널 / 대분류
    t1, t2, t3 = st.tabs(["🏷️ 브랜드별","📡 채널별","🗂️ 대분류별"])

    def render_change_tab(row_dim: str, tab_key: str):
        """공통 증감 렌더러"""
        pivot = df.groupby([row_dim, pc]).size().unstack(fill_value=0)

        # 기간 컬럼 정렬
        if pc == "월명":   pivot = pivot[sort_month_cols(pivot.columns)]
        if pc == "주차명": pivot = pivot[sort_week_idx(pivot.columns)]

        # Top-N (행 기준, 총합 내림차순)
        pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
        n = topn_controls(tab_key, max_n=len(pivot), default_n=15)
        if n: pivot = pivot.head(n)

        fig, pct_df, abs_df, raw_df = make_change_heatmap(pivot, f"{row_dim}별 증감 현황")
        st.plotly_chart(fig, use_container_width=True)

        # 라인 차트 (절대 건수 추이)
        sec(f"{row_dim}별 건수 추이")
        cmap = make_color_map(pivot.index.tolist())
        fig2 = go.Figure()
        for item in pivot.index:
            fig2.add_trace(go.Scatter(
                x=pivot.columns.tolist(),
                y=pivot.loc[item].values,
                mode="lines+markers", name=item,
                line=dict(color=cmap.get(item,"#888"), width=2),
                marker=dict(size=7),
            ))
        fig2.update_layout(
            height=300, hovermode="x unified",
            margin=dict(t=10,b=40,l=0,r=10),
            legend=dict(orientation="h",yanchor="bottom",y=1.02,
                        xanchor="right",x=1,font=dict(size=10)),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        )
        fig2.update_xaxes(showgrid=True, gridcolor="#eee")
        fig2.update_yaxes(showgrid=True, gridcolor="#eee")
        st.plotly_chart(fig2, use_container_width=True)

        # 수치 테이블
        with st.expander("📋 원본 건수 테이블", expanded=False):
            compact_table(raw_df, height=280)
        with st.expander("📋 전기대비 증감율(%) 테이블", expanded=False):
            # 첫 컬럼은 "-"(기준), 나머지는 수치
            compact_table(pct_df, height=280)

    with t1: render_change_tab("브랜드", "ch_br")
    with t2: render_change_tab("채널",   "ch_ch")
    with t3: render_change_tab("대분류", "ch_cat")


# ─────────────────────────────────────────────
# PAGE 4 — 히트맵
# ─────────────────────────────────────────────
def page_heatmap(df):
    st.markdown('<div class="page-title">🌡️ 히트맵</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">교차 집계 히트맵 — 색상 농도로 집중도 파악</div>',
                unsafe_allow_html=True)

    t1,t2,t3,t4 = st.tabs(["브랜드×대분류","브랜드×채널","브랜드×플랫폼","주차×브랜드"])
    with t1:
        pv = df.pivot_table(index="브랜드",columns="대분류",aggfunc="size",fill_value=0)
        st.plotly_chart(hmap_fig(pv,"Blues"), use_container_width=True)
    with t2:
        pv2 = df.pivot_table(index="브랜드",columns="채널",aggfunc="size",fill_value=0)
        st.plotly_chart(hmap_fig(pv2,"Greens"), use_container_width=True)
    with t3:
        bd = df[df["채널"]=="게시판"]
        if bd.empty: st.info("📭 게시판 데이터 없음")
        else:
            pv3 = bd.pivot_table(index="브랜드",columns="플랫폼",
                                  aggfunc="size",fill_value=0)
            st.plotly_chart(hmap_fig(pv3,"Oranges"), use_container_width=True)
    with t4:
        pv4 = df.pivot_table(index="주차명",columns="브랜드",
                              aggfunc="size",fill_value=0)
        pv4 = pv4.loc[sort_week_idx(pv4.index)]
        st.plotly_chart(hmap_fig(pv4,"Purples",
                                  h=max(360,len(pv4)*28+60)),
                        use_container_width=True)


# ─────────────────────────────────────────────
# PAGE 5 — 교차분석
# ─────────────────────────────────────────────
def page_cross(df):
    st.markdown('<div class="page-title">🔀 교차분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">두 차원의 교차 집계 + 드릴다운 필터</div>',
                unsafe_allow_html=True)

    cc1,cc2,cc3,_ = st.columns([2,2,2,1])
    with cc1: x  = st.selectbox("X축",["브랜드","채널","플랫폼","대분류","중분류"],key="cx")
    with cc2: y  = st.selectbox("Y축",["대분류","중분류","소분류","채널","브랜드"], key="cy")
    with cc3: ct = st.selectbox("차트 유형",["히트맵","바차트"],key="cct")

    st.markdown("**🔍 드릴다운 필터**")
    fdf = drilldown(df, "cross")
    if x=="플랫폼": fdf = fdf[fdf["채널"]=="게시판"]

    try:
        pv = fdf.pivot_table(index=x, columns=y, aggfunc="size", fill_value=0)
        if ct=="히트맵":
            fig = px.imshow(pv, aspect="auto",
                            color_continuous_scale="RdBu_r",
                            labels={"color":"건수"}, text_auto=True)
            fig.update_layout(height=max(320,len(pv)*30+80),
                              margin=dict(t=10,b=10,l=0,r=0), font=dict(size=10))
        else:
            mlt = pv.reset_index().melt(id_vars=x, var_name=y, value_name="건수")
            fig = px.bar(mlt, x=x, y="건수", color=y,
                         barmode="stack",
                         color_discrete_map=make_color_map(mlt[y].unique()))
            chart_cfg(fig, h=420)
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"차트 오류: {e}")

    with st.expander("📋 소분류 드릴다운 테이블", expanded=False):
        sub = (fdf.groupby(["대분류","중분류","소분류"])
                  .size().reset_index(name="건수")
                  .sort_values("건수", ascending=False))
        tot = sub["건수"].sum()
        sub["비중(%)"] = (sub["건수"]/tot*100).round(1) if tot>0 else 0
        compact_table(sub, height=340)


# ─────────────────────────────────────────────
# PAGE 6 — Z-Score
# ─────────────────────────────────────────────
def page_zscore(df):
    st.markdown('<div class="page-title">📐 Z-Score 분석</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">가중 Z-Score 기반 이상값 감지 및 CRI 위험도 순위</div>',
                unsafe_allow_html=True)

    t1,t2 = st.tabs(["🏷️ 브랜드별 Z-Score","🗂️ 대분류별 Z-Score"])

    with t1:
        bv  = df.groupby(["브랜드","대분류"]).size().unstack(fill_value=0)
        zd  = bv.apply(calc_z, axis=0)
        wts = [WEIGHTS.get(c,0.05) for c in zd.columns]
        cri = zd.abs().mul(wts).sum(axis=1).sort_values(ascending=False)

        ca,cb = st.columns([1,2])
        with ca:
            sec("🏆 CRI 위험도 순위")
            cri_df = pd.DataFrame({
                "CRI 점수": cri.round(3),
                "등급": cri.apply(
                    lambda v: "🔴 위험" if v>=2.0
                    else("🟠 경고" if v>=1.5
                         else("🟡 주의" if v>=1.0 else "🟢 정상"))
                ),
            })
            compact_table(cri_df, height=460)
        with cb:
            sec("Z-Score 히트맵")
            fig = px.imshow(
                zd.T, aspect="auto",
                color_continuous_scale=["#27AE60","white","#E74C3C"],
                color_continuous_midpoint=0,
                labels={"color":"Z-Score"}, text_auto=".2f",
            )
            fig.update_layout(height=460,margin=dict(t=10,b=0,l=0,r=0),
                              font=dict(size=10))
            st.plotly_chart(fig, use_container_width=True)

        sec("CRI 바 차트")
        cb2 = cri.reset_index(); cb2.columns=["브랜드","CRI"]
        cb2["색상"] = cb2["CRI"].apply(
            lambda v:"#E74C3C" if v>=2.0
            else("#E67E22" if v>=1.5 else("#F1C40F" if v>=1.0 else"#27AE60")))
        fig_b = go.Figure(go.Bar(
            x=cb2["브랜드"], y=cb2["CRI"],
            marker_color=cb2["색상"],
            text=cb2["CRI"].round(2), textposition="outside",
            textfont=dict(size=10),
        ))
        for th,col,lbl in [(2.0,"#E74C3C","위험(2.0)"),
                           (1.5,"#E67E22","경고(1.5)"),
                           (1.0,"#F1C40F","주의(1.0)")]:
            fig_b.add_hline(y=th, line_dash="dash", line_color=col,
                            annotation_text=lbl, annotation_font_size=10)
        fig_b.update_layout(
            height=280, showlegend=False,
            margin=dict(t=10,b=40,l=0,r=10),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        )
        st.plotly_chart(fig_b, use_container_width=True)

    with t2:
        cv  = df.groupby(["대분류","브랜드"]).size().unstack(fill_value=0)
        zc  = cv.apply(calc_z, axis=1)
        fig2 = px.imshow(
            zc, aspect="auto",
            color_continuous_scale=["#27AE60","white","#E74C3C"],
            color_continuous_midpoint=0,
            labels={"color":"Z-Score"}, text_auto=".2f",
        )
        fig2.update_layout(height=max(320,len(zc)*36+80),
                           margin=dict(t=10,b=0,l=0,r=0), font=dict(size=10))
        st.plotly_chart(fig2, use_container_width=True)


# ─────────────────────────────────────────────
# PAGE 7 — ALERT
# ─────────────────────────────────────────────
def page_alert(df):
    st.markdown('<div class="page-title">🚨 이상 징후 알림판</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">CRI 임계값 기반 실시간 브랜드 위험 등급 알림</div>',
                unsafe_allow_html=True)

    bv  = df.groupby(["브랜드","대분류"]).size().unstack(fill_value=0)
    zd  = bv.apply(calc_z, axis=0)
    wts = [WEIGHTS.get(c,0.05) for c in zd.columns]
    cri = zd.abs().mul(wts).sum(axis=1)

    cr = cri[cri>=2.0].sort_values(ascending=False)
    wa = cri[(cri>=1.5)&(cri<2.0)].sort_values(ascending=False)
    wt = cri[(cri>=1.0)&(cri<1.5)].sort_values(ascending=False)
    ok = cri[cri<1.0].sort_values(ascending=False)

    k1,k2,k3,k4 = st.columns(4)
    with k1: kpi_card("🔴 CRITICAL",f"{len(cr)}건",color="#e74c3c")
    with k2: kpi_card("🟠 WARNING", f"{len(wa)}건",color="#e67e22")
    with k3: kpi_card("🟡 WATCH",   f"{len(wt)}건",color="#f1c40f")
    with k4: kpi_card("🟢 NORMAL",  f"{len(ok)}건",color="#27ae60")

    st.markdown("<br>",unsafe_allow_html=True)
    sec("전체 CRI 분포")
    all_cri = cri.reset_index(); all_cri.columns=["브랜드","CRI"]
    all_cri = all_cri.sort_values("CRI",ascending=True)
    all_cri["색상"] = all_cri["CRI"].apply(
        lambda v:"#E74C3C" if v>=2.0
        else("#E67E22" if v>=1.5 else("#F1C40F" if v>=1.0 else"#27AE60")))
    fig_g = go.Figure(go.Bar(
        y=all_cri["브랜드"], x=all_cri["CRI"],
        orientation="h", marker_color=all_cri["색상"],
        text=all_cri["CRI"].round(2), textposition="outside",
        textfont=dict(size=10),
    ))
    for th,col,lbl in [(2.0,"#E74C3C","위험"),(1.5,"#E67E22","경고"),(1.0,"#F1C40F","주의")]:
        fig_g.add_vline(x=th, line_dash="dash", line_color=col,
                        annotation_text=lbl, annotation_position="top")
    fig_g.update_layout(
        height=max(260,len(all_cri)*26+60),
        margin=dict(t=30,b=10,l=10,r=60), showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11), xaxis=dict(title="CRI 점수"),
    )
    st.plotly_chart(fig_g, use_container_width=True)

    st.markdown("---")
    sec("브랜드별 상세 알림")
    for b,v in cr.items():
        z_items=[f"<b>{c}</b> Z={zd.loc[b,c]:.2f}"
                 for c in zd.columns if abs(zd.loc[b,c])>=1.5]
        st.markdown(
            f'<div class="alert-c"><b>🔴 {b}</b> &nbsp; CRI:{v:.2f}'
            f'<br><small style="color:#c0392b">{" | ".join(z_items)}</small></div>',
            unsafe_allow_html=True)
    for b,v in wa.items():
        st.markdown(
            f'<div class="alert-w"><b>🟠 {b}</b> &nbsp; CRI:{v:.2f}</div>',
            unsafe_allow_html=True)
    for b,v in wt.items():
        st.markdown(
            f'<div class="alert-t"><b>🟡 {b}</b> &nbsp; CRI:{v:.2f}</div>',
            unsafe_allow_html=True)
    if not len(cr) and not len(wa) and not len(wt):
        st.markdown('<div class="alert-ok">✅ 이상 징후 없음</div>',
                    unsafe_allow_html=True)
    with st.expander("🟢 정상 브랜드",expanded=False):
        for b,v in ok.items():
            st.markdown(
                f'<div class="alert-ok" style="padding:6px 16px">'
                f'🟢 <b>{b}</b> &nbsp; CRI:{v:.2f}</div>',
                unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE 8 — 채널 트렌드
# ─────────────────────────────────────────────
def page_trend_channel(df):
    st.markdown('<div class="page-title">📅 채널 트렌드</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">기간 단위별 채널 인입량 추이</div>',
                unsafe_allow_html=True)

    co1,co2 = st.columns([2,3])
    with co1: period = st.radio("기간 단위",list(PERIOD_MAP.keys()),
                                horizontal=True, key="tch_p")
    with co2: metric = st.radio("지표",["건수","비중(%)","Z-Score"],
                                horizontal=True, key="tch_m")
    pc  = PERIOD_MAP[period]
    grp = df.groupby(["채널",pc]).size().unstack(fill_value=0)
    if pc=="월명":   grp = grp[sort_month_cols(grp.columns)]
    if pc=="주차명": grp = grp[sort_week_idx(grp.columns)]

    plot_data, y_lbl = make_safe_pct_line(grp, metric)
    cmap = make_color_map(plot_data.index.tolist())

    fig = go.Figure()
    for ch in plot_data.index:
        fig.add_trace(go.Scatter(
            x=plot_data.columns.tolist(), y=plot_data.loc[ch].values,
            mode="lines+markers", name=ch,
            line=dict(color=cmap.get(ch,"#888"),width=2.5), marker=dict(size=8),
        ))
    fig.update_layout(
        height=360, yaxis_title=y_lbl, hovermode="x unified",
        margin=dict(t=10,b=40,l=40,r=10),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,
                    xanchor="right",x=1,font=dict(size=11)),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(size=11),
    )
    fig.update_xaxes(showgrid=True,gridcolor="#eee",tickangle=-30)
    fig.update_yaxes(showgrid=True,gridcolor="#eee")
    st.plotly_chart(fig, use_container_width=True)

    sec("채널별 누적 볼륨")
    bar_melt = (grp.T.reset_index().rename(columns={"index":pc})
                    .melt(id_vars=pc,var_name="채널",value_name="건수"))
    fig2 = px.bar(bar_melt,x=pc,y="건수",color="채널",
                  barmode="stack",color_discrete_map=cmap)
    chart_cfg(fig2, h=260)
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("📋 수치 테이블",expanded=False):
        compact_table(plot_data.T.reset_index(), height=260)


# ─────────────────────────────────────────────
# PAGE 9 — 브랜드 트렌드
# ─────────────────────────────────────────────
def page_trend_brand(df):
    st.markdown('<div class="page-title">🏷️ 브랜드 트렌드</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">기간 단위별 브랜드 인입량 추이</div>',
                unsafe_allow_html=True)

    co1,co2 = st.columns([2,3])
    with co1: period = st.radio("기간 단위",list(PERIOD_MAP.keys()),
                                horizontal=True, key="tbr_p")
    with co2: metric = st.radio("지표",["건수","비중(%)","Z-Score"],
                                horizontal=True, key="tbr_m")
    pc  = PERIOD_MAP[period]
    grp = df.groupby(["브랜드",pc]).size().unstack(fill_value=0)
    if pc=="월명":   grp = grp[sort_month_cols(grp.columns)]
    if pc=="주차명": grp = grp[sort_week_idx(grp.columns)]

    n_br  = topn_controls("tbr", max_n=len(grp), default_n=10)
    total = grp.sum(axis=1).sort_values(ascending=False)
    if n_br: grp = grp.loc[total.head(n_br).index]

    plot_data, y_lbl = make_safe_pct_line(grp, metric)
    cmap = make_color_map(plot_data.index.tolist())

    fig = go.Figure()
    for br in plot_data.index:
        fig.add_trace(go.Scatter(
            x=plot_data.columns.tolist(), y=plot_data.loc[br].values,
            mode="lines+markers", name=br,
            line=dict(color=cmap.get(br,"#888"),width=2), marker=dict(size=7),
        ))
    fig.update_layout(
        height=380, yaxis_title=y_lbl, hovermode="x unified",
        margin=dict(t=10,b=40,l=40,r=10),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,
                    xanchor="right",x=1,font=dict(size=10)),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(size=11),
    )
    fig.update_xaxes(showgrid=True,gridcolor="#eee",tickangle=-30)
    fig.update_yaxes(showgrid=True,gridcolor="#eee")
    st.plotly_chart(fig, use_container_width=True)

    sec("전체 기간 브랜드 비중")
    pie_d = total
    if n_br: pie_d = pie_d.head(n_br)     # ★ 기타(묶음) 없음
    pie_df = pie_d.reset_index(); pie_df.columns=["브랜드","건수"]
    fig2 = px.pie(pie_df,names="브랜드",values="건수",hole=0.50,
                  color_discrete_sequence=COLORS)
    fig2.update_traces(textposition="inside",textinfo="percent+label",textfont_size=10)
    fig2.update_layout(height=300,margin=dict(t=0,b=0,l=0,r=0),
                       legend=dict(font=dict(size=10),orientation="v",x=1))
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("📋 수치 테이블",expanded=False):
        compact_table(plot_data.T.reset_index(), height=260)


# ─────────────────────────────────────────────
# PAGE 10 — 문의유형 트렌드
# ─────────────────────────────────────────────
def page_trend_type(df):
    st.markdown('<div class="page-title">🗂️ 문의유형 트렌드</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">대/중/소 분류별 기간 추이 — 계층형 드릴다운 지원</div>',
                unsafe_allow_html=True)

    co1,co2 = st.columns([2,3])
    with co1: period = st.radio("기간 단위",list(PERIOD_MAP.keys()),
                                horizontal=True, key="tty_p")
    with co2: metric = st.radio("지표",["건수","비중(%)","Z-Score"],
                                horizontal=True, key="tty_m")
    pc = PERIOD_MAP[period]

    st.markdown("**🔍 분류 계층 선택**")
    hc1,hc2,hc3 = st.columns(3)
    with hc1: level = st.selectbox("분석 레벨",["대분류","중분류","소분류"],key="tty_lv")
    with hc2:
        cat_f   = ["전체"]+sorted(df["대분류"].dropna().unique())
        sel_cat = st.selectbox("대분류 필터",cat_f,key="tty_cat")
    fdf = df if sel_cat=="전체" else df[df["대분류"]==sel_cat]
    with hc3:
        if level=="소분류":
            mid_f   = ["전체"]+sorted(fdf["중분류"].dropna().unique())
            sel_mid = st.selectbox("중분류 필터",mid_f,key="tty_mid")
            fdf = fdf if sel_mid=="전체" else fdf[fdf["중분류"]==sel_mid]
        else:
            st.empty()

    n_type = topn_controls("tty", max_n=max(1,fdf[level].nunique()), default_n=10)
    grp    = fdf.groupby([level,pc]).size().unstack(fill_value=0)
    if pc=="월명":   grp = grp[sort_month_cols(grp.columns)]
    if pc=="주차명": grp = grp[sort_week_idx(grp.columns)]

    top_keys = grp.sum(axis=1).nlargest(n_type).index if n_type else grp.index
    grp      = grp.loc[top_keys]

    plot_data, y_lbl = make_safe_pct_line(grp, metric)
    cmap = make_color_map(plot_data.index.tolist())

    fig = go.Figure()
    for cat in plot_data.index:
        fig.add_trace(go.Scatter(
            x=plot_data.columns.tolist(), y=plot_data.loc[cat].values,
            mode="lines+markers", name=cat,
            line=dict(color=cmap.get(cat,"#888"),width=2), marker=dict(size=7),
        ))
    fig.update_layout(
        height=360, yaxis_title=y_lbl, hovermode="x unified",
        margin=dict(t=10,b=40,l=40,r=10),
        legend=dict(orientation="h",yanchor="bottom",y=1.02,
                    xanchor="right",x=1,font=dict(size=10)),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(size=11),
    )
    fig.update_xaxes(showgrid=True,gridcolor="#eee",tickangle=-30)
    fig.update_yaxes(showgrid=True,gridcolor="#eee")
    st.plotly_chart(fig, use_container_width=True)

    sec(f"{level}별 누적 볼륨")
    bar_melt = fdf.groupby([level,pc]).size().reset_index(name="건수")
    bar_melt = bar_melt[bar_melt[level].isin(top_keys)]
    fig2 = px.bar(bar_melt,x=pc,y="건수",color=level,
                  barmode="stack",color_discrete_map=cmap)
    chart_cfg(fig2, h=260)
    st.plotly_chart(fig2, use_container_width=True)

    sec(f"{level} 전체 기간 볼륨 순위")
    rank = (fdf.groupby(level).size().reset_index(name="건수").sort_values("건수"))
    rank = rank[rank[level].isin(top_keys)]
    fig3 = px.bar(rank,y=level,x="건수",orientation="h",
                  color=level,color_discrete_map=cmap,text="건수")
    fig3.update_traces(textposition="outside",textfont_size=10)
    fig3.update_layout(
        height=max(240,len(rank)*28+60),
        margin=dict(t=10,b=10,l=0,r=60), showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(size=11),
    )
    st.plotly_chart(fig3, use_container_width=True)

    with st.expander("📋 수치 테이블",expanded=False):
        compact_table(plot_data.T.reset_index(), height=260)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:6px 0 10px">
            <span style="font-size:30px">📊</span>
            <div style="font-size:15px;font-weight:800;color:#fff;
                        letter-spacing:0.5px;margin-top:2px">VOC 분석기</div>
            <div style="font-size:10px;color:#7a9cc6;margin-top:1px">
                문의유형 인입 분석 대시보드</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        st.markdown('<span class="sb-group-header">📁 데이터</span>',
                    unsafe_allow_html=True)
        uploaded = st.file_uploader("Excel 파일 업로드",
                                    type=["xlsx","xls"], key="uploader")
        if uploaded is not None:
            fb = uploaded.read()
            if ("file_id" not in st.session_state
                    or st.session_state.file_id != uploaded.file_id):
                st.session_state.file_id = uploaded.file_id
                st.session_state.df_raw  = load_data(fb)
                st.session_state.pop("_ps", None)
                st.session_state.pop("_pe", None)
                st.session_state.pop("_date_ver", None)
            st.success(f"✅ {uploaded.name}")

        if "df_raw" in st.session_state:
            df_raw = st.session_state.df_raw
            min_d  = df_raw["일자"].min().date()
            max_d  = df_raw["일자"].max().date()
            st.markdown("---")

            st.markdown('<span class="sb-group-header">📅 날짜 필터</span>',
                        unsafe_allow_html=True)
            qc1,qc2,qc3 = st.columns(3)
            with qc1:
                st.button("7일",  key="q7",  on_click=_cb_set_dates,
                          args=(max_d-timedelta(days=6), max_d))
            with qc2:
                st.button("30일", key="q30", on_click=_cb_set_dates,
                          args=(max_d-timedelta(days=29), max_d))
            with qc3:
                st.button("전체", key="qall",on_click=_cb_set_dates,
                          args=(min_d, max_d))

            ver = st.session_state.get("_date_ver", 0)
            ps  = st.session_state.get("_ps", min_d)
            pe  = st.session_state.get("_pe", max_d)
            ps  = max(min_d, min(max_d, ps))
            pe  = max(min_d, min(max_d, pe))
            if ps > pe: ps = pe

            d_start = st.date_input("시작일", value=ps,
                                    min_value=min_d, max_value=max_d,
                                    key=f"ds_{ver}")
            d_end   = st.date_input("종료일", value=pe,
                                    min_value=min_d, max_value=max_d,
                                    key=f"de_{ver}")
            st.markdown("---")

            st.markdown('<span class="sb-group-header">🏷️ 브랜드 필터</span>',
                        unsafe_allow_html=True)
            all_b = sorted(df_raw["브랜드"].dropna().unique())
            sel_b = st.multiselect("브랜드 선택", all_b, default=[],
                                   key="sb", placeholder="미선택 = 전체")

            st.markdown('<span class="sb-group-header">📡 채널 필터</span>',
                        unsafe_allow_html=True)
            all_c = sorted(df_raw["채널"].dropna().unique())
            sel_c = st.multiselect("채널 선택", all_c, default=[],
                                   key="sc", placeholder="미선택 = 전체")

            st.session_state.filters = (d_start, d_end, sel_b, sel_c)
            st.markdown("---")

        if "menu" not in st.session_state:
            st.session_state.menu = "전체현황"

        for group_name, items in MENU_GROUPS.items():
            st.markdown(f'<span class="sb-group-header">{group_name}</span>',
                        unsafe_allow_html=True)
            for icon, name in items:
                is_active = st.session_state.menu == name
                label     = f"▶ {icon}  {name}" if is_active else f"    {icon}  {name}"
                if st.button(label, key=f"m_{name}"):
                    st.session_state.menu = name
                    st.rerun()

        st.markdown("---")
        st.markdown("""
        <div style="text-align:center">
            <span style="font-size:9px;color:#4a6fa5">
                VOC Analyzer v2.5 · Enhanced Edition
            </span>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
PAGE_ROUTER = {
    "전체현황":     page_overview,
    "비중분석":     page_weight,
    "증감분석":     page_change,
    "히트맵":       page_heatmap,
    "교차분석":     page_cross,
    "Z-Score":      page_zscore,
    "ALERT":        page_alert,
    "채널트렌드":   page_trend_channel,
    "브랜드트렌드": page_trend_brand,
    "유형트렌드":   page_trend_type,
}

def main():
    render_sidebar()

    if "df_raw" not in st.session_state:
        st.markdown("""
        <div class="info-banner">
            <h2>📊 VOC 문의유형 분석기</h2>
            <p style="font-size:15px;color:#c8daf5;margin:8px 0 16px">
                왼쪽 사이드바에서 Excel 파일을 업로드하세요
            </p>
            <hr style="border-color:rgba(255,255,255,0.15);margin:14px 0">
            <p><b style="color:#7ab3e8">필수 컬럼</b></p>
            <p>일자 | 브랜드 | 채널 | 대분류 | 중분류 | 소분류</p>
            <br>
            <p><b style="color:#7ab3e8">선택 컬럼 (게시판 한정)</b></p>
            <p>플랫폼</p>
        </div>
        """, unsafe_allow_html=True)
        return

    df_raw = st.session_state.df_raw
    d_start,d_end,sel_b,sel_c = st.session_state.get(
        "filters",
        (df_raw["일자"].min().date(), df_raw["일자"].max().date(),[],[])
    )
    df = filter_df(df_raw,(d_start,d_end),sel_b,sel_c)

    if df.empty:
        st.warning("⚠️ 선택한 필터 조건에 해당하는 데이터가 없습니다.")
        return

    menu = st.session_state.get("menu","전체현황")
    PAGE_ROUTER.get(menu, page_overview)(df)

if __name__ == "__main__":
    main()

