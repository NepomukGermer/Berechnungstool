import streamlit as st

st.set_page_config(page_title="Klima- & Berechnungs-Hub", layout="wide")

if "nachtmodus" not in st.session_state:
    st.session_state.nachtmodus = True
if "moor_step" not in st.session_state:
    st.session_state.moor_step = 0


def toggle_nachtmodus():
    st.session_state.nachtmodus = not st.session_state.nachtmodus


def get_theme_palette(dark: bool) -> dict:
    if dark:
        return {
            "app_bg": "#111317",
            "text": "#f8fafc",
            "label_text": "#f1f5f9",
            "muted": "#cbd5e1",
            "card_bg": "#1c212b",
            "card_bg_alt": "#151922",
            "input_bg": "#262d3b",
            "border": "#475569",
            "border_hover": "#60a5fa",
            "hero_bg": "linear-gradient(120deg, #064e3b 0%, #1e293b 55%, #1d4ed8 100%)",
            "hero_sub": "#e2e8f0",
            "step_active_bg": "#132a24",
            "step_active_border": "#34d399",
            "step_active_num": "#6ee7b7",
            "step_done_bg": "#172538",
            "step_done_border": "#60a5fa",
            "step_done_num": "#93c5fd",
            "best_fg": "#86efac",
            "best_star": "#4ade80",
            "best_radio_text": "#4ade80",
            "best_radio_bg": "rgba(74, 222, 128, 0.18)",
            "best_radio_border": "#4ade80",
            "best_bg": "#14532d",
            "best_border": "#4ade80",
            "step_btn_bg": "#475569",
            "step_btn_hover": "#64748b",
            "alert_info_bg": "#172538",
            "alert_info_border": "#3b82f6",
            "alert_info_text": "#f8fafc",
            "pegel_bg": "linear-gradient(180deg, #172236 0%, #1c212b 100%)",
            "pegel_border": "#475569",
            "pegel_title": "#bfdbfe",
            "pegel_sub": "#e2e8f0",
            "pegel_box_bg": "#141820",
            "pegel_box_border": "#475569",
            "pegel_water_bg": "#163852",
            "pegel_tick_pos": "#f8fafc",
            "pegel_tick_neg": "#fca5a5",
            "pegel_band_bg": "rgba(59, 130, 246, 0.36)",
            "pegel_band_border": "#60a5fa",
            "pegel_badge_bg": "#2563eb",
            "pegel_zero_line": "#f87171",
        }
    return {
        "app_bg": "#ffffff",
        "text": "#0f172a",
        "label_text": "#0f172a",
        "muted": "#334155",
        "card_bg": "#ffffff",
        "card_bg_alt": "#f1f5f9",
        "input_bg": "#f8fafc",
        "border": "#cbd5e1",
        "border_hover": "#2563eb",
        "hero_bg": "linear-gradient(120deg, #064e3b 0%, #0f766e 52%, #1d4ed8 100%)",
        "hero_sub": "#f1f5f9",
        "step_active_bg": "#ecfdf5",
        "step_active_border": "#10b981",
        "step_active_num": "#047857",
        "step_done_bg": "#f0f9ff",
        "step_done_border": "#38bdf8",
        "step_done_num": "#0369a1",
        "best_fg": "#15803d",
        "best_star": "#16a34a",
        "best_radio_text": "#15803d",
        "best_radio_bg": "rgba(34, 197, 94, 0.16)",
        "best_radio_border": "#16a34a",
        "best_bg": "#dcfce7",
        "best_border": "#16a34a",
        "step_btn_bg": "#64748b",
        "step_btn_hover": "#475569",
        "alert_info_bg": "#dbeafe",
        "alert_info_border": "#2563eb",
        "alert_info_text": "#0f172a",
        "pegel_bg": "linear-gradient(180deg, #eff6ff 0%, #f8fafc 100%)",
        "pegel_border": "#93c5fd",
        "pegel_title": "#1e3a8a",
        "pegel_sub": "#1e40af",
        "pegel_box_bg": "#ffffff",
        "pegel_box_border": "#cbd5e1",
        "pegel_water_bg": "#e0f2fe",
        "pegel_tick_pos": "#111827",
        "pegel_tick_neg": "#dc2626",
        "pegel_band_bg": "rgba(37, 99, 235, 0.32)",
        "pegel_band_border": "#1d4ed8",
        "pegel_badge_bg": "#1d4ed8",
        "pegel_zero_line": "#dc2626",
    }


