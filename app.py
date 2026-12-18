import html
import json
import os
import re
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from groq import Groq

# ------------------------------------------------------------
# PantryPal | Zero-Waste Kitchen
# ------------------------------------------------------------
st.set_page_config(
    page_title="PantryPal | Zero-Waste Kitchen",
    page_icon=":material/eco:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- State ----------
DEFAULTS = {
    "recipes": [],
    "selected_recipe": 0,
    "cooked_count": 0,
    "estimated_kg_saved": 0.0,
    "estimated_money_saved": 0.0,
    "cooked_log": [],
    "last_inputs": {},
    "saved_recipe_names": [],
    "ai_extras": {},
    "dark_mode": False,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

COMMON_INGREDIENTS = [
    "Chicken", "Eggs", "Rice", "Potatoes", "Onions", "Tomatoes",
    "Spinach", "Carrots", "Bread", "Milk", "Yogurt", "Lentils",
    "Chickpeas", "Pasta", "Bell peppers", "Cucumber", "Garlic",
    "Ginger", "Cheese", "Cabbage", "Peas", "Cauliflower",
]

# ---------- Themes ----------
LIGHT = dict(
    ink="#19352c", muted="#6d8178", green="#236b4e", green_dark="#174b38",
    bg1="#fbfaf5", bg2="#f7faf6", glow="rgba(217,237,155,.24)",
    surface="#ffffff", soft="rgba(255,255,255,.88)", line="#e4ebe4",
    sidebar="#f0f6ef", header="rgba(251,250,245,.82)",
    tag_bg="#edf5e9", tag_ink="#326344",
    warn_bg="#fff6e8", warn_line="#f4dfb9", warn_ink="#76552a",
    ok_bg="#edf7ed", ok_line="#d5e9d5", ok_ink="#2c6342",
    err_bg="#fff1f2", err_line="#f3c9ce", err_ink="#9e303b",
    info_bg="#edf5ff", info_line="#cfe0f7", info_ink="#244fb4",
    primary="#236b4e", primary_hover="#174b38", accent="#75a879",
    brand_bg="#dceecf", brand_ink="#174b38", need="#b36a28", have="#2d7953",
    hero="linear-gradient(120deg,#174b38 0%,#236b4e 58%,#4e8a61 100%)",
)
DARK = dict(
    ink="#e4eee7", muted="#9db3a6", green="#5fbf8f", green_dark="#bfe8d0",
    bg1="#0e1813", bg2="#111f18", glow="rgba(95,191,143,.10)",
    surface="#16251d", soft="rgba(22,37,29,.92)", line="#294237",
    sidebar="#0b130f", header="rgba(14,24,19,.85)",
    tag_bg="#1f3a2e", tag_ink="#b7e3c9",
    warn_bg="#2c2515", warn_line="#574722", warn_ink="#f0d9a8",
    ok_bg="#142e20", ok_line="#25503a", ok_ink="#a9e2c0",
    err_bg="#2e1719", err_line="#5a2a2f", err_ink="#f2b8bd",
    info_bg="#14233a", info_line="#2a4468", info_ink="#b5cdf2",
    primary="#2a8c62", primary_hover="#34a174", accent="#5fbf8f",
    brand_bg="#1f3a2e", brand_ink="#bfe8d0", need="#f0a263", have="#6fcf9f",
    hero="linear-gradient(120deg,#0f2f23 0%,#17533b 58%,#2c7452 100%)",
)
THEME = DARK if st.session_state.dark_mode else LIGHT

# ---------- Icons (Lucide-style line icons, drawn as inline SVG) ----------
ICONS = {
    "sprout": '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "chef": '<path d="M17 21a1 1 0 0 0 1-1v-5.35c0-.457.316-.844.727-1.041a4 4 0 0 0-2.134-7.589 5 5 0 0 0-9.186 0 4 4 0 0 0-2.134 7.588c.411.198.727.585.727 1.041V20a1 1 0 0 0 1 1Z"/><path d="M6 17h12"/>',
    "bulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "hourglass": '<path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414A2 2 0 0 0 7 17.828V22"/><path d="M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "plus": '<path d="M5 12h14"/><path d="M12 5v14"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
}


def icon(name, size=18, color="currentColor", stroke=2):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke}" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'style="flex:none;vertical-align:-0.2em" aria-hidden="true">{ICONS[name]}</svg>'
    )


def esc(value):
    return html.escape(str(value), quote=True)


