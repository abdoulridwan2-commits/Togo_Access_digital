import re
import textwrap
from pathlib import Path

import folium
import geopandas as gpd
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster


_streamlit_markdown = st.markdown


def render_markdown(body, *args, **kwargs):
    """Normalise les blocs HTML avant leur rendu par Streamlit."""
    if kwargs.get("unsafe_allow_html") and "<div" in body:
        html_renderer = getattr(st, "html", None)
        if html_renderer is not None:
            return html_renderer(body)

        body = re.sub(r">\s+<", "><", body)

    return _streamlit_markdown(body, *args, **kwargs)


st.markdown = render_markdown


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Togo Digital Access",
    page_icon="📡",
    layout="wide",
)


# ============================================================
# CHEMINS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "processed" / "priorites_prefectures.csv"
PREFECTURES_PATH = BASE_DIR / "data" / "processed" / "prefectures_adm2.geojson"
MOBILE_MONEY_PATH = BASE_DIR / "data" / "processed" / "agents_mobile_money.csv"


# ============================================================
# STYLE
# ============================================================

st.markdown(
    textwrap.dedent(
        """
    <style>

    .stApp {
        background:
            linear-gradient(180deg, #f4f7fb 0%, #ffffff 46%, #f8fafc 100%);
        color: #172033;
    }

    .main .block-container {
        max-width: 1380px;
        padding-top: 1.2rem;
        padding-bottom: 3rem;
    }

    /* HERO */

    .hero {
        padding: 2.2rem 2.5rem;
        border-radius: 22px;
        margin-bottom: 1.25rem;

        background:
            linear-gradient(
                135deg,
                #102a43 0%,
                #0b4f6c 58%,
                #087e8b 100%
            );

        color: white;

        box-shadow: 0 18px 45px rgba(16, 42, 67, 0.20);
        border: 1px solid rgba(255,255,255,0.12);
    }

    .hero-title {
        font-size: 2.65rem;
        font-weight: 800;
        letter-spacing: 0;
        margin-bottom: 0.4rem;
    }

    .hero-subtitle {
        font-size: 1.25rem;
        color: #d8f3f0;
        margin-bottom: 1rem;
    }

    .hero-badge {
        display: inline-block;
        padding: 0.48rem 0.85rem;
        border-radius: 999px;
        background: rgba(244, 185, 66, 0.16);
        border: 1px solid rgba(244, 185, 66, 0.45);
        color: #fff4d6;
        font-size: 0.9rem;
    }

    /* TITRES */

    .section-title {
        font-size: 1.35rem;
        font-weight: 750;
        color: #102a43;
        margin-top: 1.6rem;
        margin-bottom: 0.35rem;
    }

    .section-description {
        color: #58708a;
        margin-bottom: 1rem;
    }

    /* KPI */

    div[data-testid="stMetric"] {
        background: white;
        padding: 1rem 1.1rem;
        border-radius: 6px;
        border: 1px solid #d9e2ec;
        border-top: 3px solid #0b7285;
        box-shadow: 0 5px 18px rgba(16,42,67,0.06);
    }

    div[data-testid="stMetricLabel"] {
        color: #58708a;
    }

    div[data-testid="stMetricValue"] {
        color: #102a43;
        font-weight: 800;
    }

    /* CARDS */

    .info-card {
        background: white;
        padding: 1.2rem 1.35rem;
        border-radius: 6px;
        border: 1px solid #d9e2ec;
        box-shadow: 0 5px 18px rgba(16,42,67,0.05);
        margin-bottom: 1rem;
    }

    .priority-card {
        background: linear-gradient(
            135deg,
            #fff7ed,
            #ffffff
        );
        padding: 1.15rem 1.3rem;
        border-radius: 6px;
        border: 1px solid #f4d28b;
        border-left: 5px solid #f4b942;
    }

    .warning-card {
        background: #fffbeb;
        border-left: 5px solid #f59e0b;
        padding: 1rem 1.2rem;
        border-radius: 12px;
        margin-top: 1rem;
        color: #78350f;
    }

    .success-card {
        background: #ecfdf5;
        border-left: 5px solid #10b981;
        padding: 1rem 1.2rem;
        border-radius: 12px;
        margin-top: 1rem;
        color: #065f46;
    }

    .danger-card {
        background: #fef2f2;
        border-left: 5px solid #ef4444;
        padding: 1rem 1.2rem;
        border-radius: 12px;
        margin-top: 1rem;
        color: #7f1d1d;
    }

    .executive-summary {
        display: grid;
        grid-template-columns: 1.4fr 1fr 1fr;
        gap: 1px;
        background: #d9e2ec;
        border: 1px solid #d9e2ec;
        border-radius: 6px;
        overflow: hidden;
        margin: 1.15rem 0 1.8rem;
    }

    .executive-summary > div {
        background: #ffffff;
        padding: 1.1rem 1.25rem;
    }

    .executive-label {
        color: #58708a;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
    }

    .executive-value {
        color: #102a43;
        font-size: 1.2rem;
        font-weight: 800;
        margin-top: 0.3rem;
    }

    @media (max-width: 800px) {
        .executive-summary { grid-template-columns: 1fr; }
        .hero-title { font-size: 2.1rem; }
        .hero { padding: 1.8rem 1.25rem; }
    }

    .hero-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.75rem; margin-top:1.1rem; }
    .hero-stat { background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.14); padding:.8rem 1rem; border-radius:14px; }
    .hero-stat-label {font-size:.72rem; text-transform:uppercase; letter-spacing:.07em; color:#bfe5e4;}
    .hero-stat-value {font-size:1.35rem; font-weight:850; margin-top:.15rem;}
    .action-card { background:#fff; border:1px solid #d9e2ec; border-radius:16px; padding:1.1rem 1.2rem; min-height:145px; box-shadow:0 7px 22px rgba(16,42,67,.06); }
    .action-card h4 { margin:0 0 .45rem 0; color:#102a43; }
    .action-card p { margin:0; color:#58708a; line-height:1.5; font-size:.93rem; }
    .mini-label { color:#64748b; font-size:.76rem; text-transform:uppercase; letter-spacing:.07em; font-weight:750; }
    .big-number { font-size:1.65rem; font-weight:850; color:#102a43; }
    .location-card { background:linear-gradient(135deg,#eff6ff,#ffffff); border:1px solid #bfdbfe; border-left:5px solid #2563eb; border-radius:16px; padding:1rem 1.2rem; margin:.75rem 0 1rem; }
    .coverage-note { font-size:.84rem; color:#64748b; padding:.6rem .8rem; background:#f8fafc; border-radius:10px; border:1px solid #e2e8f0; }
    .dashboard-card { background:#fff; border:1px solid #dbe4ee; border-radius:18px; padding:1.1rem 1.2rem; box-shadow:0 8px 26px rgba(15,23,42,.06); height:100%; }
    .dashboard-card .card-title { font-weight:800; color:#102a43; font-size:1.02rem; margin-bottom:.35rem; }
    .dashboard-card .card-value { font-size:1.8rem; font-weight:900; color:#0b7285; }
    .operator-legend { display:flex; flex-wrap:wrap; gap:.55rem; margin:.6rem 0 1rem; }
    .operator-pill { padding:.35rem .65rem; border-radius:999px; font-size:.8rem; font-weight:750; border:1px solid #e2e8f0; background:#fff; }
    .operator-dot { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:5px; }
    .score-strip { display:grid; grid-template-columns:repeat(3,1fr); gap:.7rem; margin:.8rem 0 1rem; }
    .score-box { padding:.8rem; border-radius:14px; background:#f8fafc; border:1px solid #e2e8f0; }
    .score-box strong { display:block; font-size:1.25rem; color:#102a43; }
    .decision-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.8rem; margin:1rem 0 1.2rem; }
    .decision-card { background:#fff; border:1px solid #dbe4ee; border-radius:16px; padding:1rem 1.1rem; box-shadow:0 7px 22px rgba(15,23,42,.05); }
    .decision-card .icon { font-size:1.35rem; }
    .decision-card .title { font-weight:800; color:#102a43; margin:.25rem 0; }
    .decision-card .body { color:#64748b; font-size:.86rem; line-height:1.45; }
    .callout { background:linear-gradient(135deg,#f0fdfa,#ffffff); border:1px solid #99f6e4; border-left:5px solid #0f766e; border-radius:16px; padding:1rem 1.2rem; margin:1rem 0; }
    .action-matrix { background:#fff; border:1px solid #dbe4ee; border-radius:18px; padding:1.1rem 1.2rem; box-shadow:0 8px 26px rgba(15,23,42,.05); }
    .method-step { text-align:center; padding:1rem .7rem; background:#f8fafc; border:1px solid #e2e8f0; border-radius:14px; }
    .method-step .num { font-size:1.35rem; font-weight:900; color:#0b7285; }
    @media (max-width: 900px) { .decision-grid { grid-template-columns:repeat(2,1fr); } }
    @media (max-width: 800px) { .score-strip { grid-template-columns:1fr; } }
    @media (max-width: 900px) { .hero-grid { grid-template-columns:repeat(2,1fr); } }

    /* TABLE */

    [data-testid="stDataFrame"] { border-radius: 15px; overflow: hidden; }
    button[data-baseweb="tab"] { font-weight:750; }
    button[data-baseweb="tab"] p { font-size:.92rem; }

    /* FOOTER */

    .footer {
        margin-top: 3rem;
        padding-top: 1.5rem;
        border-top: 1px solid #e2e8f0;
        color: #64748b;
        text-align: center;
        font-size: 0.85rem;
    }

    </style>
    """
    ).strip(),
    unsafe_allow_html=True,
)