def apply_custom_design(p: dict):
    st.markdown(
        f"""
        <style>
        :root {{
            --text-color: {p["text"]} !important;
            --background-color: {p["app_bg"]} !important;
            --secondary-background-color: {p["card_bg"]} !important;
        }}

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stMain"] {{
            background-color: {p["app_bg"]} !important;
            color: {p["text"]} !important;
            transition: background-color 0.25s ease, color 0.25s ease;
        }}
        .main .block-container {{
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
        }}

        h1, h2, h3, h4, h5, h6,
        [data-testid="stHeading"] *,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stMarkdownContainer"] strong,
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] * {{
            color: {p["label_text"]} !important;
            opacity: 1 !important;
        }}

        [data-testid="stRadio"] div[role="radiogroup"] label,
        [data-testid="stRadio"] div[role="radiogroup"] label div,
        [data-testid="stRadio"] div[role="radiogroup"] label p,
        [data-testid="stRadio"] div[role="radiogroup"] label span {{
            color: {p["label_text"]} !important;
            opacity: 1 !important;
        }}

        /* Radio-Optionen mit kostenbestem / maximalem Netto-Ergebnis gruen markieren */
        .best-radio-pos-0,
        .best-radio-pos-1,
        .best-radio-pos-2,
        .best-radio-pos-3,
        .best-radio-pos-4,
        .best-radio-pos-5 {{ display: none; }}

        div[data-testid="stElementContainer"]:has(.best-radio-pos-0) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(1),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-1) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(2),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-2) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(3),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-3) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(4),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-4) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(5),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-5) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(6) {{
            background-color: {p["best_radio_bg"]} !important;
            border: 1.5px solid {p["best_radio_border"]} !important;
            border-radius: 10px !important;
            padding: 6px 12px !important;
            margin: 3px 0 !important;
            transition: all 0.2s ease;
        }}

        div[data-testid="stElementContainer"]:has(.best-radio-pos-0) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(1),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-0) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(1) *,
        div[data-testid="stElementContainer"]:has(.best-radio-pos-1) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(2),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-1) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(2) *,
        div[data-testid="stElementContainer"]:has(.best-radio-pos-2) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(3),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-2) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(3) *,
        div[data-testid="stElementContainer"]:has(.best-radio-pos-3) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(4),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-3) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(4) *,
        div[data-testid="stElementContainer"]:has(.best-radio-pos-4) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(5),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-4) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(5) *,
        div[data-testid="stElementContainer"]:has(.best-radio-pos-5) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(6),
        div[data-testid="stElementContainer"]:has(.best-radio-pos-5) + div[data-testid="stElementContainer"] [data-testid="stRadio"] div[role="radiogroup"] > label:nth-of-type(6) * {{
            color: {p["best_radio_text"]} !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }}

        .auswahl-info-bar {{
            background-color: {p["alert_info_bg"]} !important;
            border: 1.5px solid {p["alert_info_border"]} !important;
            color: {p["alert_info_text"]} !important;
            border-radius: 12px !important;
            padding: 11px 16px !important;
            margin: 8px 0 14px 0 !important;
            font-size: 0.92rem !important;
            line-height: 1.45 !important;
        }}
        .auswahl-info-bar * {{
            color: {p["alert_info_text"]} !important;
            opacity: 1 !important;
        }}

        .best-select-marker {{
            display: none;
        }}
        div[data-testid="stElementContainer"]:has(.best-select-marker) + div[data-testid="stElementContainer"] [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
            background-color: {p["best_bg"]} !important;
            border: 1.5px solid {p["best_border"]} !important;
        }}
        div[data-testid="stElementContainer"]:has(.best-select-marker) + div[data-testid="stElementContainer"] [data-testid="stSelectbox"] div[data-baseweb="select"] span,
        div[data-testid="stElementContainer"]:has(.best-select-marker) + div[data-testid="stElementContainer"] [data-testid="stSelectbox"] div[data-baseweb="select"] div,
        div[data-testid="stElementContainer"]:has(.best-select-marker) + div[data-testid="stElementContainer"] [data-testid="stSelectbox"] svg {{
            color: {p["best_fg"]} !important;
            fill: {p["best_fg"]} !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }}

        [data-testid="stExpander"] {{
            background-color: {p["card_bg"]} !important;
            border: 1px solid {p["border"]} !important;
            border-radius: 12px !important;
        }}
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary *,
        [data-testid="stExpanderDetails"] * {{
            color: {p["text"]} !important;
            opacity: 1 !important;
        }}
        button[data-baseweb="tab"] {{
            color: {p["muted"]} !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {p["text"]} !important;
            font-weight: 700 !important;
        }}

        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stNumberInput"] input,
        [data-testid="stNumberInput"] div[data-baseweb="input"] {{
            background-color: {p["input_bg"]} !important;
            color: {p["text"]} !important;
            border-color: {p["border"]} !important;
        }}
        [data-testid="stSelectbox"] div[data-baseweb="select"] span,
        [data-testid="stSelectbox"] div[data-baseweb="select"] div,
        [data-testid="stSelectbox"] svg {{
            color: {p["text"]} !important;
            fill: {p["text"]} !important;
            opacity: 1 !important;
        }}

        [data-testid="stNumberInput"] button,
        [data-testid="stNumberInput"] [data-testid="stNumberInputStepDown"],
        [data-testid="stNumberInput"] [data-testid="stNumberInputStepUp"] {{
            background-color: {p["step_btn_bg"]} !important;
            color: #ffffff !important;
            border-color: {p["border"]} !important;
            opacity: 1 !important;
        }}
        [data-testid="stNumberInput"] button *,
        [data-testid="stNumberInput"] button svg {{
            color: #ffffff !important;
            fill: #ffffff !important;
            stroke: #ffffff !important;
            opacity: 1 !important;
        }}
        [data-testid="stNumberInput"] button:hover,
        [data-testid="stNumberInput"] [data-testid="stNumberInputStepDown"]:hover,
        [data-testid="stNumberInput"] [data-testid="stNumberInputStepUp"]:hover {{
            background-color: {p["step_btn_hover"]} !important;
            color: #ffffff !important;
        }}

        ul[data-baseweb="menu"],
        ul[data-baseweb="menu"] li,
        ul[data-baseweb="menu"] li * {{
            background-color: {p["card_bg"]} !important;
            color: {p["text"]} !important;
        }}
        ul[data-baseweb="menu"] li:hover {{
            background-color: {p["input_bg"]} !important;
        }}

        .green-opt-hint {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background-color: {p["best_radio_bg"]} !important;
            border: 1.5px solid {p["best_radio_text"]} !important;
            color: {p["best_radio_text"]} !important;
            padding: 4px 11px !important;
            border-radius: 8px !important;
            font-size: 0.86rem !important;
            font-weight: 700 !important;
            line-height: 1.35 !important;
            margin-top: 0.25rem !important;
            margin-bottom: 0.85rem !important;
            opacity: 1 !important;
        }}
        .green-star-icon {{
            color: {p["best_radio_text"]} !important;
            font-size: 1.05rem !important;
            line-height: 1 !important;
            font-weight: 900 !important;
        }}

        div[data-testid="stButton"] > button[kind="secondary"] {{
            padding: 0.25rem 0.75rem !important;
            min-height: 2.0rem !important;
            font-size: 0.8rem !important;
            font-weight: 600 !important;
            border-radius: 999px !important;
            background: {p["card_bg"]} !important;
            color: {p["text"]} !important;
            border: 1px solid {p["border"]} !important;
            white-space: nowrap !important;
        }}
        div[data-testid="stButton"] > button[kind="secondary"] * {{
            color: {p["text"]} !important;
        }}
        div[data-testid="stButton"] > button[kind="secondary"]:hover {{
            border-color: {p["border_hover"]} !important;
        }}

        .hero-banner {{
            background: {p["hero_bg"]};
            color: #ffffff !important;
            padding: 20px 24px;
            border-radius: 16px;
            margin-top: 6px;
            margin-bottom: 18px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.25);
        }}
        .hero-banner h1 {{
            margin: 0 0 4px 0;
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #ffffff !important;
        }}
        .hero-banner p {{
            margin: 0;
            font-size: 0.94rem;
            color: {p["hero_sub"]} !important;
            opacity: 0.96;
        }}

        .stepper-wrap {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin: 10px 0 14px 0;
        }}
        .step-card {{
            background: {p["card_bg"]} !important;
            border: 1.5px solid {p["border"]} !important;
            border-radius: 12px;
            padding: 10px 14px;
            transition: all 0.22s ease;
        }}
        .step-card.active {{
            background: {p["step_active_bg"]} !important;
            border-color: {p["step_active_border"]} !important;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.16);
        }}
        .step-card.done {{
            background: {p["step_done_bg"]} !important;
            border-color: {p["step_done_border"]} !important;
        }}
        .step-num {{
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: {p["muted"]} !important;
        }}
        .step-card.active .step-num {{ color: {p["step_active_num"]} !important; }}
        .step-card.done .step-num {{ color: {p["step_done_num"]} !important; }}
        .step-title {{
            font-size: 0.92rem;
            font-weight: 700;
            color: {p["text"]} !important;
            margin-top: 2px;
        }}

        div[data-testid="stMetric"] {{
            background-color: {p["card_bg"]} !important;
            border: 1.5px solid {p["border"]} !important;
            border-radius: 14px;
            padding: 15px 18px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.10);
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
        }}
        div[data-testid="stMetric"]:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.16);
            border-color: {p["border_hover"]} !important;
        }}
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] * {{
            color: {p["muted"]} !important;
            font-size: 0.92rem !important;
            font-weight: 600 !important;
            opacity: 1 !important;
        }}
        div[data-testid="stMetric"] [data-testid="stMetricValue"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"] * {{
            color: {p["text"]} !important;
            font-size: 1.55rem !important;
            font-weight: 800 !important;
            opacity: 1 !important;
        }}
        div[data-testid="stMetric"] [data-testid="stMetricDelta"],
        div[data-testid="stMetric"] [data-testid="stMetricDelta"] * {{
            color: {p["best_radio_text"]} !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }}

        .hover-img-card {{
            background: {p["card_bg"]} !important;
            border: 1px solid {p["border"]} !important;
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15);
            transition: box-shadow 0.25s ease, border-color 0.25s ease;
            margin-bottom: 12px;
        }}
        .hover-img-card:hover {{
            box-shadow: 0 12px 26px rgba(0, 0, 0, 0.22);
            border-color: {p["border_hover"]} !important;
        }}
        .hover-img-box {{
            width: 100%;
            height: 175px;
            overflow: hidden;
            position: relative;
            background: {p["card_bg_alt"]};
        }}
        .hover-img-box img,
        .hover-img-box svg {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
            transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .hover-img-card:hover .hover-img-box img,
        .hover-img-card:hover .hover-img-box svg {{
            transform: scale(1.07);
        }}
        .hover-img-caption {{
            padding: 10px 14px;
            background: {p["card_bg"]} !important;
        }}
        .hover-img-title {{
            font-size: 0.92rem;
            font-weight: 700;
            color: {p["text"]} !important;
            margin: 0;
        }}
        .hover-img-sub {{
            font-size: 0.8rem;
            color: {p["muted"]} !important;
            margin: 2px 0 0 0;
        }}

        .pegel-panel {{
            background: {p["pegel_bg"]};
            border: 1.5px solid {p["pegel_border"]};
            border-radius: 14px;
            padding: 16px 20px;
            margin: 10px 0 16px 0;
            box-shadow: 0 4px 14px rgba(29, 78, 216, 0.14);
            transition: transform 0.22s ease, box-shadow 0.22s ease;
        }}
        .pegel-panel:hover {{
            transform: translateY(-1px);
            box-shadow: 0 10px 24px rgba(29, 78, 216, 0.22);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


palette = get_theme_palette(st.session_state.nachtmodus)
apply_custom_design(palette)

_, mini_btn_col = st.columns([9, 1])
with mini_btn_col:
    st.button(
        "☀️ Tagmodus" if st.session_state.nachtmodus else "🌙 Nachtmodus",
        key="mini_nachtmodus_btn",
        on_click=toggle_nachtmodus,
    )

BILD_DATEN = {
    "moor_start": ("Moor & Klimaschutz", "Wiedervernässung, CO₂-Bindung & Paludikultur", "#065f46", "#1d4ed8", "🌿"),
    "Nasswiese": ("Nasswiese", "Feuchtgrünland, Biodiversität & Biomasse", "#15803d", "#0284c7", "🌾"),
    "Tierhaltung": ("Extensive Tierhaltung", "Wasserbüffel, Robustrinder & Wildgatter", "#78350f", "#047857", "🐃"),
    "Seggen": ("Seggen-Paludikultur", "Nasse Seggenbestände & stoffliche Nutzung", "#0f766e", "#1e40af", "🌱"),
    "Torfmoos": ("Torfmoos (Sphagnum)", "Substratrohstoff & Hochmoor-Renaturierung", "#047857", "#0369a1", "💧"),
    "Paludi-PV": ("Paludi-Photovoltaik", "Solarstrom + nasse Flächennutzung kombiniert", "#1e3a8a", "#0d9488", "☀️"),
    "Rohrglanzgras": ("Rohrglanzgras", "Sommer- oder Wintermahd & Veredelung", "#166534", "#2563eb", "🌿"),
    "Schwarzerle": ("Schwarzerle", "Lang- oder Kurzumtrieb auf nassen Böden", "#14532d", "#334155", "🌳"),
    "Schilf": ("Schilf (Phragmites)", "Dachreed, Dämmstoffe & energetische Pfade", "#0f766e", "#1d4ed8", "🌾"),
    "Rohrkolben": ("Rohrkolben (Typha)", "Hohe Wasserstände & vielseitige Biomasse", "#1e40af", "#059669", "🪴"),
    "Konventionelles Grünland / Acker": ("Ausgangsfläche", "Konventionelle Nutzung vs. Wiedervernässung", "#475569", "#64748b", "🚜"),
    "beccs_anlage": ("BECCS-Technologie", "Biomasse, CO₂-Abscheidung & Speicherung", "#0f172a", "#2563eb", "⚡"),
}


def render_hover_bild(schluessel: str, titel: str, untertitel: str = "", extra_url: str | None = None):
    svg_titel, svg_sub, c1, c2, emoji = BILD_DATEN.get(schluessel, BILD_DATEN["moor_start"])
    grad_id = f"grad_{abs(hash(schluessel))}"
    sub_html = f'<p class="hover-img-sub">{untertitel}</p>' if untertitel else ""

    if extra_url and extra_url.startswith("http"):
        medien_html = f'<img src="{extra_url}" alt="{titel}" style="width:100%; height:100%; object-fit:cover;"/>'
    else:
        medien_html = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320" '
            f'preserveAspectRatio="xMidYMid slice" style="width:100%; height:100%; display:block;">'
            f'<defs><linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>'
            f'</linearGradient></defs>'
            f'<rect width="640" height="320" fill="url(#{grad_id})"/>'
            f'<circle cx="540" cy="70" r="95" fill="#ffffff" fill-opacity="0.10"/>'
            f'<circle cx="95" cy="275" r="120" fill="#ffffff" fill-opacity="0.08"/>'
            f'<text x="36" y="84" font-size="42">{emoji}</text>'
            f'<text x="36" y="152" fill="#ffffff" font-family="sans-serif" font-size="28" font-weight="800">{svg_titel}</text>'
            f'<text x="36" y="190" fill="#e2e8f0" font-family="sans-serif" font-size="17">{svg_sub}</text>'
            f'</svg>'
        )

    html = (
        f'<div class="hover-img-card">'
        f'<div class="hover-img-box">{medien_html}</div>'
        f'<div class="hover-img-caption"><p class="hover-img-title">{titel}</p>{sub_html}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_stepper(current_step: int):
    steps = [
        ("Schritt 1", "Fläche & Ausgangslage"),
        ("Schritt 2", "Bewirtschaftung & Pegel"),
        ("Schritt 3", "Nutzung, Logistik & Ergebnis"),
    ]
    cards = []
    for idx, (num, title) in enumerate(steps):
        cls = "step-card"
        badge = ""
        if idx == current_step:
            cls += " active"
            badge = " • Aktiv"
        elif idx < current_step:
            cls += " done"
            badge = " ✓"
        cards.append(
            f'<div class="{cls}"><div class="step-num">{num}{badge}</div><div class="step-title">{title}</div></div>'
        )
    st.markdown(f'<div class="stepper-wrap">{"".join(cards)}</div>', unsafe_allow_html=True)


st.markdown(
    """
    <div class="hero-banner">
        <h1>🌱 Klima- & Berechnungs-Hub</h1>
        <p>Interaktive Wirtschaftlichkeits- & Klimawirkungsanalyse für Moor-Wiedervernässung, Paludikultur und BECCS</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def go_to_start():
    st.session_state.moor_step = 0


def go_back():
    st.session_state.moor_step = max(0, st.session_state.moor_step - 1)


def go_next():
    st.session_state.moor_step = min(2, st.session_state.moor_step + 1)


def beste_optionen_ermitteln_liste(optionen, bewertungs_fn):
    werte = {}
    bester_wert = None
    for opt in optionen:
        wert = bewertungs_fn(opt)
        werte[opt] = wert
        if bester_wert is None or wert > bester_wert:
            bester_wert = wert
    if bester_wert is None:
        return [], None
    beste_opts = [opt for opt in optionen if abs(werte[opt] - bester_wert) <= 1e-6]
    return beste_opts, bester_wert


def beste_option_ermitteln(optionen, bewertungs_fn):
    beste_opts, bester_wert = beste_optionen_ermitteln_liste(optionen, bewertungs_fn)
    return (beste_opts[0] if beste_opts else None), bester_wert


def _normalisiere_beste_liste(beste_opt, beste_opts=None):
    if beste_opts is not None:
        return list(beste_opts)
    if beste_opt is None:
        return []
    if isinstance(beste_opt, (list, tuple, set)):
        return list(beste_opt)
    return [beste_opt]


def format_radio_option(opt, beste_liste, aktiv):
    if aktiv and opt in beste_liste:
        return f"★ {opt} (kostenbestes Ergebnis)"
    return str(opt)


def render_kleinen_gruenen_hinweis(beste_liste, aktiv, p: dict):
    if aktiv and beste_liste:
        anzeige_txt = ", ".join(str(x) for x in beste_liste)
        st.markdown(
            f"<div class='green-opt-hint'><span class='green-star-icon'>★</span><span>Grün markiert (kostenbestes Ergebnis): {anzeige_txt}</span></div>",
            unsafe_allow_html=True,
        )


def best_radio(label, options, key, aktiv, p: dict, beste_opt=None, index=0, beste_opts=None):
    beste_liste = _normalisiere_beste_liste(beste_opt, beste_opts)
    if aktiv and beste_liste and key not in st.session_state:
        first_best = beste_liste[0]
        selected_index = options.index(first_best) if first_best in options else min(index, max(0, len(options) - 1))
    else:
        selected_index = min(index, max(0, len(options) - 1))

    if aktiv and beste_liste:
        pos_markers = "".join(
            f"<span class='best-radio-pos-{options.index(b)}'></span>"
            for b in beste_liste
            if b in options and 0 <= options.index(b) <= 5
        )
        if pos_markers:
            st.markdown(pos_markers, unsafe_allow_html=True)

    fmt = lambda opt: format_radio_option(opt, beste_liste, aktiv)
    val = st.radio(label, options, index=selected_index, format_func=fmt, key=key)
    render_kleinen_gruenen_hinweis(beste_liste, aktiv, p)
    return val


def opt_selectbox(label, options, key, aktiv, p: dict, beste_opt=None, index=None, format_func=None, beste_label=None):
    default_idx = 0
    if index is not None:
        default_idx = min(index, max(0, len(options) - 1))
    elif aktiv and beste_opt in options:
        default_idx = options.index(beste_opt)
    kwargs = {"index": default_idx, "key": key}
    if format_func is not None:
        kwargs["format_func"] = format_func

    aktueller_wert = st.session_state.get(key, options[default_idx] if options else None)
    ist_beste_aktiv = aktiv and beste_opt is not None and aktueller_wert == beste_opt
    if ist_beste_aktiv:
        st.markdown("<span class='best-select-marker'></span>", unsafe_allow_html=True)

    val = st.selectbox(label, options, **kwargs)
    anzeige = beste_label if beste_label is not None else beste_opt
    render_kleinen_gruenen_hinweis([anzeige] if anzeige is not None else [], aktiv, p)
    return val


WASSERSTAND_BEREICHE = {
    "Konventionelles Grünland / Acker": (-100, -50),
    "Tierhaltung": (-90, -30),
    "Nasswiese": (-80, -10),
    "Rohrglanzgras": (-70, -10),
    "Schwarzerle": (-50, 10),
    "Schilf": (-30, 20),
    "Torfmoos": (-10, 0),
    "Seggen": (-20, 15),
    "Rohrkolben": (0, 40),
    "Paludi-PV": (-20, 0),
}


def wasserstand_mittelwert(bewirtschaftung):
    w_min, w_max = WASSERSTAND_BEREICHE.get(bewirtschaftung, (-20, 0))
    return int(round((w_min + w_max) / 2))


def render_wasserstand_pegel_skala(bewirtschaftung, w_min, w_max, p: dict):
    skala_min = -100
    skala_max = 50
    gesamt_spanne = skala_max - skala_min

    null_linie_top = ((skala_max - 0) / gesamt_spanne) * 100.0
    bereich_top = ((skala_max - w_max) / gesamt_spanne) * 100.0
    bereich_height = max(2.5, ((w_max - w_min) / gesamt_spanne) * 100.0)

    ticks_teile = []
    for val in range(40, -101, -10):
        top_pct = ((skala_max - val) / gesamt_spanne) * 100.0
        ist_null = val == 0
        ist_positiv = val > 0
        farbe = p["pegel_tick_pos"] if (ist_positiv or ist_null) else p["pegel_tick_neg"]
        schrift = "700" if ist_null else "600"
        label_txt = "0 cm (Flur)" if ist_null else f"{val:+d} cm"
        strich_w = "18px" if ist_null else "11px"
        y_shift = "0%" if val == -100 else ("-100%" if val == 50 else "-50%")
        ticks_teile.append(
            f'<div style="position:absolute; top:{top_pct:.2f}%; left:0; right:0; transform:translateY({y_shift}); display:flex; align-items:center;">'
            f'<div style="width:{strich_w}; height:2px; background:{farbe};"></div>'
            f'<span style="margin-left:6px; font-size:0.76rem; font-weight:{schrift}; color:{farbe}; white-space:nowrap;">{label_txt}</span>'
            f'</div>'
        )
    ticks_html = "".join(ticks_teile)

    html = (
        f'<div class="pegel-panel">'
        f'<div style="font-weight:700; color:{p["pegel_title"]}; font-size:1.0rem; margin-bottom:2px;">'
        f'💧 Zulässiger Wasserstand für „{bewirtschaftung}“: {w_min:+d} cm bis {w_max:+d} cm'
        f'</div>'
        f'<div style="font-size:0.86rem; color:{p["pegel_sub"]}; margin-bottom:12px;">'
        f'Hinweis: In diesem Bereich darf der Wasserstand relativ zur Geländeoberkante (0 cm) liegen.'
        f'</div>'
        f'<div style="display:flex; align-items:stretch; gap:18px; max-width:520px;">'
        f'<div style="width:95px; height:250px; position:relative; display:flex; flex-direction:column; justify-content:space-between; align-items:center; font-size:0.8rem; font-weight:700;">'
        f'<div style="height:{null_linie_top:.2f}%; display:flex; flex-direction:column; align-items:center; justify-content:center; color:{p["pegel_tick_pos"]};">'
        f'<div style="font-size:1.35rem; line-height:1;">⬆</div>'
        f'<div>über Flur</div>'
        f'</div>'
        f'<div style="height:{100.0 - null_linie_top:.2f}%; display:flex; flex-direction:column; align-items:center; justify-content:center; color:{p["pegel_tick_neg"]};">'
        f'<div style="font-size:1.35rem; line-height:1;">⬇</div>'
        f'<div>unter Flur</div>'
        f'</div>'
        f'</div>'
        f'<div style="flex:1; height:250px; position:relative; background:{p["pegel_box_bg"]}; border:1px solid {p["pegel_box_border"]}; border-radius:8px; overflow:hidden;">'
        f'<div style="position:absolute; top:{null_linie_top:.2f}%; bottom:0; left:0; right:0; background:{p["pegel_water_bg"]};"></div>'
        f'<div style="position:absolute; top:{bereich_top:.2f}%; height:{bereich_height:.2f}%; left:0; right:0; background:{p["pegel_band_bg"]}; border-top:2px solid {p["pegel_band_border"]}; border-bottom:2px solid {p["pegel_band_border"]}; display:flex; align-items:center; justify-content:flex-end; padding-right:12px;">'
        f'<span style="background:{p["pegel_badge_bg"]}; color:#ffffff; font-size:0.8rem; font-weight:700; padding:3px 9px; border-radius:999px; box-shadow:0 1px 2px rgba(0,0,0,0.15);">'
        f'{w_min:+d} bis {w_max:+d} cm'
        f'</span>'
        f'</div>'
        f'<div style="position:absolute; top:{null_linie_top:.2f}%; left:0; right:0; border-top:2px dashed {p["pegel_zero_line"]}; z-index:2;"></div>'
        f'<div style="position:absolute; top:0; bottom:0; left:10px; width:10px; border-left:1px solid #94a3b8; border-right:1px solid #94a3b8; background:repeating-linear-gradient(to bottom, {p["pegel_tick_pos"]} 0px, {p["pegel_tick_pos"]} 8px, {p["pegel_box_bg"]} 8px, {p["pegel_box_bg"]} 16px); opacity:0.85;"></div>'
        f'<div style="position:absolute; top:{null_linie_top:.2f}%; bottom:0; left:10px; width:10px; border-left:1px solid #94a3b8; border-right:1px solid #94a3b8; background:repeating-linear-gradient(to bottom, {p["pegel_tick_neg"]} 0px, {p["pegel_tick_neg"]} 8px, {p["pegel_box_bg"]} 8px, {p["pegel_box_bg"]} 16px);"></div>'
        f'<div style="position:absolute; top:0; bottom:0; left:20px; right:0; z-index:3;">{ticks_html}</div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def bewirtschaftung_optionen_fuer_moortyp(moor_typ):
    alle = [
        "Nasswiese",
        "Tierhaltung",
        "Seggen",
        "Torfmoos",
        "Paludi-PV",
        "Rohrglanzgras",
        "Schwarzerle",
        "Schilf",
        "Rohrkolben",
    ]
    if moor_typ == "Niedermoor":
        alle = [b for b in alle if b != "Torfmoos"]
    return alle


def berechne_wasserstand_co2_faktor(wasserstand_cm):
    if wasserstand_cm <= -90:
        return 0.05
    if wasserstand_cm < -10:
        return max(0.05, min(1.0, (wasserstand_cm + 95.0) / 85.0))
    if wasserstand_cm <= 0:
        return 1.00
    if wasserstand_cm <= 10:
        return 0.96
    return 0.92


PALUDIKULTUR_BEWIRTSCHAFTUNGEN = {"Torfmoos", "Schilf", "Rohrkolben", "Rohrglanzgras", "Seggen", "Schwarzerle"}


def berechne_foerderung_wiedervernaesste_boeden(
    flaechen_groesse: float,
    bundesland: str,
    wasserstand_cm: int,
    bewirtschaftung: str,
    vorher_nutzung: str = "Grünland",
    verwertung: str | None = None,
    tier_art: str | None = None,
    tier_mit_vns: bool = True,
    umtrieb_art: str | None = None,
):
    if flaechen_groesse <= 0:
        return {
            "saeule1_basis": 0.0,
            "saeule1_umverteilung": 0.0,
            "saeule1_oeko_tiere": 0.0,
            "saeule1_gesamt": 0.0,
            "saeule2_moor_programm": 0.0,
            "saeule2_ausgleich": 0.0,
            "saeule2_gesamt": 0.0,
            "foerderung_gesamt": 0.0,
            "foerderung_pro_ha": 0.0,
            "details": [],
        }

    details = []
    ist_wiedervernaesst = wasserstand_cm >= -50 and bewirtschaftung != "Konventionelles Grünland / Acker"
    ist_paludikultur = (bewirtschaftung in PALUDIKULTUR_BEWIRTSCHAFTUNGEN) or (
        bewirtschaftung == "Paludi-PV" and verwertung == "Torfmoos"
    )

    flaechen_faktor_s1 = 0.85 if bewirtschaftung == "Paludi-PV" else 1.0
    foerder_ha_s1 = flaechen_groesse * flaechen_faktor_s1

    basis_satz = 147.38
    s1_basis = foerder_ha_s1 * basis_satz
    details.append(f"Säule 1 – Einkommensgrundstützung ({basis_satz:.2f} €/ha): {s1_basis:,.2f} €/a")

    ha_stufe1 = min(foerder_ha_s1, 40.0)
    ha_stufe2 = max(0.0, min(foerder_ha_s1 - 40.0, 20.0))
    s1_umverteilung = ha_stufe1 * 65.31 + ha_stufe2 * 39.19
    details.append(f"Säule 1 – Umverteilungsprämie (1.–40. ha 65,31 €/ha; 41.–60. ha 39,19 €/ha): {s1_umverteilung:,.2f} €/a")

    s1_oeko_tiere = 0.0
    ist_tierhaltung = (
        bewirtschaftung == "Tierhaltung"
        or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung")
        or (bewirtschaftung == "Paludi-PV" and verwertung == "Tierhaltung")
    )

    if bewirtschaftung == "Konventionelles Grünland / Acker":
        if wasserstand_cm >= -70:
            s1_oeko_tiere = foerder_ha_s1 * 60.0
            details.append(f"Säule 1 – ÖR 2 Vielfältige Kulturen (60,00 €/ha): {s1_oeko_tiere:,.2f} €/a")
    elif ist_tierhaltung:
        oer4 = foerder_ha_s1 * 100.0
        s1_oeko_tiere += oer4
        details.append(f"Säule 1 – ÖR 4 Extensivierung Dauergrünland (100,00 €/ha): {oer4:,.2f} €/a")
        if tier_art in ["Wasserbüffel", "Robustrinder"]:
            tiere_anzahl = foerder_ha_s1 * 0.7
            if tiere_anzahl >= 3.0:
                mutterkuh = tiere_anzahl * 85.22
                s1_oeko_tiere += mutterkuh
                details.append(f"Säule 1 – Gekoppelte Mutterkuhprämie (85,22 €/Tier): {mutterkuh:,.2f} €/a")
    elif bewirtschaftung == "Schwarzerle":
        gehoelz_anteil = 0.40 if umtrieb_art == "Kurzumtrieb" else 0.35
        oer3 = foerder_ha_s1 * gehoelz_anteil * 600.0
        s1_oeko_tiere += oer3
        details.append(f"Säule 1 – ÖR 3 Agroforst ({int(gehoelz_anteil*100)} % Gehölzfläche × 600,00 €/ha): {oer3:,.2f} €/a")
    elif bewirtschaftung in ["Nasswiese", "Seggen"]:
        if wasserstand_cm >= -80:
            oer5 = foerder_ha_s1 * 210.0
            s1_oeko_tiere += oer5
            details.append(f"Säule 1 – ÖR 5 Artenreiches Grünland (210,00 €/ha): {oer5:,.2f} €/a")
    elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben", "Torfmoos", "Paludi-PV"]:
        oer7 = foerder_ha_s1 * 40.0
        s1_oeko_tiere += oer7
        details.append(f"Säule 1 – ÖR 7 Natura-2000 / Moor-Gebietskulisse (40,00 €/ha): {oer7:,.2f} €/a")

    s1_gesamt = s1_basis + s1_umverteilung + s1_oeko_tiere

    if bewirtschaftung == "Konventionelles Grünland / Acker" and wasserstand_cm < -50:
        moor_satz_ha = {
            "Bayern": 220.0,
            "Niedersachsen": 160.0,
            "Schleswig-Holstein": 150.0,
            "Mecklenburg-Vorpommern": 140.0,
        }.get(bundesland, 150.0)
        prog_bezeichnung = f"{bundesland}: Basis-AUKM (tief entwässert < -50 cm)"
    else:
        if wasserstand_cm >= -10:
            stufe = "sehr_hoch"
        elif wasserstand_cm >= -30:
            stufe = "hoch"
        elif wasserstand_cm >= -50:
            stufe = "mittel"
        else:
            stufe = "niedrig"

        if bundesland == "Bayern":
            if wasserstand_cm >= -10 and ist_paludikultur:
                moor_satz_ha = 2200.0
                prog_bezeichnung = "Bayern: Moorbauernprogramm – Paludikultur mit Stauziel (2.200,00 €/ha)"
            elif wasserstand_cm >= -10:
                moor_satz_ha = 1450.0 if vorher_nutzung == "Grünland" else 1650.0
                prog_bezeichnung = "Bayern: Moorbauernprogramm / VNP – Hoher Wasserstand (≥ -10 cm)"
            elif stufe == "hoch":
                moor_satz_ha = 1450.0
                prog_bezeichnung = "Bayern: Moorbauernprogramm / VNP (-30 bis -10 cm)"
            elif stufe == "mittel":
                moor_satz_ha = 900.0 if bewirtschaftung == "Nasswiese" else 820.0
                prog_bezeichnung = "Bayern: Wiedervernässtes Grünland / Moorschonende Stauhaltung (-50 bis -30 cm)"
            else:
                moor_satz_ha = 420.0
                prog_bezeichnung = "Bayern: KULAP Extensive Bewirtschaftung Moor (< -50 cm)"

        elif bundesland == "Mecklenburg-Vorpommern":
            if wasserstand_cm >= -10 and ist_paludikultur:
                moor_satz_ha = 650.0
                prog_bezeichnung = "MV: Paludikultur- & Moorschutzrichtlinie (Stauziel ≥ -10 cm)"
            elif wasserstand_cm >= -10:
                moor_satz_ha = 450.0
                prog_bezeichnung = "MV: Moorschonende Stauhaltung (≥ -10 cm)"
            elif stufe == "hoch":
                moor_satz_ha = 450.0
                prog_bezeichnung = "MV: Moorschonende Stauhaltung (-30 bis -10 cm)"
            elif stufe == "mittel":
                moor_satz_ha = 320.0
                prog_bezeichnung = "MV: AUKM Moorgrünland (-50 bis -30 cm)"
            else:
                moor_satz_ha = 210.0
                prog_bezeichnung = "MV: AUKM Extensive Bewirtschaftung (< -50 cm)"

        elif bundesland == "Niedersachsen":
            if wasserstand_cm >= -10 and ist_paludikultur:
                moor_satz_ha = 780.0
                prog_bezeichnung = "Niedersachsen: Moor- & Paludikulturförderung (≥ -10 cm)"
            elif wasserstand_cm >= -10:
                moor_satz_ha = 620.0
                prog_bezeichnung = "Niedersachsen: AUKM Wiedervernässtes Moorgrünland (≥ -10 cm)"
            elif stufe == "hoch":
                moor_satz_ha = 560.0
                prog_bezeichnung = "Niedersachsen: AUKM Moorschonende Stauhaltung (-30 bis -10 cm)"
            elif stufe == "mittel":
                moor_satz_ha = 390.0
                prog_bezeichnung = "Niedersachsen: AUKM Feuchtgrünland (-50 bis -30 cm)"
            else:
                moor_satz_ha = 260.0
                prog_bezeichnung = "Niedersachsen: AUKM Extensive Bewirtschaftung (< -50 cm)"

        else:
            if wasserstand_cm >= -10 and ist_paludikultur:
                moor_satz_ha = 720.0
                prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz Paludikultur (≥ -10 cm)"
            elif wasserstand_cm >= -10:
                moor_satz_ha = 580.0
                prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz Stauziel (≥ -10 cm)"
            elif stufe == "hoch":
                moor_satz_ha = 520.0
                prog_bezeichnung = "Schleswig-Holstein: VNS / Moorschutz (-30 bis -10 cm)"
            elif stufe == "mittel":
                moor_satz_ha = 360.0
                prog_bezeichnung = "Schleswig-Holstein: VNS / Feuchtgrünland (-50 bis -30 cm)"
            else:
                moor_satz_ha = 240.0
                prog_bezeichnung = "Schleswig-Holstein: VNS Extensive Bewirtschaftung (< -50 cm)"

        if ist_tierhaltung and not tier_mit_vns:
            moor_satz_ha *= 0.65
            prog_bezeichnung += " (ohne Vertragsnaturschutz-Baustein)"
        elif bewirtschaftung == "Torfmoos":
            moor_satz_ha *= 1.10
            prog_bezeichnung += " (Sphagnum-Aufschlag +10 %)"

        if ist_wiedervernaesst and vorher_nutzung == "Ackerland" and bundesland != "Bayern":
            moor_satz_ha += 120.0
            prog_bezeichnung += " + Acker-zu-Moor-Umwandlungsbonus (+120,00 €/ha)"

    s2_moor_programm = foerder_ha_s1 * moor_satz_ha
    ausgleichszulage_ha = 65.0
    s2_ausgleich = foerder_ha_s1 * ausgleichszulage_ha
    s2_gesamt = s2_moor_programm + s2_ausgleich

    details.append(f"Säule 2 – {prog_bezeichnung} ({moor_satz_ha:,.2f} €/ha): {s2_moor_programm:,.2f} €/a")
    details.append(f"Säule 2 – Ausgleichszulage benachteiligte Moorgebiete ({ausgleichszulage_ha:.2f} €/ha): {s2_ausgleich:,.2f} €/a")

    foerderung_gesamt = s1_gesamt + s2_gesamt
    return {
        "saeule1_basis": s1_basis,
        "saeule1_umverteilung": s1_umverteilung,
        "saeule1_oeko_tiere": s1_oeko_tiere,
        "saeule1_gesamt": s1_gesamt,
        "saeule2_moor_programm": s2_moor_programm,
        "saeule2_ausgleich": s2_ausgleich,
        "saeule2_gesamt": s2_gesamt,
        "foerderung_gesamt": foerderung_gesamt,
        "foerderung_pro_ha": foerderung_gesamt / flaechen_groesse,
        "details": details,
    }


HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR = 0.60
PV_STROM_MWH_HA = {
    "Bayern": 504.0,
    "Mecklenburg-Vorpommern": 450.0,
    "Niedersachsen": 436.5,
    "Schleswig-Holstein": 432.0,
}
PV_STROM_PREIS_EUR_MWH = 75.0
PV_JAHRESKOSTEN_HA = 1650.0


def pv_strom_erloes_ha(bundesland: str) -> float:
    mwh_ha = PV_STROM_MWH_HA.get(bundesland, 450.0)
    return mwh_ha * PV_STROM_PREIS_EUR_MWH


def tierhaltung_optionen_fuer_moortyp(moor_typ):
    return ["Wasserbüffel", "Robustrinder", "Wildgatter"]


def paludi_pv_unternutzung_fuer_moortyp(moor_typ):
    opts = []
    if moor_typ != "Niedermoor":
        opts.append("Torfmoos")
    opts.extend(["Nasswiese", "Tierhaltung", "Ohne Zusatzkultur"])
    return opts


def nasswiese_pfade_fuer_moortyp(verwertung, moor_typ):
    return NASSWIESE_PFADE.get(verwertung, [])


def seggen_verwertung_fuer_moortyp(moor_typ):
    return list(SEGGEN_VERWERTUNG_BASIS.keys())


TIERHALTUNG_EINSTIEG_OPTIONEN = ["Wasserbüffel", "Robustrinder", "Wildgatter"]


def tierhaltung_haltungssysteme_fuer(einstieg_art):
    if einstieg_art == "Wildgatter":
        return ["Vollweidesystem"]
    return ["Teilweidesystem", "Vollweidesystem"]


def berechne_tierhaltung_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    tier_art,
    vermarktung_art,
    haltung_system,
    produktionsziel,
    kaufkosten_gesamt,
    mit_vertragsnaturschutz=True,
    moor_typ="Weiß ich nicht",
):
    ta = tier_art or "Wasserbüffel"
    va = vermarktung_art or "Wasserbüffel"
    hs = haltung_system or "Teilweidesystem"
    pz = produktionsziel or "Fleisch"
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    bereitstellung_ha = 547.50
    if va == "Wildgatter" or ta == "Wildgatter":
        hs = "Vollweidesystem"
        tier_kosten_ha = 1532.50 if pz == "Zucht" else 1862.50
        markterloes_ha = (620.00 if pz == "Zucht" else 950.00) * ertrags_faktor
        vns_erloes_ha = 0.0
    else:
        vns_erloes_ha = 0.0
        if hs == "Teilweidesystem":
            if ta == "Wasserbüffel":
                tier_kosten_ha = 1551.00 if pz == "Zucht" else 1981.00
                markterloes_ha = (920.00 if pz == "Zucht" else 1450.00) * ertrags_faktor
            else:
                tier_kosten_ha = 1466.00 if pz == "Zucht" else 1871.00
                markterloes_ha = (820.00 if pz == "Zucht" else 1320.00) * ertrags_faktor
        else:
            if ta == "Wasserbüffel":
                tier_kosten_ha = 1128.00 if pz == "Zucht" else 1507.00
                markterloes_ha = (790.00 if pz == "Zucht" else 1250.00) * ertrags_faktor
            else:
                tier_kosten_ha = 1078.00 if pz == "Zucht" else 1437.00
                markterloes_ha = (710.00 if pz == "Zucht" else 1146.50) * ertrags_faktor
    erloes_ha = markterloes_ha + vns_erloes_ha
    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = bereitstellung_ha + tier_kosten_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse
    return {
        "bereitstellung": bereitstellung_ha,
        "tier_kosten": tier_kosten_ha,
        "markterloes_ha": markterloes_ha,
        "vns_erloes_ha": vns_erloes_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


def max_netto_fuer_tierhaltung_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    einstieg_art=None,
    tier_art=None,
    haltung_system=None,
    produktionsziel=None,
    mit_vertragsnaturschutz=None,
    erlaubte_einstiege=None,
    moor_typ="Weiß ich nicht",
):
    basis_optionen = erlaubte_einstiege if erlaubte_einstiege is not None else TIERHALTUNG_EINSTIEG_OPTIONEN
    einstieg_liste = [einstieg_art] if einstieg_art is not None else basis_optionen
    vns_liste = [mit_vertragsnaturschutz] if mit_vertragsnaturschutz is not None else [True, False]
    pz_liste = [produktionsziel] if produktionsziel is not None else ["Fleisch", "Zucht"]
    bester_netto = None
    for ea in einstieg_liste:
        if ea == "Wildgatter":
            ta_kandidaten = ["Wildgatter"]
        else:
            ta_kandidaten = [tier_art] if tier_art in ["Wasserbüffel", "Robustrinder"] else [ea]
        hs_erlaubt = tierhaltung_haltungssysteme_fuer(ea)
        hs_liste = [haltung_system] if (haltung_system is not None and haltung_system in hs_erlaubt) else hs_erlaubt
        for ta in ta_kandidaten:
            for hs in hs_liste:
                for pz in pz_liste:
                    for vns in vns_liste:
                        netto = berechne_tierhaltung_kosten_und_erloes(
                            flaechen_groesse,
                            bisherige_ertraege_pro_ha,
                            ta,
                            ea,
                            hs,
                            pz,
                            kaufkosten_gesamt,
                            vns,
                            moor_typ=moor_typ,
                        )["netto_gesamt"]
                        if bester_netto is None or netto > bester_netto:
                            bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def render_tierhaltung_auswahl(prefix, flaeche, ertrag, kaufkosten, p: dict, moor_typ="Weiß ich nicht", aktiv=True):
    erlaubte_einstiege = tierhaltung_optionen_fuer_moortyp(moor_typ)
    beste_einstiege, _ = beste_optionen_ermitteln_liste(
        erlaubte_einstiege,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche, ertrag, kaufkosten, einstieg_art=opt, erlaubte_einstiege=erlaubte_einstiege, moor_typ=moor_typ
        ),
    )
    einstieg_val = opt_selectbox(
        "Tierart bzw. Nutzungsform wählen:",
        erlaubte_einstiege,
        key=f"{prefix}_einstieg_art_{moor_typ}",
        aktiv=aktiv,
        p=p,
        beste_opt=beste_einstiege[0] if beste_einstiege else None,
    )
    tier_val = einstieg_val
    beste_vns_opts, _ = beste_optionen_ermitteln_liste(
        ["Ja", "Nein"],
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche,
            ertrag,
            kaufkosten,
            einstieg_art=einstieg_val,
            tier_art=tier_val,
            mit_vertragsnaturschutz=(opt == "Ja"),
            erlaubte_einstiege=erlaubte_einstiege,
            moor_typ=moor_typ,
        ),
    )
    vns_wahl_str = best_radio(
        "Vertragsnaturschutz (Säule 2 Aufschlag) mit einbeziehen?",
        ["Ja", "Nein"],
        key=f"{prefix}_mit_vns_{moor_typ}",
        aktiv=aktiv,
        p=p,
        beste_opts=beste_vns_opts,
    )
    mit_vns_val = vns_wahl_str == "Ja"

    hs_opts = tierhaltung_haltungssysteme_fuer(einstieg_val)
    beste_hs_opts, _ = beste_optionen_ermitteln_liste(
        hs_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche,
            ertrag,
            kaufkosten,
            einstieg_art=einstieg_val,
            tier_art=tier_val,
            haltung_system=opt,
            mit_vertragsnaturschutz=mit_vns_val,
            erlaubte_einstiege=erlaubte_einstiege,
            moor_typ=moor_typ,
        ),
    )
    hs_val = opt_selectbox(
        "Welches Weide- bzw. Haltungssystem soll eingesetzt werden?",
        hs_opts,
        key=f"{prefix}_haltung_{einstieg_val}_{moor_typ}",
        aktiv=aktiv,
        p=p,
        beste_opt=beste_hs_opts[0] if beste_hs_opts else None,
    )
    pz_opts = ["Fleisch", "Zucht"]
    beste_pz_opts, _ = beste_optionen_ermitteln_liste(
        pz_opts,
        lambda opt: max_netto_fuer_tierhaltung_teilbaum(
            flaeche,
            ertrag,
            kaufkosten,
            einstieg_art=einstieg_val,
            tier_art=tier_val,
            haltung_system=hs_val,
            produktionsziel=opt,
            mit_vertragsnaturschutz=mit_vns_val,
            erlaubte_einstiege=erlaubte_einstiege,
            moor_typ=moor_typ,
        ),
    )
    pz_val = best_radio(
        "Welches Produktionsziel verfolgen Sie?",
        pz_opts,
        key=f"{prefix}_produktionsziel_{moor_typ}",
        aktiv=aktiv,
        p=p,
        beste_opts=beste_pz_opts,
    )
    vns_label = " + Vertragsnaturschutz" if mit_vns_val else ""
    folge_label = f"{tier_val}{vns_label} – {hs_val} – {pz_val}"
    return {
        "einstieg_art": einstieg_val,
        "tier_art": tier_val,
        "mit_vertragsnaturschutz": mit_vns_val,
        "haltung_system": hs_val,
        "produktionsziel": pz_val,
        "folge": folge_label,
    }