# ---------- Design system ----------
def inject_css(theme):
    root_vars = "".join(f"--{k.replace('_', '-')}:{v};" for k, v in theme.items())
    scheme = "dark" if theme is DARK else "light"
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
        :root {{ {root_vars} color-scheme: {scheme}; }}
        """
        + """
        html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
        .stApp {
            color: var(--ink);
            background:
              radial-gradient(circle at 92% 3%, var(--glow), transparent 22rem),
              linear-gradient(180deg, var(--bg1) 0%, var(--bg2) 100%);
        }
        [data-testid="stHeader"] { background: var(--header); }
        [data-testid="stToolbar"], [data-testid="stHeader"] svg { color: var(--ink); }
        [data-testid="stSidebar"] { background: var(--sidebar); border-right: 1px solid var(--line); }
        [data-testid="stSidebar"] > div { padding-top: 1.5rem; }
        .block-container {
            max-width: 1240px; padding-top: 2rem; padding-bottom: 4rem;
            padding-left: clamp(1rem, 4vw, 3rem); padding-right: clamp(1rem, 4vw, 3rem);
        }

        /* Text colours for native Streamlit elements (needed for dark mode) */
        .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp [data-testid="stWidgetLabel"] * { color: var(--ink); }
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] p { color: var(--muted); }
        .stApp hr { border-color: var(--line) !important; }
        h1, h2, h3 { font-family: 'Manrope', sans-serif !important; }
        h1 { letter-spacing: -1.5px; }

        /* Brand */
        .brand-lockup {
            display:flex; align-items:center; gap:.65rem;
            font-family:'Manrope',sans-serif; font-size:1.25rem; font-weight:800;
            color:var(--green-dark); margin-bottom:1.4rem;
        }
        .brand-mark {
            width:42px; height:42px; border-radius:14px; background:var(--brand-bg);
            color:var(--brand-ink); display:flex; align-items:center; justify-content:center;
        }
        .brand-sub { display:block; font-size:.68rem; color:var(--muted); font-weight:600; letter-spacing:.04em; }
        .theme-label { display:flex; align-items:center; gap:.45rem; color:var(--muted); font-size:.8rem; font-weight:600; margin-bottom:-.35rem; }

        /* Hero */
        .hero {
            position:relative; overflow:hidden; background:var(--hero);
            border-radius:28px; padding:2.4rem 2.5rem;
            box-shadow:0 18px 45px rgba(0,0,0,.14); margin-bottom:1.5rem;
        }
        .hero-art { position:absolute; right:7%; top:12%; color:#fff; opacity:.14; transform:rotate(-14deg); }
        .eyebrow {
            display:inline-flex; gap:.45rem; align-items:center;
            padding:.38rem .72rem; border-radius:99px;
            background:rgba(255,255,255,.14); color:#e6f4df;
            font-size:.76rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
        }
        .stApp .hero h1 { color:#fff; font-size:clamp(2.2rem,5vw,3.7rem); line-height:1.08; margin:.85rem 0 .7rem; }
        .stApp .hero p { color:#e1eee3; font-size:1.05rem; max-width:620px; margin:0; line-height:1.65; }
        .hero-note { margin-top:1.2rem; color:#d9ed9b; font-size:.88rem; font-weight:600; }

        /* Sections */
        .section-kicker { color:var(--muted); text-transform:uppercase; letter-spacing:.12em; font-size:.72rem; font-weight:800; margin-bottom:.35rem; }
        .section-heading { font-family:'Manrope',sans-serif; font-size:1.55rem; font-weight:800; margin:0 0 .35rem; color:var(--ink); }
        .section-sub { color:var(--muted); margin-bottom:1rem; font-size:.93rem; }

        /* Cards */
        .metric {
            background:var(--surface); border:1px solid var(--line); border-radius:18px;
            padding:1rem 1.1rem; min-height:112px; margin-bottom:.6rem;
        }
        .metric-head { display:flex; align-items:center; gap:.5rem; color:var(--muted); }
        .metric-label { color:var(--muted); font-size:.8rem; font-weight:600; }
        .metric-value { color:var(--green-dark); font-family:'Manrope',sans-serif; font-size:1.85rem; font-weight:800; margin-top:.25rem; }
        .metric-foot { color:var(--muted); font-size:.74rem; margin-top:.1rem; }
        .recipe-top {
            display:flex; justify-content:space-between; align-items:center; gap:1rem;
            border-bottom:1px solid var(--line); padding-bottom:.85rem; margin-bottom:.9rem;
        }
        .recipe-title { font-family:'Manrope',sans-serif; font-size:1.2rem; font-weight:800; color:var(--ink); }
        .recipe-desc { color:var(--muted); font-size:.88rem; margin-top:.2rem; }
        .stat { display:flex; align-items:center; gap:.65rem; color:var(--green); }
        .stat-value { font-weight:700; color:var(--ink); font-size:.95rem; }
        .stat-label { color:var(--muted); font-size:.76rem; }
        .sub-heading { display:flex; align-items:center; gap:.5rem; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.1rem; color:var(--ink); margin:.6rem 0 .5rem; }
        .sub-heading svg { color:var(--green); }
        .tag {
            display:inline-flex; align-items:center; gap:.3rem; background:var(--tag-bg); color:var(--tag-ink);
            border-radius:99px; padding:.28rem .62rem; font-size:.74rem; font-weight:700; margin:.12rem .18rem .12rem 0;
        }
        .row { display:flex; align-items:center; gap:.6rem; padding:.5rem 0; border-bottom:1px solid var(--line); color:var(--ink); }
        .row .qty { color:var(--muted); font-size:.82rem; }
        .row .have { color:var(--have); } .row .need { color:var(--need); }
        .box { width:16px; height:16px; border:1.6px solid var(--muted); border-radius:5px; flex:none; }
        .plan-day { padding:.4rem 0; border-bottom:1px solid var(--line); color:var(--ink); }
        .plan-day small { display:block; color:var(--muted); }
        .step { display:flex; gap:.7rem; margin:.55rem 0; color:var(--ink); line-height:1.55; }
        .step-n {
            flex:none; width:24px; height:24px; border-radius:50%; background:var(--tag-bg); color:var(--tag-ink);
            font-weight:800; font-size:.78rem; display:flex; align-items:center; justify-content:center; margin-top:.05rem;
        }
        .warning, .success-note { display:flex; gap:.65rem; align-items:flex-start; border-radius:14px; padding:.85rem 1rem; }
        .warning { background:var(--warn-bg); border:1px solid var(--warn-line); color:var(--warn-ink); font-size:.88rem; }
        .success-note { background:var(--ok-bg); border:1px solid var(--ok-line); color:var(--ok-ink); font-size:.9rem; align-items:center; }
        .warning b, .success-note b { color:inherit; }
        .footer { text-align:center; color:var(--muted); font-size:.78rem; padding:2rem 0 .5rem; }

        /* Buttons */
        div.stButton > button, div.stDownloadButton > button {
            border-radius:12px; font-weight:700; min-height:2.8rem; transition:all .15s ease;
        }
        div.stButton > button[kind="secondary"], div.stDownloadButton > button {
            background:var(--surface); border:1px solid var(--line); color:var(--ink);
        }
        div.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {
            background:var(--primary); border:1px solid var(--primary); color:#fff;
        }
        div.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
            background:var(--primary-hover); border-color:var(--primary-hover); color:#fff;
        }
        .stApp button[kind="primary"] p, .stApp button[data-testid="stBaseButton-primary"] p { color:#fff; }

        /* Inputs: style the real wrapper elements (found via data-testid / role) */
        .stApp [data-testid="stTextAreaRootElement"],
        .stApp [data-testid="stNumberInputContainer"],
        .stApp [data-testid="stSelectbox"] div[role="group"],
        .stApp [data-testid="stMultiSelect"] div[role="group"] {
            background-color:var(--surface) !important; border-color:var(--line) !important;
            border-radius:11px !important; color:var(--ink) !important;
        }
        .stApp input, .stApp textarea {
            background:transparent !important; color:var(--ink) !important;
            -webkit-text-fill-color:var(--ink) !important; caret-color:var(--ink);
        }
        .stApp ::placeholder { color:var(--muted) !important; opacity:1 !important; -webkit-text-fill-color:var(--muted) !important; }
        .stApp [data-testid="stSelectbox"] div[role="group"] svg, .stApp [data-testid="stMultiSelect"] div[role="group"] svg {
            color:var(--ink) !important; fill:var(--ink) !important;
        }
        .stApp [data-testid="stMultiSelect"] div[role="group"] [data-tag] svg { color:#fff !important; fill:#fff !important; }
        .stApp [data-testid="stTooltipIcon"] svg { color:var(--ink) !important; stroke:var(--ink) !important; opacity:.75; }
        /* Dropdown menus open in a popover outside .stApp */
        [data-testid$="Dropdown"], [data-testid="stSelectboxVirtualDropdown"], div[role="listbox"] {
            background-color:var(--surface) !important; color:var(--ink) !important; border-color:var(--line) !important;
        }
        [role="option"], [role="option"] * { color:var(--ink) !important; }
        [role="option"]:hover, [role="option"][aria-selected="true"] { background-color:var(--tag-bg) !important; }
        [data-testid="stNumberInput"] button { background-color:transparent !important; color:var(--ink) !important; border-color:var(--line) !important; }
        [data-testid="stNumberInput"] button svg { fill:var(--ink); }
        /* Keyed containers replace the default bordered container so the border follows the theme */
        .st-key-kitchen, .st-key-prefs, .st-key-recipe {
            border:1px solid var(--line); background:var(--soft); border-radius:20px; padding:1.1rem 1.2rem;
        }
        div[data-testid="stExpander"] { border:1px solid var(--line); border-radius:14px; background:var(--surface); }
        div[data-testid="stExpander"] summary { background-color:var(--surface) !important; border-radius:14px; }
        div[data-testid="stExpander"] summary:hover { background-color:var(--tag-bg) !important; }
        div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary * { color:var(--ink); }
        /* Built-in alerts (st.success / warning / error / info) follow the theme */
        .stApp [data-testid="stAlertContainer"] { border-radius:14px; border:1px solid var(--line); }
        .stApp [data-testid="stAlertContainer"] *, .stApp [data-testid="stAlertContainer"] p { color:inherit; }
        .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background-color:var(--ok-bg); border-color:var(--ok-line); color:var(--ok-ink); }
        .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background-color:var(--warn-bg); border-color:var(--warn-line); color:var(--warn-ink); }
        .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background-color:var(--err-bg); border-color:var(--err-line); color:var(--err-ink); }
        .stApp [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background-color:var(--info-bg); border-color:var(--info-line); color:var(--info-ink); }
        [data-testid="stElementToolbar"] { background-color:var(--surface) !important; border:1px solid var(--line); }
        [data-testid="stElementToolbar"] button, [data-testid="stElementToolbar"] svg { color:var(--ink) !important; fill:var(--ink); }
        [data-testid="stTable"] table, [data-testid="stTable"] th, [data-testid="stTable"] td {
            background:var(--surface); color:var(--ink); border-color:var(--line);
        }

        /* ---------- Responsive ---------- */
        @media (max-width: 1200px) {
            .block-container { max-width: 100%; padding-left: clamp(.9rem, 3vw, 2.2rem); padding-right: clamp(.9rem, 3vw, 2.2rem); }
        }
        @media (max-width: 992px) {
            .hero { padding: 2rem 1.8rem; border-radius: 24px; }
            .stApp .hero h1 { font-size: clamp(2rem, 6vw, 3rem); }
            .recipe-top { flex-wrap: wrap; }
            .block-container { padding-top: 1.5rem; padding-bottom: 3rem; }
        }
        @media (max-width: 760px) {
            .block-container { padding-top:1rem; padding-left: .9rem; padding-right: .9rem; }
            .hero { padding:1.5rem; border-radius:20px; }
            .hero-art { right:2%; top:8%; transform:scale(.6) rotate(-14deg); }
            .stApp .hero p { font-size:.93rem; max-width:85%; }
            .section-heading { font-size:1.3rem; }
            .metric { min-height:94px; padding:.8rem; }
            .metric-value { font-size:1.5rem; }
            div.stButton > button, div.stDownloadButton > button { width:100%; }
            .recipe-title { font-size: 1.08rem; }
            .recipe-top { flex-direction: column; align-items: flex-start; gap: .5rem; }
            .stat { gap: .5rem; }
            .sub-heading { font-size: 1rem; }
            .st-key-kitchen, .st-key-prefs, .st-key-recipe { padding: .85rem .9rem; border-radius: 16px; }
            .step { gap: .5rem; }
            .tag { font-size: .7rem; padding: .22rem .52rem; }
            .brand-lockup { font-size: 1.1rem; }
            .brand-mark { width: 36px; height: 36px; border-radius: 12px; }
        }
        @media (max-width: 520px) {
            .block-container { padding-top: .75rem; padding-left: .75rem; padding-right: .75rem; }
            .hero { padding: 1.15rem; border-radius: 16px; margin-bottom: 1rem; }
            .hero-art { display: none; }
            .stApp .hero h1 { font-size: clamp(1.65rem, 8vw, 2.2rem); margin: .6rem 0 .5rem; }
            .stApp .hero p { font-size: .86rem; max-width: 100%; line-height: 1.55; }
            .eyebrow { font-size: .66rem; padding: .3rem .56rem; }
            .hero-note { font-size: .8rem; margin-top: .85rem; }
            .section-kicker { font-size: .66rem; }
            .section-heading { font-size: 1.15rem; }
            .section-sub { font-size: .85rem; margin-bottom: .75rem; }
            .metric { min-height: 86px; padding: .7rem .8rem; border-radius: 14px; }
            .metric-value { font-size: 1.3rem; }
            .metric-label { font-size: .74rem; }
            .metric-foot { font-size: .68rem; }
            .sub-heading { font-size: .95rem; }
            .row { gap: .45rem; padding: .42rem 0; font-size: .86rem; }
            .row .qty { font-size: .76rem; }
            .step { font-size: .86rem; margin: .45rem 0; }
            .step-n { width: 20px; height: 20px; font-size: .7rem; }
            .warning, .success-note { padding: .7rem .8rem; font-size: .82rem; border-radius: 12px; }
            .tag { font-size: .66rem; padding: .2rem .46rem; margin: .1rem .14rem .1rem 0; }
            .recipe-title { font-size: 1rem; }
            .recipe-desc { font-size: .82rem; }
            .stat-value { font-size: .88rem; }
            .stat-label { font-size: .7rem; }
            .st-key-kitchen, .st-key-prefs, .st-key-recipe { padding: .7rem .75rem; border-radius: 14px; }
            .footer { font-size: .72rem; padding: 1.5rem 0 .4rem; }
            div.stButton > button, div.stDownloadButton > button { min-height: 2.6rem; font-size: .88rem; }
            [data-testid="stSidebar"] > div { padding-top: 1rem; }
        }
        @media (max-width: 380px) {
            .block-container { padding-left: .6rem; padding-right: .6rem; }
            .hero { padding: .9rem; }
            .stApp .hero h1 { font-size: 1.5rem; }
            .metric-value { font-size: 1.15rem; }
            .section-heading { font-size: 1.05rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_css(THEME)

# ---------- Helpers ----------
def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("GROQ_API_KEY", "")


def parse_json_response(content):
    content = content.strip()
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start, end = content.find("{"), content.rfind("}")
        if start >= 0 and end > start:
            return json.loads(content[start:end + 1])
        raise


def build_prompt(ingredients, use_soon, cuisine, diet, people, budget):
    return f"""
You are PantryPal, a practical home-cooking assistant focused on reducing food waste.
Create realistic, safe, affordable recipes using ingredients people commonly have at home.

Available ingredients: {", ".join(ingredients)}
PRIORITIZE these ingredients because they may spoil soon: {", ".join(use_soon) if use_soon else "No items marked"}
Cuisine preference: {cuisine}
Dietary preference: {diet}
Servings: {people}
Budget mode (prefer low-cost meals): {"ON" if budget else "OFF"}

Return ONLY valid JSON with this exact structure:
{{
  "recipes": [
    {{
      "name": "Recipe name",
      "description": "One sentence description",
      "cuisine": "Cuisine",
      "cook_time": "25 minutes",
      "difficulty": "Easy",
      "servings": {people},
      "uses_soon": ["ingredient"],
      "ingredients": [
        {{"name": "ingredient", "quantity": "amount", "available": true}}
      ],
      "steps": ["Step 1", "Step 2", "Step 3"],
      "estimated_cost_note": "Low-cost / Moderate cost",
      "waste_tip": "One practical tip"
    }}
  ],
  "weekly_plan": [
    {{"day": "Monday", "meal": "Recipe name", "uses": "Ingredients used"}}
  ],
  "storage_tips": [
    "One safe and practical storage tip"
  ],
  "leftover_idea": "A practical idea for leftovers"
}}

Rules:
- Give 3 distinct recipe options.
- Put the most urgent ingredients to use first in the first recipe.
- In ingredients, available must be true only when the item is in the user's available ingredients.
- Shopping list must be derivable from ingredients where available=false.
- Use common kitchen ingredients and sensible combinations.
- Never suggest tasting food to check whether it is safe.
- Never claim spoiled food can be made safe by cooking.
- If an ingredient may be spoiled, tell the user not to use it.
- Keep steps beginner-friendly and specific.
- Weekly plan should have 7 days, with simple meal names.
- Be honest: do not invent exact nutrition or money-saving figures.
"""


def generate_meals(ingredients, use_soon, cuisine, diet, people, budget):
    api_key = get_api_key()
    if not api_key:
        st.error("Groq API key not found. Add GROQ_API_KEY to .streamlit/secrets.toml or Streamlit Cloud Secrets.")
        st.info('Example: GROQ_API_KEY = "your_groq_api_key"')
        return None
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You return accurate, practical cooking suggestions as valid JSON only."},
                {"role": "user", "content": build_prompt(ingredients, use_soon, cuisine, diet, people, budget)},
            ],
            temperature=0.7,
            max_tokens=6000,
            response_format={"type": "json_object"},
        )
        data = parse_json_response(response.choices[0].message.content or "")
        if not isinstance(data.get("recipes"), list) or not data["recipes"]:
            raise ValueError("The AI response did not contain recipes.")
        return data
    except Exception as exc:
        st.error(f"Could not generate meals: {exc}")
        st.caption("Check your internet connection, Groq API key, and model availability, then try again.")
        return None


def safe_list(value):
    return value if isinstance(value, list) else []


def render_metric(label, value, foot, icon_name):
    st.markdown(
        f'<div class="metric"><div class="metric-head">{icon(icon_name, 16)}'
        f'<span class="metric-label">{label}</span></div>'
        f'<div class="metric-value">{value}</div><div class="metric-foot">{foot}</div></div>',
        unsafe_allow_html=True,
    )


def sub_heading(icon_name, text):
    st.markdown(f'<div class="sub-heading">{icon(icon_name, 20)}<span>{text}</span></div>', unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        f'<div class="brand-lockup"><div class="brand-mark">{icon("sprout", 24)}</div>'
        '<div>PantryPal<span class="brand-sub">ZERO-WASTE KITCHEN</span></div></div>',
        unsafe_allow_html=True,
    )
    st.toggle(":material/dark_mode: Dark mode", key="dark_mode", help="Switch between light and dark theme")
    st.markdown("### Your impact")
    render_metric("Meals cooked", st.session_state.cooked_count, "Tracked in this session", "utensils")
    render_metric("Estimated food saved", f'{st.session_state.estimated_kg_saved:.1f} kg', "Illustrative estimate", "leaf")
    render_metric("Estimated money saved", f'PKR {st.session_state.estimated_money_saved:,.0f}', "Illustrative estimate", "wallet")
    st.markdown("---")
    st.caption("Built around SDG 2 · Zero Hunger and SDG 12 · Responsible Consumption")
    st.caption("Your impact tracker resets when this app session ends. A database would be needed for permanent tracking.")

# ---------- Header ----------
st.markdown(
    f"""
    <div class="hero">
      <div class="hero-art">{icon("sprout", 150, stroke=1.2)}</div>
      <span class="eyebrow">{icon("leaf", 14)} Cook smarter · Waste less</span>
      <h1>Good food deserves<br>another chance.</h1>
      <p>Turn what’s already in your kitchen into something delicious. Use up ingredients first, spend less on groceries, and make every meal count.</p>
      <div class="hero-note">A little less waste. A lot more goodness.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Dashboard metrics ----------
m1, m2, m3 = st.columns(3)
with m1:
    render_metric("Meals saved", st.session_state.cooked_count, "Meals you've cooked from PantryPal", "utensils")
with m2:
    render_metric("Food rescued", f'{st.session_state.estimated_kg_saved:.1f} kg', "Estimated, not measured", "leaf")
with m3:
    render_metric("Budget impact", f'PKR {st.session_state.estimated_money_saved:,.0f}', "Estimated savings", "wallet")

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

# ---------- Ingredient form ----------
left, right = st.columns([1.15, 0.85], gap="large")
with left:
    st.markdown('<div class="section-kicker">01 / Your kitchen</div><div class="section-heading">What do you have?</div><div class="section-sub">Add what’s in your fridge, freezer or pantry. We’ll help you use it before it goes to waste.</div>', unsafe_allow_html=True)
    with st.container(key="kitchen"):
        ingredient_text = st.text_area(
            "Your ingredients",
            placeholder="e.g. chicken, spinach, rice, tomatoes, yogurt...",
            height=95,
            help="Separate ingredients with commas or put each on a new line.",
            key="ingredient_text",
            label_visibility="collapsed",
        )
        selected_common = st.multiselect(
            "Or pick common ingredients",
            COMMON_INGREDIENTS,
            placeholder="Choose ingredients...",
            key="common_ingredients",
            select_all=False,
        )
        typed_items = [x.strip() for x in re.split(r"[,\n]", ingredient_text) if x.strip()]
        ingredients = list(dict.fromkeys(typed_items + selected_common))
        if ingredients:
            st.caption(f"{len(ingredients)} ingredient(s) added")
            st.markdown(" ".join([f'<span class="tag">{esc(i)}</span>' for i in ingredients]), unsafe_allow_html=True)
        use_soon = st.multiselect(
            ":material/hourglass_top: Use these soon",
            ingredients,
            placeholder="Select ingredients that may spoil soon",
            help="PantryPal will prioritize these in its first recipe suggestion.",
        )

with right:
    st.markdown('<div class="section-kicker">02 / Your preferences</div><div class="section-heading">Make it your way</div><div class="section-sub">A few details help us find meals that fit your home.</div>', unsafe_allow_html=True)
    with st.container(key="prefs"):
        cuisine = st.selectbox("Cuisine", ["Any", "Desi", "Continental", "Chinese"])
        diet = st.selectbox("Dietary preference", ["No restriction", "Vegetarian", "Vegan", "Halal-friendly", "Gluten-free", "Dairy-free"])
        people = st.number_input("How many people?", min_value=1, max_value=20, value=4, step=1)
        budget = st.toggle("Budget mode · prioritize low-cost meals", value=False)
        st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
        find_clicked = st.button("Find meals for me", type="primary", icon=":material/auto_awesome:", width="stretch")

if find_clicked:
    if not ingredients:
        st.warning("Add at least one ingredient before finding meals.", icon=":material/warning:")
    else:
        with st.spinner("PantryPal is finding delicious ways to use your ingredients..."):
            result = generate_meals(ingredients, use_soon, cuisine, diet, int(people), budget)
        if result:
            st.session_state.recipes = result.get("recipes", [])
            st.session_state.selected_recipe = 0
            st.session_state.ai_extras = {
                "weekly_plan": safe_list(result.get("weekly_plan")),
                "storage_tips": safe_list(result.get("storage_tips")),
                "leftover_idea": result.get("leftover_idea", ""),
            }
            st.session_state.last_inputs = {
                "ingredients": ingredients,
                "use_soon": use_soon,
                "cuisine": cuisine,
                "diet": diet,
                "people": int(people),
            }
            st.success("Your meal ideas are ready!", icon=":material/check_circle:")

# ---------- Recipe results ----------
if st.session_state.recipes:
    st.markdown("---")
    st.markdown('<div class="section-kicker">03 / Your meal inspiration</div><div class="section-heading">Made from what you have</div><div class="section-sub">Choose a recipe to see the full method and exactly what you still need.</div>', unsafe_allow_html=True)
    recipes = st.session_state.recipes
    recipe_names = [r.get("name", f"Recipe {i+1}") for i, r in enumerate(recipes)]
    selected_name = st.radio(
        "Choose a recipe",
        recipe_names,
        index=min(st.session_state.selected_recipe, len(recipe_names) - 1),
        horizontal=True,
        label_visibility="collapsed",
    )
    selected_index = recipe_names.index(selected_name)
    st.session_state.selected_recipe = selected_index
    recipe = recipes[selected_index]

    with st.container(key="recipe"):
        st.markdown(
            f'<div class="recipe-top"><div><div class="recipe-title">{esc(recipe.get("name", "Your recipe"))}</div>'
            f'<div class="recipe-desc">{esc(recipe.get("description", "A practical meal using your kitchen ingredients."))}</div></div>'
            f'<span class="tag">{esc(recipe.get("difficulty", "Easy"))}</span></div>',
            unsafe_allow_html=True,
        )
        a, b, c = st.columns(3)
        for col, icon_name, value, label in (
            (a, "clock", recipe.get("cook_time", "—"), "Cooking time"),
            (b, "users", f"{recipe.get('servings', int(people))} servings", "Portions"),
            (c, "utensils", recipe.get("cuisine", cuisine), "Style"),
        ):
            col.markdown(
                f'<div class="stat">{icon(icon_name, 22)}<div><div class="stat-value">{esc(value)}</div>'
                f'<div class="stat-label">{label}</div></div></div>',
                unsafe_allow_html=True,
            )
        soon_used = safe_list(recipe.get("uses_soon"))
        if soon_used:
            sub_heading("hourglass", "Priority ingredients used")
            st.markdown(" ".join([f'<span class="tag">{icon("hourglass", 12)} {esc(x)}</span>' for x in soon_used]), unsafe_allow_html=True)

        ing_col, steps_col = st.columns([.9, 1.1], gap="large")
        with ing_col:
            sub_heading("utensils", "Ingredients")
            for item in safe_list(recipe.get("ingredients")):
                if isinstance(item, dict):
                    available = item.get("available", False)
                    mark = icon("check", 16, stroke=2.6) if available else icon("plus", 16, stroke=2.6)
                    cls = "have" if available else "need"
                    st.markdown(
                        f'<div class="row"><span class="{cls}">{mark}</span>'
                        f'<span>{esc(item.get("name", "Ingredient"))} <span class="qty">{esc(item.get("quantity", ""))}</span></span></div>',
                        unsafe_allow_html=True,
                    )
            missing = [
                f"{x.get('name', '')} — {x.get('quantity', '')}".strip(" —")
                for x in safe_list(recipe.get("ingredients"))
                if isinstance(x, dict) and not x.get("available", False)
            ]
            sub_heading("cart", "Shopping list")
            if missing:
                for item in missing:
                    st.markdown(f'<div class="row"><span class="box"></span><span>{esc(item)}</span></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="success-note">{icon("check", 18, stroke=2.6)}<span>You already have everything for this recipe. No shopping needed!</span></div>', unsafe_allow_html=True)
            if missing:
                st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
                st.download_button(
                    "Download shopping list",
                    data="PantryPal shopping list\n" + "\n".join(f"- {x}" for x in missing),
                    file_name="pantrypal_shopping_list.txt",
                    mime="text/plain",
                    icon=":material/download:",
                    width="stretch",
                )
        with steps_col:
            sub_heading("chef", "How to make it")
            for idx, step in enumerate(safe_list(recipe.get("steps")), start=1):
                st.markdown(f'<div class="step"><span class="step-n">{idx}</span><span>{esc(step)}</span></div>', unsafe_allow_html=True)
            st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)
            st.markdown(
                f'<div class="warning">{icon("bulb", 20)}<span><b>Pantry tip:</b> '
                f'{esc(recipe.get("waste_tip", "Store leftovers safely and use them promptly."))}</span></div>',
                unsafe_allow_html=True,
            )

    recipe_key = f"cooked_{selected_index}_{recipe.get('name', 'recipe')}"
    if recipe_key not in st.session_state:
        st.session_state[recipe_key] = False
    if not st.session_state[recipe_key]:
        if st.button("I cooked this!", type="primary", icon=":material/restaurant:", key=f"cook_btn_{selected_index}"):
            st.session_state[recipe_key] = True
            st.session_state.cooked_count += 1
            # Explicit illustrative assumptions, not measured environmental data.
            st.session_state.estimated_kg_saved += 0.35
            st.session_state.estimated_money_saved += 300
            st.session_state.cooked_log.append({
                "meal": recipe.get("name", "Meal"),
                "date": datetime.now().strftime("%d %b %Y"),
                "estimated_food_kg": 0.35,
                "estimated_savings_pkr": 300,
            })
            st.rerun()
    else:
        st.markdown(f'<div class="success-note">{icon("check", 18, stroke=2.6)}<span>This meal is counted in your session impact tracker.</span></div>', unsafe_allow_html=True)

    extras = st.session_state.get("ai_extras", {})
    with st.expander("Your 7-day meal plan", icon=":material/calendar_month:"):
        plan = safe_list(extras.get("weekly_plan"))
        if plan:
            for day in plan:
                if isinstance(day, dict):
                    st.markdown(
                        f'<div class="plan-day"><b>{esc(day.get("day", "Day"))}</b> — {esc(day.get("meal", "Meal"))}'
                        f'<small>{esc(day.get("uses", ""))}</small></div>',
                        unsafe_allow_html=True,
                    )
            if len(plan) < 7:
                st.caption(f"Only {len(plan)} of 7 days were returned (response may have been cut short). Generate again for the full plan.")
        else:
            st.caption("No weekly plan was returned. Generate meals again to try.")

    with st.expander("Leftover idea & storage tips", icon=":material/inventory_2:"):
        has_content = False
        if extras.get("leftover_idea"):
            st.markdown(f"**Tomorrow's leftover idea:** {extras['leftover_idea']}")
            has_content = True
        for tip in safe_list(extras.get("storage_tips")):
            st.markdown(f"- {tip}")
            has_content = True
        if not has_content:
            st.caption("No leftover idea or storage tips were returned. Generate meals again to try.")

# ---------- Impact chart ----------
if st.session_state.cooked_log:
    st.markdown("---")
    st.markdown('<div class="section-kicker">04 / Small actions, real habits</div><div class="section-heading">Your zero-waste journey</div><div class="section-sub">These are illustrative estimates for your current app session, not measured savings.</div>', unsafe_allow_html=True)
    log_df = pd.DataFrame(st.session_state.cooked_log)
    chart_df = log_df.groupby("date", as_index=False)["estimated_food_kg"].sum()
    chart = (
        alt.Chart(chart_df)
        .mark_bar(color=THEME["accent"], cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("date:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("estimated_food_kg:Q", title="Estimated food saved (kg)"),
            tooltip=["date", "estimated_food_kg"],
        )
        .properties(height=280)
        .configure(background="transparent")
        .configure_axis(
            labelColor=THEME["muted"], titleColor=THEME["muted"],
            gridColor=THEME["line"], domainColor=THEME["line"], tickColor=THEME["line"],
        )
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, width="stretch", theme=None)
    with st.expander("View cooked meals", icon=":material/table_rows:"):
        st.table(log_df.rename(columns={
            "meal": "Meal", "date": "Date",
            "estimated_food_kg": "Food (kg, est.)", "estimated_savings_pkr": "Savings (PKR, est.)",
        }).set_index("Meal"))

# ---------- Safety & footer ----------
st.markdown("---")
st.markdown(
    f'<div class="warning">{icon("alert", 20)}<span><b>Food safety first:</b> PantryPal cannot tell whether food is safe to eat. Do not use food that is moldy, slimy, smells unusual, has damaged packaging, or has been stored unsafely. Never taste food to test it. When in doubt, throw it out. Follow reliable food-storage guidance for your ingredients.</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="footer">PantryPal · Less waste, more taste<br>Supporting SDG 2: Zero Hunger & SDG 12: Responsible Consumption and Production</div>',
    unsafe_allow_html=True,
)