# ============================================================
# FONCTIONS
# ============================================================

def format_number(value):
    if pd.isna(value):
        return "—"

    return f"{value:,.0f}".replace(",", " ")


def format_decimal(value, digits=2):
    if pd.isna(value):
        return "—"

    return f"{value:.{digits}f}".replace(".", ",")


def niveau_badge(niveau):

    if niveau == "Forte":
        return (
            '<span style="background:#fee2e2;color:#991b1b;'
            'padding:5px 10px;border-radius:999px;font-weight:700;">'
            "🔴 Forte</span>"
        )

    if niveau == "Moyenne":
        return (
            '<span style="background:#fef3c7;color:#92400e;'
            'padding:5px 10px;border-radius:999px;font-weight:700;">'
            "🟠 Moyenne</span>"
        )

    return (
        '<span style="background:#dcfce7;color:#166534;'
        'padding:5px 10px;border-radius:999px;font-weight:700;">'
        "🟢 Faible</span>"
    )


# ============================================================
# CHARGEMENT DES DONNÉES
# ============================================================

@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    numeric_columns = [
        "population_worldpop",
        "agents_mobile_money",
        "agents_mm_pour_10000_hab",
        "antennes_opencellid",
        "agences_telecom",
        "agences_moov",
        "agences_togocom",
        "agences_canal",
        "score_priorite",
    ]

    for col in numeric_columns:

        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce",
            ).fillna(0)

    return df


@st.cache_data
def load_prefectures():

    gdf = gpd.read_file(PREFECTURES_PATH)

    if "shapeName" in gdf.columns:
        gdf = gdf.rename(
            columns={
                "shapeName": "prefecture"
            }
        )

    return gdf


@st.cache_data
def load_mobile_money():

    if not MOBILE_MONEY_PATH.exists():
        return pd.DataFrame()

    return pd.read_csv(MOBILE_MONEY_PATH)


# ============================================================
# CHARGEMENT
# ============================================================

try:

    df = load_data()

except Exception as e:

    st.error(
        f"❌ Impossible de charger les données principales.\n\n"
        f"Erreur : {e}"
    )

    st.stop()


try:

    prefectures = load_prefectures()

except Exception as e:

    prefectures = None

    st.warning(
        f"⚠️ Les limites administratives n'ont pas pu être chargées : {e}"
    )


try:

    mobile_money_raw = load_mobile_money()

except Exception:

    mobile_money_raw = pd.DataFrame()


# ============================================================
# NORMALISATION
# ============================================================

df.columns = [
    str(column).strip()
    for column in df.columns
]


if "prefecture" not in df.columns:

    possible_names = [
        "prefecture_nom_bdd",
        "shapeName",
        "nom_prefecture",
    ]

    for name in possible_names:

        if name in df.columns:

            df = df.rename(
                columns={
                    name: "prefecture"
                }
            )

            break


if "prefecture" not in df.columns:

    st.error(
        "❌ La colonne 'prefecture' est absente du fichier "
        "priorites_prefectures.csv."
    )

    st.stop()


# ============================================================
# HERO

nb_total = int(df["prefecture"].nunique())
nb_forte = int(df["niveau_priorite"].eq("Forte").sum())
top_priority = df.sort_values("score_priorite", ascending=False).iloc[0]

st.markdown(
    f"""<div class="hero">
      <div class="hero-title">📡 Togo Digital Access</div>
      <div class="hero-subtitle">Diagnostic territorial de l'accès aux services numériques au Togo</div>
      <div class="hero-badge">🇹🇬 Économie numérique · Analyse territoriale · Aide à la décision</div>
      <div class="hero-grid">
        <div class="hero-stat"><div class="hero-stat-label">Territoires analysés</div><div class="hero-stat-value">{nb_total}</div></div>
        <div class="hero-stat"><div class="hero-stat-label">Priorités fortes</div><div class="hero-stat-value">{nb_forte} / {nb_total}</div></div>
        <div class="hero-stat"><div class="hero-stat-label">Top priorité</div><div class="hero-stat-value">{top_priority['prefecture']}</div></div>
        <div class="hero-stat"><div class="hero-stat-label">Score maximal</div><div class="hero-stat-value">{format_decimal(top_priority['score_priorite'], 3)}</div></div>
      </div>
    </div>""",
    unsafe_allow_html=True,
)


# INTRODUCTION

st.markdown('<div class="section-title">🧭 Comprendre le tableau de bord</div>', unsafe_allow_html=True)
st.markdown('<div class="section-description">Le dashboard répond à quatre questions : <b>où agir ?</b> <b>qui est concerné ?</b> <b>que vérifier ?</b> et <b>comment prioriser l&#39;action ?</b></div>', unsafe_allow_html=True)
a1, a2, a3, a4 = st.columns(4)
for col, title, body in [
    (a1, "📍 Où agir ?", "Localiser les territoires à forte priorité et les infrastructures observées sur la carte."),
    (a2, "👥 Qui est concerné ?", "Comparer population, agents Mobile Money et densité de services par préfecture."),
    (a3, "📡 Que vérifier ?", "Repérer les zones où la donnée signale un déficit ou nécessite une vérification terrain."),
    (a4, "🛠️ Comment agir ?", "Orienter l'implantation d'agents, d'agences et les contrôles de couverture selon les besoins."),
]:
    with col:
        st.markdown(f'<div class="action-card"><h4>{title}</h4><p>{body}</p></div>', unsafe_allow_html=True)


# FILTRES

st.markdown('<div class="section-title">🎛️ Explorer et localiser</div>', unsafe_allow_html=True)
st.markdown('<div class="section-description">Les filtres pilotent les indicateurs, les graphiques, le classement et la lecture territoriale.</div>', unsafe_allow_html=True)
filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)
with filter_col1:
    niveaux = ["Tous"] + sorted(df["niveau_priorite"].dropna().unique().tolist())
    niveau_selection = st.selectbox("🎯 Priorité", niveaux)
with filter_col2:
    prefecture_options = ["Toutes"] + sorted(df["prefecture"].dropna().unique().tolist())
    prefecture_selection = st.selectbox("📍 Préfecture", prefecture_options)
with filter_col3:
    indicateurs = {
        "Priorité territoriale": "score_priorite",
        "Population": "population_worldpop",
        "Agents Mobile Money / 10 000 hab.": "agents_mm_pour_10000_hab",
        "Antennes OpenCelliD": "antennes_opencellid",
    }
    indicateur_label = st.selectbox("📊 Indicateur", list(indicateurs.keys()))
    indicateur = indicateurs[indicateur_label]
with filter_col4:
    recherche = st.text_input("🔎 Rechercher une préfecture", placeholder="Ex. Blitta, Zio...")


# APPLICATION DES FILTRES

df_filtre = df.copy()
if niveau_selection != "Tous":
    df_filtre = df_filtre[df_filtre["niveau_priorite"] == niveau_selection]
if prefecture_selection != "Toutes":
    df_filtre = df_filtre[df_filtre["prefecture"] == prefecture_selection]