def berechne_schwarzerle_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    umtrieb_art,
    verwertung,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    etab_ha = 35.38 if etablierungs_art == "Natürliche Sukzession" else 75.77
    eingriff_ha = 21.00
    ernte_ha = 120.00
    laufend_ha = 45.00

    if umtrieb_art == "Kurzumtrieb":
        erloes_ha = 280.00 * ertrags_faktor
    else:
        if verwertung == "Mit Stammholz":
            erloes_ha = (128.00 + 104.00) * ertrags_faktor
        else:
            erloes_ha = 190.00 * ertrags_faktor

    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = etab_ha + eingriff_ha + ernte_ha + laufend_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse

    return {
        "etablierung": etab_ha,
        "eingriff": eingriff_ha,
        "ernte": ernte_ha,
        "laufend": laufend_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


def max_netto_fuer_schwarzerle_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    etab_art=None,
    umtrieb_art=None,
    verwertung=None,
    moor_typ="Weiß ich nicht",
):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    umtrieb_liste = [umtrieb_art] if umtrieb_art is not None else ["Langumtrieb", "Kurzumtrieb"]
    bester_netto = None

    for ea in etab_liste:
        for ua in umtrieb_liste:
            verw_liste = (
                [verwertung]
                if verwertung is not None
                else (["Industrie-/Brennholz"] if ua == "Kurzumtrieb" else ["Mit Stammholz", "Nur Brenn-/Industrieholz"])
            )
            for v in verw_liste:
                netto = berechne_schwarzerle_kosten_und_erloes(
                    flaechen_groesse=flaechen_groesse,
                    bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                    etablierungs_art=ea,
                    umtrieb_art=ua,
                    verwertung=v,
                    kaufkosten_gesamt=kaufkosten_gesamt,
                    moor_typ=moor_typ,
                )["netto_gesamt"]
                if bester_netto is None or netto > bester_netto:
                    bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def rohrglanzgras_szenario_daten(etablierungs_art, mahd_zeitpunkt):
    ist_ansaat = etablierungs_art == "Erstetablierung"
    ist_sommer = mahd_zeitpunkt == "Sommermahd"
    if ist_sommer and ist_ansaat:
        return {
            "key": "sommer_ansaat",
            "ertrag_tm": 10.0,
            "fm_haeck_ballen": 12.50,
            "fm_pellets": 11.11,
            "etablierung": 35.0,
            "laufend": 60.0,
            "ernte_haeck": 310.0,
            "ernte_ballen": 350.0,
            "ernte_langgut": 250.0,
            "pressen": 400.00,
            "stationaer_pellet": 581.60,
            "brikettierung": 600.00,
            "mobil_pellet": 1795.00,
            "transport_haeck": {2.5: 91.0, 5.0: 109.0, 10.0: 146.0, 20.0: 219.0, 30.0: 293.0, 50.0: 440.0},
            "transport_ballen": {2.5: 57.0, 5.0: 65.0, 10.0: 79.0, 20.0: 108.0, 30.0: 137.0, 50.0: 196.0},
            "transport_pellets": {2.5: 23.0, 5.0: 27.0, 10.0: 34.0, 20.0: 48.0, 30.0: 61.0, 50.0: 89.0},
            "lager_haeck_halle": 187.50,
            "lager_haeck_frei": 71.25,
            "lager_ballen_halle": 318.75,
            "lager_ballen_alt": 137.50,
            "lager_ballen_frei": 66.25,
            "lager_pellets_halle": 130.56,
        }
    elif ist_sommer and not ist_ansaat:
        return {
            "key": "sommer_sukzession",
            "ertrag_tm": 7.5,
            "fm_haeck_ballen": 9.38,
            "fm_pellets": 8.33,
            "etablierung": 0.0,
            "laufend": 60.0,
            "ernte_haeck": 310.0,
            "ernte_ballen": 350.0,
            "ernte_langgut": 250.0,
            "pressen": 300.00,
            "stationaer_pellet": 436.20,
            "brikettierung": 450.00,
            "mobil_pellet": 1346.25,
            "transport_haeck": {2.5: 68.3, 5.0: 81.8, 10.0: 109.5, 20.0: 164.3, 30.0: 219.8, 50.0: 330.0},
            "transport_ballen": {2.5: 42.8, 5.0: 48.8, 10.0: 59.3, 20.0: 81.0, 30.0: 102.8, 50.0: 147.0},
            "transport_pellets": {2.5: 17.3, 5.0: 20.3, 10.0: 25.5, 20.0: 36.0, 30.0: 45.8, 50.0: 66.8},
            "lager_haeck_halle": 140.63,
            "lager_haeck_frei": 53.44,
            "lager_ballen_halle": 239.07,
            "lager_ballen_alt": 103.13,
            "lager_ballen_frei": 49.69,
            "lager_pellets_halle": 97.92,
        }
    elif not ist_sommer and ist_ansaat:
        return {
            "key": "winter_ansaat",
            "ertrag_tm": 4.0,
            "fm_haeck_ballen": 5.00,
            "fm_pellets": 4.44,
            "etablierung": 35.0,
            "laufend": 60.0,
            "ernte_haeck": 300.0,
            "ernte_ballen": 320.0,
            "ernte_langgut": 250.0,
            "pressen": 160.00,
            "stationaer_pellet": 232.64,
            "brikettierung": 240.00,
            "mobil_pellet": 718.00,
            "transport_haeck": {2.5: 36.4, 5.0: 43.6, 10.0: 58.4, 20.0: 87.6, 30.0: 117.2, 50.0: 176.0},
            "transport_ballen": {2.5: 22.8, 5.0: 26.0, 10.0: 31.6, 20.0: 43.2, 30.0: 54.8, 50.0: 78.4},
            "transport_pellets": {2.5: 9.2, 5.0: 10.8, 10.0: 13.6, 20.0: 19.2, 30.0: 24.4, 50.0: 35.6},
            "lager_haeck_halle": 75.00,
            "lager_haeck_frei": 28.50,
            "lager_ballen_halle": 127.50,
            "lager_ballen_alt": 55.00,
            "lager_ballen_frei": 26.50,
            "lager_pellets_halle": 52.22,
        }
    else:
        return {
            "key": "winter_sukzession",
            "ertrag_tm": 3.0,
            "fm_haeck_ballen": 3.75,
            "fm_pellets": 3.33,
            "etablierung": 0.0,
            "laufend": 60.0,
            "ernte_haeck": 300.0,
            "ernte_ballen": 320.0,
            "ernte_langgut": 250.0,
            "pressen": 120.00,
            "stationaer_pellet": 174.48,
            "brikettierung": 180.00,
            "mobil_pellet": 538.50,
            "transport_haeck": {2.5: 27.3, 5.0: 32.7, 10.0: 43.8, 20.0: 65.7, 30.0: 87.9, 50.0: 132.0},
            "transport_ballen": {2.5: 17.1, 5.0: 19.5, 10.0: 23.7, 20.0: 32.4, 30.0: 41.1, 50.0: 58.8},
            "transport_pellets": {2.5: 6.9, 5.0: 8.1, 10.0: 10.2, 20.0: 14.4, 30.0: 18.3, 50.0: 26.7},
            "lager_haeck_halle": 56.25,
            "lager_haeck_frei": 21.38,
            "lager_ballen_halle": 95.63,
            "lager_ballen_alt": 41.25,
            "lager_ballen_frei": 19.88,
            "lager_pellets_halle": 39.17,
        }