if recherche.strip():
    q = recherche.strip().lower()
    df_filtre = df_filtre[df_filtre["prefecture"].astype(str).str.lower().str.contains(q, na=False)]


# KPI

st.markdown('<div class="section-title">📊 Situation du périmètre sélectionné</div>', unsafe_allow_html=True)
source_kpi = df_filtre if not df_filtre.empty else df.iloc[0:0]
population_total = source_kpi["population_worldpop"].sum()
mobile_money_total = source_kpi["agents_mobile_money"].sum()
antennes_total = source_kpi["antennes_opencellid"].sum()
agences_total = source_kpi["agences_telecom"].sum()
nb_prefectures = source_kpi["prefecture"].nunique()
nb_priorite_forte = source_kpi["niveau_priorite"].eq("Forte").sum()
k1, k2, k3, k4, k5 = st.columns(5)
with k1: st.metric("👥 Population", format_number(population_total))
with k2: st.metric("💳 Agents Mobile Money", format_number(mobile_money_total))
with k3: st.metric("📡 Antennes observées", format_number(antennes_total))
with k4: st.metric("🏢 Agences télécom", format_number(agences_total))
with k5: st.metric("🔴 Priorités fortes", f"{int(nb_priorite_forte)} / {nb_prefectures}")
if df_filtre.empty:
    st.warning("Aucun territoire ne correspond aux filtres. Les graphiques restent basés sur les données nationales.")
    analysis_df = df.copy()
else:
    analysis_df = df_filtre.copy()
top_priority_filtered = analysis_df.sort_values("score_priorite", ascending=False).iloc[0]
st.markdown(
    f"""<div class="executive-summary">
      <div><div class="executive-label">Périmètre</div><div class="executive-value">{len(analysis_df)} territoire(s) · {indicateur_label}</div></div>
      <div><div class="executive-label">Point d'action</div><div class="executive-value">{top_priority_filtered['prefecture']} · score {format_decimal(top_priority_filtered['score_priorite'],3)}</div></div>
      <div><div class="executive-label">Méthode</div><div class="executive-value">Population 40% · Mobile Money 40% · Antennes 20%</div></div>
    </div>""", unsafe_allow_html=True)

# LECTURE RAPIDE POUR LE JURY
strong_count = int(analysis_df["niveau_priorite"].eq("Forte").sum())
low_mm_count = int((analysis_df["agents_mm_pour_10000_hab"] < df["agents_mm_pour_10000_hab"].mean()).sum())
zero_cell_count = int((analysis_df["antennes_opencellid"] == 0).sum())
st.markdown('<div class="decision-grid">'
    '<div class="decision-card"><div class="icon">🎯</div><div class="title">Où commencer ?</div><div class="body">' + str(strong_count) + ' territoire(s) classé(s) en priorité forte dans le périmètre affiché.</div></div>'
    '<div class="decision-card"><div class="icon">💳</div><div class="title">Quel signal ?</div><div class="body">' + str(low_mm_count) + ' territoire(s) sous la moyenne de densité Mobile Money.</div></div>'
    '<div class="decision-card"><div class="icon">📡</div><div class="title">Que vérifier ?</div><div class="body">' + str(zero_cell_count) + ' territoire(s) sans antenne recensée dans OpenCelliD dans le périmètre.</div></div>'
    '<div class="decision-card"><div class="icon">🧭</div><div class="title">Quelle suite ?</div><div class="body">Présélection → diagnostic → validation terrain avant décision d’investissement.</div></div>'
    '</div>', unsafe_allow_html=True)


# TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🏠 Vue nationale",
        "🗺️ Carte territoriale",
        "🏆 Priorités",
        "🔎 Diagnostic",
        "🎯 Recommandations",
    ]
)


# ============================================================
# TAB 1
# ============================================================

with tab1:

    st.markdown(
        '<div class="section-title">📈 Lecture nationale</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-description">Comparaison des principaux indicateurs territoriaux et identification des zones où une action numérique peut être priorisée.</div>',
        unsafe_allow_html=True,
    )
    top3 = analysis_df.sort_values("score_priorite", ascending=False).head(3)
    c1, c2, c3 = st.columns(3)
    for col, (_, row) in zip([c1, c2, c3], top3.iterrows()):
        with col:
            st.markdown(f'<div class="priority-card"><div class="mini-label">Zone à examiner</div><div class="big-number">{row["prefecture"]}</div><div>Score : <b>{format_decimal(row["score_priorite"],3)}</b> · MM : <b>{format_decimal(row["agents_mm_pour_10000_hab"],1)}</b> agents/10k</div><div style="margin-top:.4rem;color:#64748b;font-size:.86rem;">Population {format_number(row["population_worldpop"])} · Agences {format_number(row.get("agences_telecom",0))}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🛠️ Parcours d&#39;action</div>', unsafe_allow_html=True)
    o1, o2, o3 = st.columns(3)
    with o1: st.markdown('<div class="action-card"><h4>1. Localiser</h4><p>Ouvrir la carte pour voir les territoires et les infrastructures observées.</p></div>', unsafe_allow_html=True)
    with o2: st.markdown('<div class="action-card"><h4>2. Diagnostiquer</h4><p>Comparer population, agents Mobile Money et densité de service pour comprendre le besoin.</p></div>', unsafe_allow_html=True)
    with o3: st.markdown('<div class="action-card"><h4>3. Agir / vérifier</h4><p>Renforcer les services là où le besoin est élevé et vérifier les signaux OpenCelliD sur le terrain.</p></div>', unsafe_allow_html=True)


    # RELATION POPULATION / ACCES
    st.markdown('<div class="section-title">🔬 Population et densité Mobile Money</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Chaque point représente une préfecture. Les points situés vers une population élevée et une faible densité Mobile Money constituent des signaux à examiner.</div>', unsafe_allow_html=True)
    scatter_df = analysis_df[["prefecture", "population_worldpop", "agents_mm_pour_10000_hab", "score_priorite", "niveau_priorite"]].copy()
    fig_access = px.scatter(scatter_df, x="population_worldpop", y="agents_mm_pour_10000_hab", size="score_priorite", color="niveau_priorite", hover_name="prefecture", title="Population × densité Mobile Money", labels={"population_worldpop":"Population estimée", "agents_mm_pour_10000_hab":"Agents / 10 000 hab.", "niveau_priorite":"Priorité"}, color_discrete_map={"Forte":"#ef4444", "Moyenne":"#f59e0b", "Faible":"#22c55e"})
    fig_access.update_layout(height=470, plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20,r=20,t=70,b=20))
    st.plotly_chart(fig_access, use_container_width=True)

    col_left, col_right = st.columns(2)


    # --------------------------------------------------------
    # POPULATION
    # --------------------------------------------------------

    with col_left:

        population_chart = (
            analysis_df.sort_values(
                "population_worldpop",
                ascending=False,
            )
            .head(15)
            .sort_values("population_worldpop")
        )


        fig_population = px.bar(
            population_chart,
            x="population_worldpop",
            y="prefecture",
            orientation="h",
            title="👥 Top 15 des préfectures par population",
            labels={
                "population_worldpop": "Population estimée",
                "prefecture": "Préfecture",
            },
            text="population_worldpop",
        )


        fig_population.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
        )


        fig_population.update_layout(
            height=550,
            margin=dict(
                l=20,
                r=40,
                t=70,
                b=20,
            ),
            plot_bgcolor="white",
            paper_bgcolor="white",
            title_font_size=16,
        )


        st.plotly_chart(
            fig_population,
            use_container_width=True,
        )


    # --------------------------------------------------------
    # MOBILE MONEY
    # --------------------------------------------------------

    with col_right:

        mm_chart = (
            analysis_df.sort_values(
                "agents_mm_pour_10000_hab",
                ascending=True,
            )
            .head(15)
        )


        fig_mm = px.bar(
            mm_chart,
            x="agents_mm_pour_10000_hab",
            y="prefecture",
            orientation="h",
            title="💳 Plus faible densité Mobile Money",
            labels={
                "agents_mm_pour_10000_hab":
                    "Agents / 10 000 habitants",
                "prefecture":
                    "Préfecture",
            },
            text="agents_mm_pour_10000_hab",
        )


        fig_mm.update_traces(
            texttemplate="%{text:.1f}",
            textposition="outside",
        )


        fig_mm.update_layout(
            height=550,
            margin=dict(
                l=20,
                r=40,
                t=70,
                b=20,
            ),
            plot_bgcolor="white",
            paper_bgcolor="white",
            title_font_size=16,
        )


        st.plotly_chart(
            fig_mm,
            use_container_width=True,
        )


    # --------------------------------------------------------
    # AGENCES
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">🏢 Présence des agences télécom</div>',
        unsafe_allow_html=True,
    )


    # NB : "agences_telecom" est le référentiel agrégé = union de
    # agences_moov + agences_togocom (vérifié à la source). On l'exclut
    # ici pour éviter d'afficher un double comptage dans la répartition
    # par opérateur.
    agency_columns = [
        col
        for col in [
            "agences_moov",
            "agences_togocom",
            "agences_canal",
        ]
        if col in df.columns
    ]


    if agency_columns:

        agency_data = pd.DataFrame(
            {
                "Opérateur": [
                    col.replace(
                        "agences_",
                        ""
                    ).capitalize()
                    for col in agency_columns
                ],
                "Nombre": [
                    df[col].sum()
                    for col in agency_columns
                ],
            }
        )


        fig_agencies = px.bar(
            agency_data,
            x="Opérateur",
            y="Nombre",
            text="Nombre",
            title="Répartition des agences par opérateur",
        )


        fig_agencies.update_traces(
            textposition="outside"
        )


        fig_agencies.update_layout(
            height=420,
            plot_bgcolor="white",
            paper_bgcolor="white",
        )


        st.plotly_chart(
            fig_agencies,
            use_container_width=True,
        )


    # --------------------------------------------------------
    # MOBILE MONEY OPERATEURS
    # --------------------------------------------------------

    if (
        not mobile_money_raw.empty
        and "operateur" in mobile_money_raw.columns
    ):

        st.markdown(
            '<div class="section-title">'
            "💳 Structure du réseau Mobile Money"
            "</div>",
            unsafe_allow_html=True,
        )


        operator_counts = (
            mobile_money_raw["operateur"]
            .fillna("Non renseigné")
            .astype(str)
            .value_counts()
            .reset_index()
        )


        operator_counts.columns = [
            "operateur",
            "nombre",
        ]


        operator_color_map = {
            "Moov": "#2563eb",
            "Togocom": "#f59e0b",
            "Moov, Togocom": "#7c3aed",
            "Non renseigné": "#64748b",
        }
        fig_operator = px.pie(
            operator_counts,
            names="operateur",
            values="nombre",
            hole=0.55,
            title="Répartition des points Mobile Money par opérateur",
            color="operateur",
            color_discrete_map=operator_color_map,
        )


        fig_operator.update_layout(
            height=430,
            paper_bgcolor="white",
        )


        st.plotly_chart(
            fig_operator,
            use_container_width=True,
        )

        if "region_nom_bdd" in mobile_money_raw.columns:
            region_counts = mobile_money_raw["region_nom_bdd"].fillna("Non renseignée").astype(str).value_counts().reset_index()
            region_counts.columns = ["Région", "Agents observés"]
            fig_region = px.bar(region_counts.sort_values("Agents observés"), x="Agents observés", y="Région", orientation="h", title="📍 Localisation des agents Mobile Money par région", text="Agents observés")
            fig_region.update_traces(textposition="outside")
            fig_region.update_layout(height=430, plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20,r=50,t=70,b=20))
            st.plotly_chart(fig_region, use_container_width=True)