def rohrglanzgras_erloes_pro_ha(etablierungs_art, mahd_zeitpunkt, ernteform, verwertung, folge, ballen_winter):
    sz = rohrglanzgras_szenario_daten(etablierungs_art, mahd_zeitpunkt)
    k = sz["key"]
    ist_sommer = mahd_zeitpunkt == "Sommermahd"
    ist_pellet_form = (
        ernteform in ["Pelletierte Form (mobile Pelletierungsmaschine)", "Brikettierte Form (mobile Brikettierungsmaschine)"]
        or folge in ["Pellets", "Briketts", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
        or ballen_winter in ["Pellets", "Briketts"]
    )

    if ist_pellet_form:
        ziel = folge or verwertung or ballen_winter
        if ziel in ["Verbrennen", "Brennstoff-Pellets / Briketts", "Briketts", "Pellets"]:
            return 0.0 if ist_sommer else (880.0 if k == "winter_ansaat" else 660.0)
        if ziel in ["Tiereinstreu", "Einstreu"]:
            return {"sommer_ansaat": 2800.0, "sommer_sukzession": 2100.0, "winter_ansaat": 1120.0, "winter_sukzession": 840.0}[k]
        if ziel in ["Raufutterersatz", "Raufutter"]:
            return {"sommer_ansaat": 3100.0, "sommer_sukzession": 2325.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Organischer Dünger", "Dünger"]:
            return {"sommer_ansaat": 2400.0, "sommer_sukzession": 1800.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Torfersatz in Kultursubstraten", "Torf- und Kompostersatz", "Kultursubstrate"]:
            return {"sommer_ansaat": 2100.0, "sommer_sukzession": 1575.0, "winter_ansaat": 840.0, "winter_sukzession": 630.0}[k]
        if ziel in ["Mulch-Pellets", "Mulchmaterial"]:
            return {"sommer_ansaat": 2300.0, "sommer_sukzession": 1725.0, "winter_ansaat": 920.0, "winter_sukzession": 690.0}[k]
        if ziel in ["Biokunststoffe & Spritzguss", "Biokunststoffe"]:
            return {"sommer_ansaat": 2700.0, "sommer_sukzession": 2025.0, "winter_ansaat": 1080.0, "winter_sukzession": 810.0}[k]
        if ziel in ["Faserplatten & Dämmstoffe", "Faserplatten und Biokunststoffe", "Plattenwerkstoffe"]:
            return {"sommer_ansaat": 2100.0, "sommer_sukzession": 1575.0, "winter_ansaat": 840.0, "winter_sukzession": 630.0}[k]
        if ziel in ["Biogas-Substrat", "Biogasproduktion", "Biogassubstrat"]:
            return {"sommer_ansaat": 1100.0, "sommer_sukzession": 825.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Papier herstellen", "Papier- und Kartonherstellung"]:
            return {"sommer_ansaat": 1800.0, "sommer_sukzession": 1350.0, "winter_ansaat": 720.0, "winter_sukzession": 540.0}[k]

    ziel = folge or verwertung
    if ziel in ["Pferdeheu", "Heu"]:
        return {"sommer_ansaat": 1765.0, "sommer_sukzession": 1325.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel == "Raufutter":
        return {"sommer_ansaat": 1100.0, "sommer_sukzession": 825.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel in ["Silage", "Biogasproduktion", "Biogassubstrat"]:
        return {"sommer_ansaat": 600.0, "sommer_sukzession": 450.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel == "Proteinkonzentrat":
        return {"sommer_ansaat": 1400.0, "sommer_sukzession": 1050.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel in ["Einstreu", "Tiereinstreu"]:
        return {"sommer_ansaat": 0.0, "sommer_sukzession": 0.0, "winter_ansaat": 400.0, "winter_sukzession": 300.0}[k]
    if ziel in ["Mulchmaterial", "Mulch"]:
        return {"sommer_ansaat": 450.0, "sommer_sukzession": 337.5, "winter_ansaat": 340.0, "winter_sukzession": 255.0}[k]
    if ziel in ["Dünger", "Organischer Dünger"]:
        return {"sommer_ansaat": 550.0, "sommer_sukzession": 412.5, "winter_ansaat": 80.0, "winter_sukzession": 60.0}[k]
    if ziel == "Einblasdämmung":
        return 0.0
    if ziel in ["Dämmmatten", "Dämmplatten"]:
        return {"sommer_ansaat": 0.0, "sommer_sukzession": 0.0, "winter_ansaat": 640.0, "winter_sukzession": 480.0}[k]
    if ziel in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe", "Bau- & Dämmstoffe", "Dämmen und Bauen"]:
        return {"sommer_ansaat": 900.0, "sommer_sukzession": 675.0, "winter_ansaat": 740.0, "winter_sukzession": 555.0}[k]
    if ziel in ["Thermische Verwertung", "Direkte Verbrennung", "Verbrennung"]:
        return 0.0 if ist_sommer else (673.0 if k == "winter_ansaat" else 504.75)
    if ziel in ["Torf- und Kompostersatz", "Kultursubstrate"]:
        return {"sommer_ansaat": 455.0, "sommer_sukzession": 341.25, "winter_ansaat": 1552.5, "winter_sukzession": 1164.38}[k]
    if ziel in ["Pflanzenkohle & Aktivkohle", "Pflanzenkohle"]:
        return 0.0 if ist_sommer else (1190.5 if k == "winter_ansaat" else 892.88)
    if ziel in ["Papier- und Kartonherstellung", "Papier herstellen"]:
        return 0.0 if ist_sommer else (1190.5 if k == "winter_ansaat" else 892.88)
    if ziel == "Biokunststoffe":
        return 0.0 if ist_sommer else (2329.0 if k == "winter_ansaat" else 1746.75)

    return {"sommer_ansaat": 950.0, "sommer_sukzession": 712.5, "winter_ansaat": 380.0, "winter_sukzession": 285.0}[k]


def berechne_rohrglanzgras_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    mahd_zeitpunkt,
    ernteform_biomasse,
    verwertung,
    folge_auswahl,
    ballen_winter_option,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    sz = rohrglanzgras_szenario_daten(etablierungs_art, mahd_zeitpunkt)
    etab_ha = sz["etablierung"]
    laufend_ha = sz["laufend"]

    ist_mobil_pellet = ernteform_biomasse == "Pelletierte Form (mobile Pelletierungsmaschine)"
    ist_mobil_brikett = ernteform_biomasse == "Brikettierte Form (mobile Brikettierungsmaschine)"
    ist_pellet_oder_brikett = (
        ist_mobil_pellet
        or ist_mobil_brikett
        or folge_auswahl in ["Pellets", "Briketts", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
        or ballen_winter_option in ["Pellets", "Briketts"]
    )

    if ernteform_biomasse == "Häckselgut":
        ernte_ha = sz["ernte_haeck"]
    elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
        ernte_ha = sz["ernte_ballen"]
    elif ernteform_biomasse == "Loses Langgut":
        ernte_ha = sz["ernte_langgut"]
    elif ist_mobil_pellet:
        ernte_ha = sz["mobil_pellet"] * ertrags_faktor
    elif ist_mobil_brikett:
        ernte_ha = sz["brikettierung"] * ertrags_faktor
    else:
        ernte_ha = sz["ernte_ballen"]

    endprodukt_ha = 0.0
    if ernteform_biomasse in ["Rundballen", "Quaderballen"] and mahd_zeitpunkt == "Wintermahd":
        if ballen_winter_option == "Pellets":
            endprodukt_ha += sz["stationaer_pellet"] * ertrags_faktor
        elif ballen_winter_option == "Briketts":
            endprodukt_ha += sz["brikettierung"] * ertrags_faktor
        elif ballen_winter_option == "Pressen":
            endprodukt_ha += sz["pressen"] * ertrags_faktor

    if not ist_mobil_pellet and not ist_mobil_brikett:
        if folge_auswahl in ["Pellets", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]:
            endprodukt_ha += sz["stationaer_pellet"] * ertrags_faktor
        elif folge_auswahl == "Briketts":
            endprodukt_ha += sz["brikettierung"] * ertrags_faktor
        elif folge_auswahl in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe"] or verwertung in ["Bau- & Dämmstoffe", "Dämmen und Bauen"]:
            endprodukt_ha += 920.0 * ertrags_faktor
        elif folge_auswahl == "Biokunststoffe":
            endprodukt_ha += 1280.0 * ertrags_faktor

    if ist_pellet_oder_brikett:
        t_map = sz["transport_pellets"]
    elif ernteform_biomasse == "Häckselgut":
        t_map = sz["transport_haeck"]
    else:
        t_map = sz["transport_ballen"]

    if transport_bekannt == "Ja":
        transport_ha = t_map.get(transport_km, t_map[10.0]) * ertrags_faktor
    else:
        transport_ha = t_map[10.0] * ertrags_faktor

    lager_ha = 0.0
    if lagerung_geplant == "Ja":
        if ist_pellet_oder_brikett:
            if lagerung_art == "In einer Halle":
                lager_ha = sz["lager_pellets_halle"] * ertrags_faktor
        elif ernteform_biomasse == "Häckselgut":
            lager_ha = {
                "In einer Halle": sz["lager_haeck_halle"],
                "Auf einer freien Fläche mit Abdeckung": sz["lager_haeck_frei"],
            }.get(lagerung_art, 0.0) * ertrags_faktor
        else:
            lager_ha = {
                "In einer Halle": sz["lager_ballen_halle"],
                "In einem Altgebäude": sz["lager_ballen_alt"],
                "Auf einer freien Fläche mit Abdeckung": sz["lager_ballen_frei"],
            }.get(lagerung_art, 0.0) * ertrags_faktor

    erloes_ha = rohrglanzgras_erloes_pro_ha(
        etablierungs_art, mahd_zeitpunkt, ernteform_biomasse, verwertung, folge_auswahl, ballen_winter_option
    ) * ertrags_faktor

    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = etab_ha + laufend_ha + ernte_ha + endprodukt_ha + transport_ha + lager_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse

    return {
        "etablierung": etab_ha,
        "laufend": laufend_ha,
        "ernte": ernte_ha,
        "endprodukt": endprodukt_ha,
        "transport": transport_ha,
        "lager": lager_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


def berechne_rohrglanzgras_netto_pro_ha(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    mahd_zeitpunkt,
    ernteform_biomasse,
    verwertung,
    folge_auswahl,
    ballen_winter_option,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    return berechne_rohrglanzgras_kosten_und_erloes(
        flaechen_groesse,
        bisherige_ertraege_pro_ha,
        etablierungs_art,
        mahd_zeitpunkt,
        ernteform_biomasse,
        verwertung,
        folge_auswahl,
        ballen_winter_option,
        transport_bekannt,
        transport_km,
        lagerung_geplant,
        lagerung_art,
        kaufkosten_gesamt,
        moor_typ=moor_typ,
    )["netto_gesamt"]


def rohrglanzgras_ernteformen_fuer_mahd(mahd):
    opts = ["Häckselgut", "Rundballen", "Quaderballen", "Bunde", "Loses Langgut"]
    if mahd != "Sommermahd":
        opts.extend([
            "Pelletierte Form (mobile Pelletierungsmaschine)",
            "Brikettierte Form (mobile Brikettierungsmaschine)",
        ])
    return opts


def rohrglanzgras_pfade_fuer(etab_art, mahd, ernteform):
    pfade = []
    if ernteform == "Häckselgut":
        bereiche = ["Energetische Verwertung", "Bau- und Werkstoffe", "Gartenbau und Landwirtschaft"]
        if mahd != "Sommermahd":
            bereiche.append("Thermische Verwertung")
        for b in bereiche:
            if b == "Thermische Verwertung":
                folgen = ["Verbrennung", "Pellets", "Briketts"]
            elif b == "Energetische Verwertung":
                if mahd == "Sommermahd":
                    folgen = ["Biogasproduktion"]
                else:
                    folgen = ["Direkte Verbrennung", "Pellets und Briketts"]
            elif b == "Bau- und Werkstoffe":
                folgen = ["Faserplatten und Biokunststoffe"] if mahd == "Sommermahd" else ["Faserplatten und Biokunststoffe", "Papier- und Kartonherstellung"]
            else:
                folgen = ["Torf- und Kompostersatz", "Mulchmaterial"] if mahd == "Sommermahd" else ["Torf- und Kompostersatz", "Mulchmaterial", "Tiereinstreu", "Pflanzenkohle & Aktivkohle"]
            for f in folgen:
                if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, b, f, None) > 0:
                    pfade.append((b, f, None))

    elif ernteform in ["Rundballen", "Quaderballen"]:
        ballen_opts = ["Keine zusätzliche Verarbeitung", "Pellets", "Briketts", "Pressen"] if mahd == "Wintermahd" else ["Keine zusätzliche Verarbeitung"]
        for bw in ballen_opts:
            if bw != "Keine zusätzliche Verarbeitung":
                if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, bw, bw, bw) > 0:
                    pfade.append((bw, bw, bw))
            else:
                verw_list = ["Pferdeheu", "Raufutter", "Proteinkonzentrat", "Bau- & Dämmstoffe"] if mahd == "Sommermahd" else ["Einstreu", "Thermische Verwertung", "Bau- & Dämmstoffe"]
                for v in verw_list:
                    if v == "Bau- & Dämmstoffe":
                        folgen = ["Plattenwerkstoffe"] if mahd == "Sommermahd" else ["Dämmmatten", "Dämmplatten", "Plattenwerkstoffe"]
                        for f in folgen:
                            if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, f, bw) > 0:
                                pfade.append((v, f, bw))
                    elif v == "Thermische Verwertung":
                        for f in ["Briketts", "Pellets", "Trockenmasse / Direktverbrennung"]:
                            if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, f, bw) > 0:
                                pfade.append((v, f, bw))
                    else:
                        if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, None, bw) > 0:
                            pfade.append((v, None, bw))

    elif ernteform == "Bunde":
        verw_list = ["Pferdeheu", "Raufutter", "Proteinkonzentrat", "Bau- & Dämmstoffe"] if mahd == "Sommermahd" else ["Einstreu", "Thermische Verwertung", "Bau- & Dämmstoffe"]
        for v in verw_list:
            if v == "Bau- & Dämmstoffe":
                folgen = ["Plattenwerkstoffe"] if mahd == "Sommermahd" else ["Dämmmatten", "Dämmplatten", "Plattenwerkstoffe"]
                for f in folgen:
                    if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, f, None) > 0:
                        pfade.append((v, f, None))
            elif v == "Thermische Verwertung":
                for f in ["Briketts", "Pellets", "Trockenmasse / Direktverbrennung"]:
                    if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, f, None) > 0:
                        pfade.append((v, f, None))
            else:
                if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, None, None) > 0:
                    pfade.append((v, None, None))

    elif ernteform == "Loses Langgut":
        direkt = ["Raufutter", "Heu", "Silage", "Dünger", "Mulchmaterial"] if mahd == "Sommermahd" else ["Einstreu", "Dünger", "Mulchmaterial"]
        weiter = ["Biogassubstrat"] if mahd == "Sommermahd" else ["Stationäre Pelletieranlage", "Briketts", "Pflanzenkohle"]
        for f in direkt:
            if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, "Direkte Nutzung", f, None) > 0:
                pfade.append(("Direkte Nutzung", f, None))
        for f in weiter:
            if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, "Weiterverarbeitung", f, None) > 0:
                pfade.append(("Weiterverarbeitung", f, None))

    else:
        pellet_opts = [
            "Verbrennen",
            "Tiereinstreu",
            "Raufutterersatz",
            "Organischer Dünger",
            "Torfersatz in Kultursubstraten",
            "Mulch-Pellets",
            "Biokunststoffe & Spritzguss",
            "Faserplatten & Dämmstoffe",
            "Pflanzenkohle & Aktivkohle",
            "Biogas-Substrat",
            "Papier herstellen",
        ]
        for v in pellet_opts:
            if rohrglanzgras_erloes_pro_ha(etab_art, mahd, ernteform, v, v, None) > 0:
                pfade.append((v, v, None))

    return pfade


def max_netto_fuer_rohrglanzgras_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    etab_art=None,
    mahd=None,
    ernteform=None,
    verwertung=None,
    folge=None,
    ballen_winter=None,
    transport_bekannt=None,
    transport_km=None,
    lagerung_geplant=None,
    lagerung_art=None,
    moor_typ="Weiß ich nicht",
):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester_netto = None

    for ea in etab_liste:
        for m in mahd_liste:
            ef_liste = [ernteform] if ernteform is not None else rohrglanzgras_ernteformen_fuer_mahd(m)
            for ef in ef_liste:
                alle_pfade = rohrglanzgras_pfade_fuer(ea, m, ef)
                for v, f, bw in alle_pfade:
                    if verwertung is not None and v != verwertung:
                        continue
                    if folge is not None and f != folge:
                        continue
                    if ballen_winter is not None and bw != ballen_winter:
                        continue

                    tb = transport_bekannt if transport_bekannt is not None else "Ja"
                    tk = transport_km if transport_km is not None else 10.0
                    lg = lagerung_geplant if lagerung_geplant is not None else "Nein"
                    la = lagerung_art if lagerung_art is not None else None

                    netto = berechne_rohrglanzgras_netto_pro_ha(
                        flaechen_groesse=flaechen_groesse,
                        bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                        etablierungs_art=ea,
                        mahd_zeitpunkt=m,
                        ernteform_biomasse=ef,
                        verwertung=v,
                        folge_auswahl=f,
                        ballen_winter_option=bw,
                        transport_bekannt=tb,
                        transport_km=tk,
                        lagerung_geplant=lg,
                        lagerung_art=la,
                        kaufkosten_gesamt=kaufkosten_gesamt,
                        moor_typ=moor_typ,
                    )
                    if bester_netto is None or netto > bester_netto:
                        bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def berechne_schilf_netto_pro_ha(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    etablierungs_detail,
    mahd_zeitpunkt,
    ernteform_biomasse,
    verwertung,
    folge_auswahl,
    ballen_winter_option,
    erntetechnik,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    if ernteform_biomasse == "Loses Langgut":
        if etablierungs_art == "Erstetablierung":
            etablierung_kosten_pro_ha_jahr = (
                680.00 if etablierungs_detail == "Anpflanzung mit Jungpflanzen" else 410.00
            )
        else:
            etablierung_kosten_pro_ha_jahr = 380.00
        laufende_kosten_pro_ha_jahr = 0.0
    else:
        if etablierungs_art == "Erstetablierung":
            etablierung_kosten_pro_ha_jahr = (
                378.50 if etablierungs_detail == "Anpflanzung mit Jungpflanzen" else 247.22
            )
        else:
            etablierung_kosten_pro_ha_jahr = 224.00
        laufende_kosten_pro_ha_jahr = 693.75

    sonderkosten_schilf_pro_ha_jahr = 0.0
    entfaellt_ernte_und_transport = False
    if verwertung == "Thermische Verwertung" and folge_auswahl == "Ethanol":
        sonderkosten_schilf_pro_ha_jahr = 2387.00 * ertrags_faktor
        entfaellt_ernte_und_transport = True
    elif verwertung == "Energetische Verwertung" and folge_auswahl == "Biogasanlage":
        sonderkosten_schilf_pro_ha_jahr = 1900.00 * ertrags_faktor
        entfaellt_ernte_und_transport = True

    if entfaellt_ernte_und_transport or ernteform_biomasse == "Loses Langgut":
        erntekosten_pro_ha_jahr = 0.0
    elif ernteform_biomasse in ["Rundballen", "Quaderballen", "Häckselgut"]:
        erntekosten_pro_ha_jahr = 410.00
    elif ernteform_biomasse == "Bunde":
        erntekosten_pro_ha_jahr = 640.00
    elif ernteform_biomasse == "Pelletierte Form (mobile Pelletierungsmaschine)":
        erntekosten_pro_ha_jahr = (2719.43 if mahd_zeitpunkt == "Sommermahd" else 1759.10) * ertrags_faktor
    else:
        erntekosten_pro_ha_jahr = 350.00

    if ernteform_biomasse in ["Rundballen", "Quaderballen"] and mahd_zeitpunkt == "Wintermahd":
        erntekosten_pro_ha_jahr += {
            "Pellets": 569.97,
            "Briketts": 588.00,
            "Pressen": 392.00,
        }.get(ballen_winter_option, 0.0) * ertrags_faktor

    ist_mobile_pellet_oder_brikett = ernteform_biomasse in [
        "Pelletierte Form (mobile Pelletierungsmaschine)",
        "Brikettierte Form (mobile Brikettierungsmaschine)",
    ]
    endprodukt_kosten_pro_ha_jahr = 0.0
    if not ist_mobile_pellet_oder_brikett:
        if (
            folge_auswahl in ["Pellets", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
            or ballen_winter_option == "Pellets"
        ):
            endprodukt_kosten_pro_ha_jahr = 1000.00 * ertrags_faktor
        elif folge_auswahl in ["Briketts"] or ballen_winter_option == "Briketts":
            endprodukt_kosten_pro_ha_jahr = 800.00 * ertrags_faktor
        elif (
            folge_auswahl in ["Formteile", "Plattenwerkstoffe", "Faserplatten und Biokunststoffe"]
            or verwertung in ["Werkstoffe", "Faserplatten & Dämmstoffe"]
        ):
            endprodukt_kosten_pro_ha_jahr = 920.00 * ertrags_faktor
        elif folge_auswahl == "Biokunststoffe" or verwertung == "Biokunststoffe":
            endprodukt_kosten_pro_ha_jahr = 1280.00 * ertrags_faktor
        elif (
            folge_auswahl in ["Einblasdämmung", "Dämmmatten", "Dämmstoffe (Einblasdämmung / Dämmmatten)"]
            or verwertung == "Dämm- und Baustoffe"
        ):
            endprodukt_kosten_pro_ha_jahr = 11200.00 * ertrags_faktor

    transport_kosten_pro_ha_jahr = 0.0
    if not entfaellt_ernte_und_transport:
        ist_pellet_brikett_produkt = (
            ist_mobile_pellet_oder_brikett
            or folge_auswahl in [
                "Pellets",
                "Briketts",
                "Pellets und Briketts",
                "Stationäre Pelletieranlage",
                "Brennstoff-Pellets / Briketts",
            ]
            or ballen_winter_option in ["Pellets", "Briketts"]
        )
        ist_dachschilf_bunde_langgut = (
            verwertung == "Dachreed"
            or folge_auswahl == "Sortierung zu Dachreetbunden"
            or ernteform_biomasse in ["Bunde", "Loses Langgut"]
        )

        if ernteform_biomasse == "Häckselgut":
            if mahd_zeitpunkt == "Sommermahd":
                transport_kosten_pro_ha_jahr = (
                    {2.5: 137.87, 5.0: 165.14, 10.0: 221.19, 20.0: 331.79, 30.0: 443.90, 50.0: 666.60}.get(transport_km, 387.85)
                    if transport_bekannt == "Ja"
                    else 387.85
                )
            else:
                transport_kosten_pro_ha_jahr = (
                    {2.5: 89.18, 5.0: 106.82, 10.0: 143.08, 20.0: 214.62, 30.0: 287.14, 50.0: 431.20}.get(transport_km, 250.88)
                    if transport_bekannt == "Ja"
                    else 250.88
                )
        elif ist_dachschilf_bunde_langgut:
            if mahd_zeitpunkt == "Sommermahd":
                if flaechen_groesse >= 2.5:
                    transport_kosten_pro_ha_jahr = (
                        {2.5: 89.39, 5.0: 99.99, 10.0: 122.72, 20.0: 166.65, 30.0: 212.10, 50.0: 299.997}.get(transport_km, 189.76)
                        if transport_bekannt == "Ja"
                        else 189.76
                    )
                else:
                    transport_kosten_pro_ha_jahr = (
                        {2.5: 212.10, 5.0: 236.34, 10.0: 284.82, 20.0: 383.30, 30.0: 480.26, 50.0: 677.21}.get(transport_km, 431.78)
                        if transport_bekannt == "Ja"
                        else 431.78
                    )
            else:
                if flaechen_groesse >= 2.5:
                    transport_kosten_pro_ha_jahr = (
                        {2.5: 57.82, 5.0: 64.68, 10.0: 79.38, 20.0: 107.80, 30.0: 137.20, 50.0: 194.04}.get(transport_km, 122.50)
                        if transport_bekannt == "Ja"
                        else 122.50
                    )
                else:
                    transport_kosten_pro_ha_jahr = (
                        {2.5: 137.20, 5.0: 152.88, 10.0: 184.24, 20.0: 247.94, 30.0: 310.66, 50.0: 438.06}.get(transport_km, 279.30)
                        if transport_bekannt == "Ja"
                        else 279.30
                    )
        elif ist_pellet_brikett_produkt and mahd_zeitpunkt == "Wintermahd":
            transport_kosten_pro_ha_jahr = (
                {2.5: 22.54, 5.0: 26.46, 10.0: 33.32, 20.0: 47.04, 30.0: 59.78, 50.0: 87.22}.get(transport_km, 53.41)
                if transport_bekannt == "Ja"
                else 53.41
            )
        elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
            if mahd_zeitpunkt == "Sommermahd":
                transport_kosten_pro_ha_jahr = (
                    {2.5: 86.36, 5.0: 98.48, 10.0: 119.69, 20.0: 163.62, 30.0: 207.56, 50.0: 296.94}.get(transport_km, 185.59)
                    if transport_bekannt == "Ja"
                    else 185.59
                )
            else:
                transport_kosten_pro_ha_jahr = (
                    {2.5: 55.86, 5.0: 63.70, 10.0: 77.42, 20.0: 105.84, 30.0: 134.26, 50.0: 192.08}.get(transport_km, 120.05)
                    if transport_bekannt == "Ja"
                    else 120.05
                )
        elif transport_bekannt == "Ja":
            transport_kosten_pro_ha_jahr = transport_km * 3.5
    transport_kosten_pro_ha_jahr *= ertrags_faktor

    lager_kosten_pro_ha_jahr = 0.0
    if lagerung_geplant == "Ja" and ernteform_biomasse not in ["Bunde", "Loses Langgut"]:
        ist_pellet_brikett_lager = (
            ist_mobile_pellet_oder_brikett
            or folge_auswahl in [
                "Pellets",
                "Briketts",
                "Pellets und Briketts",
                "Stationäre Pelletieranlage",
                "Brennstoff-Pellets / Briketts",
            ]
            or ballen_winter_option in ["Pellets", "Briketts"]
        )
        if ist_pellet_brikett_lager:
            if lagerung_art == "In einer Halle":
                lager_kosten_pro_ha_jahr = 178.01 if mahd_zeitpunkt == "Sommermahd" else 115.15
        elif ernteform_biomasse == "Häckselgut":
            if mahd_zeitpunkt == "Sommermahd":
                lager_kosten_pro_ha_jahr = {"In einer Halle": 227.25, "Auf einer freien Fläche mit Abdeckung": 86.36}.get(lagerung_art, 0.0)
            else:
                lager_kosten_pro_ha_jahr = {"In einer Halle": 147.00, "Auf einer freien Fläche mit Abdeckung": 55.86}.get(lagerung_art, 0.0)
        elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
            if mahd_zeitpunkt == "Sommermahd":
                lager_kosten_pro_ha_jahr = {"In einer Halle": 386.33, "In einem Altgebäude": 166.65, "Auf einer freien Fläche mit Abdeckung": 80.30}.get(lagerung_art, 0.0)
            else:
                lager_kosten_pro_ha_jahr = {"In einer Halle": 249.90, "In einem Altgebäude": 107.80, "Auf einer freien Fläche mit Abdeckung": 51.94}.get(lagerung_art, 0.0)
        else:
            lager_kosten_pro_ha_jahr = {"In einer Halle": 120.0, "In einem Altgebäude": 65.0, "Auf einer freien Fläche mit Abdeckung": 35.0}.get(lagerung_art, 0.0)
    lager_kosten_pro_ha_jahr *= ertrags_faktor

    ist_sommer = mahd_zeitpunkt == "Sommermahd"
    nutzung_erloes_pro_ha_jahr = 1050.0

    if verwertung == "Dachreed" or folge_auswahl == "Sortierung zu Dachreetbunden":
        nutzung_erloes_pro_ha_jahr = 4704.00
    elif verwertung == "Dämmplatten" or folge_auswahl in ["Dämmplatten", "Dämmplatten & Leichtbaumatten"]:
        nutzung_erloes_pro_ha_jahr = 4410.00
    elif folge_auswahl in ["Einblasdämmung", "Dämmmatten"]:
        nutzung_erloes_pro_ha_jahr = 13600.00
    elif folge_auswahl == "Putzträger":
        nutzung_erloes_pro_ha_jahr = 1750.00
    elif folge_auswahl == "Zuschlagstoff für Lehm- und Kalkputze":
        nutzung_erloes_pro_ha_jahr = 1400.00
    elif folge_auswahl == "Papier- und Kartonherstellung" or verwertung == "Papier herstellen":
        nutzung_erloes_pro_ha_jahr = 1127.00
    elif folge_auswahl in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe"] or verwertung == "Faserplatten & Dämmstoffe":
        nutzung_erloes_pro_ha_jahr = 632.50 if ist_sommer else 2400.00
    elif folge_auswahl == "Formteile":
        nutzung_erloes_pro_ha_jahr = 715.00 if ist_sommer else 1440.00
    elif (
        ist_mobile_pellet_oder_brikett
        or folge_auswahl in [
            "Pellets",
            "Briketts",
            "Pellets und Briketts",
            "Stationäre Pelletieranlage",
            "Brennstoff-Pellets / Briketts",
        ]
        or ballen_winter_option in ["Pellets", "Briketts"]
    ):
        nutzung_erloes_pro_ha_jahr = 2100.00
    elif verwertung == "Thermische Verwertung" and folge_auswahl == "Verbrennung":
        if ernteform_biomasse == "Häckselgut":
            nutzung_erloes_pro_ha_jahr = 1430.80
        elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
            nutzung_erloes_pro_ha_jahr = 950.60 if etablierungs_art == "Erstetablierung" else 676.20
    elif folge_auswahl == "Heu":
        nutzung_erloes_pro_ha_jahr = 211.50 if ist_sommer else 395.25
    elif folge_auswahl in ["Biogasproduktion", "Biogassubstrat", "Biogasanlage", "Biogas"]:
        nutzung_erloes_pro_ha_jahr = 100.00
    elif verwertung in ["Kultursubstrate", "Torfersatz in Kultursubstraten"]:
        nutzung_erloes_pro_ha_jahr = 375.00 if ist_sommer else 1200.00
    elif folge_auswahl == "Torf- und Kompostersatz":
        nutzung_erloes_pro_ha_jahr = 275.00 if ist_sommer else 480.00
    elif folge_auswahl == "Mulchmaterial" or verwertung == "Mulch-Pellets":
        nutzung_erloes_pro_ha_jahr = 225.00 if ist_sommer else 720.00
    elif verwertung in ["Einstreu", "Tiereinstreu"] or folge_auswahl in ["Einstreu", "Tiereinstreu"]:
        nutzung_erloes_pro_ha_jahr = 720.00
    elif folge_auswahl in ["Raufutter", "Silage"] or verwertung == "Raufutterersatz":
        nutzung_erloes_pro_ha_jahr = 500.00
    elif folge_auswahl == "Dünger" or verwertung == "Organischer Dünger":
        nutzung_erloes_pro_ha_jahr = 300.00 if ist_sommer else 160.00

    nutzung_erloes_pro_ha_jahr *= ertrags_faktor
    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = (
        etablierung_kosten_pro_ha_jahr
        + laufende_kosten_pro_ha_jahr
        + sonderkosten_schilf_pro_ha_jahr
        + erntekosten_pro_ha_jahr
        + endprodukt_kosten_pro_ha_jahr
        + transport_kosten_pro_ha_jahr
        + lager_kosten_pro_ha_jahr
        + kauf_annuitaet_pro_ha
    )
    erloes_pro_ha = bisherige_ertraege_pro_ha + nutzung_erloes_pro_ha_jahr
    return (erloes_pro_ha - kosten_pro_ha) * flaechen_groesse


def schilf_ernteformen_fuer_mahd(mahd):
    opts = ["Häckselgut", "Rundballen", "Quaderballen", "Bunde", "Loses Langgut"]
    if mahd != "Sommermahd":
        opts.extend([
            "Pelletierte Form (mobile Pelletierungsmaschine)",
            "Brikettierte Form (mobile Brikettierungsmaschine)",
        ])
    return opts


def schilf_pfade_fuer(mahd, ernteform):
    pfade = []
    if ernteform == "Häckselgut":
        bereiche = ["Energetische Verwertung", "Bau- und Werkstoffe", "Gartenbau und Landwirtschaft"]
        if mahd != "Sommermahd":
            bereiche.append("Thermische Verwertung")
        for b in bereiche:
            if b == "Thermische Verwertung":
                folgen = ["Verbrennung"] + (["Pellets", "Briketts"] if mahd != "Sommermahd" else [])
            elif b == "Energetische Verwertung":
                folgen = []
                if mahd == "Sommermahd":
                    folgen.append("Biogasproduktion")
                if mahd == "Wintermahd":
                    folgen.append("Direkte Verbrennung")
                if mahd != "Sommermahd":
                    folgen.append("Pellets und Briketts")
                folgen.append("Zellulose-Ethanol")
                if mahd == "Sommermahd":
                    folgen.append("Biogasanlage")
            elif b == "Bau- und Werkstoffe":
                if mahd == "Sommermahd":
                    folgen = ["Dämmplatten", "Faserplatten und Biokunststoffe", "Papier- und Kartonherstellung"]
                else:
                    folgen = [
                        "Einblasdämmung",
                        "Dämmplatten & Leichtbaumatten",
                        "Zuschlagstoff für Lehm- und Kalkputze",
                        "Faserplatten und Biokunststoffe",
                        "Papier- und Kartonherstellung",
                    ]
            else:
                folgen = ["Torf- und Kompostersatz", "Mulchmaterial", "Pflanzenkohle & Aktivkohle"]
                if mahd == "Wintermahd":
                    folgen.insert(2, "Tiereinstreu")
            for f in folgen:
                pfade.append((b, f, None))

    elif ernteform in ["Rundballen", "Quaderballen"]:
        ballen_opts = ["Keine zusätzliche Verarbeitung", "Pellets", "Briketts", "Pressen"] if mahd == "Wintermahd" else ["Keine zusätzliche Verarbeitung"]
        for bw in ballen_opts:
            if bw != "Keine zusätzliche Verarbeitung":
                pfade.append((bw, bw, bw))
            else:
                verw_list = (
                    ["Dämmplatten", "Kultursubstrate", "Plattformchemikalien"]
                    if mahd == "Sommermahd"
                    else ["Dämmen", "Werkstoffe", "Thermische Verwertung", "Kultursubstrate", "Einstreu", "Bio-Aktivkohle", "Plattformchemikalien"]
                )
                for v in verw_list:
                    if v == "Dämmen":
                        for f in ["Dämmplatten", "Putzträger"]:
                            pfade.append((v, f, bw))
                    elif v == "Werkstoffe":
                        for f in ["Plattenwerkstoffe", "Formteile"]:
                            pfade.append((v, f, bw))
                    elif v == "Thermische Verwertung":
                        t_opts = ["Verbrennung", "Ethanol"] + (["Briketts", "Pellets"] if mahd != "Sommermahd" else [])
                        for f in t_opts:
                            pfade.append((v, f, bw))
                    else:
                        pfade.append((v, None, bw))

    elif ernteform == "Bunde":
        if mahd == "Sommermahd":
            verw_list = ["Dämmplatten", "Kultursubstrate", "Plattformchemikalien"]
        else:
            verw_list = ["Dachreed", "Dämmen", "Werkstoffe", "Thermische Verwertung", "Kultursubstrate", "Einstreu", "Bio-Aktivkohle", "Plattformchemikalien"]
        for v in verw_list:
            if v == "Dachreed":
                for f in ["Sortierung zu Dachreetbunden", "Direktverkauf ungeschnitten"]:
                    pfade.append((v, f, None))
            elif v == "Dämmen":
                for f in ["Dämmplatten", "Putzträger"]:
                    pfade.append((v, f, None))
            elif v == "Werkstoffe":
                for f in ["Plattenwerkstoffe", "Formteile"]:
                    pfade.append((v, f, None))
            elif v == "Thermische Verwertung":
                t_opts = ["Verbrennung", "Ethanol"] + (["Briketts", "Pellets"] if mahd != "Sommermahd" else [])
                for f in t_opts:
                    pfade.append((v, f, None))
            else:
                pfade.append((v, None, None))

    elif ernteform == "Loses Langgut":
        direkt = ["Raufutter", "Heu", "Silage", "Dünger", "Mulchmaterial"] if mahd == "Sommermahd" else ["Einstreu", "Dünger", "Mulchmaterial"]
        weiter = ["Biogassubstrat"] if mahd == "Sommermahd" else ["Stationäre Pelletieranlage", "Briketts", "Pflanzenkohle"]
        for f in direkt:
            pfade.append(("Direkte Nutzung", f, None))
        for f in weiter:
            pfade.append(("Weiterverarbeitung", f, None))

    else:
        pellet_opts = [
            "Verbrennen",
            "Tiereinstreu",
            "Raufutterersatz",
            "Organischer Dünger",
            "Torfersatz in Kultursubstraten",
            "Mulch-Pellets",
            "Biokunststoffe & Spritzguss",
            "Faserplatten & Dämmstoffe",
            "Pflanzenkohle & Aktivkohle",
            "Biogas-Substrat",
            "Papier herstellen",
        ]
        for v in pellet_opts:
            pfade.append((v, v, None))

    return pfade


def max_netto_fuer_schilf_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    etab_art=None,
    etab_detail=None,
    mahd=None,
    ernteform=None,
    verwertung=None,
    folge=None,
    ballen_winter=None,
    erntetechnik=None,
    transport_bekannt=None,
    transport_km=None,
    lagerung_geplant=None,
    lagerung_art=None,
    moor_typ="Weiß ich nicht",
):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester_netto = None

    for ea in etab_liste:
        ed_liste = (
            [etab_detail]
            if (ea == "Erstetablierung" and etab_detail is not None)
            else (["Anpflanzung mit Jungpflanzen", "Ansaat"] if ea == "Erstetablierung" else [None])
        )
        for ed in ed_liste:
            for m in mahd_liste:
                ef_liste = [ernteform] if ernteform is not None else schilf_ernteformen_fuer_mahd(m)
                for ef in ef_liste:
                    alle_pfade = schilf_pfade_fuer(m, ef)
                    for v, f, bw in alle_pfade:
                        if verwertung is not None and v != verwertung:
                            continue
                        if folge is not None and f != folge:
                            continue
                        if ballen_winter is not None and bw != ballen_winter:
                            continue

                        tb = transport_bekannt if transport_bekannt is not None else "Ja"
                        tk = transport_km if transport_km is not None else 10.0
                        lg = lagerung_geplant if lagerung_geplant is not None else "Nein"
                        la = lagerung_art if lagerung_art is not None else None

                        netto = berechne_schilf_netto_pro_ha(
                            flaechen_groesse=flaechen_groesse,
                            bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                            etablierungs_art=ea,
                            etablierungs_detail=ed,
                            mahd_zeitpunkt=m,
                            ernteform_biomasse=ef,
                            verwertung=v,
                            folge_auswahl=f,
                            ballen_winter_option=bw,
                            erntetechnik=erntetechnik,
                            transport_bekannt=tb,
                            transport_km=tk,
                            lagerung_geplant=lg,
                            lagerung_art=la,
                            kaufkosten_gesamt=kaufkosten_gesamt,
                            moor_typ=moor_typ,
                        )
                        if bester_netto is None or netto > bester_netto:
                            bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


def rohrkolben_szenario_daten(etablierungs_art, mahd_zeitpunkt):
    ist_ansaat = etablierungs_art == "Erstetablierung"
    ist_sommer = mahd_zeitpunkt == "Sommermahd"
    if ist_sommer and ist_ansaat:
        return {
            "key": "sommer_ansaat",
            "ertrag_tm": 10.0,
            "fm_haeck_ballen": 12.50,
            "fm_pellets": 11.11,
            "etablierung": 65.0,
            "laufend": 70.0,
            "ernte_haeck": 320.0,
            "ernte_ballen": 360.0,
            "ernte_langgut": 260.0,
            "pressen": 400.00,
            "stationaer_pellet": 581.60,
            "brikettierung": 600.00,
            "mobil_pellet": 1795.00,
            "transport_haeck": {2.5: 91.0, 5.0: 109.0, 10.0: 146.0, 20.0: 219.0, 30.0: 293.0, 50.0: 440.0},
            "transport_ballen": {2.5: 57.0, 5.0: 65.0, 10.0: 79.0, 20.0: 108.0, 30.0: 137.0, 50.0: 196.0},
            "transport_pellets": {2.5: 23.0, 5.0: 27.0, 10.0: 34.0, 20.0: 48.0, 30.0: 61.0, 50.0: 89.0},
            "lager_haeck_halle": 187.50,
            "lager_haeck_frei": 71.25,
            "lager_ballen_halle": 318.75,
            "lager_ballen_alt": 137.50,
            "lager_ballen_frei": 66.25,
            "lager_pellets_halle": 130.56,
        }
    elif ist_sommer and not ist_ansaat:
        return {
            "key": "sommer_sukzession",
            "ertrag_tm": 7.5,
            "fm_haeck_ballen": 9.38,
            "fm_pellets": 8.33,
            "etablierung": 0.0,
            "laufend": 70.0,
            "ernte_haeck": 320.0,
            "ernte_ballen": 360.0,
            "ernte_langgut": 260.0,
            "pressen": 300.00,
            "stationaer_pellet": 436.20,
            "brikettierung": 450.00,
            "mobil_pellet": 1346.25,
            "transport_haeck": {2.5: 68.3, 5.0: 81.8, 10.0: 109.5, 20.0: 164.3, 30.0: 219.8, 50.0: 330.0},
            "transport_ballen": {2.5: 42.8, 5.0: 48.8, 10.0: 59.3, 20.0: 81.0, 30.0: 102.8, 50.0: 147.0},
            "transport_pellets": {2.5: 17.3, 5.0: 20.3, 10.0: 25.5, 20.0: 36.0, 30.0: 45.8, 50.0: 66.8},
            "lager_haeck_halle": 140.63,
            "lager_haeck_frei": 53.44,
            "lager_ballen_halle": 239.07,
            "lager_ballen_alt": 103.13,
            "lager_ballen_frei": 49.69,
            "lager_pellets_halle": 97.92,
        }
    elif not ist_sommer and ist_ansaat:
        return {
            "key": "winter_ansaat",
            "ertrag_tm": 4.0,
            "fm_haeck_ballen": 5.00,
            "fm_pellets": 4.44,
            "etablierung": 65.0,
            "laufend": 70.0,
            "ernte_haeck": 310.0,
            "ernte_ballen": 330.0,
            "ernte_langgut": 260.0,
            "pressen": 160.00,
            "stationaer_pellet": 232.64,
            "brikettierung": 240.00,
            "mobil_pellet": 718.00,
            "transport_haeck": {2.5: 36.4, 5.0: 43.6, 10.0: 58.4, 20.0: 87.6, 30.0: 117.2, 50.0: 176.0},
            "transport_ballen": {2.5: 22.8, 5.0: 26.0, 10.0: 31.6, 20.0: 43.2, 30.0: 54.8, 50.0: 78.4},
            "transport_pellets": {2.5: 9.2, 5.0: 10.8, 10.0: 13.6, 20.0: 19.2, 30.0: 24.4, 50.0: 35.6},
            "lager_haeck_halle": 75.00,
            "lager_haeck_frei": 28.50,
            "lager_ballen_halle": 127.50,
            "lager_ballen_alt": 55.00,
            "lager_ballen_frei": 26.50,
            "lager_pellets_halle": 52.22,
        }
    else:
        return {
            "key": "winter_sukzession",
            "ertrag_tm": 3.0,
            "fm_haeck_ballen": 3.75,
            "fm_pellets": 3.33,
            "etablierung": 0.0,
            "laufend": 70.0,
            "ernte_haeck": 310.0,
            "ernte_ballen": 330.0,
            "ernte_langgut": 260.0,
            "pressen": 120.00,
            "stationaer_pellet": 174.48,
            "brikettierung": 180.00,
            "mobil_pellet": 538.50,
            "transport_haeck": {2.5: 27.3, 5.0: 32.7, 10.0: 43.8, 20.0: 65.7, 30.0: 87.9, 50.0: 132.0},
            "transport_ballen": {2.5: 17.1, 5.0: 19.5, 10.0: 23.7, 20.0: 32.4, 30.0: 41.1, 50.0: 58.8},
            "transport_pellets": {2.5: 6.9, 5.0: 8.1, 10.0: 10.2, 20.0: 14.4, 30.0: 18.3, 50.0: 26.7},
            "lager_haeck_halle": 56.25,
            "lager_haeck_frei": 21.38,
            "lager_ballen_halle": 95.63,
            "lager_ballen_alt": 41.25,
            "lager_ballen_frei": 19.88,
            "lager_pellets_halle": 39.17,
        }


def rohrkolben_erloes_pro_ha(etablierungs_art, mahd_zeitpunkt, ernteform, verwertung, folge, ballen_winter):
    sz = rohrkolben_szenario_daten(etablierungs_art, mahd_zeitpunkt)
    k = sz["key"]
    ist_sommer = mahd_zeitpunkt == "Sommermahd"
    ist_pellet_form = (
        ernteform in ["Pelletierte Form (mobile Pelletierungsmaschine)", "Brikettierte Form (mobile Brikettierungsmaschine)"]
        or folge in ["Pellets", "Briketts", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
        or ballen_winter in ["Pellets", "Briketts"]
    )

    if ist_pellet_form:
        ziel = folge or verwertung or ballen_winter
        if ziel in ["Verbrennen", "Brennstoff-Pellets / Briketts", "Briketts", "Pellets"]:
            return 0.0 if ist_sommer else (920.0 if k == "winter_ansaat" else 690.0)
        if ziel in ["Tiereinstreu", "Einstreu"]:
            return {"sommer_ansaat": 2650.0, "sommer_sukzession": 1987.5, "winter_ansaat": 1150.0, "winter_sukzession": 862.5}[k]
        if ziel in ["Raufutterersatz", "Raufutter"]:
            return {"sommer_ansaat": 2950.0, "sommer_sukzession": 2212.5, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Organischer Dünger", "Dünger"]:
            return {"sommer_ansaat": 2300.0, "sommer_sukzession": 1725.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Torfersatz in Kultursubstraten", "Torf- und Kompostersatz", "Kultursubstrate"]:
            return {"sommer_ansaat": 2250.0, "sommer_sukzession": 1687.5, "winter_ansaat": 950.0, "winter_sukzession": 712.5}[k]
        if ziel in ["Mulch-Pellets", "Mulchmaterial"]:
            return {"sommer_ansaat": 2150.0, "sommer_sukzession": 1612.5, "winter_ansaat": 880.0, "winter_sukzession": 660.0}[k]
        if ziel in ["Biokunststoffe & Spritzguss", "Biokunststoffe"]:
            return {"sommer_ansaat": 2850.0, "sommer_sukzession": 2137.5, "winter_ansaat": 1200.0, "winter_sukzession": 900.0}[k]
        if ziel in ["Faserplatten & Dämmstoffe", "Faserplatten und Biokunststoffe", "Plattenwerkstoffe"]:
            return {"sommer_ansaat": 2400.0, "sommer_sukzession": 1800.0, "winter_ansaat": 1050.0, "winter_sukzession": 787.5}[k]
        if ziel in ["Biogas-Substrat", "Biogasproduktion", "Biogassubstrat"]:
            return {"sommer_ansaat": 1200.0, "sommer_sukzession": 900.0, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
        if ziel in ["Papier herstellen", "Papier- und Kartonherstellung"]:
            return {"sommer_ansaat": 1900.0, "sommer_sukzession": 1425.0, "winter_ansaat": 800.0, "winter_sukzession": 600.0}[k]

    ziel = folge or verwertung
    if ziel in ["Pferdeheu", "Heu"]:
        return {"sommer_ansaat": 1650.0, "sommer_sukzession": 1237.5, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel == "Raufutter":
        return {"sommer_ansaat": 1050.0, "sommer_sukzession": 787.5, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel in ["Silage", "Biogasproduktion", "Biogassubstrat"]:
        return {"sommer_ansaat": 650.0, "sommer_sukzession": 487.5, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel == "Proteinkonzentrat":
        return {"sommer_ansaat": 1350.0, "sommer_sukzession": 1012.5, "winter_ansaat": 0.0, "winter_sukzession": 0.0}[k]
    if ziel in ["Einstreu", "Tiereinstreu"]:
        return {"sommer_ansaat": 0.0, "sommer_sukzession": 0.0, "winter_ansaat": 450.0, "winter_sukzession": 337.5}[k]
    if ziel in ["Mulchmaterial", "Mulch"]:
        return {"sommer_ansaat": 480.0, "sommer_sukzession": 360.0, "winter_ansaat": 360.0, "winter_sukzession": 270.0}[k]
    if ziel in ["Dünger", "Organischer Dünger"]:
        return {"sommer_ansaat": 580.0, "sommer_sukzession": 435.0, "winter_ansaat": 100.0, "winter_sukzession": 75.0}[k]
    if ziel == "Einblasdämmung":
        return 0.0
    if ziel in ["Dämmmatten", "Dämmplatten"]:
        return {"sommer_ansaat": 0.0, "sommer_sukzession": 0.0, "winter_ansaat": 820.0, "winter_sukzession": 615.0}[k]
    if ziel in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe", "Bau- & Dämmstoffe", "Dämmen und Bauen"]:
        return {"sommer_ansaat": 980.0, "sommer_sukzession": 735.0, "winter_ansaat": 850.0, "winter_sukzession": 637.5}[k]
    if ziel in ["Thermische Verwertung", "Direkte Verbrennung", "Verbrennung"]:
        return 0.0 if ist_sommer else (710.0 if k == "winter_ansaat" else 532.5)
    if ziel in ["Torf- und Kompostersatz", "Kultursubstrate"]:
        return {"sommer_ansaat": 520.0, "sommer_sukzession": 390.0, "winter_ansaat": 1680.0, "winter_sukzession": 1260.0}[k]
    if ziel in ["Pflanzenkohle & Aktivkohle", "Pflanzenkohle"]:
        return 0.0 if ist_sommer else (1250.0 if k == "winter_ansaat" else 937.5)
    if ziel in ["Papier- und Kartonherstellung", "Papier herstellen"]:
        return 0.0 if ist_sommer else (1220.0 if k == "winter_ansaat" else 915.0)
    if ziel == "Biokunststoffe":
        return 0.0 if ist_sommer else (2450.0 if k == "winter_ansaat" else 1837.5)

    return {"sommer_ansaat": 1020.0, "sommer_sukzession": 765.0, "winter_ansaat": 420.0, "winter_sukzession": 315.0}[k]


def berechne_rohrkolben_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    mahd_zeitpunkt,
    ernteform_biomasse,
    verwertung,
    folge_auswahl,
    ballen_winter_option,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    sz = rohrkolben_szenario_daten(etablierungs_art, mahd_zeitpunkt)
    etab_ha = sz["etablierung"]
    laufend_ha = sz["laufend"]

    ist_mobil_pellet = ernteform_biomasse == "Pelletierte Form (mobile Pelletierungsmaschine)"
    ist_mobil_brikett = ernteform_biomasse == "Brikettierte Form (mobile Brikettierungsmaschine)"
    ist_pellet_oder_brikett = (
        ist_mobil_pellet
        or ist_mobil_brikett
        or folge_auswahl in ["Pellets", "Briketts", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]
        or ballen_winter_option in ["Pellets", "Briketts"]
    )

    if ernteform_biomasse == "Häckselgut":
        ernte_ha = sz["ernte_haeck"]
    elif ernteform_biomasse in ["Rundballen", "Quaderballen"]:
        ernte_ha = sz["ernte_ballen"]
    elif ernteform_biomasse == "Loses Langgut":
        ernte_ha = sz["ernte_langgut"]
    elif ist_mobil_pellet:
        ernte_ha = sz["mobil_pellet"] * ertrags_faktor
    elif ist_mobil_brikett:
        ernte_ha = sz["brikettierung"] * ertrags_faktor
    else:
        ernte_ha = sz["ernte_ballen"]

    endprodukt_ha = 0.0
    if ernteform_biomasse in ["Rundballen", "Quaderballen"] and mahd_zeitpunkt == "Wintermahd":
        if ballen_winter_option == "Pellets":
            endprodukt_ha += sz["stationaer_pellet"] * ertrags_faktor
        elif ballen_winter_option == "Briketts":
            endprodukt_ha += sz["brikettierung"] * ertrags_faktor
        elif ballen_winter_option == "Pressen":
            endprodukt_ha += sz["pressen"] * ertrags_faktor

    if not ist_mobil_pellet and not ist_mobil_brikett:
        if folge_auswahl in ["Pellets", "Pellets und Briketts", "Stationäre Pelletieranlage", "Brennstoff-Pellets / Briketts"]:
            endprodukt_ha += sz["stationaer_pellet"] * ertrags_faktor
        elif folge_auswahl == "Briketts":
            endprodukt_ha += sz["brikettierung"] * ertrags_faktor
        elif folge_auswahl in ["Plattenwerkstoffe", "Faserplatten und Biokunststoffe"] or verwertung in ["Bau- & Dämmstoffe", "Dämmen und Bauen"]:
            endprodukt_ha += 920.0 * ertrags_faktor
        elif folge_auswahl == "Biokunststoffe":
            endprodukt_ha += 1280.0 * ertrags_faktor

    if ist_pellet_oder_brikett:
        t_map = sz["transport_pellets"]
    elif ernteform_biomasse == "Häckselgut":
        t_map = sz["transport_haeck"]
    else:
        t_map = sz["transport_ballen"]

    if transport_bekannt == "Ja":
        transport_ha = t_map.get(transport_km, t_map[10.0]) * ertrags_faktor
    else:
        transport_ha = t_map[10.0] * ertrags_faktor

    lager_ha = 0.0
    if lagerung_geplant == "Ja":
        if ist_pellet_oder_brikett:
            if lagerung_art == "In einer Halle":
                lager_ha = sz["lager_pellets_halle"] * ertrags_faktor
        elif ernteform_biomasse == "Häckselgut":
            lager_ha = {
                "In einer Halle": sz["lager_haeck_halle"],
                "Auf einer freien Fläche mit Abdeckung": sz["lager_haeck_frei"],
            }.get(lagerung_art, 0.0) * ertrags_faktor
        else:
            lager_ha = {
                "In einer Halle": sz["lager_ballen_halle"],
                "In einem Altgebäude": sz["lager_ballen_alt"],
                "Auf einer freien Fläche mit Abdeckung": sz["lager_ballen_frei"],
            }.get(lagerung_art, 0.0) * ertrags_faktor

    erloes_ha = rohrkolben_erloes_pro_ha(
        etablierungs_art, mahd_zeitpunkt, ernteform_biomasse, verwertung, folge_auswahl, ballen_winter_option
    ) * ertrags_faktor

    kauf_annuitaet_pro_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_pro_ha = etab_ha + laufend_ha + ernte_ha + endprodukt_ha + transport_ha + lager_ha + kauf_annuitaet_pro_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_pro_ha) * flaechen_groesse

    return {
        "etablierung": etab_ha,
        "laufend": laufend_ha,
        "ernte": ernte_ha,
        "endprodukt": endprodukt_ha,
        "transport": transport_ha,
        "lager": lager_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
    }


def berechne_rohrkolben_netto_pro_ha(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etablierungs_art,
    mahd_zeitpunkt,
    ernteform_biomasse,
    verwertung,
    folge_auswahl,
    ballen_winter_option,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    return berechne_rohrkolben_kosten_und_erloes(
        flaechen_groesse,
        bisherige_ertraege_pro_ha,
        etablierungs_art,
        mahd_zeitpunkt,
        ernteform_biomasse,
        verwertung,
        folge_auswahl,
        ballen_winter_option,
        transport_bekannt,
        transport_km,
        lagerung_geplant,
        lagerung_art,
        kaufkosten_gesamt,
        moor_typ=moor_typ,
    )["netto_gesamt"]


def max_netto_fuer_rohrkolben_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    etab_art=None,
    mahd=None,
    ernteform=None,
    verwertung=None,
    folge=None,
    ballen_winter=None,
    transport_bekannt=None,
    transport_km=None,
    lagerung_geplant=None,
    lagerung_art=None,
    moor_typ="Weiß ich nicht",
):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Erstetablierung"]
    mahd_liste = [mahd] if mahd is not None else ["Sommermahd", "Wintermahd"]
    bester_netto = None

    for ea in etab_liste:
        for m in mahd_liste:
            ef_liste = [ernteform] if ernteform is not None else rohrglanzgras_ernteformen_fuer_mahd(m)
            for ef in ef_liste:
                alle_pfade = rohrglanzgras_pfade_fuer(ea, m, ef)
                for v, f, bw in alle_pfade:
                    if verwertung is not None and v != verwertung:
                        continue
                    if folge is not None and f != folge:
                        continue
                    if ballen_winter is not None and bw != ballen_winter:
                        continue

                    tb = transport_bekannt if transport_bekannt is not None else "Ja"
                    tk = transport_km if transport_km is not None else 10.0
                    lg = lagerung_geplant if lagerung_geplant is not None else "Nein"
                    la = lagerung_art if lagerung_art is not None else None

                    netto = berechne_rohrkolben_netto_pro_ha(
                        flaechen_groesse=flaechen_groesse,
                        bisherige_ertraege_pro_ha=bisherige_ertraege_pro_ha,
                        etablierungs_art=ea,
                        mahd_zeitpunkt=m,
                        ernteform_biomasse=ef,
                        verwertung=v,
                        folge_auswahl=f,
                        ballen_winter_option=bw,
                        transport_bekannt=tb,
                        transport_km=tk,
                        lagerung_geplant=lg,
                        lagerung_art=la,
                        kaufkosten_gesamt=kaufkosten_gesamt,
                        moor_typ=moor_typ,
                    )
                    if bester_netto is None or netto > bester_netto:
                        bester_netto = netto
    return bester_netto if bester_netto is not None else 0.0


SEGGEN_ETAB_KOSTEN = {"Natürliche Sukzession": 85.0, "Saat": 165.0, "Anpflanzung": 365.0}
SEGGEN_ETAB_FAKTOR = {"Anpflanzung": 1.0, "Saat": 0.92, "Natürliche Sukzession": 0.78}
SEGGEN_VERWERTUNG_BASIS = {
    "Gepresste Ballen (Feldrand -> Verbrennung / Industrie)": (691.00, 650.25, "ballen"),
    "Stroh-Ersatz / Einstreu (gehächselt / Ballen)": (729.25, 688.50, "ballen"),
    "Heu / Extensiv-Raufutter (nur Frühschnitt-Ballen)": (706.00, 650.25, "ballen"),
    "Silage / Biogas-Substrat (Frischmahd & Silieren)": (539.75, 321.30, "haeck_gross"),
    "Direkte Verbrennung (Ballen / Häcksel im Halmgut-Heizwerk)": (691.00, 612.00, "ballen"),
    "Stationäre Pellets (Brennstoff / Einstreu)": (829.92, 1109.25, "pellets"),
    "Mobile Pellets (Pelletierung am Feldrand)": (1758.17, 1109.25, "pellets"),
    "Briketts (Heizbriketts)": (844.00, 994.50, "pellets"),
    "Einblasdämmung / Dämmplatten (Faseraufschluss)": (1226.50, 1683.00, "ballen"),
    "Lehmbau-Zuschlagstoff (kurz gehäckselt / getrocknet)": (805.75, 918.00, "haeck_gross"),
    "Papier & Kartonage (aufbereiteter Zellstoff)": (1341.25, 1759.50, "ballen"),
    "Einweggeschirr / Formfaser (inkl. Presswerk)": (3139.00, 4743.00, "ballen"),
    "Bio- / Aktivkohle (Pyrolyse, ~2,07 t Kohle/ha)": (1609.00, 1836.00, "kohle"),
    "Gartenbau-Substrat / Torfersatz (Kompost / Extrusion)": (998.75, 1185.75, "haeck_gross"),
    "Bioraffinerie / Plattformchemikalien (Biokunststoffe)": (2108.00, 2142.00, "pellets"),
}
SEGGEN_TRANSPORT_MATRIZEN = {
    "haeck_gross": {5.0: 83.39, 10.0: 111.69, 20.0: 167.53, 30.0: 224.15, 50.0: 336.60},
    "haeck_klein": {5.0: 188.96, 10.0: 250.16, 20.0: 374.08, 30.0: 498.01, 50.0: 745.11},
    "ballen": {5.0: 49.73, 10.0: 60.44, 20.0: 82.62, 30.0: 104.80, 50.0: 118.73},
    "pellets": {5.0: 20.66, 10.0: 26.01, 20.0: 36.72, 30.0: 46.66, 50.0: 68.09},
    "kohle": {5.0: 7.88, 10.0: 9.95, 20.0: 13.85, 30.0: 17.59, 50.0: 25.86},
}


def seggen_lager_optionen_fuer_gruppe(gruppe):
    if gruppe == "ballen":
        return ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
    if gruppe in ["pellets", "kohle"]:
        return ["In einer Halle"]
    return ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]


def seggen_lager_kosten_basis(gruppe, lager_art):
    if not lager_art:
        return 0.0
    if gruppe == "ballen":
        return {"In einer Halle": 195.08, "In einem Altgebäude": 84.15, "Auf einer freien Fläche mit Abdeckung": 40.55}.get(lager_art, 0.0)
    if gruppe == "pellets":
        return {"In einer Halle": 89.89}.get(lager_art, 0.0)
    if gruppe == "kohle":
        return {"In einer Halle": 28.92}.get(lager_art, 0.0)
    return {"In einer Halle": 114.75, "Auf einer freien Fläche mit Abdeckung": 43.61}.get(lager_art, 0.0)


def berechne_seggen_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    etab_art,
    folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    ea = etab_art if etab_art in SEGGEN_ETAB_KOSTEN else "Natürliche Sukzession"
    faktor = SEGGEN_ETAB_FAKTOR[ea] * ertrags_faktor
    etab_kost = SEGGEN_ETAB_KOSTEN[ea]
    k_prod, e_basis, grp = SEGGEN_VERWERTUNG_BASIS.get(folge, (710.00, 552.50, "ballen"))
    t_basis = 0.0
    if transport_gewuenscht == "Ja":
        t_map = SEGGEN_TRANSPORT_MATRIZEN.get(grp, SEGGEN_TRANSPORT_MATRIZEN["ballen"])
        t_basis = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
    l_basis = seggen_lager_kosten_basis(grp, lager_art) if lagerung_geplant == "Ja" else 0.0
    t_kost = t_basis * faktor
    l_kost = l_basis * faktor
    erloes_ha = e_basis * faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = etab_kost + k_prod + t_kost + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_ha) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "erloes_ha": erloes_ha,
        "netto_gesamt": netto_gesamt,
        "gruppe": grp,
    }


def max_netto_fuer_seggen_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    etab_art=None,
    folge=None,
    moor_typ="Weiß ich nicht",
):
    etab_liste = [etab_art] if etab_art is not None else ["Natürliche Sukzession", "Saat", "Anpflanzung"]
    folge_liste = [folge] if folge is not None else list(SEGGEN_VERWERTUNG_BASIS.keys())
    bester = None
    for ea in etab_liste:
        for f in folge_liste:
            netto = berechne_seggen_kosten_und_erloes(
                flaechen_groesse, bisherige_ertraege_pro_ha, ea, f, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ
            )["netto_gesamt"]
            if bester is None or netto > bester:
                bester = netto
    return bester if bester is not None else 0.0


TORFMOOS_STANDORTE = {
    "Abgetrocknetes Moor": {
        "etab_ha": 9000.0,
        "weisstorf_erloes": 925.00,
        "orchidee_erloes": 4125.00,
        "saatgut_erloes": 30000.0,
        "verband_kosten_20j": 3482.75,
        "verband_erloes": 9000.00,
        "absorp_kosten_20j": 2282.75,
        "absorp_erloes": 4500.00,
        "substrat_kosten_20j": 1702.00,
        "substrat_erloes": 4050.00,
    },
    "Ehemaliges Moorgrasland": {
        "etab_ha": 5000.0,
        "weisstorf_erloes": 809.38,
        "orchidee_erloes": 3300.00,
        "saatgut_erloes": 26250.0,
        "verband_kosten_20j": 3282.75,
        "verband_erloes": 9500.00,
        "absorp_kosten_20j": 2082.75,
        "absorp_erloes": 4750.00,
        "substrat_kosten_20j": 1502.00,
        "substrat_erloes": 4275.00,
    },
    "Schwimmende Matten ohne Vorbehandlung": {
        "etab_ha": 12000.0,
        "weisstorf_erloes": 1156.25,
        "orchidee_erloes": 5775.00,
        "saatgut_erloes": 37500.0,
        "verband_kosten_20j": 3632.75,
        "verband_erloes": 10000.00,
        "absorp_kosten_20j": 2432.75,
        "absorp_erloes": 5000.00,
        "substrat_kosten_20j": 1852.00,
        "substrat_erloes": 4500.00,
    },
    "Vorbehandelte Sphagnum-Matten": {
        "etab_ha": 15000.0,
        "weisstorf_erloes": 925.00,
        "orchidee_erloes": 4455.00,
        "saatgut_erloes": 30000.0,
        "verband_kosten_20j": 3782.75,
        "verband_erloes": 10800.00,
        "absorp_kosten_20j": 2582.75,
        "absorp_erloes": 5400.00,
        "substrat_kosten_20j": 2002.00,
        "substrat_erloes": 4860.00,
    },
}
TORFMOOS_TRANSPORT_MATRIZEN = {
    "gross": {5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "klein": {5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
}


def berechne_torfmoos_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    standort,
    verwertung,
    mit_sonnentau,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lager_art,
    kaufkosten_gesamt,
):
    st_info = TORFMOOS_STANDORTE.get(standort, TORFMOOS_STANDORTE["Abgetrocknetes Moor"])
    ernte_transport_basis = 2775.0
    if verwertung == "Kultursubstrate herstellen (Weißtorf)":
        erloes_basis = st_info["weisstorf_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Kultursubstrate herstellen (Orchideenzucht)":
        erloes_basis = st_info["orchidee_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Saatgut ernten":
        erloes_basis = st_info["saatgut_erloes"]
        kosten_basis = st_info["etab_ha"] + ernte_transport_basis
    elif verwertung == "Verbands- & Hygieneartikel":
        erloes_basis = st_info["verband_erloes"]
        kosten_basis = st_info["verband_kosten_20j"]
    elif verwertung == "Absorptionsmittel & Wasserfilter":
        erloes_basis = st_info["absorp_erloes"]
        kosten_basis = st_info["absorp_kosten_20j"]
    else:
        erloes_basis = st_info["substrat_erloes"]
        kosten_basis = st_info["substrat_kosten_20j"]
    if mit_sonnentau == "Ja":
        kosten_basis += 650.0 + 650.0 + 3675.0
        erloes_basis += 15750.0
    t_zusatz = 0.0
    if transport_gewuenscht == "Ja":
        t_map = TORFMOOS_TRANSPORT_MATRIZEN["gross"] if flaechen_groesse >= 5.0 else TORFMOOS_TRANSPORT_MATRIZEN["klein"]
        t_zusatz = (
            t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
            if transport_bekannt == "Ja"
            else ((t_map[20.0] + t_map[30.0]) / 2.0)
        )
        if mit_sonnentau == "Ja":
            t_zusatz += 175.0
    l_zusatz = 0.0
    if lagerung_geplant == "Ja":
        l_zusatz += 42.50 if lager_art == "Miete / BigBag auf befestigtem Platz (8,50 €/t TM)" else 0.0
        if mit_sonnentau == "Ja":
            l_zusatz += 175.0
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = kosten_basis + t_zusatz + l_zusatz + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + erloes_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "erloes_ha": erloes_basis,
        "netto_gesamt": netto_gesamt,
    }


def max_netto_fuer_torfmoos_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    standort=None,
    verwertung=None,
    mit_sonnentau=None,
):
    st_liste = [standort] if standort is not None else list(TORFMOOS_STANDORTE.keys())
    v_liste = (
        [verwertung]
        if verwertung is not None
        else [
            "Kultursubstrate herstellen (Weißtorf)",
            "Kultursubstrate herstellen (Orchideenzucht)",
            "Saatgut ernten",
            "Verbands- & Hygieneartikel",
            "Absorptionsmittel & Wasserfilter",
            "Gartenbau-Substrat",
        ]
    )
    s_liste = [mit_sonnentau] if mit_sonnentau is not None else ["Nein", "Ja"]
    bester = None
    for st_item in st_liste:
        for v_item in v_liste:
            for s_item in s_liste:
                netto = berechne_torfmoos_kosten_und_erloes(
                    flaechen_groesse, bisherige_ertraege_pro_ha, st_item, v_item, s_item, "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt
                )["netto_gesamt"]
                if bester is None or netto > bester:
                    bester = netto
    return bester if bester is not None else 0.0


NASSWIESE_PFADE = {
    "Tierhaltung": [
        ("Wasserbüffel", "Teilweidesystem", "Fleisch"),
        ("Wasserbüffel", "Teilweidesystem", "Zucht"),
        ("Wasserbüffel", "Vollweidesystem", "Fleisch"),
        ("Wasserbüffel", "Vollweidesystem", "Zucht"),
        ("Robustrinder", "Teilweidesystem", "Fleisch"),
        ("Robustrinder", "Teilweidesystem", "Zucht"),
        ("Robustrinder", "Vollweidesystem", "Fleisch"),
        ("Robustrinder", "Vollweidesystem", "Zucht"),
        ("Wildgatter", "Vollweidesystem", "Fleisch"),
        ("Wildgatter", "Vollweidesystem", "Zucht"),
    ],
    "Landwirtschaftliche Nutzung": [
        ("Raufutter", None, 470.00, 670.00, "ballen_heu"),
        ("Heu", None, 475.00, 575.00, "ballen_heu"),
        ("Silage", None, 560.00, 425.00, "haeck_gross"),
        ("Einstreu", None, 535.00, 450.00, "ballen_heu"),
        ("Dünger", None, 610.00, 375.00, "haeck_gross"),
        ("Proteinkonzentrat als Futter", None, 1460.00, 0.0, "haeck_gross"),
        ("Pressen am Feldrand", None, 675.00, 425.00, "ballen_heu"),
        ("Pelletierung mobil (Nasswiesenheu)", None, 1372.50, 725.00, "pellets_briketts"),
        ("Brikettierung (Nasswiesenheu)", None, 775.00, 650.00, "pellets_briketts"),
    ],
    "Stoffliche und industrielle Verwertung": [
        ("Papier- und Kartonherstellung", None, 450.00, 1245.00, "ballen_heu"),
        ("Faserguss-Produkte", None, 1030.00, 1065.00, "ballen_heu"),
        ("Dämm- und Baustoffe", None, 945.00, 1100.00, "ballen_heu"),
        ("Biokunststoffe", None, 1630.00, 720.00, "pellets_briketts"),
        ("Torfersatz", None, 795.00, 775.00, "haeck_gross"),
        ("Einweggeschirr", None, 570.00, 500.00, "ballen_heu"),
    ],
    "Energetische Verwertung": [
        ("Biogasproduktion", None, 590.00, 400.00, "haeck_gross"),
        ("Brennstoff-Pellets / Briketts", None, 765.80, 725.00, "pellets_briketts"),
        ("Direkte Verbrennung", "Häckselgut", 660.00, 280.00, "haeck_gross"),
        ("Direkte Verbrennung", "Ballen", 660.00, 280.00, "ballen_heu"),
        ("Pflanzenkohle", None, 1300.00, 1215.00, "kohle"),
    ],
}
NASSWIESE_TRANSPORT_MATRIZEN = {
    "haeck_gross": {5.0: 54.50, 10.0: 73.00, 20.0: 109.50, 30.0: 146.50, 50.0: 220.00},
    "haeck_klein": {5.0: 123.50, 10.0: 163.50, 20.0: 244.50, 30.0: 325.50, 50.0: 487.00},
    "ballen_heu": {5.0: 32.50, 10.0: 39.50, 20.0: 54.00, 30.0: 68.50, 50.0: 77.60},
    "pellets_briketts": {5.0: 13.50, 10.0: 17.00, 20.0: 24.00, 30.0: 30.50, 50.0: 44.50},
    "kohle": {5.0: 5.13, 10.0: 6.48, 20.0: 9.05, 30.0: 11.48, 50.0: 16.88},
}


def nasswiese_transport_gruppe(verwertung, folge, unter_folge):
    for v_key, eintraege in NASSWIESE_PFADE.items():
        if v_key == verwertung:
            for e in eintraege:
                if len(e) == 5 and e[0] == folge and e[1] == unter_folge:
                    return e[4]
                if len(e) == 5 and e[0] == folge and e[1] is None:
                    return e[4]
    return "haeck_gross"


def nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_gewuenscht, transport_bekannt, transport_km):
    if transport_gewuenscht != "Ja":
        return 0.0
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    t_map = NASSWIESE_TRANSPORT_MATRIZEN.get(gruppe, NASSWIESE_TRANSPORT_MATRIZEN["haeck_gross"])
    if transport_bekannt == "Ja":
        return t_map.get(transport_km, (t_map[20.0] + t_map[30.0]) / 2.0)
    return (t_map[20.0] + t_map[30.0]) / 2.0


def nasswiese_lager_optionen(verwertung, folge, unter_folge):
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    if gruppe in ["kohle", "pellets_briketts"]:
        return ["In einer Halle"]
    if gruppe == "ballen_heu":
        return ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
    return ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]


def nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art):
    if lagerung_geplant != "Ja" or not lagerung_art:
        return 0.0
    gruppe = nasswiese_transport_gruppe(verwertung, folge, unter_folge)
    if gruppe == "kohle":
        return {"In einer Halle": 18.90}.get(lagerung_art, 0.0)
    if gruppe == "pellets_briketts":
        return {"In einer Halle": 58.75}.get(lagerung_art, 0.0)
    if gruppe == "ballen_heu":
        return {"In einer Halle": 127.50, "In einem Altgebäude": 55.00, "Auf einer freien Fläche mit Abdeckung": 26.50}.get(lagerung_art, 0.0)
    return {"In einer Halle": 75.00, "Auf einer freien Fläche mit Abdeckung": 28.50}.get(lagerung_art, 0.0)


def berechne_nasswiese_biomasse_kosten_und_erloes(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    verwertung,
    folge,
    unter_folge,
    transport_gewuenscht,
    transport_bekannt,
    transport_km,
    lagerung_geplant,
    lagerung_art,
    kaufkosten_gesamt,
    moor_typ="Weiß ich nicht",
):
    ertrags_faktor = HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0
    k_basis, e_basis = 550.0, 750.0
    for e in NASSWIESE_PFADE.get(verwertung, []):
        if len(e) == 5 and e[0] == folge and e[1] == unter_folge:
            k_basis, e_basis = e[2], e[3]
            break
        if len(e) == 5 and e[0] == folge and e[1] is None:
            k_basis, e_basis = e[2], e[3]
            break
    e_basis *= ertrags_faktor
    t_kost = nasswiese_transport_kosten_ha(verwertung, folge, unter_folge, transport_gewuenscht, transport_bekannt, transport_km) * ertrags_faktor
    l_kost = nasswiese_lager_kosten_ha(verwertung, folge, unter_folge, lagerung_geplant, lagerung_art) * ertrags_faktor
    kauf_ann_ha = (kaufkosten_gesamt / 50.0) / flaechen_groesse if flaechen_groesse > 0 else 0.0
    kosten_bauer_ha = k_basis + t_kost + l_kost + kauf_ann_ha
    netto_gesamt = ((bisherige_ertraege_pro_ha + e_basis) - kosten_bauer_ha) * flaechen_groesse
    return {
        "kosten_bauer_ha": kosten_bauer_ha,
        "erloes_ha": e_basis,
        "netto_gesamt": netto_gesamt,
    }


def max_netto_fuer_nasswiese_teilbaum(
    flaechen_groesse,
    bisherige_ertraege_pro_ha,
    kaufkosten_gesamt,
    verwertung=None,
    folge=None,
    moor_typ="Weiß ich nicht",
):
    kat_liste = [verwertung] if verwertung is not None else ["Tierhaltung", "Landwirtschaftliche Nutzung", "Stoffliche und industrielle Verwertung", "Energetische Verwertung"]
    bester = None
    for kat in kat_liste:
        if kat == "Tierhaltung":
            netto = max_netto_fuer_tierhaltung_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, moor_typ=moor_typ)
            if bester is None or netto > bester:
                bester = netto
        else:
            for e in NASSWIESE_PFADE.get(kat, []):
                if folge is not None and e[0] != folge:
                    continue
                netto = berechne_nasswiese_biomasse_kosten_und_erloes(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kat, e[0], e[1], "Nein", "Nein", 20.0, "Nein", None, kaufkosten_gesamt, moor_typ=moor_typ
                )["netto_gesamt"]
                if bester is None or netto > bester:
                    bester = netto
    return bester if bester is not None else 0.0


def max_netto_fuer_bewirtschaftung(bew, flaeche, ertrag, kaufkosten, moor_typ="Weiß ich nicht", bundesland="Schleswig-Holstein"):
    if bew == "Tierhaltung":
        return max_netto_fuer_tierhaltung_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Schwarzerle":
        return max_netto_fuer_schwarzerle_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Rohrglanzgras":
        return max_netto_fuer_rohrglanzgras_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Schilf":
        return max_netto_fuer_schilf_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Rohrkolben":
        return max_netto_fuer_rohrkolben_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Seggen":
        return max_netto_fuer_seggen_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Torfmoos":
        return max_netto_fuer_torfmoos_teilbaum(flaeche, ertrag, kaufkosten)
    if bew == "Nasswiese":
        return max_netto_fuer_nasswiese_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ)
    if bew == "Paludi-PV":
        beste_unternutzung = max(
            max_netto_fuer_torfmoos_teilbaum(flaeche, ertrag, kaufkosten) if moor_typ != "Niedermoor" else -1e9,
            max_netto_fuer_tierhaltung_teilbaum(flaeche, ertrag, kaufkosten, moor_typ=moor_typ),
        )
        pv_saldo = flaeche * (pv_strom_erloes_ha(bundesland) - PV_JAHRESKOSTEN_HA)
        return beste_unternutzung + pv_saldo
    return 0.0