# ============================================================
# TAB 2 — CARTE
# ============================================================

with tab2:

    st.markdown(
        '<div class="section-title">'
        "🗺️ Carte de la priorité numérique"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-description">'
        "Visualisation territoriale du niveau de priorité."
        "</div>",
        unsafe_allow_html=True,
    )


    if prefectures is not None:

        map_data = prefectures.copy()


        merge_columns = [
            "prefecture",
            "population_worldpop",
            "agents_mobile_money",
            "agents_mm_pour_10000_hab",
            "antennes_opencellid",
            "score_priorite",
            "niveau_priorite",
        ]


        merge_columns = [
            col
            for col in merge_columns
            if col in df.columns
        ]


        map_data = map_data.merge(
            df[merge_columns],
            on="prefecture",
            how="left",
        )

        map_filter_col1, map_filter_col2 = st.columns(2)

        with map_filter_col1:
            map_niveau_options = ["Tous"] + sorted(
                map_data["niveau_priorite"].dropna().astype(str).unique().tolist()
            )
            map_niveau = st.selectbox(
                "Niveau à afficher",
                map_niveau_options,
                key="map_niveau",
            )

        with map_filter_col2:
            map_prefecture_options = ["Toutes"] + sorted(
                map_data["prefecture"].dropna().astype(str).unique().tolist()
            )
            map_prefecture = st.selectbox(
                "Préfecture à analyser",
                map_prefecture_options,
                key="map_prefecture",
            )

        map_filtered = map_data.copy()
        if map_niveau != "Tous":
            map_filtered = map_filtered[
                map_filtered["niveau_priorite"].astype(str) == map_niveau
            ]
        if map_prefecture != "Toutes":
            map_filtered = map_filtered[
                map_filtered["prefecture"] == map_prefecture
            ]

        if map_prefecture != "Toutes" and not map_filtered.empty:
            selected_geom = map_filtered.iloc[0].geometry
            point = selected_geom.representative_point()
            st.markdown(f'<div class="location-card"><b>📍 Localisation : {map_prefecture}</b><br>Point représentatif : latitude <b>{point.y:.5f}</b> · longitude <b>{point.x:.5f}</b><br><span style="color:#58708a">Ce point représente le territoire sélectionné, pas nécessairement l&#39;emplacement exact d&#39;un agent.</span></div>', unsafe_allow_html=True)

        map_kpi1, map_kpi2, map_kpi3 = st.columns(3)
        with map_kpi1:
            st.metric("Territoires affichés", len(map_filtered))
        with map_kpi2:
            st.metric(
                "Population concernée",
                format_number(map_filtered["population_worldpop"].sum()),
            )
        with map_kpi3:
            st.metric(
                "Score moyen",
                format_decimal(map_filtered["score_priorite"].mean(), 3),
            )

        show_points = st.checkbox(
            "Afficher les infrastructures et services ponctuels",
            value=True,
            help="Les points proviennent des sources ouvertes nettoyées. "
            "OpenCelliD ne constitue pas un inventaire exhaustif.",
        )

        st.markdown(
            '<div class="coverage-note"><b>🧩 Comment lire la carte :</b> les surfaces indiquent la priorité territoriale ; les points indiquent des infrastructures observées ; les bulles vertes représentent le volume d&#39;agents Mobile Money agrégé par préfecture. Une absence dans OpenCelliD doit être interprétée comme une limite de donnée, pas comme une preuve d&#39;absence de couverture.</div>',
            unsafe_allow_html=True,
        )


        if map_prefecture != "Toutes" and not map_filtered.empty:
            map_point = map_filtered.iloc[0].geometry.representative_point()
            map_location = [map_point.y, map_point.x]
            map_zoom = 10
        else:
            map_location = [8.65, 1.15]
            map_zoom = 7

        m = folium.Map(location=map_location, zoom_start=map_zoom, tiles="CartoDB positron")


        def style_function(feature):

            niveau = feature[
                "properties"
            ].get(
                "niveau_priorite",
                "Faible",
            )


            if niveau == "Forte":

                fill_color = "#ef4444"

            elif niveau == "Moyenne":

                fill_color = "#f59e0b"

            else:

                fill_color = "#22c55e"


            return {
                "fillColor": fill_color,
                "color": "#ffffff",
                "weight": 1,
                "fillOpacity": 0.70,
            }


        tooltip_fields = [
            "prefecture",
        ]

        tooltip_aliases = [
            "Préfecture",
        ]


        optional_map_fields = [
            (
                "population_worldpop",
                "Population",
            ),
            (
                "agents_mobile_money",
                "Agents Mobile Money",
            ),
            (
                "agents_mm_pour_10000_hab",
                "Agents / 10 000 hab.",
            ),
            (
                "antennes_opencellid",
                "Antennes OpenCelliD",
            ),
            (
                "score_priorite",
                "Score priorité",
            ),
            (
                "niveau_priorite",
                "Niveau",
            ),
        ]


        for field, alias in optional_map_fields:

            if field in map_data.columns:

                tooltip_fields.append(field)

                tooltip_aliases.append(alias)


        tooltip = folium.GeoJsonTooltip(
            fields=tooltip_fields,
            aliases=tooltip_aliases,
            localize=True,
            sticky=False,
            labels=True,
        )


        folium.GeoJson(
            map_filtered.to_json(),
            name="Priorité numérique",
            style_function=style_function,
            tooltip=tooltip,
        ).add_to(m)

        if show_points:
            point_layers = [
                ("Agences Moov", "agences_moov.csv", "#0b7285", "Agence"),
                ("Agences Togocom", "agences_togocom.csv", "#f4b942", "Agence"),
                ("Datacenters", "datacenters.csv", "#7c3aed", "Datacenter"),
            ]
            for layer_name, filename, color, point_type in point_layers:
                points_path = BASE_DIR / "data" / "processed" / filename
                if not points_path.exists():
                    continue
                points_df = pd.read_csv(points_path)
                if points_df.empty or "geometry" not in points_df.columns:
                    continue
                points = gpd.GeoDataFrame(
                    points_df,
                    geometry=gpd.GeoSeries.from_wkt(points_df["geometry"]),
                    crs="EPSG:4326",
                )
                joined_points = gpd.sjoin(
                    points,
                    map_filtered[["prefecture", "geometry"]],
                    how="inner",
                    predicate="within",
                )
                feature_group = folium.FeatureGroup(name=layer_name)
                for _, point in joined_points.iterrows():
                    folium.CircleMarker(
                        location=[point.geometry.y, point.geometry.x],
                        radius=5,
                        color=color,
                        fill=True,
                        fill_color=color,
                        fill_opacity=0.85,
                        tooltip=f"{point_type} · {point.get('prefecture', 'Territoire')}",
                    ).add_to(feature_group)
                feature_group.add_to(m)

            cell_path = BASE_DIR / "data" / "processed" / "opencellid_615.csv"
            if cell_path.exists():
                cells = pd.read_csv(cell_path)
                cell_group = folium.FeatureGroup(name="Antennes OpenCelliD")
                for _, cell in cells.dropna(subset=["lat", "lon"]).iterrows():
                    cell_point = gpd.GeoSeries.from_xy(
                        [cell["lon"]], [cell["lat"]], crs="EPSG:4326"
                    ).iloc[0]
                    if not map_filtered.geometry.contains(cell_point).any():
                        continue
                    folium.CircleMarker(
                        location=[cell["lat"], cell["lon"]],
                        radius=4,
                        color="#dc2626",
                        fill=True,
                        fill_color="#dc2626",
                        fill_opacity=0.8,
                        tooltip="Antenne observée · OpenCelliD",
                    ).add_to(cell_group)
                cell_group.add_to(m)

            mobile_group = folium.FeatureGroup(name="Mobile Money par préfecture")
            for _, territory in map_filtered.iterrows():
                centroid = territory.geometry.representative_point()
                agents = territory.get("agents_mobile_money", 0)
                radius = max(5, min(18, 5 + agents / 250))
                folium.CircleMarker(
                    location=[centroid.y, centroid.x],
                    radius=radius,
                    color="#16a34a",
                    fill=True,
                    fill_color="#16a34a",
                    fill_opacity=0.35,
                    tooltip=(
                        f"Mobile Money · {territory['prefecture']} · "
                        f"{format_number(agents)} agents"
                    ),
                ).add_to(mobile_group)
            mobile_group.add_to(m)

            folium.LayerControl(collapsed=False).add_to(m)


        legend_html = """
        <div style="
            position: fixed;
            bottom: 35px;
            left: 35px;
            z-index: 9999;
            background: white;
            padding: 12px 15px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.15);
            font-size: 13px;
        ">

            <b>Priorité</b><br>

            <span style="color:#ef4444;">●</span>
            Forte<br>

            <span style="color:#f59e0b;">●</span>
            Moyenne<br>

            <span style="color:#22c55e;">●</span>
            Faible

        </div>
        """


        m.get_root().html.add_child(
            folium.Element(
                legend_html
            )
        )


        st_folium(
            m,
            width=None,
            height=650,
            returned_objects=[],
        )

        # --------------------------------------------------------
        # LOCALISATION DES AGENTS MOBILE MONEY
        # --------------------------------------------------------
        if not mobile_money_raw.empty and "geometry" in mobile_money_raw.columns:
            st.markdown('<div class="section-title">📍 Localisation des agents Mobile Money</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-description">Chaque point représente un agent observé dans les données. Les couleurs distinguent les opérateurs renseignés ; « Moov, Togocom » signifie que les deux opérateurs sont associés au même point dans la source.</div>', unsafe_allow_html=True)
            operator_colors = {
                "Moov": "#2563eb",
                "Togocom": "#f59e0b",
                "Moov, Togocom": "#7c3aed",
                "Nsp": "#64748b",
            }
            legend_html = '<div class="operator-legend">' + ''.join([f'<span class="operator-pill"><span class="operator-dot" style="background:{c};"></span>{o}</span>' for o,c in operator_colors.items()]) + '</div>'
            st.markdown(legend_html, unsafe_allow_html=True)
            selected_names = set(map_filtered["prefecture"].astype(str)) if not map_filtered.empty else set()
            agent_scope = mobile_money_raw[mobile_money_raw["prefecture_nom_bdd"].astype(str).isin(selected_names)].copy() if selected_names else mobile_money_raw.copy()
            operator_options = ["Tous"] + sorted(agent_scope["operateur"].fillna("Nsp").astype(str).unique().tolist()) if not agent_scope.empty else ["Tous"]
            selected_operator = st.selectbox("👥 Opérateur à afficher", operator_options, key="agent_operator_filter")
            if selected_operator != "Tous":
                agent_scope = agent_scope[agent_scope["operateur"].fillna("Nsp").astype(str) == selected_operator]
            agent_count_display = len(agent_scope)
            st.markdown(f'<div class="coverage-note"><b>📍 Points affichés :</b> {format_number(agent_count_display)} agents observés. Les points sont regroupés automatiquement pour garder la carte fluide à grande échelle.</div>', unsafe_allow_html=True)
            try:
                agent_gdf = gpd.GeoDataFrame(agent_scope, geometry=gpd.GeoSeries.from_wkt(agent_scope["geometry"].astype(str)), crs="EPSG:4326")
                if not agent_gdf.empty:
                    agent_map = folium.Map(location=[agent_gdf.geometry.y.mean(), agent_gdf.geometry.x.mean()], zoom_start=7, tiles="CartoDB positron")
                    for op, group in agent_gdf.groupby(agent_gdf["operateur"].fillna("Nsp").astype(str)):
                        fg = folium.FeatureGroup(name=f"Agents · {op}")
                        cluster = MarkerCluster(name=f"Cluster · {op}", show=True, options={"maxClusterRadius": 38}).add_to(fg)
                        color = operator_colors.get(op, "#64748b")
                        for _, pt in group.iterrows():
                            folium.CircleMarker(location=[pt.geometry.y, pt.geometry.x], radius=3.5, color=color, fill=True, fill_color=color, fill_opacity=.78, tooltip=f"Agent Mobile Money · {op} · {pt.get('prefecture_nom_bdd','')} · {pt.get('commune_nom_bdd','')}").add_to(cluster)
                        fg.add_to(agent_map)
                    folium.LayerControl(collapsed=False).add_to(agent_map)
                    st_folium(agent_map, width=None, height=540, returned_objects=[])
            except Exception as e:
                st.warning(f"La carte détaillée des agents n'a pas pu être affichée : {e}")

        st.markdown(
            '<div class="section-title">📋 Données des territoires affichés</div>',
            unsafe_allow_html=True,
        )
        map_table = map_filtered[
            [
                "prefecture",
                "niveau_priorite",
                "score_priorite",
                "population_worldpop",
                "agents_mm_pour_10000_hab",
                "antennes_opencellid",
            ]
        ].copy().sort_values("score_priorite", ascending=False)
        map_table.columns = [
            "Préfecture",
            "Priorité",
            "Score",
            "Population",
            "Agents MM / 10k",
            "Antennes",
        ]
        map_table["Population"] = map_table["Population"].round(0).astype(int)
        map_table["Score"] = map_table["Score"].round(3)
        map_table["Agents MM / 10k"] = map_table["Agents MM / 10k"].round(2)
        map_table["Antennes"] = map_table["Antennes"].round(0).astype(int)
        st.dataframe(
            map_table,
            use_container_width=True,
            hide_index=True,
        )

        if not mobile_money_raw.empty and not map_filtered.empty and "prefecture_nom_bdd" in mobile_money_raw.columns and "operateur" in mobile_money_raw.columns:
            selected_names = set(map_filtered["prefecture"].astype(str))
            mm_scope = mobile_money_raw[mobile_money_raw["prefecture_nom_bdd"].astype(str).isin(selected_names)]
            if not mm_scope.empty:
                operator_scope = mm_scope["operateur"].fillna("Non renseigné").astype(str).value_counts().reset_index()
                operator_scope.columns = ["Opérateur", "Agents observés"]
                st.markdown('<div class="section-title">💳 Répartition des agents par opérateur</div>', unsafe_allow_html=True)
                fig_agents = px.bar(operator_scope, x="Opérateur", y="Agents observés", text="Agents observés", title="Agents Mobile Money dans la sélection", color="Opérateur", color_discrete_map={"Moov":"#2563eb", "Togocom":"#f59e0b", "Moov, Togocom":"#7c3aed", "Non renseigné":"#64748b"})
                fig_agents.update_traces(textposition="outside")
                fig_agents.update_layout(height=350, plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=20,r=20,t=65,b=20))
                st.plotly_chart(fig_agents, use_container_width=True)

        if not map_filtered.empty:
            weakest_mm = map_filtered.sort_values("agents_mm_pour_10000_hab", ascending=True).iloc[0]
            st.markdown(f'<div class="coverage-note"><b>💳 Où sont les agents ?</b> Dans la sélection, la plus faible densité observée est à <b>{weakest_mm["prefecture"]}</b> : {format_decimal(weakest_mm["agents_mm_pour_10000_hab"],1)} agents / 10 000 habitants. Ce signal aide à cibler une vérification ou un renforcement de service.</div>', unsafe_allow_html=True)

        zero_antenna = map_filtered[
            map_filtered["antennes_opencellid"] == 0
        ]["prefecture"].tolist()
        if zero_antenna:
            st.info(
                "Zones sans antenne observée dans OpenCelliD : "
                + ", ".join(zero_antenna)
                + ". Cela signale une absence dans la donnée disponible, "
                "pas nécessairement une absence réelle de couverture."
            )


    else:

        st.error(
            "La carte ne peut pas être affichée sans "
            "le fichier des limites administratives."
        )


# ============================================================
# TAB 3 — PRIORITÉS
# ============================================================

with tab3:

    st.markdown(
        '<div class="section-title">'
        "🏆 Classement des territoires prioritaires"
        "</div>",
        unsafe_allow_html=True,
    )


    st.markdown(
        '<div class="section-description">'
        "Les territoires sont classés selon le score de priorité."
        "</div>",
        unsafe_allow_html=True,
    )


    top_priorites = (
        df_filtre.sort_values(
            indicateur,
            ascending=False,
        )
        .head(15)
        .copy()
    )


    fig_priority = px.bar(
        top_priorites.sort_values(
            indicateur
        ),
        x=indicateur,
        y="prefecture",
        orientation="h",
        color="niveau_priorite",
        text=indicateur,
        title=f"Top des préfectures — {indicateur_label}",
        labels={
            "score_priorite":
                "Score de priorité",
            indicateur:
                indicateur_label,
            "prefecture":
                "Préfecture",
            "niveau_priorite":
                "Niveau",
        },
        color_discrete_map={
            "Forte": "#ef4444",
            "Moyenne": "#f59e0b",
            "Faible": "#22c55e",
        },
    )


    fig_priority.update_traces(
        texttemplate=(
            "%{text:.2f}"
            if indicateur in [
                "score_priorite",
                "agents_mm_pour_10000_hab",
            ]
            else "%{text:,.0f}"
        ),
        textposition="outside",
    )


    fig_priority.update_layout(
        height=600,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=20,
            r=60,
            t=70,
            b=20,
        ),
    )


    st.plotly_chart(
        fig_priority,
        use_container_width=True,
    )


    st.markdown(
        '<div class="section-title">📋 Tableau détaillé</div>',
        unsafe_allow_html=True,
    )


    table_columns = [
        "prefecture",
        "population_worldpop",
        "agents_mobile_money",
        "agents_mm_pour_10000_hab",
        "antennes_opencellid",
        "score_priorite",
        "niveau_priorite",
    ]


    table_columns = [
        col
        for col in table_columns
        if col in top_priorites.columns
    ]


    display_df = top_priorites[
        table_columns
    ].copy()


    display_df = display_df.rename(
        columns={
            "prefecture": "Préfecture",
            "population_worldpop": "Population",
            "agents_mobile_money": "Agents MM",
            "agents_mm_pour_10000_hab":
                "MM / 10k hab.",
            "antennes_opencellid": "Antennes",
            "score_priorite": "Score",
            "niveau_priorite": "Priorité",
        }
    )


    if "Population" in display_df.columns:

        display_df["Population"] = (
            display_df["Population"]
            .round(0)
            .astype(int)
        )


    if "Agents MM" in display_df.columns:

        display_df["Agents MM"] = (
            display_df["Agents MM"]
            .round(0)
            .astype(int)
        )


    if "Antennes" in display_df.columns:

        display_df["Antennes"] = (
            display_df["Antennes"]
            .round(0)
            .astype(int)
        )


    if "MM / 10k hab." in display_df.columns:

        display_df["MM / 10k hab."] = (
            display_df["MM / 10k hab."]
            .round(2)
        )


    if "Score" in display_df.columns:

        display_df["Score"] = (
            display_df["Score"]
            .round(3)
        )


    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Télécharger le classement filtré (CSV)",
        data=display_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="classement_priorites_filtre.csv",
        mime="text/csv",
    )