tab1, tab2, tab3 = st.tabs(["🌱 Moor-Berechnung", "⚡ BECCS-Berechnung", "📊 Vergleich & Volkswirtschaft"])

with tab1:
    st.header("Moor-Wiedervernässung & Paludikultur")
    render_stepper(st.session_state.moor_step)

    flaechen_groesse = st.session_state.get("moor_flaeche_val", 10.0)
    bundesland = st.session_state.get("moor_bundesland_val", "Schleswig-Holstein")
    moor_typ = st.session_state.get("moor_typ_val", "Hochmoor")
    besitz_status = st.session_state.get("moor_besitz_val", "Bereits im Besitz")
    vorher_nutzung = st.session_state.get("moor_vorher_val", "Grünland")
    bisherige_ertraege_pro_ha = 0.0
    kaufkosten_gesamt = st.session_state.get("moor_kaufkosten_val", 0.0)
    co2_schadenskosten_satz = st.session_state.get("moor_co2_schaden_val", 990.0)

    bew_optionen_aktuell = bewirtschaftung_optionen_fuer_moortyp(moor_typ)
    bewirtschaftung = st.session_state.get(
        "moor_bewirtschaftung_val",
        bew_optionen_aktuell[0] if bew_optionen_aktuell else "Nasswiese",
    )
    if bew_optionen_aktuell and bewirtschaftung not in bew_optionen_aktuell:
        bewirtschaftung = bew_optionen_aktuell[0]

    wasserstand_cm = st.session_state.get("moor_wasserstand_val", wasserstand_mittelwert(bewirtschaftung))
    etablierungs_art = st.session_state.get("moor_etablierung_val", "Natürliche Sukzession")
    etablierungs_detail = st.session_state.get("moor_etablierung_detail_val", None)
    torfmoos_standort = st.session_state.get("moor_torfmoos_standort_val", "Abgetrocknetes Moor")
    torfmoos_sonnentau = st.session_state.get("moor_torfmoos_sonnentau_val", "Nein")
    verwertung = st.session_state.get("moor_verwertung_val", None)
    folge_auswahl = st.session_state.get("moor_folge_val", None)
    unter_folge_auswahl = st.session_state.get("moor_unter_folge_val", None)
    tier_art = st.session_state.get("moor_tier_art_val", "Wasserbüffel")
    tier_vermarktung_art = st.session_state.get("moor_tier_vermarktung_art_val", "Wasserbüffel")
    tier_haltungssystem = st.session_state.get("moor_tier_haltung_val", "Teilweidesystem")
    tier_produktionsziel = st.session_state.get("moor_tier_produktionsziel_val", "Fleisch")
    tier_mit_vns = st.session_state.get("moor_tier_mit_vns_val", True)
    transport_gewuenscht = st.session_state.get("moor_transport_gewuenscht_val", "Nein")
    transport_bekannt = st.session_state.get("moor_transport_bekannt_val", "Nein")
    transport_km = st.session_state.get("moor_transport_km_val", 20.0)
    lagerung_geplant = st.session_state.get("moor_lagerung_geplant_val", "Nein")
    lagerung_art = st.session_state.get("moor_lagerung_art_val", None)

    w_min_akt, w_max_akt = WASSERSTAND_BEREICHE.get(bewirtschaftung, (-20, 0))

    if st.session_state.moor_step >= 1:
        info_teile = [
            f"<strong>Bundesland:</strong> {bundesland}",
            f"<strong>Fläche:</strong> {flaechen_groesse:.1f} ha",
            f"<strong>Moortyp:</strong> {moor_typ}",
            f"<strong>Status:</strong> {besitz_status}",
            f"<strong>Vorher:</strong> {vorher_nutzung}",
        ]
        if st.session_state.moor_step == 2:
            info_teile.append(f"<strong>Bewirtschaftung:</strong> {bewirtschaftung}")
            info_teile.append(f"<strong>Wasserstandsspanne:</strong> {w_min_akt:+d} bis {w_max_akt:+d} cm")
        st.markdown(
            f"<div class='auswahl-info-bar'>📌 <strong>Aktuelle Auswahl:</strong> {' &nbsp;|&nbsp; '.join(info_teile)}</div>",
            unsafe_allow_html=True,
        )

    if st.session_state.moor_step == 0:
        st.markdown(
            "<div class='green-opt-hint' style='margin-top:0; margin-bottom:14px;'><span class='green-star-icon'>★</span><span>Hinweis: Grün markierte Optionen führen jeweils zum kostenbesten / maximalen Netto-Ergebnis.</span></div>",
            unsafe_allow_html=True,
        )
        col_f0, col_b0 = st.columns([2, 1])
        with col_b0:
            render_hover_bild("moor_start", "Moorlandschaft im Wandel", "Wiedervernässung & CO₂-Minderung")
        with col_f0:
            st.subheader("Schritt 1 von 3: Startmaske – Fläche & Ausgangslage")
            bundesland_optionen = ["Schleswig-Holstein", "Bayern", "Niedersachsen", "Mecklenburg-Vorpommern"]
            bundesland_input = st.selectbox(
                "In welchem Bundesland liegt das Moor?",
                bundesland_optionen,
                index=bundesland_optionen.index(bundesland) if bundesland in bundesland_optionen else 0,
                key="input_bundesland",
            )
            flaeche_input = st.number_input(
                "Wie viel Hektar (ha) möchten Sie wiedervernässen?",
                min_value=0.1,
                value=float(flaechen_groesse),
                step=0.1,
                key="input_flaeche",
            )
            moor_typ_input = st.selectbox(
                "Um welchen Moortyp handelt es sich?",
                ["Hochmoor", "Niedermoor", "Weiß ich nicht"],
                index=["Hochmoor", "Niedermoor", "Weiß ich nicht"].index(moor_typ),
                key="input_moortyp",
            )

            besitz_input = best_radio(
                "Besitzen Sie die Fläche bereits oder müssen Sie sie kaufen?",
                ["Bereits im Besitz", "Muss gekauft werden"],
                key="input_besitz",
                aktiv=True,
                p=palette,
                beste_opts=["Bereits im Besitz"],
                index=["Bereits im Besitz", "Muss gekauft werden"].index(besitz_status),
            )
            kaufkosten_tmp = 0.0
            kaufpreis_bundesland_map = {
                "Schleswig-Holstein": 26875.0,
                "Bayern": 60864.0,
                "Niedersachsen": 33497.0,
                "Mecklenburg-Vorpommern": 21822.0,
            }
            if besitz_input == "Muss gekauft werden":
                preis_bekannt = st.radio("Kennen Sie den Kaufpreis für das Grundstück?", ["Ja", "Nein"], key="input_preis_bekannt")
                if preis_bekannt == "Ja":
                    kaufpreis_pro_ha = st.number_input(
                        "Kaufpreis (€/ha):",
                        min_value=0.0,
                        value=float(kaufpreis_bundesland_map[bundesland_input]),
                        step=500.0,
                        key="input_kaufpreis_ha",
                    )
                    kaufkosten_tmp = kaufpreis_pro_ha * flaeche_input
                else:
                    richtwert_ha = kaufpreis_bundesland_map[bundesland_input]
                    kaufkosten_tmp = richtwert_ha * flaeche_input
            vorher_input = st.selectbox(
                "Was war die Fläche vorher?",
                ["Ackerland", "Grünland"],
                index=["Ackerland", "Grünland"].index(vorher_nutzung),
                key="input_vorher",
            )
            co2_schaden_input = st.number_input(
                "Eingesparte CO₂-Folgekosten (€ / t CO₂, UBA-Methodenkonvention 4.0):",
                min_value=0.0,
                value=float(co2_schadenskosten_satz),
                step=10.0,
                key="input_co2_schaden",
            )
        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_0"):
            st.session_state.moor_bundesland_val = bundesland_input
            st.session_state.moor_flaeche_val = flaeche_input
            st.session_state.moor_typ_val = moor_typ_input
            st.session_state.moor_besitz_val = besitz_input
            st.session_state.moor_kaufkosten_val = kaufkosten_tmp
            st.session_state.moor_vorher_val = vorher_input
            st.session_state.moor_co2_schaden_val = co2_schaden_input
            erlaubte_bew_neu = bewirtschaftung_optionen_fuer_moortyp(moor_typ_input)
            if st.session_state.get("moor_bewirtschaftung_val") not in erlaubte_bew_neu:
                st.session_state.moor_bewirtschaftung_val = erlaubte_bew_neu[0]
            go_next()
            st.rerun()

    elif st.session_state.moor_step == 1:
        nav_col1, nav_col2, _ = st.columns([1, 1, 4])
        with nav_col1:
            st.button("← Schritt zurück", on_click=go_back, key="btn_zurueck_1")
        with nav_col2:
            st.button("🏠 Zur Startseite", on_click=go_to_start, key="btn_start_1")
        st.subheader("Schritt 2 von 3: Bewirtschaftung & Wasserstand")
        ertrag_tmp = 0.0
        bew_optionen = bewirtschaftung_optionen_fuer_moortyp(moor_typ)
        aktuelle_bew = bewirtschaftung if bewirtschaftung in bew_optionen else bew_optionen[0]

        beste_bew, _ = beste_option_ermitteln(
            bew_optionen,
            lambda opt: max_netto_fuer_bewirtschaftung(
                opt, flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, moor_typ=moor_typ, bundesland=bundesland
            ),
        )

        col_s1_left, col_s1_right = st.columns([1.45, 1.0])
        with col_s1_left:
            bew_tmp = opt_selectbox(
                "Wie möchten Sie wirtschaften?",
                bew_optionen,
                key=f"input_bewirtschaftung_{moor_typ}",
                aktiv=True,
                p=palette,
                beste_opt=beste_bew,
                index=bew_optionen.index(aktuelle_bew),
            )
            w_min_sel, w_max_sel = WASSERSTAND_BEREICHE.get(bew_tmp, (-20, 0))
            wasserstand_tmp = wasserstand_mittelwert(bew_tmp)
            render_wasserstand_pegel_skala(bew_tmp, w_min_sel, w_max_sel, palette)
        with col_s1_right:
            render_hover_bild(
                bew_tmp,
                bew_tmp,
                f"Richtpegel: {w_min_sel:+d} bis {w_max_sel:+d} cm (Moortyp: {moor_typ})",
            )

        etab_tmp = etablierungs_art
        etab_detail_tmp = etablierungs_detail
        torfmoos_standort_tmp = torfmoos_standort
        torfmoos_sonnentau_tmp = torfmoos_sonnentau

        if bew_tmp == "Seggen":
            seggen_etab_opts = ["Natürliche Sukzession", "Saat", "Anpflanzung"]
            beste_seggen_etab_opts, _ = beste_optionen_ermitteln_liste(
                seggen_etab_opts,
                lambda opt: max_netto_fuer_seggen_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ),
            )
            etab_tmp = best_radio(
                "Wie entsteht / erfolgt die Etablierung der Seggen?",
                seggen_etab_opts,
                key="input_seggen_etab",
                aktiv=True,
                p=palette,
                beste_opts=beste_seggen_etab_opts,
                index=seggen_etab_opts.index(etablierungs_art) if etablierungs_art in seggen_etab_opts else 0,
            )
        elif bew_tmp == "Torfmoos":
            torfmoos_etab_opts = ["Ansaat", "Anpflanzung"]
            etab_tmp = st.radio(
                "Wie erfolgt die Etablierung bei Torfmoos? (Spontane Sukzession entfällt)",
                torfmoos_etab_opts,
                index=torfmoos_etab_opts.index(etablierungs_art) if etablierungs_art in torfmoos_etab_opts else 0,
                key="input_torfmoos_etab",
            )
            torfmoos_standort_opts = list(TORFMOOS_STANDORTE.keys())
            beste_tm_st, _ = beste_option_ermitteln(
                torfmoos_standort_opts,
                lambda opt: max_netto_fuer_torfmoos_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, standort=opt),
            )
            torfmoos_standort_tmp = opt_selectbox(
                "Ausgangszustand / Etablierungsverfahren für Torfmoos:",
                torfmoos_standort_opts,
                key="input_torfmoos_standort",
                aktiv=True,
                p=palette,
                beste_opt=beste_tm_st,
                index=torfmoos_standort_opts.index(torfmoos_standort) if torfmoos_standort in torfmoos_standort_opts else 0,
            )
            beste_tm_sonne_opts, _ = beste_optionen_ermitteln_liste(
                ["Nein", "Ja"],
                lambda opt: max_netto_fuer_torfmoos_teilbaum(
                    flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, standort=torfmoos_standort_tmp, mit_sonnentau=opt
                ),
            )
            torfmoos_sonnentau_tmp = best_radio(
                "Begleitkultur Sonnentau (Drosera) integrieren?",
                ["Nein", "Ja"],
                key="input_torfmoos_sonnentau",
                aktiv=True,
                p=palette,
                beste_opts=beste_tm_sonne_opts,
                index=["Nein", "Ja"].index(torfmoos_sonnentau) if torfmoos_sonnentau in ["Nein", "Ja"] else 0,
            )
        elif bew_tmp in ["Schwarzerle", "Rohrglanzgras", "Schilf", "Rohrkolben"]:
            etab_opts = ["Natürliche Sukzession", "Erstetablierung"]
            beste_etab_opts, _ = beste_optionen_ermitteln_liste(
                etab_opts,
                lambda opt: (
                    max_netto_fuer_schwarzerle_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                    if bew_tmp == "Schwarzerle"
                    else (
                        max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                        if bew_tmp == "Rohrglanzgras"
                        else (
                            max_netto_fuer_schilf_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                            if bew_tmp == "Schilf"
                            else max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=opt, moor_typ=moor_typ)
                        )
                    )
                ),
            )
            etab_tmp = best_radio(
                f"Wie entsteht / erfolgt die Etablierung bei {bew_tmp}?",
                etab_opts,
                key=f"input_{bew_tmp.lower()}_etab",
                aktiv=True,
                p=palette,
                beste_opts=beste_etab_opts,
                index=etab_opts.index(etablierungs_art) if etablierungs_art in etab_opts else 0,
            )
            if bew_tmp == "Schilf" and etab_tmp == "Erstetablierung":
                det_opts = ["Anpflanzung mit Jungpflanzen", "Ansaat"]
                beste_det, _ = beste_option_ermitteln(
                    det_opts,
                    lambda opt: max_netto_fuer_schilf_teilbaum(
                        flaechen_groesse, ertrag_tmp, kaufkosten_gesamt, etab_art=etab_tmp, etab_detail=opt, moor_typ=moor_typ
                    ),
                )
                etab_detail_tmp = opt_selectbox(
                    "Welche Form der Erstetablierung bei Schilf?",
                    det_opts,
                    key="input_schilf_etab_detail",
                    aktiv=True,
                    p=palette,
                    beste_opt=beste_det,
                )

        st.markdown("---")
        if st.button("Weiter →", type="primary", key="btn_weiter_1"):
            st.session_state.moor_ertrag_val = 0.0
            st.session_state.moor_bewirtschaftung_val = bew_tmp
            st.session_state.moor_wasserstand_val = int(wasserstand_tmp)
            st.session_state.moor_etablierung_val = etab_tmp
            st.session_state.moor_etablierung_detail_val = etab_detail_tmp
            st.session_state.moor_torfmoos_standort_val = torfmoos_standort_tmp
            st.session_state.moor_torfmoos_sonnentau_val = torfmoos_sonnentau_tmp
            go_next()
            st.rerun()

    elif st.session_state.moor_step == 2:
        nav_col1, nav_col2, _ = st.columns([1, 1, 4])
        with nav_col1:
            st.button("← Schritt zurück", on_click=go_back, key="btn_zurueck_2")
        with nav_col2:
            st.button("🏠 Zur Startseite", on_click=go_to_start, key="btn_start_2")
        st.subheader("Schritt 3 von 3: Nutzung, Transport, Lagerung & Auswertung")
        verwertung_tmp = None
        folge_tmp = None
        unter_folge_tmp = None
        tier_art_tmp = tier_art
        tier_vermarktung_art_tmp = tier_vermarktung_art
        tier_haltung_tmp = tier_haltungssystem
        tier_produktionsziel_tmp = tier_produktionsziel
        tier_mit_vns_tmp = tier_mit_vns
        transport_gewuenscht_tmp = "Nein"
        transport_bekannt_tmp = "Nein"
        transport_km_tmp = 20.0
        lagerung_geplant_tmp = "Nein"
        lagerung_art_tmp = None

        render_hover_bild(bewirtschaftung, f"Pfadkonfiguration: {bewirtschaftung}", "Nutzung, Logistik und Ergebnisberechnung")

        if bewirtschaftung == "Tierhaltung":
            verwertung_tmp = "Tierhaltung"
            th_res = render_tierhaltung_auswahl(
                "direkt_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, palette, moor_typ=moor_typ, aktiv=True
            )
            tier_vermarktung_art_tmp = th_res["einstieg_art"]
            tier_art_tmp = th_res["tier_art"]
            tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
            tier_haltung_tmp = th_res["haltung_system"]
            tier_produktionsziel_tmp = th_res["produktionsziel"]
            folge_tmp = th_res["folge"]

        elif bewirtschaftung == "Schwarzerle":
            verwertung_tmp = "Schwarzerle-Nutzung"
            umtrieb_opts = ["Langumtrieb", "Kurzumtrieb"]
            beste_umt_opts, _ = beste_optionen_ermitteln_liste(
                umtrieb_opts,
                lambda opt: max_netto_fuer_schwarzerle_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, umtrieb_art=opt, moor_typ=moor_typ
                ),
            )
            umtrieb_val = best_radio(
                "Welcher Umtrieb soll bei der Schwarzerle gewählt werden?",
                umtrieb_opts,
                key="sel_umtrieb_schwarzerle",
                aktiv=True,
                p=palette,
                beste_opts=beste_umt_opts,
            )
            verw_opts = ["Mit Stammholz", "Nur Brenn-/Industrieholz"] if umtrieb_val == "Langumtrieb" else ["Industrie-/Brennholz"]
            beste_verw_se, _ = beste_option_ermitteln(
                verw_opts,
                lambda opt: max_netto_fuer_schwarzerle_teilbaum(
                    flaechen_groesse,
                    bisherige_ertraege_pro_ha,
                    kaufkosten_gesamt,
                    etab_art=etablierungs_art,
                    umtrieb_art=umtrieb_val,
                    verwertung=opt,
                    moor_typ=moor_typ,
                ),
            )
            folge_tmp = opt_selectbox(
                "Welche Verwertung der Schwarzerle soll erfolgen?",
                verw_opts,
                key="sel_folge_schwarzerle",
                aktiv=True,
                p=palette,
                beste_opt=beste_verw_se,
            )
            unter_folge_tmp = umtrieb_val

        elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben"]:
            verwertung_tmp = f"{bewirtschaftung}-Nutzung"
            mahd_opts = ["Sommermahd", "Wintermahd"]

            def _max_mahd(m_opt):
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=m_opt, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=m_opt, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=m_opt, moor_typ=moor_typ)

            beste_mahd_opts, _ = beste_optionen_ermitteln_liste(mahd_opts, _max_mahd)
            mahd_val = best_radio(
                f"Wann erfolgt die Mahd bei {bewirtschaftung}?",
                mahd_opts,
                key=f"sel_mahd_{bewirtschaftung.lower()}",
                aktiv=True,
                p=palette,
                beste_opts=beste_mahd_opts,
            )

            ernte_opts = rohrglanzgras_ernteformen_fuer_mahd(mahd_val) if bewirtschaftung != "Schilf" else schilf_ernteformen_fuer_mahd(mahd_val)

            def _max_ef(ef_opt):
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_opt, moor_typ=moor_typ)

            beste_ef, _ = beste_option_ermitteln(ernte_opts, _max_ef)
            ef_val = opt_selectbox(
                f"Welche Ernte- bzw. Aufbereitungsform für {bewirtschaftung}?",
                ernte_opts,
                key=f"sel_ef_{bewirtschaftung.lower()}",
                aktiv=True,
                p=palette,
                beste_opt=beste_ef,
            )

            pfade = rohrglanzgras_pfade_fuer(etablierungs_art, mahd_val, ef_val) if bewirtschaftung != "Schilf" else schilf_pfade_fuer(mahd_val, ef_val)
            pfad_labels = [f"{v} – {f}" if f else f"{v}" for v, f, _ in pfade]

            def _max_pfad_idx(idx_opt):
                v_p, f_p, bw_p = pfade[idx_opt]
                if bewirtschaftung == "Rohrglanzgras":
                    return max_netto_fuer_rohrglanzgras_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)
                if bewirtschaftung == "Schilf":
                    return max_netto_fuer_schilf_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, etab_detail=etablierungs_detail, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)
                return max_netto_fuer_rohrkolben_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, mahd=mahd_val, ernteform=ef_val, verwertung=v_p, folge=f_p, ballen_winter=bw_p, moor_typ=moor_typ)

            beste_p_idx, _ = beste_option_ermitteln(list(range(len(pfade))), _max_pfad_idx)
            chosen_p_idx = opt_selectbox(
                "Welcher Verwertungs- bzw. Nutzungspfad soll gewählt werden?",
                list(range(len(pfade))),
                key=f"sel_pfad_{bewirtschaftung.lower()}",
                aktiv=True,
                p=palette,
                beste_opt=beste_p_idx,
                format_func=lambda idx: pfad_labels[idx],
                beste_label=pfad_labels[beste_p_idx] if pfade else None,
            )
            v_sel, f_sel, bw_sel = pfade[chosen_p_idx]
            folge_tmp = f"{mahd_val} | {ef_val} | {pfad_labels[chosen_p_idx]}"
            unter_folge_tmp = f"{mahd_val}||{ef_val}||{v_sel}||{f_sel or ''}||{bw_sel or ''}"

            st.markdown("---")
            st.subheader(f"Transport & Lagerung ({bewirtschaftung})")
            transport_gewuenscht_tmp = best_radio(
                "Möchten Sie die Biomasse transportieren?",
                ["Nein", "Ja"],
                key=f"{bewirtschaftung.lower()}_t_gew",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = st.radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key=f"{bewirtschaftung.lower()}_t_bek")
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox(
                        "Transportentfernung (km):",
                        [2.5, 5.0, 10.0, 20.0, 30.0, 50.0],
                        index=2,
                        format_func=lambda x: f"{x:g} km",
                        key=f"{bewirtschaftung.lower()}_t_km",
                    )
            lagerung_geplant_tmp = best_radio(
                "Möchten Sie lagern?",
                ["Nein", "Ja"],
                key=f"{bewirtschaftung.lower()}_l_gew",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if lagerung_geplant_tmp == "Ja":
                if ef_val in ["Pelletierte Form (mobile Pelletierungsmaschine)", "Brikettierte Form (mobile Brikettierungsmaschine)"] or f_sel in ["Pellets", "Briketts", "Pellets und Briketts"]:
                    l_opts = ["In einer Halle"]
                elif ef_val == "Häckselgut":
                    l_opts = ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]
                elif ef_val in ["Rundballen", "Quaderballen"]:
                    l_opts = ["In einer Halle", "In einem Altgebäude", "Auf einer freien Fläche mit Abdeckung"]
                else:
                    l_opts = ["In einer Halle", "Auf einer freien Fläche mit Abdeckung"]
                lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", l_opts, key=f"{bewirtschaftung.lower()}_l_art")

        elif bewirtschaftung == "Seggen":
            verwertung_tmp = "Seggen-Verwertung"
            seggen_verw_opts = seggen_verwertung_fuer_moortyp(moor_typ)
            beste_seg_verw, _ = beste_option_ermitteln(
                seggen_verw_opts,
                lambda opt: max_netto_fuer_seggen_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, etab_art=etablierungs_art, folge=opt, moor_typ=moor_typ
                ),
            )
            folge_tmp = opt_selectbox(
                "Welche Verwertung / Aufbereitung für Seggen soll erfolgen?",
                seggen_verw_opts,
                key=f"sel_folge_seggen_{moor_typ}",
                aktiv=True,
                p=palette,
                beste_opt=beste_seg_verw,
            )
            grp_s = SEGGEN_VERWERTUNG_BASIS[folge_tmp][2]
            st.markdown("---")
            st.subheader("Transport & Lagerung (Seggen)")
            transport_gewuenscht_tmp = best_radio(
                "Möchten Sie die Seggen-Biomasse transportieren?",
                ["Nein", "Ja"],
                key="seggen_transport_gewuenscht",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = st.radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="seggen_transport_bekannt")
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox(
                        "Transportentfernung (km):",
                        [5.0, 10.0, 20.0, 30.0, 50.0],
                        index=2,
                        format_func=lambda x: f"{x:g} km",
                        key="seggen_transport_km",
                    )
            lagerung_geplant_tmp = best_radio(
                "Möchten Sie lagern?",
                ["Nein", "Ja"],
                key="seggen_lagerung_geplant",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if lagerung_geplant_tmp == "Ja":
                lagerung_art_tmp = st.selectbox("Wo möchten Sie lagern?", seggen_lager_optionen_fuer_gruppe(grp_s), key="seggen_lagerung_art")

        elif bewirtschaftung == "Torfmoos":
            torf_opts = [
                "Kultursubstrate herstellen (Weißtorf)",
                "Kultursubstrate herstellen (Orchideenzucht)",
                "Saatgut ernten",
                "Verbands- & Hygieneartikel",
                "Absorptionsmittel & Wasserfilter",
                "Gartenbau-Substrat",
            ]
            beste_torf_v, _ = beste_option_ermitteln(
                torf_opts,
                lambda opt: max_netto_fuer_torfmoos_teilbaum(
                    flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, standort=torfmoos_standort, verwertung=opt, mit_sonnentau=torfmoos_sonnentau
                ),
            )
            verwertung_tmp = opt_selectbox(
                "Was möchten Sie mit Torfmoos tun?",
                torf_opts,
                key="sel_verwertung_torfmoos",
                aktiv=True,
                p=palette,
                beste_opt=beste_torf_v,
            )
            folge_tmp = verwertung_tmp
            st.markdown("---")
            st.subheader("Lieferung / Transport & Lagerung (Torfmoos)")
            transport_gewuenscht_tmp = best_radio(
                "Möchten Sie die Ware liefern / transportieren?",
                ["Nein", "Ja"],
                key="torf_transport_gewuenscht",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if transport_gewuenscht_tmp == "Ja":
                transport_bekannt_tmp = st.radio("Wissen Sie, wie weit geliefert / transportiert werden soll?", ["Ja", "Nein"], key="torf_transport_bekannt")
                if transport_bekannt_tmp == "Ja":
                    transport_km_tmp = st.selectbox(
                        "Liefer- / Transportentfernung (km):",
                        [5.0, 10.0, 20.0, 30.0, 50.0],
                        index=2,
                        format_func=lambda x: f"{x:g} km",
                        key="torf_transport_km",
                    )
            lagerung_geplant_tmp = best_radio(
                "Möchten Sie lagern?",
                ["Nein", "Ja"],
                key="torf_lagerung_geplant",
                aktiv=True,
                p=palette,
                beste_opts=["Nein"],
            )
            if lagerung_geplant_tmp == "Ja":
                torf_lager_opts = ["Miete / BigBag auf befestigtem Platz (8,50 €/t TM)", "Keine zusätzliche Flächenlagerung"]
                lagerung_art_tmp = st.selectbox("Welche Lagerungsart möchten Sie wählen?", torf_lager_opts, key="torf_lagerung_art")

        elif bewirtschaftung == "Paludi-PV":
            st.info(
                f"Standort-Solarertrag ({bundesland}): {PV_STROM_MWH_HA.get(bundesland, 450.0):,.1f} MWh/ha/a "
                f"bei {PV_STROM_PREIS_EUR_MWH:,.2f} €/MWh → {pv_strom_erloes_ha(bundesland):,.2f} €/ha/a Stromerlös."
            )
            pv_unternutzung_opts = paludi_pv_unternutzung_fuer_moortyp(moor_typ)
            verwertung_tmp = st.selectbox(
                "Welche landwirtschaftliche Nutzung unter den PV-Anlagen soll erfolgen?",
                pv_unternutzung_opts,
                key=f"sel_pv_unternutzung_{moor_typ}",
            )
            folge_tmp = verwertung_tmp
            if verwertung_tmp == "Torfmoos":
                st.markdown("---")
                st.subheader("Transport / Lieferung & Lagerung (Paludi-PV mit Torfmoos)")
                transport_gewuenscht_tmp = best_radio(
                    "Möchten Sie die Ware liefern / transportieren?",
                    ["Nein", "Ja"],
                    key="pv_torf_transport_gewuenscht",
                    aktiv=True,
                    p=palette,
                    beste_opts=["Nein"],
                )
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = st.radio("Wissen Sie, wie weit geliefert / transportiert werden soll?", ["Ja", "Nein"], key="pv_torf_transport_bekannt")
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox(
                            "Liefer- / Transportentfernung (km):",
                            [5.0, 10.0, 20.0, 30.0, 50.0],
                            index=2,
                            format_func=lambda x: f"{x:g} km",
                            key="pv_torf_transport_km",
                        )
                lagerung_geplant_tmp = best_radio(
                    "Möchten Sie lagern?",
                    ["Nein", "Ja"],
                    key="pv_torf_lagerung_geplant",
                    aktiv=True,
                    p=palette,
                    beste_opts=["Nein"],
                )
                if lagerung_geplant_tmp == "Ja":
                    lagerung_art_tmp = st.selectbox(
                        "Welche Lagerungsart möchten Sie wählen?",
                        ["Miete / BigBag auf befestigtem Platz (8,50 €/t TM)", "Keine zusätzliche Flächenlagerung"],
                        key="pv_torf_lagerung_art",
                    )
            elif verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl(
                    "pv_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, palette, moor_typ=moor_typ, aktiv=True
                )
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
            elif verwertung_tmp == "Nasswiese":
                pv_nw_eintraege = nasswiese_pfade_fuer_moortyp("Landwirtschaftliche Nutzung", moor_typ)
                folge_tmp = st.selectbox(
                    "Welche Nasswiesen-Nutzung unter PV soll erfolgen?",
                    [e[0] for e in pv_nw_eintraege],
                    key=f"pv_nw_folge_{moor_typ}",
                )

        elif bewirtschaftung == "Nasswiese":
            nw_kategorien = ["Tierhaltung", "Landwirtschaftliche Nutzung", "Stoffliche und industrielle Verwertung", "Energetische Verwertung"]
            beste_nw_kat, _ = beste_option_ermitteln(
                nw_kategorien,
                lambda opt: max_netto_fuer_nasswiese_teilbaum(flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung=opt, moor_typ=moor_typ),
            )
            verwertung_tmp = opt_selectbox(
                "Welche Nutzung auf der Nasswiese streben Sie an?",
                nw_kategorien,
                key=f"sel_verwertung_nasswiese_{moor_typ}",
                aktiv=True,
                p=palette,
                beste_opt=beste_nw_kat,
            )
            if verwertung_tmp == "Tierhaltung":
                th_res = render_tierhaltung_auswahl(
                    "nasswiese_th", flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, palette, moor_typ=moor_typ, aktiv=True
                )
                tier_vermarktung_art_tmp = th_res["einstieg_art"]
                tier_art_tmp = th_res["tier_art"]
                tier_mit_vns_tmp = th_res["mit_vertragsnaturschutz"]
                tier_haltung_tmp = th_res["haltung_system"]
                tier_produktionsziel_tmp = th_res["produktionsziel"]
                folge_tmp = th_res["folge"]
            elif verwertung_tmp == "Landwirtschaftliche Nutzung":
                nw_lw_eintraege = nasswiese_pfade_fuer_moortyp("Landwirtschaftliche Nutzung", moor_typ)
                nw_lw_opts = [e[0] for e in nw_lw_eintraege]
                beste_nw_lw, _ = beste_option_ermitteln(
                    nw_lw_opts,
                    lambda opt: max_netto_fuer_nasswiese_teilbaum(
                        flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung="Landwirtschaftliche Nutzung", folge=opt, moor_typ=moor_typ
                    ),
                )
                folge_tmp = opt_selectbox(
                    "Welche landwirtschaftliche Nutzung soll erfolgen?",
                    nw_lw_opts,
                    key=f"nasswiese_landwirtschaft_{moor_typ}",
                    aktiv=True,
                    p=palette,
                    beste_opt=beste_nw_lw,
                )
            elif verwertung_tmp == "Stoffliche und industrielle Verwertung":
                nw_st_eintraege = nasswiese_pfade_fuer_moortyp("Stoffliche und industrielle Verwertung", moor_typ)
                nw_st_opts = [e[0] for e in nw_st_eintraege]
                beste_nw_st, _ = beste_option_ermitteln(
                    nw_st_opts,
                    lambda opt: max_netto_fuer_nasswiese_teilbaum(
                        flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung="Stoffliche und industrielle Verwertung", folge=opt, moor_typ=moor_typ
                    ),
                )
                folge_tmp = opt_selectbox(
                    "Welche stoffliche und industrielle Verwertung soll erfolgen?",
                    nw_st_opts,
                    key=f"nasswiese_stofflich_{moor_typ}",
                    aktiv=True,
                    p=palette,
                    beste_opt=beste_nw_st,
                )
            elif verwertung_tmp == "Energetische Verwertung":
                nw_en_eintraege = nasswiese_pfade_fuer_moortyp("Energetische Verwertung", moor_typ)
                nw_en_opts = []
                for e in nw_en_eintraege:
                    if e[0] not in nw_en_opts:
                        nw_en_opts.append(e[0])
                beste_nw_en, _ = beste_option_ermitteln(
                    nw_en_opts,
                    lambda opt: max_netto_fuer_nasswiese_teilbaum(
                        flaechen_groesse, bisherige_ertraege_pro_ha, kaufkosten_gesamt, verwertung="Energetische Verwertung", folge=opt, moor_typ=moor_typ
                    ),
                )
                folge_tmp = opt_selectbox(
                    "Welche energetische Verwertung soll erfolgen?",
                    nw_en_opts,
                    key=f"nasswiese_energetisch_{moor_typ}",
                    aktiv=True,
                    p=palette,
                    beste_opt=beste_nw_en,
                )
                if folge_tmp == "Direkte Verbrennung":
                    unter_folge_tmp = best_radio(
                        "In welcher Form erfolgt die direkte Verbrennung?",
                        ["Häckselgut", "Ballen"],
                        key="nasswiese_direkt_verbrennung_form",
                        aktiv=True,
                        p=palette,
                        beste_opts=["Ballen"],
                    )
            if verwertung_tmp != "Tierhaltung":
                st.markdown("---")
                st.subheader("Transport & Lagerung (Nasswiese)")
                transport_gewuenscht_tmp = best_radio(
                    "Möchten Sie die Biomasse / das Produkt transportieren?",
                    ["Nein", "Ja"],
                    key="nasswiese_transport_gewuenscht",
                    aktiv=True,
                    p=palette,
                    beste_opts=["Nein"],
                )
                if transport_gewuenscht_tmp == "Ja":
                    transport_bekannt_tmp = st.radio("Wissen Sie, wie weit transportiert werden soll?", ["Ja", "Nein"], key="nasswiese_transport_bekannt")
                    if transport_bekannt_tmp == "Ja":
                        transport_km_tmp = st.selectbox(
                            "Transportentfernung (km):",
                            [5.0, 10.0, 20.0, 30.0, 50.0],
                            index=2,
                            format_func=lambda x: f"{x:g} km",
                            key="nasswiese_transport_km",
                        )
                lagerung_geplant_tmp = best_radio(
                    "Möchten Sie lagern?",
                    ["Nein", "Ja"],
                    key="nasswiese_lagerung_geplant",
                    aktiv=True,
                    p=palette,
                    beste_opts=["Nein"],
                )
                if lagerung_geplant_tmp == "Ja":
                    lagerung_art_tmp = st.selectbox(
                        "Wo möchten Sie lagern?",
                        nasswiese_lager_optionen(verwertung_tmp, folge_tmp, unter_folge_tmp),
                        key="nasswiese_lagerung_art",
                    )

        st.session_state.moor_verwertung_val = verwertung_tmp
        st.session_state.moor_folge_val = folge_tmp
        st.session_state.moor_unter_folge_val = unter_folge_tmp
        st.session_state.moor_tier_art_val = tier_art_tmp
        st.session_state.moor_tier_vermarktung_art_val = tier_vermarktung_art_tmp
        st.session_state.moor_tier_haltung_val = tier_haltung_tmp
        st.session_state.moor_tier_produktionsziel_val = tier_produktionsziel_tmp
        st.session_state.moor_tier_mit_vns_val = tier_mit_vns_tmp
        st.session_state.moor_transport_gewuenscht_val = transport_gewuenscht_tmp
        st.session_state.moor_transport_bekannt_val = transport_bekannt_tmp
        st.session_state.moor_transport_km_val = transport_km_tmp
        st.session_state.moor_lagerung_geplant_val = lagerung_geplant_tmp
        st.session_state.moor_lagerung_art_val = lagerung_art_tmp

        verwertung, folge_auswahl, unter_folge_auswahl = verwertung_tmp, folge_tmp, unter_folge_tmp
        tier_art, tier_vermarktung_art, tier_haltungssystem = tier_art_tmp, tier_vermarktung_art_tmp, tier_haltung_tmp
        tier_produktionsziel, tier_mit_vns = tier_produktionsziel_tmp, tier_mit_vns_tmp
        transport_gewuenscht, transport_bekannt, transport_km = transport_gewuenscht_tmp, transport_bekannt_tmp, transport_km_tmp
        lagerung_geplant, lagerung_art = lagerung_geplant_tmp, lagerung_art_tmp

    moor_basis_co2 = {"Hochmoor": 28.0, "Niedermoor": 24.0, "Weiß ich nicht": 26.0}[moor_typ]
    vorher_aufschlag = 1.15 if vorher_nutzung == "Ackerland" else 1.0
    wasserstand_faktor = berechne_wasserstand_co2_faktor(wasserstand_cm)
    co2_minderung_moor = flaechen_groesse * moor_basis_co2 * vorher_aufschlag * wasserstand_faktor
    kauf_annuitaet_jahr = kaufkosten_gesamt / 50.0

    foerder_daten = berechne_foerderung_wiedervernaesste_boeden(
        flaechen_groesse=flaechen_groesse,
        bundesland=bundesland,
        wasserstand_cm=wasserstand_cm,
        bewirtschaftung=bewirtschaftung,
        vorher_nutzung=vorher_nutzung,
        verwertung=verwertung,
        tier_art=tier_art,
        tier_mit_vns=tier_mit_vns,
        umtrieb_art=unter_folge_auswahl if bewirtschaftung == "Schwarzerle" else None,
    )
    foerderung_gesamt_jahr = foerder_daten["foerderung_gesamt"]

    if bewirtschaftung == "Konventionelles Grünland / Acker":
        kosten_bauer_jahr = flaechen_groesse * 450.0 + kauf_annuitaet_jahr
        markterloes_moor_jahr = flaechen_groesse * bisherige_ertraege_pro_ha

    elif (
        bewirtschaftung == "Tierhaltung"
        or (bewirtschaftung == "Nasswiese" and verwertung == "Tierhaltung")
        or (bewirtschaftung == "Paludi-PV" and verwertung == "Tierhaltung")
    ):
        tier_daten = berechne_tierhaltung_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            tier_art,
            tier_vermarktung_art,
            tier_haltungssystem,
            tier_produktionsziel,
            kaufkosten_gesamt,
            tier_mit_vns,
            moor_typ=moor_typ,
        )
        pv_zusatz_kosten = flaechen_groesse * PV_JAHRESKOSTEN_HA if bewirtschaftung == "Paludi-PV" else 0.0
        pv_zusatz_erloes = flaechen_groesse * pv_strom_erloes_ha(bundesland) if bewirtschaftung == "Paludi-PV" else 0.0
        kosten_bauer_jahr = flaechen_groesse * (tier_daten["bereitstellung"] + tier_daten["tier_kosten"]) + kauf_annuitaet_jahr + pv_zusatz_kosten
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + tier_daten["erloes_ha"]) + pv_zusatz_erloes

    elif bewirtschaftung == "Schwarzerle":
        se_d = berechne_schwarzerle_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            etablierungs_art,
            unter_folge_auswahl or "Langumtrieb",
            folge_auswahl or "Mit Stammholz",
            kaufkosten_gesamt,
            moor_typ=moor_typ,
        )
        kosten_bauer_jahr = flaechen_groesse * (se_d["etablierung"] + se_d["eingriff"] + se_d["ernte"] + se_d["laufend"]) + kauf_annuitaet_jahr
        markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + se_d["erloes_ha"])

    elif bewirtschaftung in ["Rohrglanzgras", "Schilf", "Rohrkolben"]:
        parts = (unter_folge_auswahl or "Sommermahd||Häckselgut||Energetische Verwertung||Biogasproduktion||").split("||")
        m_p = parts[0] if len(parts) > 0 and parts[0] else "Sommermahd"
        ef_p = parts[1] if len(parts) > 1 and parts[1] else "Häckselgut"
        v_p = parts[2] if len(parts) > 2 and parts[2] else None
        f_p = parts[3] if len(parts) > 3 and parts[3] else None
        bw_p = parts[4] if len(parts) > 4 and parts[4] else None

        if bewirtschaftung == "Rohrglanzgras":
            rg_d = berechne_rohrglanzgras_kosten_und_erloes(
                flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, m_p, ef_p, v_p, f_p, bw_p,
                transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ,
            )
            k_ha = rg_d["etablierung"] + rg_d["laufend"] + rg_d["ernte"] + rg_d["endprodukt"] + rg_d["transport"] + rg_d["lager"]
            kosten_bauer_jahr = flaechen_groesse * k_ha + kauf_annuitaet_jahr
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + rg_d["erloes_ha"])
        elif bewirtschaftung == "Schilf":
            netto_ohne_gap = berechne_schilf_netto_pro_ha(
                flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, etablierungs_detail, m_p, ef_p, v_p, f_p, bw_p,
                None, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ,
            )
            erloes_basis_schilf = 1050.0 * (HOCHMOOR_BIOMASSE_ERTRAGSFAKTOR if moor_typ == "Hochmoor" else 1.0)
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + erloes_basis_schilf)
            kosten_bauer_jahr = max(0.0, markterloes_moor_jahr - netto_ohne_gap)
        else:
            rk_d = berechne_rohrkolben_kosten_und_erloes(
                flaechen_groesse, bisherige_ertraege_pro_ha, etablierungs_art, m_p, ef_p, v_p, f_p, bw_p,
                transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ,
            )
            k_ha = rk_d["etablierung"] + rk_d["laufend"] + rk_d["ernte"] + rk_d["endprodukt"] + rk_d["transport"] + rk_d["lager"]
            kosten_bauer_jahr = flaechen_groesse * k_ha + kauf_annuitaet_jahr
            markterloes_moor_jahr = flaechen_groesse * (bisherige_ertraege_pro_ha + rk_d["erloes_ha"])

    elif bewirtschaftung == "Seggen":
        s_daten = berechne_seggen_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            etablierungs_art,
            folge_auswahl,
            transport_gewuenscht,
            transport_bekannt,
            transport_km,
            lagerung_geplant,
            lagerung_art,
            kaufkosten_gesamt,
            moor_typ=moor_typ,
        )
        kosten_bauer_jahr = s_daten["kosten_bauer_ha"] * flaechen_groesse
        markterloes_moor_jahr = (bisherige_ertraege_pro_ha + s_daten["erloes_ha"]) * flaechen_groesse

    elif bewirtschaftung == "Torfmoos" or (bewirtschaftung == "Paludi-PV" and verwertung == "Torfmoos"):
        tm_daten = berechne_torfmoos_kosten_und_erloes(
            flaechen_groesse,
            bisherige_ertraege_pro_ha,
            torfmoos_standort,
            verwertung,
            torfmoos_sonnentau,
            transport_gewuenscht,
            transport_bekannt,
            transport_km,
            lagerung_geplant,
            lagerung_art,
            kaufkosten_gesamt,
        )
        pv_zusatz_kosten = flaechen_groesse * PV_JAHRESKOSTEN_HA if bewirtschaftung == "Paludi-PV" else 0.0
        pv_zusatz_erloes = flaechen_groesse * pv_strom_erloes_ha(bundesland) if bewirtschaftung == "Paludi-PV" else 0.0
        kosten_bauer_jahr = tm_daten["kosten_bauer_ha"] * flaechen_groesse + pv_zusatz_kosten
        markterloes_moor_jahr = (bisherige_ertraege_pro_ha + tm_daten["erloes_ha"]) * flaechen_groesse + pv_zusatz_erloes

    elif bewirtschaftung == "Paludi-PV" and verwertung == "Nasswiese":
        nw_d = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, "Landwirtschaftliche Nutzung", folge_auswahl, None,
            transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ,
        )
        kosten_bauer_jahr = nw_d["kosten_bauer_ha"] * flaechen_groesse + flaechen_groesse * PV_JAHRESKOSTEN_HA
        markterloes_moor_jahr = (bisherige_ertraege_pro_ha + nw_d["erloes_ha"]) * flaechen_groesse + flaechen_groesse * pv_strom_erloes_ha(bundesland)

    elif bewirtschaftung == "Paludi-PV":
        kosten_bauer_jahr = flaechen_groesse * PV_JAHRESKOSTEN_HA + kauf_annuitaet_jahr
        markterloes_moor_jahr = flaechen_groesse * pv_strom_erloes_ha(bundesland)

    else:
        nw_d = berechne_nasswiese_biomasse_kosten_und_erloes(
            flaechen_groesse, bisherige_ertraege_pro_ha, verwertung, folge_auswahl, unter_folge_auswahl,
            transport_gewuenscht, transport_bekannt, transport_km, lagerung_geplant, lagerung_art, kaufkosten_gesamt, moor_typ=moor_typ,
        )
        kosten_bauer_jahr = nw_d["kosten_bauer_ha"] * flaechen_groesse
        markterloes_moor_jahr = (bisherige_ertraege_pro_ha + nw_d["erloes_ha"]) * flaechen_groesse

    erloes_bauer_jahr = markterloes_moor_jahr + foerderung_gesamt_jahr
    netto_ertrag_bauer_jahr = erloes_bauer_jahr - kosten_bauer_jahr
    gesparte_co2_kosten_jahr = co2_minderung_moor * co2_schadenskosten_satz
    netto_volkswirtschaft_jahr = netto_ertrag_bauer_jahr + gesparte_co2_kosten_jahr
    abatement_kosten_pro_t_moor = (
        max(0.0, kosten_bauer_jahr - markterloes_moor_jahr) / co2_minderung_moor if co2_minderung_moor > 0 else 0.0
    )

    if st.session_state.moor_step == 2:
        st.markdown("---")
        st.subheader("Förderung wiedervernässter Böden (GAP Säule 1 & Säule 2)")
        f_col1, f_col2, f_col3 = st.columns(3)
        f_col1.metric("EU-Agrarförderung Säule 1", f"{foerder_daten['saeule1_gesamt']:,.2f} €/a")
        f_col2.metric("Moor-Förderung Säule 2 (Land & Ausgleich)", f"{foerder_daten['saeule2_gesamt']:,.2f} €/a")
        f_col3.metric(
            "Förderung gesamt",
            f"{foerderung_gesamt_jahr:,.2f} €/a",
            delta=f"{foerder_daten['foerderung_pro_ha']:,.2f} €/ha/a",
        )
        with st.expander("Förderbausteine im Detail anzeigen"):
            for d_zeile in foerder_daten["details"]:
                st.write(f"• {d_zeile}")

        st.markdown("---")
        st.subheader("Ergebnisse – Moor-Wiedervernässung")
        m1, m2, m3 = st.columns(3)
        m1.metric("CO₂-Minderung Moor", f"{co2_minderung_moor:,.1f} t CO₂/a")
        m2.metric("Kosten (Bauer / Fläche)", f"{kosten_bauer_jahr:,.2f} €/a")
        m3.metric("Erlöse inkl. Förderung (Bauer)", f"{erloes_bauer_jahr:,.2f} €/a")

        m4, m5, m6 = st.columns(3)
        m4.metric("Netto-Ergebnis (Bauer)", f"{netto_ertrag_bauer_jahr:,.2f} €/a")
        m5.metric("Netto-Ergebnis (Volkswirtschaft)", f"{netto_volkswirtschaft_jahr:,.2f} €/a")
        m6.metric("CO₂-Vermeidungskosten", f"{abatement_kosten_pro_t_moor:,.2f} €/t CO₂")

with tab2:
    st.header("BECCS (Bioenergy with Carbon Capture and Storage)")
    col_beccs_l, col_beccs_r = st.columns([1.6, 1.0])
    with col_beccs_r:
        render_hover_bild("beccs_anlage", "BECCS-Prozesskette", "Biomassebereitstellung, Abscheidung & Speicherung")
    with col_beccs_l:
        st.subheader("Anlagen- & Prozessparameter")
        beccs_biomasse_t = st.number_input("Eingesetzte Biomasse (t Trockenmasse / Jahr):", min_value=100.0, value=50000.0, step=1000.0, key="beccs_biomasse_t")
        beccs_co2_faktor = st.number_input("Spezifische CO₂-Abscheidung (t CO₂ / t Biomasse):", min_value=0.1, value=1.45, step=0.05, key="beccs_co2_faktor")
        beccs_capex_annuitaet = st.number_input("Kapitalkosten / Annuität der Anlage (€ / Jahr):", min_value=0.0, value=4200000.0, step=100000.0, key="beccs_capex")
        beccs_opex_jahr = st.number_input("Laufende Betriebs- & Biomassekosten (€ / Jahr):", min_value=0.0, value=6800000.0, step=100000.0, key="beccs_opex")
        beccs_transport_speicherung_pro_t = st.number_input("CO₂-Transport & geologische Speicherung (€ / t CO₂):", min_value=0.0, value=28.0, step=1.0, key="beccs_t_s")
        beccs_strom_waerme_erloes_pro_t = st.number_input("Energie- / Zertifikatserlöse (€ / t CO₂):", min_value=0.0, value=35.0, step=1.0, key="beccs_erloes")
        beccs_co2_schaden_satz = st.number_input("Gesellschaftlicher CO₂-Wert (€ / t CO₂):", min_value=0.0, value=float(co2_schadenskosten_satz), step=10.0, key="beccs_co2_schaden")

    beccs_co2_entfernt_jahr = beccs_biomasse_t * beccs_co2_faktor
    beccs_kosten_gesamt_jahr = beccs_capex_annuitaet + beccs_opex_jahr + (beccs_co2_entfernt_jahr * beccs_transport_speicherung_pro_t)
    beccs_erloese_gesamt_jahr = beccs_co2_entfernt_jahr * beccs_strom_waerme_erloes_pro_t
    beccs_netto_betreiber_jahr = beccs_erloese_gesamt_jahr - beccs_kosten_gesamt_jahr
    beccs_abatement_pro_t = max(0.0, beccs_kosten_gesamt_jahr - beccs_erloese_gesamt_jahr) / beccs_co2_entfernt_jahr if beccs_co2_entfernt_jahr > 0 else 0.0
    beccs_netto_volkswirtschaft_jahr = beccs_netto_betreiber_jahr + (beccs_co2_entfernt_jahr * beccs_co2_schaden_satz)

    st.markdown("---")
    st.subheader("Ergebnisse – BECCS")
    b1, b2, b3 = st.columns(3)
    b1.metric("CO₂-Entfernung (CDR)", f"{beccs_co2_entfernt_jahr:,.1f} t CO₂/a")
    b2.metric("Gesamtkosten BECCS", f"{beccs_kosten_gesamt_jahr:,.2f} €/a")
    b3.metric("Erlöse BECCS", f"{beccs_erloese_gesamt_jahr:,.2f} €/a")

    b4, b5, b6 = st.columns(3)
    b4.metric("Netto-Ergebnis (Betreiber)", f"{beccs_netto_betreiber_jahr:,.2f} €/a")
    b5.metric("Netto-Ergebnis (Volkswirtschaft)", f"{beccs_netto_volkswirtschaft_jahr:,.2f} €/a")
    b6.metric("CO₂-Vermeidungskosten", f"{beccs_abatement_pro_t:,.2f} €/t CO₂")