# ============================================================
# TAB 4 — DIAGNOSTIC
# ============================================================

with tab4:

    st.markdown(
        '<div class="section-title">'
        "🔎 Diagnostic d’une préfecture"
        "</div>",
        unsafe_allow_html=True,
    )


    st.markdown(
        '<div class="section-description">'
        "Sélectionnez une préfecture pour obtenir une lecture détaillée."
        "</div>",
        unsafe_allow_html=True,
    )


    diagnostic_options = sorted(
        df["prefecture"]
        .dropna()
        .unique()
        .tolist()
    )


    diagnostic_prefecture = st.selectbox(
        "📍 Choisir une préfecture",
        diagnostic_options,
        key="diagnostic_prefecture",
    )


    row = df[
        df["prefecture"]
        == diagnostic_prefecture
    ].iloc[0]


    niveau = row["niveau_priorite"]


    if niveau == "Forte":

        st.markdown(
            textwrap.dedent(
                """
            <div class="danger-card">

                <b>🔴 Priorité forte</b><br><br>

                Cette préfecture présente un besoin relatif important
                au regard des indicateurs retenus.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


    elif niveau == "Moyenne":

        st.markdown(
            textwrap.dedent(
                """
            <div class="warning-card">

                <b>🟠 Priorité moyenne</b><br><br>

                Cette préfecture présente une situation intermédiaire
                nécessitant une surveillance et potentiellement
                des actions ciblées.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


    else:

        st.markdown(
            textwrap.dedent(
                """
            <div class="success-card">

                <b>🟢 Priorité faible</b><br><br>

                Les indicateurs disponibles suggèrent une situation
                relativement moins prioritaire.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


    st.write("")


    # --------------------------------------------------------
    # KPI DIAGNOSTIC
    # --------------------------------------------------------

    d1, d2, d3, d4 = st.columns(4)


    with d1:

        st.metric(
            "👥 Population",
            format_number(
                row["population_worldpop"]
            ),
        )


    with d2:

        st.metric(
            "💳 Agents Mobile Money",
            format_number(
                row["agents_mobile_money"]
            ),
        )


    with d3:

        st.metric(
            "📊 MM / 10 000 hab.",
            format_decimal(
                row["agents_mm_pour_10000_hab"],
                2,
            ),
        )


    with d4:

        st.metric(
            "📡 Antennes",
            format_number(
                row["antennes_opencellid"]
            ),
        )


    # --------------------------------------------------------
    # COMPARAISON NATIONALE
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">'
        "📐 Positionnement"
        "</div>",
        unsafe_allow_html=True,
    )


    national_mm = df[
        "agents_mm_pour_10000_hab"
    ].mean()


    national_population = df[
        "population_worldpop"
    ].mean()


    national_antennas = df[
        "antennes_opencellid"
    ].mean()


    comp1, comp2, comp3 = st.columns(3)


    with comp1:

        value = row[
            "agents_mm_pour_10000_hab"
        ]


        if value < national_mm:

            st.markdown(
                f"""
                <div class="danger-card">

                    <b>💳 Mobile Money</b><br><br>

                    {format_decimal(value, 2)}
                    agents / 10 000 habitants

                    <br>

                    Moyenne :
                    {format_decimal(national_mm, 2)}

                    <br><br>

                    <b>
                    → Densité inférieure à la moyenne.
                    </b>

                </div>
                """,
                unsafe_allow_html=True,
            )


        else:

            st.markdown(
                f"""
                <div class="success-card">

                    <b>💳 Mobile Money</b><br><br>

                    {format_decimal(value, 2)}
                    agents / 10 000 habitants

                    <br>

                    Moyenne :
                    {format_decimal(national_mm, 2)}

                    <br><br>

                    <b>
                    → Densité supérieure à la moyenne.
                    </b>

                </div>
                """,
                unsafe_allow_html=True,
            )


    with comp2:

        population_value = row[
            "population_worldpop"
        ]


        if population_value > national_population:

            population_message = (
                "Population supérieure à la moyenne."
            )

        else:

            population_message = (
                "Population inférieure à la moyenne."
            )


        st.markdown(
            f"""
            <div class="info-card">

                <b>👥 Pression démographique</b>

                <br><br>

                Population :
                <b>{format_number(population_value)}</b>

                <br>

                Moyenne :
                <b>{format_number(national_population)}</b>

                <br><br>

                {population_message}

            </div>
            """,
            unsafe_allow_html=True,
        )


    with comp3:

        antenna_value = row[
            "antennes_opencellid"
        ]


        if antenna_value <= national_antennas:

            antenna_message = (
                "Présence d'antennes observées "
                "inférieure ou égale à la moyenne."
            )

        else:

            antenna_message = (
                "Présence d'antennes observées "
                "supérieure à la moyenne."
            )


        st.markdown(
            f"""
            <div class="info-card">

                <b>📡 Infrastructure observée</b>

                <br><br>

                Antennes OpenCelliD :
                <b>{format_number(antenna_value)}</b>

                <br>

                Moyenne :
                <b>{format_decimal(national_antennas, 2)}</b>

                <br><br>

                {antenna_message}

            </div>
            """,
            unsafe_allow_html=True,
        )


    # --------------------------------------------------------
    # SCATTER
    # --------------------------------------------------------

    comparaison = df[
        [
            "prefecture",
            "population_worldpop",
            "agents_mm_pour_10000_hab",
            "antennes_opencellid",
            "score_priorite",
            "niveau_priorite",
        ]
    ].copy()


    fig_scatter = px.scatter(
        comparaison,
        x="agents_mm_pour_10000_hab",
        y="score_priorite",
        size="population_worldpop",
        color="niveau_priorite",
        hover_name="prefecture",
        hover_data=[
            "population_worldpop",
            "antennes_opencellid",
        ],
        title="💳 Mobile Money et niveau de priorité",
        labels={
            "agents_mm_pour_10000_hab":
                "Agents Mobile Money / 10 000 hab.",
            "score_priorite":
                "Score de priorité",
            "population_worldpop":
                "Population",
            "niveau_priorite":
                "Priorité",
        },
        color_discrete_map={
            "Forte": "#ef4444",
            "Moyenne": "#f59e0b",
            "Faible": "#22c55e",
        },
    )


    selected_point = comparaison[
        comparaison["prefecture"]
        == diagnostic_prefecture
    ]


    if not selected_point.empty:

        fig_scatter.add_scatter(
            x=selected_point[
                "agents_mm_pour_10000_hab"
            ],
            y=selected_point[
                "score_priorite"
            ],
            mode="markers",
            marker=dict(
                size=20,
                symbol="star",
                line=dict(
                    width=2,
                    color="black",
                ),
            ),
            name="Préfecture sélectionnée",
        )


    fig_scatter.update_layout(
        height=560,
        plot_bgcolor="white",
        paper_bgcolor="white",
    )


    st.plotly_chart(
        fig_scatter,
        use_container_width=True,
    )


# ============================================================
# TAB 5 — RECOMMANDATIONS
# ============================================================

with tab5:

    st.markdown(
        '<div class="section-title">'
        "🎯 Recommandations stratégiques"
        "</div>",
        unsafe_allow_html=True,
    )


    st.markdown(
        '<div class="section-description">'
        "Des pistes d'action sont proposées à partir du profil "
        "des territoires."
        "</div>",
        unsafe_allow_html=True,
    )

    with st.expander(
        "⚠️ Limites méthodologiques et conditions de lecture",
        expanded=True,
    ):
        st.markdown(
            """
            **À retenir avant toute décision d'investissement :**

            - La population provient de l'estimation WorldPop 2020 : elle sert à comparer les territoires, mais ne remplace pas un recensement.
            - OpenCelliD est une base collaborative. Une antenne non observée signifie une absence dans la donnée, pas nécessairement une absence réelle de couverture.
            - Le score combine la pression démographique (40 %), le déficit Mobile Money (40 %) et les antennes observées (20 %).
            - Le classement est un outil de présélection. Il doit être confirmé par des données réseau officielles, une validation terrain et une analyse de la qualité de service.
            - Les agences Telecom sont un référentiel agrégé : elles ne doivent pas être additionnées aux agences Moov et Togocom pour éviter le double comptage.
            """
        )


    # --------------------------------------------------------
    # TOP 5
    # --------------------------------------------------------

    top5 = (
        df.sort_values(
            "score_priorite",
            ascending=False,
        )
        .head(5)
    )


    st.markdown(
        textwrap.dedent(
            """
        <div class="priority-card">

            <b>🚨 Territoires à examiner en premier</b>

        </div>
        """
        ).strip(),
        unsafe_allow_html=True,
    )


    st.write("")


    for index, (_, row_rec) in enumerate(
        top5.iterrows(),
        start=1,
    ):

        prefecture = row_rec["prefecture"]

        score = row_rec["score_priorite"]

        mm_density = row_rec[
            "agents_mm_pour_10000_hab"
        ]

        antennas = row_rec[
            "antennes_opencellid"
        ]

        population = row_rec[
            "population_worldpop"
        ]


        if mm_density < national_mm:

            mm_action = (
                "renforcer en priorité la densité "
                "du réseau Mobile Money"
            )

        else:

            mm_action = (
                "maintenir la couverture Mobile Money "
                "tout en surveillant l'évolution de la demande"
            )


        if antennas == 0:

            antenna_action = (
                "évaluer la nécessité d'un renforcement "
                "de la couverture mobile"
            )

        else:

            antenna_action = (
                "examiner la capacité et la répartition "
                "des infrastructures existantes"
            )


        st.markdown(
            f"""
            <div class="info-card">

                <b>{index}. {prefecture}</b>

                &nbsp;&nbsp;

                {niveau_badge(
                    row_rec["niveau_priorite"]
                )}

                <br><br>

                <b>Score de priorité :</b>
                {format_decimal(score, 3)}

                &nbsp; · &nbsp;

                <b>Population :</b>
                {format_number(population)}

                &nbsp; · &nbsp;

                <b>Mobile Money :</b>
                {format_decimal(mm_density, 2)}
                / 10 000 hab.

                &nbsp; · &nbsp;

                <b>Antennes :</b>
                {format_number(antennas)}

                <br><br>

                <b>➡️ Orientation :</b>

                <br>

                • {mm_action}.

                <br>

                • {antenna_action}.

                <br>

                • Prioriser une validation terrain avant
                  tout investissement majeur.

            </div>
            """,
            unsafe_allow_html=True,
        )


    # --------------------------------------------------------
    # GRAPHIQUES D'AIDE À LA DÉCISION
    # --------------------------------------------------------
    st.markdown('<div class="section-title">📊 Pourquoi ces territoires sont prioritaires ?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Décomposition du score sur les territoires les plus prioritaires. Les composantes proviennent directement du modèle existant ; aucune donnée fictive n’est ajoutée.</div>', unsafe_allow_html=True)
    top10_components = top5.copy().sort_values("score_priorite", ascending=True)
    component_cols = [c for c in ["score_population", "score_deficit_mobile_money", "score_deficit_antennes"] if c in top10_components.columns]
    if component_cols:
        comp_long = top10_components[["prefecture"] + component_cols].melt(id_vars="prefecture", var_name="Composante", value_name="Contribution")
        labels_comp = {"score_population":"Population (40%)", "score_deficit_mobile_money":"Déficit Mobile Money (40%)", "score_deficit_antennes":"Déficit antennes (20%)"}
        comp_long["Composante"] = comp_long["Composante"].map(labels_comp).fillna(comp_long["Composante"])
        fig_comp = px.bar(comp_long, x="Contribution", y="prefecture", color="Composante", orientation="h", title="Décomposition du score — Top 5", text_auto=".2f")
        fig_comp.update_layout(height=430, barmode="stack", plot_bgcolor="white", paper_bgcolor="white", xaxis_title="Contribution au score", yaxis_title="")
        st.plotly_chart(fig_comp, use_container_width=True)

    rec_col1, rec_col2 = st.columns(2)
    with rec_col1:
        mm_priority = df.sort_values("agents_mm_pour_10000_hab", ascending=True).head(10).sort_values("agents_mm_pour_10000_hab")
        fig_mm_priority = px.bar(mm_priority, x="agents_mm_pour_10000_hab", y="prefecture", orientation="h", title="🔴 Zones où renforcer le diagnostic Mobile Money", text="agents_mm_pour_10000_hab")
        fig_mm_priority.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig_mm_priority.update_layout(height=430, plot_bgcolor="white", paper_bgcolor="white", xaxis_title="Agents / 10 000 habitants", yaxis_title="")
        st.plotly_chart(fig_mm_priority, use_container_width=True)
    with rec_col2:
        action_df = top5[["prefecture", "population_worldpop", "agents_mm_pour_10000_hab", "score_priorite"]].copy()
        action_df["Indice besoin"] = action_df["score_priorite"] * 100
        fig_action = px.scatter(action_df, x="population_worldpop", y="agents_mm_pour_10000_hab", size="Indice besoin", color="score_priorite", hover_name="prefecture", title="🎯 Ciblage : population × densité Mobile Money", labels={"population_worldpop":"Population estimée", "agents_mm_pour_10000_hab":"Agents / 10 000 hab.", "score_priorite":"Score"})
        fig_action.update_layout(height=430, plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_action, use_container_width=True)

    # --------------------------------------------------------
    # AXES D'ACTION
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">'
        "🧭 Axes d’action proposés"
        "</div>",
        unsafe_allow_html=True,
    )


    rec1, rec2 = st.columns(2)


    with rec1:

        st.markdown(
            textwrap.dedent(
                """
            <div class="info-card">

                <b>
                1️⃣ Étendre les services dans les territoires sous-dotés
                </b>

                <br><br>

                Concentrer les diagnostics complémentaires sur les
                préfectures combinant forte population et faible densité
                de services Mobile Money.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


        st.markdown(
            textwrap.dedent(
                """
            <div class="info-card">

                <b>
                2️⃣ Renforcer le maillage numérique
                </b>

                <br><br>

                Utiliser la combinaison des indicateurs démographiques
                et d'infrastructures pour identifier les zones nécessitant
                une analyse technique plus approfondie.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


    with rec2:

        st.markdown(
            textwrap.dedent(
                """
            <div class="info-card">

                <b>
                3️⃣ Prioriser les investissements
                </b>

                <br><br>

                Le score de priorité peut servir de mécanisme de
                présélection des territoires avant les études de terrain,
                les audits réseau et les arbitrages d'investissement.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


        st.markdown(
            textwrap.dedent(
                """
            <div class="info-card">

                <b>
                4️⃣ Améliorer progressivement la donnée
                </b>

                <br><br>

                Compléter les données disponibles par des mesures
                actualisées de couverture réseau, de qualité de service,
                de capacité des antennes et de fréquentation réelle
                des services numériques.

            </div>
            """
            ).strip(),
            unsafe_allow_html=True,
        )


# ============================================================
# MATRICE DE DÉCISION — SYNTHÈSE POUR LE JURY
# ============================================================

st.markdown('<div class="section-title">🧭 Matrice de décision territoriale</div>', unsafe_allow_html=True)
st.markdown('<div class="section-description">Les orientations ci-dessous sont dérivées uniquement des indicateurs observés. Elles servent à organiser la vérification et non à annoncer un investissement automatique.</div>', unsafe_allow_html=True)
md = df[["prefecture", "score_priorite", "population_worldpop", "agents_mm_pour_10000_hab", "antennes_opencellid", "niveau_priorite"]].copy()
mm_mean = df["agents_mm_pour_10000_hab"].mean()
pop_q75 = df["population_worldpop"].quantile(.75)
rows = []
for _, r in md.iterrows():
    if r["niveau_priorite"] == "Forte" and r["agents_mm_pour_10000_hab"] < mm_mean:
        action = "Renforcer le diagnostic Mobile Money"
    elif r["niveau_priorite"] == "Forte" and r["antennes_opencellid"] == 0:
        action = "Vérifier la couverture et la donnée antennes"
    elif r["population_worldpop"] >= pop_q75:
        action = "Surveiller la capacité face à la demande"
    else:
        action = "Suivi territorial"
    rows.append((r["prefecture"], r["score_priorite"], action))
action_table = pd.DataFrame(rows, columns=["Préfecture", "Score", "Orientation"]).sort_values("Score", ascending=False)
st.dataframe(action_table.head(12).assign(Score=lambda x: x["Score"].round(3)), use_container_width=True, hide_index=True)


# ============================================================
# MÉTHODOLOGIE
# ============================================================

with st.expander(
    "📐 Voir la méthodologie du score de priorité"
):

    st.markdown(
        textwrap.dedent(
            """
        Le score de priorité repose sur trois dimensions :

        ### 1. Pression démographique — 40 %

        Les territoires fortement peuplés obtiennent une priorité
        plus importante.

        ### 2. Déficit Mobile Money — 40 %

        Une faible densité d'agents Mobile Money par rapport à la
        population augmente le niveau de priorité.

        ### 3. Déficit d'antennes observées — 20 %

        Une faible présence d'antennes OpenCelliD augmente également
        le niveau de priorité.

        ### Formule

        **Score = 0,40 × Population
        + 0,40 × Déficit Mobile Money
        + 0,20 × Déficit Antennes**

        Les indicateurs sont normalisés avant leur combinaison.

        Le score sert à hiérarchiser les territoires et doit être
        interprété comme un outil d'aide à la décision.
        """
        ).strip()
    )


# ============================================================
# ============================================================
# SYNTHÈSE MÉTHODOLOGIQUE — VISIBLE POUR LE JURY
# ============================================================

st.markdown('<div class="section-title">🧠 Comment passer de la donnée à l’action ?</div>', unsafe_allow_html=True)
st.markdown('<div class="section-description">Une chaîne de décision simple et traçable : les données observées alimentent les indicateurs, puis le score aide à présélectionner les territoires.</div>', unsafe_allow_html=True)
ms1, ms2, ms3, ms4 = st.columns(4)
for col, num, title, body in [
    (ms1, "01", "Données", "Population, Mobile Money, agences et infrastructures observées."),
    (ms2, "02", "Indicateurs", "Densités et déficits relatifs calculés à partir du périmètre analysé."),
    (ms3, "03", "Score", "40 % population · 40 % déficit Mobile Money · 20 % déficit antennes."),
    (ms4, "04", "Décision", "Classer, localiser, diagnostiquer puis confirmer sur le terrain."),
]:
    with col:
        st.markdown(f'<div class="method-step"><div class="num">{num}</div><b>{title}</b><br><span style="color:#64748b;font-size:.84rem;">{body}</span></div>', unsafe_allow_html=True)


# FOOTER
# ============================================================

st.markdown(
    textwrap.dedent(
        """
    <div class="footer">

        <b>Togo Digital Access</b>

        <br>

        Défi Économie numérique · Analyse territoriale du Togo

        <br>

        Python · Streamlit · GeoPandas · Folium · Plotly

    </div>
    """
    ).strip(),
    unsafe_allow_html=True,
)