with tab3:
    st.header("Vergleich Moor-Wiedervernässung vs. BECCS")
    st.dataframe(
        [
            {
                "Pfad": f"Moor ({bewirtschaftung}, {flaechen_groesse:.1f} ha)",
                "CO₂-Wirkung (t CO₂/a)": round(co2_minderung_moor, 1),
                "Kosten (€/a)": round(kosten_bauer_jahr, 2),
                "Erlöse inkl. Förderung (€/a)": round(erloes_bauer_jahr, 2),
                "Netto Betrieb / Bauer (€/a)": round(netto_ertrag_bauer_jahr, 2),
                "Netto Volkswirtschaft (€/a)": round(netto_volkswirtschaft_jahr, 2),
                "Vermeidungskosten (€/t CO₂)": round(abatement_kosten_pro_t_moor, 2),
            },
            {
                "Pfad": "BECCS-Anlage",
                "CO₂-Wirkung (t CO₂/a)": round(beccs_co2_entfernt_jahr, 1),
                "Kosten (€/a)": round(beccs_kosten_gesamt_jahr, 2),
                "Erlöse (€/a)": round(beccs_erloese_gesamt_jahr, 2),
                "Netto Betrieb / Bauer (€/a)": round(beccs_netto_betreiber_jahr, 2),
                "Netto Volkswirtschaft (€/a)": round(beccs_netto_volkswirtschaft_jahr, 2),
                "Vermeidungskosten (€/t CO₂)": round(beccs_abatement_pro_t, 2),
            },
        ],
        use_container_width=True,
    )
