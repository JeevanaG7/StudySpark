import os
import json
import sqlite3
import re
import hashlib
from datetime import date, datetime, timedelta
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

# ---------------------------------------------------------
# 1. APP CONFIGURATION
# ---------------------------------------------------------

load_dotenv(Path(__file__).with_name(".env"))

DB_PATH = Path(__file__).with_name("study_assistant.db")
PREFERENCES_PATH = Path(__file__).with_name("study_preferences.json")

st.set_page_config(
    page_title="StudySpark • Personal Study Assistant",
    page_icon="✨",
    layout="wide"
)


# ---------------------------------------------------------
# PREMIUM UI THEME
# ---------------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

:root {
    --nova-ink: #17233b;
    --nova-muted: #68758c;
    --nova-blue: #4169e1;
    --nova-violet: #7657e8;
    --nova-cyan: #27b8c5;
    --nova-line: #e7ebf4;
    --nova-surface: rgba(255,255,255,.88);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 8% 0%, rgba(112, 91, 232, .10), transparent 27rem),
        radial-gradient(circle at 96% 12%, rgba(39, 184, 197, .10), transparent 25rem),
        linear-gradient(180deg, #f7f8fd 0%, #f3f6fb 55%, #f8f9fc 100%);
    color: var(--nova-ink);
}

[data-testid="stHeader"] {
    background: #f7f8fd !important;
    backdrop-filter: none !important;
}

.block-container {
    max-width: 1440px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--nova-ink);
    letter-spacing: -0.035em;
}

h1 { font-weight: 800 !important; }
h2, h3 { font-weight: 750 !important; }

p, label, .stCaption, [data-testid="stMarkdownContainer"] {
    color: #46536b;
}

.nova-hero {
    position: relative;
    overflow: hidden;
    padding: 2.1rem 2.25rem;
    margin: .25rem 0 1.55rem 0;
    border-radius: 25px;
    color: white;
    background: linear-gradient(115deg, #17284f 0%, #344c9b 48%, #7358d8 100%);
    box-shadow: 0 18px 45px rgba(47, 61, 130, .20);
}
.nova-hero:before {
    content: "";
    position: absolute;
    width: 330px;
    height: 330px;
    right: -70px;
    top: -180px;
    border-radius: 50%;
    background: rgba(255,255,255,.12);
}
.nova-hero:after {
    content: "";
    position: absolute;
    width: 210px;
    height: 210px;
    right: 180px;
    bottom: -155px;
    border-radius: 50%;
    background: rgba(45,220,218,.18);
}
.nova-eyebrow {
    position: relative;
    z-index: 1;
    color: #cbd7ff;
    font-size: .76rem;
    font-weight: 800;
    letter-spacing: .18em;
    text-transform: uppercase;
    margin-bottom: .65rem;
}
.nova-title {
    position: relative;
    z-index: 1;
    color: #fff !important;
    font-family: 'Manrope', sans-serif;
    font-size: clamp(2rem, 4vw, 3.15rem);
    font-weight: 800;
    letter-spacing: -.055em;
    line-height: 1.08;
    margin: 0;
}
.nova-subtitle {
    position: relative;
    z-index: 1;
    color: #e1e7ff;
    font-size: 1rem;
    margin-top: .75rem;
    max-width: 680px;
}
.nova-pills {
    position: relative;
    z-index: 1;
    display: flex;
    flex-wrap: wrap;
    gap: .55rem;
    margin-top: 1.25rem;
}
.nova-pill {
    color: #f4f6ff;
    background: rgba(255,255,255,.13);
    border: 1px solid rgba(255,255,255,.20);
    border-radius: 999px;
    padding: .38rem .75rem;
    font-size: .78rem;
    font-weight: 600;
    backdrop-filter: blur(8px);
}

.stTabs [data-baseweb="tab-list"] {
    gap: .35rem;
    padding: .45rem;
    background: rgba(255,255,255,.78);
    border: 1px solid var(--nova-line);
    border-radius: 16px;
    box-shadow: 0 7px 24px rgba(34,49,88,.045);
    overflow-x: auto;
}
.stTabs [data-baseweb="tab"] {
    height: 2.8rem;
    padding: 0 1rem;
    border-radius: 11px;
    color: #64718a;
    font-weight: 700;
    white-space: nowrap;
}
.stTabs [aria-selected="true"] {
    color: #fff !important;
    background: linear-gradient(110deg, #4169e1, #7657e8) !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none;
}

[data-testid="stMetric"] {
    background: var(--nova-surface);
    border: 1px solid var(--nova-line);
    border-radius: 18px;
    padding: 1rem 1.15rem;
    box-shadow: 0 8px 24px rgba(35,49,85,.055);
}
[data-testid="stMetricLabel"] {
    color: #68758c !important;
    font-weight: 650;
}
[data-testid="stMetricValue"] {
    color: #1c2b4a !important;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.78);
    border: 1px solid var(--nova-line) !important;
    border-radius: 18px !important;
    box-shadow: 0 8px 24px rgba(35,49,85,.045);
}

.stButton > button, .stFormSubmitButton > button {
    border: 0 !important;
    border-radius: 11px !important;
    min-height: 2.65rem;
    padding: .55rem 1.05rem;
    color: white !important;
    font-weight: 750 !important;
    background: linear-gradient(110deg, #4169e1, #7657e8) !important;
    box-shadow: 0 7px 16px rgba(76,91,201,.18);
    transition: transform .16s ease, box-shadow .16s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 11px 22px rgba(76,91,201,.25);
}
.stButton > button:disabled {
    opacity: .45;
    transform: none;
}

.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stDateInput input, .stSelectbox [data-baseweb="select"] {
    border-radius: 11px !important;
    border-color: #dfe5f0 !important;
    background: rgba(255,255,255,.92) !important;
}
.stTextInput input:focus, .stTextArea textarea:focus,
.stNumberInput input:focus {
    border-color: #7185e9 !important;
    box-shadow: 0 0 0 2px rgba(113,133,233,.13) !important;
}

[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(113,133,233,.12);
}
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #27b8c5, #4169e1, #7657e8);
    border-radius: 99px;
}
hr {
    border-color: #e5eaf3 !important;
    margin: 1.5rem 0 !important;
}
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.82);
    border: 1px solid var(--nova-line);
    border-radius: 16px;
    padding: .8rem 1rem;
    margin-bottom: .7rem;
}
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,.72);
    border: 1px dashed #aebbe0;
    border-radius: 16px;
    padding: .5rem;
}

/* ---------- NOVA ACCESSIBILITY + VISUAL POLISH ---------- */
:root {
    --nova-primary: #3157d5;
    --nova-primary-dark: #2444b5;
    --nova-accent: #0e9f9a;
    --nova-text: #17233b;
    --nova-muted: #64718a;
}

/* High-contrast buttons: readable text on every button state */
.stButton > button,
.stFormSubmitButton > button,
[data-testid="stDownloadButton"] > button,
[data-testid="stLinkButton"] > a {
    color: #ffffff !important;
    background: linear-gradient(115deg, #3157d5 0%, #5948c8 55%, #7047b8 100%) !important;
    border: 1px solid rgba(255,255,255,.18) !important;
    font-weight: 800 !important;
    text-shadow: 0 1px 1px rgba(10,20,55,.18);
    box-shadow: 0 8px 18px rgba(49,87,213,.20);
}
.stButton > button *,
.stFormSubmitButton > button *,
[data-testid="stDownloadButton"] > button *,
[data-testid="stLinkButton"] > a * {
    color: #ffffff !important;
    fill: #ffffff !important;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
[data-testid="stDownloadButton"] > button:hover,
[data-testid="stLinkButton"] > a:hover {
    color: #ffffff !important;
    background: linear-gradient(115deg, #2448c4 0%, #4938b7 55%, #6038a7 100%) !important;
    border-color: rgba(255,255,255,.35) !important;
    transform: translateY(-2px);
    box-shadow: 0 13px 25px rgba(49,87,213,.28);
}
.stButton > button:focus,
.stFormSubmitButton > button:focus {
    outline: 3px solid rgba(49,87,213,.25) !important;
    outline-offset: 2px;
}

/* Tabs remain legible whether selected or not */
.stTabs [data-baseweb="tab"] {
    color: #53617b !important;
    font-weight: 750 !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #294bb9 !important;
    background: #eef2ff !important;
}
.stTabs [aria-selected="true"],
.stTabs [aria-selected="true"] * {
    color: #ffffff !important;
}

/* Refined surfaces and icon treatments */
[data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stExpander"],
[data-testid="stChatMessage"] {
    transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
}
[data-testid="stMetric"]:hover,
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-4px);
    border-color: #d7def7 !important;
    box-shadow: 0 16px 34px rgba(39,53,91,.10);
}
[data-testid="stExpander"] {
    border: 1px solid #e5eaf5 !important;
    border-radius: 15px !important;
    background: rgba(255,255,255,.88);
}
[data-testid="stExpander"]:hover {
    border-color: #cbd5f4 !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f7f8ff 0%, #eef3fb 100%);
    border-right: 1px solid #e4e9f4;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #43516c;
}

/* Gentle motion: floating hero graphics and entrance reveal */
@keyframes novaFloat {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-11px) rotate(1deg); }
}
@keyframes novaGlow {
    0%, 100% { box-shadow: 0 15px 50px rgba(9,15,55,.25), inset 0 1px rgba(255,255,255,.4); }
    50% { box-shadow: 0 18px 60px rgba(67,91,220,.38), inset 0 1px rgba(255,255,255,.55); }
}
@keyframes novaFadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}
.nova-hero-v2 { position: relative; overflow: hidden; animation: novaFadeUp .65s ease both; }
.nova-hero-v2:before {
    content: "";
    position: absolute;
    width: 380px; height: 380px;
    right: 10%; top: -250px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(125,211,252,.22), transparent 68%);
    pointer-events: none;
}
.nova-orbit-one { animation: novaFloat 7s ease-in-out infinite; }
.nova-orbit-two { animation: novaFloat 9s ease-in-out infinite reverse; }
.nova-orbit-core { animation: novaGlow 4s ease-in-out infinite; }
.nova-float-top { animation: novaFloat 5.5s ease-in-out infinite; }
.nova-float-bottom { animation: novaFloat 6.5s ease-in-out infinite reverse; }
.nova-pill { transition: transform .2s ease, background .2s ease; }
.nova-pill:hover { transform: translateY(-2px); background: rgba(255,255,255,.22); }

/* Cleaner form controls and clearer labels */
.stTextInput label, .stTextArea label, .stSelectbox label,
.stNumberInput label, .stDateInput label, .stFileUploader label {
    color: #34425e !important;
    font-weight: 750 !important;
}
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stDateInput input {
    color: #1d2a45 !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: #8a96aa !important;
}
[data-testid="stCaptionContainer"] p { color: #77839a !important; }

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        scroll-behavior: auto !important;
        transition-duration: .01ms !important;
    }
}

footer { visibility: hidden; }

@media (max-width: 700px) {
    .block-container { padding: 1rem .8rem 2rem .8rem; }
    .nova-hero { padding: 1.5rem; border-radius: 19px; }
    .stTabs [data-baseweb="tab"] { padding: 0 .7rem; }
}

/* NOVA website-style visual upgrade */
.block-container { max-width: 1500px; padding-top: 1.1rem; }
.nova-topbar { display:flex; align-items:center; justify-content:space-between; gap:1rem; padding:.25rem .15rem 1.15rem; margin-bottom:1.1rem; border-bottom:1px solid rgba(116,130,165,.16); }
.nova-brand { display:flex; align-items:center; gap:.65rem; color:#18264a; font-family:'Manrope',sans-serif; font-weight:900; font-size:1.25rem; letter-spacing:-.04em; }
.nova-brand-mark { display:grid; place-items:center; width:34px; height:34px; border-radius:11px; color:#fff; background:linear-gradient(135deg,#4268e8,#8861ed); box-shadow:0 6px 15px rgba(88,93,210,.25); }
.nova-brand-light { color:#7a68d8; font-weight:650; }
.nova-topbar-note { color:#77829a; font-size:.72rem; font-weight:800; letter-spacing:.13em; }
.nova-live-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:#29c5a3; margin-right:.45rem; box-shadow:0 0 0 4px rgba(41,197,163,.12); }
.nova-topbar-tag { color:#675bd1; background:#efedff; border:1px solid #e1ddff; border-radius:999px; padding:.48rem .8rem; font-size:.68rem; font-weight:850; letter-spacing:.07em; }
.nova-hero-v2 { display:flex; align-items:center; justify-content:space-between; min-height:315px; padding:2.4rem 3rem; border-radius:27px; background:linear-gradient(112deg,#17254b 0%,#293e83 48%,#6954c9 100%); box-shadow:0 22px 55px rgba(38,49,111,.20); }
.nova-hero-copy { position:relative; z-index:2; max-width:690px; }
.nova-hero-v2 .nova-title { font-size:clamp(2.3rem,4.7vw,4rem); line-height:1.04; }
.nova-hero-v2 .nova-title span { color:#b9b2ff !important; }
.nova-hero-v2 .nova-subtitle { max-width:560px; line-height:1.75; font-size:1.02rem; }
.nova-hero-visual { position:relative; width:300px; height:245px; flex:0 0 300px; display:grid; place-items:center; }
.nova-orbit { position:absolute; border:1px solid rgba(255,255,255,.22); border-radius:50%; transform:rotate(-25deg); }
.nova-orbit-one { width:230px; height:160px; }
.nova-orbit-two { width:180px; height:220px; transform:rotate(42deg); }
.nova-orbit-core { display:grid; place-items:center; width:105px; height:105px; border-radius:32px; color:white; font-size:3rem; background:linear-gradient(145deg,rgba(255,255,255,.3),rgba(255,255,255,.08)); border:1px solid rgba(255,255,255,.4); box-shadow:0 15px 50px rgba(9,15,55,.25),inset 0 1px rgba(255,255,255,.4); backdrop-filter:blur(12px); }
.nova-float-card { position:absolute; display:flex; align-items:center; gap:.65rem; padding:.7rem .9rem; border-radius:14px; color:#243253; background:rgba(255,255,255,.94); box-shadow:0 12px 30px rgba(10,18,58,.2); }
.nova-float-card>span { display:grid; place-items:center; width:34px; height:34px; border-radius:10px; color:#6b5bdd; background:#efedff; font-size:1.1rem; }
.nova-float-card b,.nova-float-card small { display:block; }
.nova-float-card b { font-size:.78rem; }
.nova-float-card small { color:#8290a8; font-size:.66rem; margin-top:2px; }
.nova-float-top { top:13px; right:-4px; }
.nova-float-bottom { bottom:13px; left:-8px; }
.nova-section-intro { display:flex; justify-content:space-between; align-items:end; gap:1rem; margin:1.8rem .15rem 1.1rem; }
.nova-section-intro h2 { margin:.18rem 0 .15rem; font-size:1.55rem; }
.nova-section-intro p { margin:0; color:#8490a5; font-size:.88rem; }
.nova-section-kicker { color:#7768d8; font-size:.68rem; font-weight:900; letter-spacing:.16em; }
.nova-date-chip { color:#64718b; background:#fff; border:1px solid #e7eaf3; border-radius:999px; padding:.55rem .85rem; font-size:.68rem; font-weight:800; letter-spacing:.06em; }
.stTabs [data-baseweb="tab-list"] { padding:.5rem; gap:.42rem; background:rgba(255,255,255,.9); border:1px solid #e8ebf4; box-shadow:0 12px 32px rgba(39,53,91,.06); }
.stTabs [data-baseweb="tab"] { height:2.9rem; }
[data-testid="stMetric"] { min-height:116px; display:flex; flex-direction:column; justify-content:center; transition:transform .18s ease,box-shadow .18s ease; }
[data-testid="stMetric"]:hover { transform:translateY(-3px); box-shadow:0 14px 30px rgba(35,49,85,.09); }
[data-testid="stVerticalBlockBorderWrapper"] { transition:transform .18s ease,box-shadow .18s ease; }
[data-testid="stVerticalBlockBorderWrapper"]:hover { box-shadow:0 14px 30px rgba(35,49,85,.075); }
@media (max-width:850px) { .nova-hero-v2 { padding:2rem; } .nova-hero-visual { width:220px; flex-basis:220px; transform:scale(.85); } }
@media (max-width:650px) { .nova-topbar-note,.nova-topbar-tag,.nova-hero-visual,.nova-date-chip { display:none; } .nova-hero-v2 { min-height:0; padding:1.7rem; } .nova-section-intro { align-items:start; } }


/* ===== THEME ENGINE + STUDENT DASHBOARD ===== */
.nova-theme-tag { display:inline-block; margin:0 0 .8rem .2rem; border-radius:999px; padding:.42rem .8rem; font-size:.66rem; font-weight:900; letter-spacing:.12em; }
.nova-theme-symbol { font-size:3.5rem; text-shadow:0 0 25px rgba(255,255,255,.35); }
.nova-hero-bottom { display:flex; align-items:center; gap:1rem; flex-wrap:wrap; margin:-.45rem .15rem 1.7rem; padding:1rem 1.2rem; border:1px solid var(--nova-line); border-radius:20px; background:var(--nova-surface); box-shadow:0 12px 30px rgba(30,45,80,.055); backdrop-filter:blur(14px); }
.nova-goal-card { display:flex; align-items:center; gap:.8rem; min-width:245px; }
.nova-goal-ring { --goal:0%; position:relative; display:grid; place-items:center; width:62px; height:62px; flex:0 0 62px; border-radius:50%; transition:background .45s ease; animation:novaPulse 3.4s ease-in-out infinite; }
.nova-goal-ring:before { content:""; position:absolute; inset:6px; border-radius:50%; }
.nova-goal-ring span { position:relative; z-index:1; color:white; font-size:1.12rem; font-weight:900; }
.nova-goal-ring small { font-size:.65rem; opacity:.75; }
.nova-goal-card b,.nova-goal-card small { display:block; }
.nova-goal-card b { color:var(--nova-ink); font-size:.88rem; }
.nova-goal-card small { color:var(--nova-muted); font-size:.72rem; margin-top:3px; }
.nova-hero-stat { display:flex; flex-direction:column; justify-content:center; gap:2px; padding:0 1rem; border-left:1px solid var(--nova-line); min-height:45px; }
.nova-hero-stat strong { font-size:1.1rem; font-weight:900; }
.nova-hero-stat span { color:var(--nova-muted); font-size:.7rem; }
.nova-motivation { margin-left:auto; color:var(--nova-muted); font-size:.68rem; font-weight:900; letter-spacing:.11em; }
.nova-quick-panel { padding:1.2rem 1.3rem; border:1px solid; border-radius:20px; box-shadow:0 12px 30px rgba(30,45,80,.05); }
.nova-calendar { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:.5rem; margin:.8rem 0 1rem; }
.nova-calendar-day { display:flex; flex-direction:column; align-items:center; gap:.45rem; padding:.65rem .25rem; border:1px solid; border-radius:13px; background:rgba(255,255,255,.62); }
.nova-calendar-day .dot { width:13px;height:13px;border-radius:50%;background:#dfe5ed; }
.nova-calendar-day.active .dot { background:rgba(255,255,255,.95); box-shadow:0 0 0 3px rgba(255,255,255,.18); }
.nova-calendar-day b { color:var(--nova-muted); font-size:.68rem; }
.nova-calendar-day small { color:var(--nova-muted); font-size:.6rem; }
.nova-theme-symbol { animation:novaFloat 5s ease-in-out infinite,novaGlow 3.5s ease-in-out infinite; }
@media(max-width:760px) { .nova-hero-bottom{gap:.75rem}.nova-goal-card{min-width:100%}.nova-hero-stat{padding-left:.65rem}.nova-motivation{width:100%;margin:0}.nova-calendar{gap:.25rem}.nova-calendar-day{padding:.5rem .1rem} }

/* ===== NOVA MOTION + GRAPHICS PACK ===== */
@keyframes novaDrift { 0%,100%{transform:translate3d(0,0,0)} 50%{transform:translate3d(14px,-18px,0)} }
@keyframes novaSpin { from{transform:rotate(0)} to{transform:rotate(360deg)} }
@keyframes novaPulse { 0%,100%{opacity:.45;transform:scale(.92)} 50%{opacity:1;transform:scale(1.08)} }
@keyframes novaShimmer { 0%{background-position:-220% 0} 100%{background-position:220% 0} }
@keyframes novaRise { from{opacity:0;transform:translateY(24px)} to{opacity:1;transform:translateY(0)} }
@keyframes novaBar { from{transform:scaleY(.25)} to{transform:scaleY(1)} }
@keyframes novaOrbit { from{transform:rotate(0deg) translateX(108px) rotate(0deg)} to{transform:rotate(360deg) translateX(108px) rotate(-360deg)} }

.nova-hero-v2 { isolation:isolate; }
.nova-hero-v2:after {
    content:""; position:absolute; inset:0; z-index:0; pointer-events:none;
    background-image:radial-gradient(rgba(255,255,255,.22) 1px,transparent 1.5px);
    background-size:27px 27px; opacity:.24;
    mask-image:linear-gradient(90deg,transparent 35%,#000 100%);
}
.nova-hero-copy,.nova-hero-visual { z-index:1; }
.nova-hero-visual:before,.nova-hero-visual:after {
    content:""; position:absolute; border-radius:50%; pointer-events:none;
    background:rgba(139,221,255,.16); filter:blur(1px);
}
.nova-hero-visual:before { width:210px;height:210px; animation:novaPulse 4s ease-in-out infinite; }
.nova-hero-visual:after { width:270px;height:270px;border:1px dashed rgba(255,255,255,.25);background:transparent;animation:novaSpin 28s linear infinite; }
.nova-orbit-one { border-style:dashed; animation:novaSpin 24s linear infinite; }
.nova-orbit-two { animation:novaSpin 32s linear infinite reverse; }
.nova-orbit-core { position:relative; z-index:3; animation:novaGlow 3.5s ease-in-out infinite,novaFloat 5s ease-in-out infinite; }
.nova-float-card { z-index:4; animation:novaFloat 5.2s ease-in-out infinite; }
.nova-float-bottom { animation-delay:-2.3s; }
.nova-spark { position:absolute; z-index:3; color:#fff; font-size:1.15rem; text-shadow:0 0 15px #9eeaff; animation:novaPulse 2.4s ease-in-out infinite; }
.nova-spark.s1{top:22px;left:35px}.nova-spark.s2{right:24px;bottom:37px;animation-delay:.8s}.nova-spark.s3{left:22px;bottom:53px;animation-delay:1.3s}
.nova-hero-v2 .nova-title { animation:novaRise .7s .08s both; }
.nova-hero-v2 .nova-subtitle { animation:novaRise .7s .2s both; }
.nova-pills { display:flex;flex-wrap:wrap;gap:.55rem;margin-top:1.15rem;position:relative;z-index:2; }
.nova-pill { display:inline-flex;align-items:center;padding:.48rem .78rem;border:1px solid rgba(255,255,255,.2);border-radius:999px;color:#f4f5ff;background:rgba(255,255,255,.10);font-size:.74rem;font-weight:700;backdrop-filter:blur(8px); }
.nova-pill:hover { box-shadow:0 7px 22px rgba(0,0,0,.16); }
.stButton>button,.stFormSubmitButton>button,[data-testid="stDownloadButton"]>button {
    position:relative;overflow:hidden;transition:transform .2s ease,box-shadow .2s ease,filter .2s ease;
}
.stButton>button:before,.stFormSubmitButton>button:before {
    content:"";position:absolute;inset:0;transform:translateX(-120%);
    background:linear-gradient(105deg,transparent 30%,rgba(255,255,255,.23) 48%,transparent 66%);
    transition:transform .65s ease;pointer-events:none;
}
.stButton>button:hover:before,.stFormSubmitButton>button:hover:before { transform:translateX(120%); }
.stButton>button:hover,.stFormSubmitButton>button:hover { transform:translateY(-2px);filter:brightness(1.04);box-shadow:0 10px 24px rgba(91,83,205,.22); }
[data-testid="stMetric"],[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"] {
    animation:novaRise .55s ease both;
}
.stTabs [data-baseweb="tab"] { transition:background .2s ease,transform .2s ease; }
.stTabs [data-baseweb="tab"]:hover { transform:translateY(-2px);background:#f0efff; }
[data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#496fe8,#8c63eb,#36c7c6);background-size:220% 100%;animation:novaShimmer 3s linear infinite; }
[data-testid="stMetricValue"] { letter-spacing:-.05em; }
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlockBorderWrapper"] { animation:novaRise .48s ease both; }
[data-testid="stAppViewContainer"] [data-testid="stMetric"] { animation:novaRise .48s ease both; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { animation:novaRise .5s ease both; }
.nova-mini-graphic { display:flex;align-items:end;gap:7px;height:38px;margin-top:8px; }
.nova-mini-graphic i { display:block;width:9px;border-radius:7px 7px 2px 2px;background:linear-gradient(180deg,#39c8ca,#7964e9);transform-origin:bottom;animation:novaBar .8s ease both; }
.nova-mini-graphic i:nth-child(1){height:35%;animation-delay:.05s}.nova-mini-graphic i:nth-child(2){height:62%;animation-delay:.12s}.nova-mini-graphic i:nth-child(3){height:48%;animation-delay:.19s}.nova-mini-graphic i:nth-child(4){height:88%;animation-delay:.26s}.nova-mini-graphic i:nth-child(5){height:70%;animation-delay:.33s}.nova-mini-graphic i:nth-child(6){height:100%;animation-delay:.4s}
@media (max-width:650px) { .nova-hero-visual {display:none!important;} .nova-hero-v2:after{opacity:.12;} }
@media (prefers-reduced-motion:reduce) {
 .nova-hero-v2:after,.nova-orbit-one,.nova-orbit-two,.nova-orbit-core,.nova-float-card,.nova-spark,.nova-mini-graphic i,.stApp:before,[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stMetric"] {animation:none!important;transition:none!important}
}

</style>
""", unsafe_allow_html=True)



# ---------------------------------------------------------
# 2. DATABASE
# ---------------------------------------------------------

def db():
    """Open the SQLite database and make sure all tables exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL,
            estimated_hours REAL NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_days (
            study_date TEXT PRIMARY KEY
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL NOT NULL,
            quiz_date TEXT NOT NULL
        )
    """)


    conn.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            memory TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            chunk_text TEXT NOT NULL,
            chunk_hash TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            due_date TEXT NOT NULL,
            dismissed INTEGER NOT NULL DEFAULT 0
        )
    """)

    conn.commit()
    return conn


def add_task(title, subject, due, hours, priority):
    with db() as conn:
        conn.execute(
            """
            INSERT INTO tasks
            (title, subject, due_date, estimated_hours, priority, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                subject,
                due.isoformat(),
                hours,
                priority,
                "Pending",
                datetime.now().isoformat()
            )
        )


def get_tasks(status=None):
    with db() as conn:
        if status:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE status=? ORDER BY due_date",
                (status,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY due_date"
            ).fetchall()

    return [dict(row) for row in rows]


def update_status(task_id, status):
    with db() as conn:
        conn.execute(
            "UPDATE tasks SET status=? WHERE id=?",
            (status, task_id)
        )

        if status == "Completed":
            conn.execute(
                "INSERT OR IGNORE INTO study_days (study_date) VALUES (?)",
                (date.today().isoformat(),)
            )


def delete_task(task_id):
    with db() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id=?",
            (task_id,)
        )


def calculate_study_streak():
    with db() as conn:
        rows = conn.execute(
            "SELECT study_date FROM study_days ORDER BY study_date DESC"
        ).fetchall()

    if not rows:
        return 0

    study_dates = {
        date.fromisoformat(row["study_date"])
        for row in rows
    }

    today = date.today()
    latest_date = max(study_dates)

    # A streak remains active if the last study day was today or yesterday.
    if (today - latest_date).days > 1:
        return 0

    streak = 0
    current_date = latest_date

    while current_date in study_dates:
        streak += 1
        current_date -= timedelta(days=1)

    return streak


def get_weekly_activity():
    today = date.today()
    start_date = today - timedelta(days=6)

    with db() as conn:
        rows = conn.execute(
            """
            SELECT study_date
            FROM study_days
            WHERE study_date BETWEEN ? AND ?
            """,
            (start_date.isoformat(), today.isoformat())
        ).fetchall()

    study_dates = {row["study_date"] for row in rows}
    weekly_data = []

    for i in range(7):
        current_date = start_date + timedelta(days=i)
        weekly_data.append({
            "Date": current_date.strftime("%a"),
            "Activity": (
                1 if current_date.isoformat() in study_dates else 0
            )
        })

    return weekly_data


def save_quiz_result(topic, score, total_questions):
    if total_questions <= 0:
        return

    percentage = (score / total_questions) * 100

    with db() as conn:
        conn.execute(
            """
            INSERT INTO quiz_results
            (topic, score, total_questions, percentage, quiz_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                topic,
                score,
                total_questions,
                percentage,
                date.today().isoformat()
            )
        )


def get_quiz_history():
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM quiz_results ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]



# ---------------------------------------------------------
# 3. AGENT MEMORY, DOCUMENT KNOWLEDGE AND NOTIFICATIONS
# ---------------------------------------------------------

def save_memory(memory):
    memory = memory.strip()
    if not memory:
        return
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO memories (memory, created_at) VALUES (?, ?)",
            (memory, datetime.now().isoformat())
        )


def get_memories(limit=30):
    with db() as conn:
        rows = conn.execute(
            "SELECT memory FROM memories ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [row["memory"] for row in rows]


def delete_memory(memory_id):
    with db() as conn:
        conn.execute("DELETE FROM memories WHERE id=?", (memory_id,))


def save_chat_message(role, message):
    with db() as conn:
        conn.execute(
            "INSERT INTO chat_messages (role, message, created_at) VALUES (?, ?, ?)",
            (role, message, datetime.now().isoformat())
        )


def get_recent_chat(limit=12):
    with db() as conn:
        rows = conn.execute(
            "SELECT role, message FROM chat_messages ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return list(reversed([dict(row) for row in rows]))


def clear_chat_history():
    with db() as conn:
        conn.execute("DELETE FROM chat_messages")


def split_into_chunks(text, chunk_size=900, overlap=120):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def extract_uploaded_text(uploaded_file):
    filename = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()

    if filename.endswith(".txt") or filename.endswith(".md"):
        return raw.decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            import io
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except ImportError:
            raise ValueError("PDF support needs pypdf. Install it with: pip install pypdf")

    if filename.endswith(".docx"):
        try:
            from docx import Document
            import io
            document = Document(io.BytesIO(raw))
            return "\n".join(p.text for p in document.paragraphs)
        except ImportError:
            raise ValueError("DOCX support needs python-docx. Install it with: pip install python-docx")

    raise ValueError("Supported formats: PDF, TXT, MD and DOCX.")


def store_document(filename, text):
    chunks = split_into_chunks(text)
    if not chunks:
        return 0
    saved = 0
    with db() as conn:
        for chunk in chunks:
            digest = hashlib.sha256((filename + chunk).encode("utf-8")).hexdigest()
            cursor = conn.execute(
                """INSERT OR IGNORE INTO document_chunks
                   (filename, chunk_text, chunk_hash, created_at)
                   VALUES (?, ?, ?, ?)""",
                (filename, chunk, digest, datetime.now().isoformat())
            )
            saved += cursor.rowcount
    return saved


def retrieve_document_context(question, limit=5):
    words = {
        word.lower() for word in re.findall(r"[A-Za-z0-9_]+", question)
        if len(word) > 2
    }
    if not words:
        return []
    with db() as conn:
        rows = conn.execute(
            "SELECT filename, chunk_text FROM document_chunks"
        ).fetchall()

    ranked = []
    for row in rows:
        chunk_words = set(
            word.lower() for word in re.findall(r"[A-Za-z0-9_]+", row["chunk_text"])
        )
        overlap = len(words & chunk_words)
        if overlap:
            ranked.append((overlap, row["filename"], row["chunk_text"]))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [
        {"filename": filename, "text": chunk}
        for _, filename, chunk in ranked[:limit]
    ]


def get_document_names():
    with db() as conn:
        rows = conn.execute(
            "SELECT filename, COUNT(*) AS chunks FROM document_chunks GROUP BY filename"
        ).fetchall()
    return [dict(row) for row in rows]


def delete_document(filename):
    with db() as conn:
        conn.execute("DELETE FROM document_chunks WHERE filename=?", (filename,))


def create_due_notifications():
    """Create reminders for pending tasks due today or tomorrow."""
    today = date.today()
    tomorrow = today + timedelta(days=1)
    tasks = get_tasks("Pending")
    with db() as conn:
        for task in tasks:
            due = date.fromisoformat(task["due_date"])
            if due in (today, tomorrow):
                label = "today" if due == today else "tomorrow"
                message = f"Task '{task['title']}' ({task['subject']}) is due {label}."
                exists = conn.execute(
                    "SELECT id FROM notifications WHERE message=? AND due_date=?",
                    (message, due.isoformat())
                ).fetchone()
                if not exists:
                    conn.execute(
                        "INSERT INTO notifications (message, due_date) VALUES (?, ?)",
                        (message, due.isoformat())
                    )


def get_notifications():
    create_due_notifications()
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM notifications WHERE dismissed=0 ORDER BY due_date"
        ).fetchall()
    return [dict(row) for row in rows]


def dismiss_notification(notification_id):
    with db() as conn:
        conn.execute(
            "UPDATE notifications SET dismissed=1 WHERE id=?",
            (notification_id,)
        )


def adaptive_difficulty():
    """Choose a starting quiz level using recent quiz accuracy."""
    history = get_quiz_history()
    if not history:
        return "Beginner", "No quiz history yet; starting at Beginner."
    recent = history[:5]
    average = sum(item["percentage"] for item in recent) / len(recent)
    if average >= 85:
        return "Advanced", f"Recent average is {average:.0f}%; increasing difficulty."
    if average >= 60:
        return "Intermediate", f"Recent average is {average:.0f}%; using intermediate questions."
    return "Beginner", f"Recent average is {average:.0f}%; reinforcing fundamentals."


def agent_route(message):
    """Lightweight agent controller: selects the best available tool."""
    text = message.lower()
    if any(word in text for word in ["task", "deadline", "todo", "assignment due"]):
        return "task_tool"
    if any(word in text for word in ["quiz", "test me", "mcq", "questions"]):
        return "quiz_tool"
    if any(word in text for word in ["flashcard", "flash cards", "remember cards"]):
        return "flashcard_tool"
    if any(word in text for word in ["my notes", "uploaded", "pdf", "document", "according to"]):
        return "rag_tool"
    if any(word in text for word in ["plan", "schedule", "timetable"]):
        return "planning_tool"
    return "study_chat"


def build_agent_context(message):
    route = agent_route(message)
    memories = get_memories()
    docs = retrieve_document_context(message)
    tasks = get_tasks("Pending")

    context_parts = [
        f"Selected agent tool: {route}",
        "Saved student memory:\n" + ("\n".join(memories) if memories else "No saved memory."),
    ]

    if route == "task_tool":
        context_parts.append("Pending tasks:\n" + json.dumps(tasks, ensure_ascii=False))
    if route == "rag_tool":
        if docs:
            context_parts.append(
                "Retrieved document passages:\n" +
                "\n\n".join(
                    f"Source: {item['filename']}\n{item['text']}" for item in docs
                )
            )
        else:
            context_parts.append("No matching uploaded document passages were found.")
    if route == "planning_tool":
        context_parts.append("Pending tasks:\n" + json.dumps(tasks, ensure_ascii=False))
        context_parts.append("Study preferences:\n" + json.dumps(load_study_preferences()))
    return route, "\n\n".join(context_parts)


def run_study_agent(message):
    route, context = build_agent_context(message)
    history = get_recent_chat()
    history_text = "\n".join(
        f"{item['role'].upper()}: {item['message']}" for item in history
    )

    prompt = f"""
You are the reasoning brain of a Personal Study Agent.
You must answer helpfully and clearly for a beginner student.

AGENT TOOL ROUTING:
{context}

RECENT CONVERSATION:
{history_text}

CURRENT STUDENT REQUEST:
{message}

Rules:
- Use retrieved document passages when relevant. If they do not contain the answer, say so.
- Never claim you read a document unless matching passages are supplied.
- Use the student's saved memories only when relevant.
- For tasks, analyse the actual pending task list. Do not create or delete tasks yourself.
- For a requested plan, use actual pending tasks and preferences.
- If a task should be created, suggest its title, subject, deadline (YYYY-MM-DD), estimated hours and priority, then ask the student to confirm. Do not claim it is saved.
- Explain your reasoning briefly and give a clear next action.
- If unsure, be transparent.
"""
    answer, error = ai_answer(prompt)
    return answer, error, route


# ---------------------------------------------------------
# 3. TASK PLANNING FUNCTIONS
# ---------------------------------------------------------

def priority_score(task):
    days_left = (
        date.fromisoformat(task["due_date"]) - date.today()
    ).days

    urgency = 10 if days_left <= 0 else max(0, 10 - days_left)
    importance = {
        "High": 8,
        "Medium": 5,
        "Low": 2
    }.get(task["priority"], 2)

    return urgency * 2 + importance


def build_schedule(tasks, available_hours):
    pending = [
        task for task in tasks
        if task["status"] == "Pending"
    ]
    pending.sort(key=priority_score, reverse=True)

    slots = []
    remaining = float(available_hours)

    for task in pending:
        if remaining <= 0:
            break

        block = min(
            float(task["estimated_hours"]),
            remaining
        )

        if block > 0:
            slots.append((task, block))
            remaining -= block

    return slots, remaining


# ---------------------------------------------------------
# 4. AI FUNCTIONS
# ---------------------------------------------------------

def ai_answer(prompt):
    """Send a prompt to Gemini and return (answer, error)."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        return None, (
            "AI key not configured. Add GEMINI_API_KEY to your .env "
            "file and restart the app."
        )

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        if not response.text:
            return None, "The AI returned an empty response. Please try again."

        return response.text, None

    except Exception as exc:
        return None, f"AI request failed: {exc}"


def parse_ai_json(text):
    """Parse JSON even if the AI surrounds it with Markdown fences."""
    cleaned = text.strip()

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    return json.loads(cleaned)


def ai_prioritize_tasks(tasks):
    if not tasks:
        return "You have no pending tasks. Add some tasks first.", None

    task_details = ""

    for task in tasks:
        due = date.fromisoformat(task["due_date"])
        days_left = (due - date.today()).days

        task_details += f"""
Task ID: {task['id']}
Task: {task['title']}
Subject: {task['subject']}
Deadline: {task['due_date']}
Days remaining: {days_left}
Estimated hours: {task['estimated_hours']}
Importance: {task['priority']}
"""

    prompt = f"""
You are an intelligent Personal Study Assistant.

Analyse these pending tasks:

{task_details}

Your responsibilities:
1. Rank all tasks from highest to lowest priority.
2. Consider deadlines, importance and estimated hours.
3. Explain why each task has that priority.
4. Recommend which task to start immediately.
5. Suggest how many hours to spend on each task.
6. Give a realistic study strategy.

Important:
- Include every task exactly once.
- Do not invent tasks.
- Do not ignore urgent deadlines.
- If there is insufficient study time, explain the problem.
- Give your answer in a clear table followed by recommendations.
"""

    return ai_answer(prompt)


def generate_daily_plan(
    tasks,
    available_hours,
    learning_style,
    session_length,
    study_goal
):
    if not tasks:
        return "You have no pending tasks. Add some tasks first.", None

    task_details = ""

    for task in tasks:
        task_details += f"""
Task: {task['title']}
Subject: {task['subject']}
Due date: {task['due_date']}
Estimated hours: {task['estimated_hours']}
Priority: {task['priority']}
"""

    prompt = f"""
You are a Personalised Study Assistant.

STUDENT PREFERENCES:
Available study hours: {available_hours}
Preferred learning style: {learning_style}
Preferred study session length: {session_length} minutes
Today's study goal: {study_goal}

PENDING TASKS:
{task_details}

Create a personalised daily study timetable.

Instructions:
1. Prioritise urgent and important tasks.
2. Respect the student's available hours.
3. Follow the preferred learning style.
4. Divide study into the preferred session lengths.
5. Include short breaks.
6. Help the student achieve today's study goal.
7. Do not invent tasks.
Explain why you created this timetable.
"""

    return ai_answer(prompt)


def analyse_study_performance():
    tasks = get_tasks()

    completed = [
        task for task in tasks
        if task["status"] == "Completed"
    ]
    pending = [
        task for task in tasks
        if task["status"] == "Pending"
    ]

    weekly_data = get_weekly_activity()
    active_days = sum(item["Activity"] for item in weekly_data)
    streak = calculate_study_streak()
    total_tasks = len(tasks)

    completion_rate = (
        (len(completed) / total_tasks) * 100
        if total_tasks > 0 else 0
    )

    prompt = f"""
You are an intelligent Personal Study Performance Analyzer.

Analyse the student's actual study records.

STUDENT DATA:
Total tasks: {total_tasks}
Completed tasks: {len(completed)}
Pending tasks: {len(pending)}
Task completion rate: {completion_rate:.1f}%
Active study days in the last 7 days: {active_days}
Current study streak: {streak} days
Weekly activity: {weekly_data}

Your responsibilities:
1. Analyse task completion performance.
2. Identify positive study habits.
3. Identify areas that need improvement.
4. Analyse weekly consistency.
5. Give five practical recommendations.
6. Suggest three achievable study goals for tomorrow.

IMPORTANT:
- Use only the supplied information.
- Do not invent study hours or activities.
- Do not assume pending tasks are failures.
- Be encouraging and realistic.
"""

    return ai_answer(prompt)


def generate_flashcards(topic):
    prompt = f"""
You are an expert study assistant.
Generate exactly 10 flashcards about: {topic}

Return ONLY valid JSON in this format:
[
  {{
    "question": "What is a pointer?",
    "answer": "A pointer is a variable that stores a memory address."
  }}
]

Keep answers beginner-friendly.
Do not include Markdown code blocks.
"""
    return ai_answer(prompt)


def generate_quiz(topic, difficulty='Beginner'):
    prompt = f"""
You are an expert quiz generator.
Generate exactly 10 {difficulty}-level multiple-choice questions about: {topic}

Return ONLY valid JSON in this format:
[
  {{
    "question": "Which symbol is used for a pointer?",
    "options": ["&", "*", "%", "#"],
    "answer": "*",
    "explanation": "The * symbol is used to declare a pointer."
  }}
]

Rules:
1. Each question must have exactly 4 options.
2. Only one option must be correct.
3. The answer must exactly match one of the options.
4. Provide a short explanation.
5. Keep questions beginner-friendly.
6. Do not include Markdown code blocks.
"""
    return ai_answer(prompt)


# ---------------------------------------------------------
# 5. STUDY PREFERENCES
# ---------------------------------------------------------

def save_study_preferences(preferences):
    with open(PREFERENCES_PATH, "w", encoding="utf-8") as file:
        json.dump(preferences, file, indent=4)


def load_study_preferences():
    if PREFERENCES_PATH.exists():
        try:
            with open(PREFERENCES_PATH, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            pass

    return {
        "learning_style": "Practical examples",
        "session_length": 45,
        "study_goal": ""
    }


# ---------------------------------------------------------
# 6. MAIN APP HEADER AND NAVIGATION
# ---------------------------------------------------------

# ---------------------------------------------------------
# LIVE THEME ENGINE + PERSONALIZED HERO
# ---------------------------------------------------------

THEMES = {
    "Clean Focus": {
        "key": "clean", "icon": "✦", "accent": "#5578ec", "accent2": "#8b6ce8",
        "page": "radial-gradient(circle at 8% 0%, rgba(112,91,232,.12), transparent 28rem), radial-gradient(circle at 95% 10%, rgba(39,184,197,.13), transparent 25rem), linear-gradient(180deg,#f8faff 0%,#f2f5fc 100%)",
        "hero": "linear-gradient(115deg,#17284f 0%,#344c9b 52%,#765de0 100%)", "surface": "rgba(255,255,255,.88)",
        "ink": "#17233b", "muted": "#68758c", "line": "#e7ebf4", "radius": "20px", "button_radius": "12px",
        "font": "'Manrope',sans-serif", "timer_bg": "#f5f7ff", "timer_text": "#1d2a49", "timer_accent": "#5b70e8", "timer_accent2": "#8b65e8",
        "headline": "Make every study|session count.", "sub": "A calmer space to plan better, understand faster, and turn small steps into real progress.",
        "pill1": "AI study partner", "pill2": "Smart planning", "pill3": "Your learning hub", "motivation": "SMALL STEPS. BIG RESULTS.",
        "float1": "Learn with AI", "float2": "Stay in flow", "float1sub": "Your personal tutor", "float2sub": "One session at a time", "symbol": "✦",
    },
    "Sports Fan": {
        "key": "sports", "icon": "⚽", "accent": "#e53935", "accent2": "#ff8a65",
        "page": "radial-gradient(circle at 10% 0%,rgba(229,57,53,.15),transparent 27rem), repeating-linear-gradient(0deg,rgba(160,25,25,.025) 0 2px,transparent 2px 42px),linear-gradient(180deg,#fff7f6 0%,#ffeded 100%)",
        "hero": "linear-gradient(115deg,#5b1017 0%,#b71c1c 55%,#ef5350 125%)", "surface": "rgba(255,255,255,.92)",
        "ink": "#4a171b", "muted": "#8a5558", "line": "#f0d5d5", "radius": "14px", "button_radius": "8px",
        "font": "'Barlow Condensed','Manrope',sans-serif", "timer_bg": "#451015", "timer_text": "#fff5f4", "timer_accent": "#ff5252", "timer_accent2": "#ffab91",
        "headline": "Train your mind|win your goals.", "sub": "Every focused session is another point on the board. Build consistency, beat your personal best, and keep the streak alive.",
        "pill1": "Daily training", "pill2": "Goal scoreboard", "pill3": "Streak mode", "motivation": "ONE MORE SESSION. ONE MORE WIN.",
        "float1": "Personal best", "float2": "Streak alive", "float1sub": "Your progress is rising", "float2sub": "Keep the momentum", "symbol": "⚽",
    },
    "Music Fan": {
        "key": "music", "icon": "🎧", "accent": "#a56be8", "accent2": "#f0a44b",
        "page": "radial-gradient(circle at 12% 0%,rgba(165,107,232,.18),transparent 30rem),radial-gradient(circle at 90% 20%,rgba(240,164,75,.13),transparent 24rem),linear-gradient(180deg,#fbf6ff 0%,#f7effb 100%)",
        "hero": "linear-gradient(115deg,#29133f 0%,#58316f 54%,#bd754b 120%)", "surface": "rgba(255,255,255,.9)",
        "ink": "#352044", "muted": "#806c8d", "line": "#eadcf1", "radius": "24px", "button_radius": "999px",
        "font": "'DM Sans',sans-serif", "timer_bg": "#241333", "timer_text": "#fff7ef", "timer_accent": "#bb7aff", "timer_accent2": "#ffb36b",
        "headline": "Find your rhythm|flow into focus.", "sub": "Settle into your own study soundtrack. Turn distractions down, ideas up, and make every session feel like your zone.",
        "pill1": "Lo-fi focus", "pill2": "Flow sessions", "pill3": "Study playlist", "motivation": "PRESS PLAY ON YOUR POTENTIAL.",
        "float1": "Deep focus mix", "float2": "In the zone", "float1sub": "Your study soundtrack", "float2sub": "Keep the rhythm going", "symbol": "🎧",
    },
    "Movie / Cinema": {
        "key": "cinema", "icon": "🎬", "accent": "#c79b43", "accent2": "#e2c77f",
        "page": "radial-gradient(circle at 12% 0%,rgba(199,155,67,.13),transparent 28rem),linear-gradient(180deg,#f7f7fb 0%,#eceef5 100%)",
        "hero": "linear-gradient(115deg,#09172e 0%,#142d51 58%,#74562b 125%)", "surface": "rgba(255,255,255,.91)",
        "ink": "#17243b", "muted": "#68758c", "line": "#e4e5ec", "radius": "12px", "button_radius": "10px",
        "font": "'Playfair Display','Manrope',serif", "timer_bg": "#0b1930", "timer_text": "#fff8e8", "timer_accent": "#d5ad58", "timer_accent2": "#f2dfaa",
        "headline": "Your next great chapter|starts now.", "sub": "Lights down on distractions. Spotlight on your goals. Make today's study session the scene where everything changes.",
        "pill1": "Now playing: Focus", "pill2": "Your study story", "pill3": "Progress premiere", "motivation": "YOUR GOALS. YOUR STORY. YOUR PREMIERE.",
        "float1": "Now playing", "float2": "Coming up next", "float1sub": "A focused study session", "float2sub": "Your next big achievement", "symbol": "🎬",
    },
}

bar_left, bar_middle, bar_right = st.columns([1.15, 2.1, 1.35], vertical_alignment="center")
with bar_left:
    st.markdown('<div class="nova-brand"><span class="nova-brand-mark">S</span><span>Study<span class="nova-brand-light">Spark</span></span></div>', unsafe_allow_html=True)
with bar_middle:
    st.markdown('<div class="nova-topbar-note"><span class="nova-live-dot"></span> YOUR PERSONAL AI LEARNING SPACE</div>', unsafe_allow_html=True)
with bar_right:
    selected_theme = st.selectbox(
        "Choose your vibe", list(THEMES.keys()),
        format_func=lambda name: f"{THEMES[name]['icon']}  {name}",
        key="nova_theme_selector", label_visibility="collapsed"
    )

T = THEMES[selected_theme]
theme_css = f"""
<style>
:root {{ --nova-accent:{T['accent']}; --nova-accent2:{T['accent2']}; --nova-ink:{T['ink']}; --nova-muted:{T['muted']}; --nova-line:{T['line']}; --nova-surface:{T['surface']}; --nova-radius:{T['radius']}; }}
.stApp {{ background:{T['page']} !important; color:{T['ink']} !important; transition:background .45s ease,color .35s ease; }}
h1,h2,h3,h4 {{ color:{T['ink']} !important; font-family:{T['font']} !important; }}
[data-testid="stHeader"] {{ background:#f7f8fd !important; backdrop-filter:none !important; }}
.block-container {{ padding-top:3.6rem !important; }}
@media(max-width:700px) {{ .block-container {{ padding:3.6rem .8rem 2rem !important; }} }}
[data-testid="stMetric"], [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"] {{ background:{T['surface']} !important; border-color:{T['line']} !important; border-radius:{T['radius']} !important; transition:all .35s ease; }}
.stButton>button,.stFormSubmitButton>button,[data-testid="stDownloadButton"]>button {{ border-radius:{T['button_radius']} !important; background:linear-gradient(110deg,{T['accent']},{T['accent2']}) !important; color:white !important; }}
.stTabs [aria-selected="true"] {{ background:linear-gradient(110deg,{T['accent']},{T['accent2']}) !important; }}
.stTabs [data-baseweb="tab-list"] {{ background:{T['surface']} !important; border-color:{T['line']} !important; }}
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stDateInput input {{ border-radius:{T['button_radius']} !important; }}
[data-testid="stProgressBar"] > div > div {{ background:linear-gradient(90deg,{T['accent']},{T['accent2']}) !important; }}

/* NOVA navigation: bold, theme-reactive glass buttons with neon interaction. */
.stTabs [data-baseweb="tab-list"] {{
  display:flex !important; flex-wrap:wrap !important; align-items:center !important;
  gap:.68rem !important; padding:.82rem !important; margin:.35rem 0 1.15rem !important;
  border-radius:25px !important;
  background:linear-gradient(135deg,color-mix(in srgb,{T['surface']} 93%,white),color-mix(in srgb,{T['accent']} 5%,{T['surface']})) !important;
  border:1px solid color-mix(in srgb,{T['accent']} 24%,{T['line']}) !important;
  box-shadow:0 17px 42px rgba(24,35,65,.12),inset 0 1px 0 rgba(255,255,255,.88) !important;
  backdrop-filter:blur(20px) !important;
}}
.stTabs [data-baseweb="tab"] {{
  position:relative !important; isolation:isolate !important; overflow:hidden !important;
  flex:0 0 auto !important; min-height:54px !important; padding:.78rem 1.25rem !important;
  border:1px solid color-mix(in srgb,{T['accent']} 28%,{T['line']}) !important;
  border-radius:999px !important;
  background:linear-gradient(145deg,color-mix(in srgb,{T['surface']} 96%,white),color-mix(in srgb,{T['accent']} 8%,{T['surface']})) !important;
  color:{T['ink']} !important; font-size:.92rem !important; font-weight:900 !important;
  letter-spacing:-.015em !important; white-space:nowrap !important;
  box-shadow:0 6px 16px rgba(24,35,65,.075),inset 0 1px 0 rgba(255,255,255,.92),0 0 0 1px color-mix(in srgb,{T['accent']} 5%,transparent) !important;
  transition:transform .24s ease,box-shadow .24s ease,border-color .24s ease,filter .24s ease,background .24s ease !important;
}}
.stTabs [data-baseweb="tab"] > div {{ position:relative !important; z-index:2 !important; font-weight:900 !important; }}
.stTabs [data-baseweb="tab"]:before {{
  content:""; position:absolute; z-index:1; top:-35%; bottom:-35%; left:-75%; width:48%;
  transform:skewX(-22deg); background:linear-gradient(90deg,transparent,rgba(255,255,255,.78),transparent);
  pointer-events:none; transition:left .72s ease;
}}
.stTabs [data-baseweb="tab"]:hover:before {{ left:135%; }}
.stTabs [data-baseweb="tab"]:hover {{
  transform:translateY(-4px) scale(1.035) !important;
  border-color:color-mix(in srgb,{T['accent']} 68%,white) !important;
  filter:brightness(1.045) !important;
  box-shadow:0 13px 28px color-mix(in srgb,{T['accent']} 25%,transparent),inset 0 1px 0 rgba(255,255,255,.95) !important;
}}
/* Add Task is intentionally emphasized as the primary action. */
.stTabs [data-baseweb="tab"]:nth-child(2) {{
  border:1px solid color-mix(in srgb,{T['accent2']} 72%,white) !important;
  background:linear-gradient(120deg,color-mix(in srgb,{T['accent']} 14%,{T['surface']}),color-mix(in srgb,{T['accent2']} 20%,{T['surface']})) !important;
  box-shadow:0 7px 19px color-mix(in srgb,{T['accent']} 17%,transparent),inset 0 1px 0 white !important;
}}
.stTabs [data-baseweb="tab"]:nth-child(2):hover {{
  box-shadow:0 0 0 3px color-mix(in srgb,{T['accent']} 12%,transparent),0 14px 30px color-mix(in srgb,{T['accent']} 34%,transparent) !important;
}}
.stTabs [data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"]:hover {{
  color:#fff !important; transform:translateY(-3px) scale(1.055) !important;
  font-weight:950 !important; border:1px solid color-mix(in srgb,{T['accent2']} 76%,white) !important;
  background:linear-gradient(118deg,{T['accent']},{T['accent2']}) !important;
  box-shadow:0 0 0 3px color-mix(in srgb,{T['accent']} 17%,transparent),0 12px 30px color-mix(in srgb,{T['accent']} 42%,transparent),inset 0 1px 0 rgba(255,255,255,.48) !important;
}}
.stTabs [data-baseweb="tab"] * {{ color:inherit !important; }}
.stTabs [data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"] * {{ color:#fff !important; }}
.stTabs [data-baseweb="tab"]:focus-visible {{ outline:3px solid color-mix(in srgb,{T['accent']} 55%,white) !important; outline-offset:4px !important; }}
/* Reminders carries a small pulsing alert indicator and its live pending count. */
.stTabs [data-baseweb="tab"]:last-child:after {{
  content:""; display:inline-block; width:8px; height:8px; margin-left:8px; vertical-align:middle;
  border-radius:50%; background:{T['accent2']};
  box-shadow:0 0 0 3px color-mix(in srgb,{T['accent2']} 18%,transparent),0 0 14px {T['accent2']};
  animation:novaBadgePulse 1.7s ease-in-out infinite;
}}
@keyframes novaBadgePulse {{ 0%,100% {{ transform:scale(.88);opacity:.78; }} 50% {{ transform:scale(1.3);opacity:1; }} }}
@media(max-width:760px) {{
  .stTabs [data-baseweb="tab-list"] {{ flex-wrap:nowrap !important; overflow-x:auto !important; padding:.65rem !important; gap:.5rem !important; scrollbar-width:thin !important; }}
  .stTabs [data-baseweb="tab"] {{ min-height:48px !important; padding:.62rem .9rem !important; font-size:.82rem !important; }}
}}
@media(prefers-reduced-motion:reduce) {{ .stTabs [data-baseweb="tab"],.stTabs [data-baseweb="tab"]:before {{ transition:none !important; animation:none !important; }} }}

/* FINAL NAVIGATION OVERRIDE — every section is its own large button. */
.stTabs [data-baseweb="tab-list"] {{
  display:flex !important;
  flex-flow:row wrap !important;
  align-items:stretch !important;
  justify-content:flex-start !important;
  gap:14px !important;
  width:100% !important;
  padding:0 !important;
  margin:14px 0 24px !important;
  overflow:visible !important;
  background:transparent !important;
  border:0 !important;
  border-radius:0 !important;
  box-shadow:none !important;
  backdrop-filter:none !important;
}}
.stTabs [data-baseweb="tab"] {{
  display:flex !important;
  flex:0 1 190px !important;
  min-width:145px !important;
  max-width:calc(25% - 10px) !important;
  min-height:54px !important;
  align-items:center !important;
  justify-content:center !important;
  padding:10px 14px !important;
  margin:0 !important;
  border:1px solid color-mix(in srgb,{T['accent']} 34%,white) !important;
  border-radius:18px !important;
  background:linear-gradient(145deg,#ffffff,color-mix(in srgb,{T['accent']} 10%,#f5f7ff)) !important;
  color:{T['ink']} !important;
  font-size:.88rem !important;
  line-height:1.2 !important;
  font-weight:850 !important;
  white-space:normal !important;
  text-align:center !important;
  box-shadow:0 8px 20px rgba(26,39,75,.10),inset 0 1px 0 #fff !important;
}}
.stTabs [data-baseweb="tab"] > div {{
  justify-content:center !important;
  font-size:.88rem !important;
  font-weight:850 !important;
  color:inherit !important;
}}
.stTabs [data-baseweb="tab"]:hover {{
  transform:translateY(-5px) scale(1.025) !important;
  box-shadow:0 15px 30px color-mix(in srgb,{T['accent']} 28%,transparent) !important;
}}
.stTabs [data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"]:hover {{
  color:#fff !important;
  background:linear-gradient(125deg,{T['accent']},{T['accent2']}) !important;
  border:1px solid color-mix(in srgb,{T['accent2']} 70%,white) !important;
  box-shadow:0 0 0 4px color-mix(in srgb,{T['accent']} 14%,transparent),0 13px 30px color-mix(in srgb,{T['accent']} 42%,transparent) !important;
  transform:translateY(-3px) !important;
}}
.stTabs [data-baseweb="tab"] * {{ color:inherit !important; }}
.stTabs [data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"] * {{ color:#fff !important; }}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"] {{ display:none !important; }}
@media(max-width:1050px) {{
  .stTabs [data-baseweb="tab"] {{ flex:0 1 190px !important; min-width:145px !important; max-width:calc(33.333% - 10px) !important; }}
}}
@media(max-width:720px) {{
  .stTabs [data-baseweb="tab-list"] {{ gap:10px !important; }}
  .stTabs [data-baseweb="tab"] {{ flex:1 1 160px !important; min-width:calc(50% - 6px) !important; max-width:calc(50% - 5px) !important; min-height:50px !important; padding:9px 8px !important; font-size:.82rem !important; }}
  .stTabs [data-baseweb="tab"] > div {{ font-size:.82rem !important; }}
}}
@media(max-width:430px) {{
  .stTabs [data-baseweb="tab"] {{ flex:1 1 100% !important; min-width:100% !important; max-width:100% !important; }}
}}
.stButton>button,.stFormSubmitButton>button,[data-testid="stDownloadButton"]>button {{ min-height:42px !important; font-weight:850 !important; letter-spacing:.01em !important; border:1px solid rgba(255,255,255,.24) !important; box-shadow:0 7px 17px color-mix(in srgb,{T['accent']} 18%,transparent) !important; }}
.stButton>button:active,.stFormSubmitButton>button:active {{ transform:scale(.975) !important; }}

/* Floating ambient graphics, recolored for the selected student theme. */
.stApp:before {{ content:""; position:fixed; inset:0; z-index:0; pointer-events:none; opacity:.48; background:{'radial-gradient(circle at 12% 18%,rgba(85,120,236,.15),transparent 18rem),radial-gradient(circle at 88% 32%,rgba(139,108,232,.13),transparent 20rem),radial-gradient(circle at 68% 90%,rgba(39,184,197,.10),transparent 18rem)' if T['key']=='clean' else 'repeating-linear-gradient(118deg,transparent 0 115px,rgba(229,57,53,.045) 116px 118px,transparent 119px 210px),radial-gradient(circle at 85% 18%,rgba(229,57,53,.15),transparent 19rem)' if T['key']=='sports' else 'radial-gradient(circle at 12% 22%,rgba(165,107,232,.16),transparent 18rem),radial-gradient(circle at 88% 34%,rgba(240,164,75,.14),transparent 17rem),repeating-linear-gradient(90deg,transparent 0 28px,rgba(165,107,232,.025) 29px 30px)' if T['key']=='music' else 'radial-gradient(circle at 50% 4%,rgba(213,173,88,.16),transparent 22rem),radial-gradient(rgba(199,155,67,.22) .8px,transparent 1.3px)'}; background-size:100% 100%; animation:novaAmbient 18s ease-in-out infinite alternate; }}
.stApp > header {{ position:relative; z-index:2; }}
.stApp [data-testid="stAppViewContainer"] {{ position:relative; z-index:1; }}
@keyframes novaAmbient {{ from {{ transform:translate3d(0,0,0) scale(1); }} to {{ transform:translate3d(0,-10px,0) scale(1.015); }} }}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stMetric"], [data-testid="stExpander"] {{ box-shadow:0 8px 24px rgba(24,35,65,.045); }}
[data-testid="stVerticalBlockBorderWrapper"]:hover,[data-testid="stMetric"]:hover,[data-testid="stExpander"]:hover {{ transform:translateY(-3px); box-shadow:0 15px 32px color-mix(in srgb,{T['accent']} 13%,rgba(24,35,65,.07)); }}
.nova-topbar-note {{ color:{T['muted']}; }}
.nova-brand-mark {{ background:linear-gradient(135deg,{T['accent']},{T['accent2']}) !important; }}
.nova-brand-light {{ color:{T['accent']} !important; }}
.nova-hero-v2 {{ background:{T['hero']} !important; }}
.nova-hero-v2 .nova-title span {{ color:{T['accent2']} !important; }}
.nova-section-kicker {{ color:{T['accent']} !important; }}
.nova-date-chip {{ border-color:{T['line']}; }}
.nova-goal-ring {{ background:conic-gradient({T['accent']} var(--goal),rgba(255,255,255,.18) 0); }}
.nova-goal-ring:before {{ background:{T['hero']}; }}
.nova-hero-stat strong {{ color:{T['accent2']}; }}
.nova-calendar-day.active {{ background:{T['accent']} !important; box-shadow:0 0 0 3px color-mix(in srgb,{T['accent']} 18%,transparent); }}
.nova-calendar-day {{ border-color:{T['line']}; }}
.nova-theme-tag {{ background:color-mix(in srgb,{T['accent']} 12%,white); color:{T['accent']}; }}
.nova-hero-v2:before {{ background:radial-gradient(circle, color-mix(in srgb,{T['accent2']} 30%,transparent), transparent 68%); }}
.nova-float-card>span {{ color:{T['accent']}; background:color-mix(in srgb,{T['accent']} 12%,white); }}
{("[data-testid=\"stProgressBar\"] > div > div { background:repeating-linear-gradient(135deg," + T['accent'] + " 0 8px," + T['accent2'] + " 8px 16px) !important; border-radius:4px !important; } .nova-hero-v2:after { background-image:repeating-linear-gradient(135deg,rgba(255,255,255,.08) 0 2px,transparent 2px 14px); opacity:.35; }" if T['key'] == 'sports' else "")}
{(".nova-hero-v2:after { background-image:radial-gradient(rgba(255,255,255,.22) 1px,transparent 1.5px); background-size:22px 22px; opacity:.28; }" if T['key'] == 'music' else "")}
{(".nova-hero-v2 { border:1px solid rgba(213,173,88,.35); box-shadow:0 24px 60px rgba(9,23,46,.24); } .nova-float-card { border-radius:7px; } [data-testid=\"stVerticalBlockBorderWrapper\"] { border-top:2px solid " + T['accent'] + " !important; }" if T['key'] == 'cinema' else "")}
{("[data-testid=\"stVerticalBlockBorderWrapper\"] { border-left:4px solid " + T['accent'] + " !important; background:linear-gradient(135deg,rgba(255,255,255,.96),rgba(246,235,255,.88)) !important; }" if T['key'] == 'music' else "")}
{("[data-testid=\"stVerticalBlockBorderWrapper\"] { border-left:4px solid " + T['accent2'] + " !important; } [data-testid=\"stMetricValue\"] { font-family:monospace !important; }" if T['key'] == 'sports' else "")}
</style>
"""
st.markdown(theme_css, unsafe_allow_html=True)

header_tasks = get_tasks()
today_iso = date.today().isoformat()
today_due_tasks = [x for x in header_tasks if x["due_date"] == today_iso]
today_done_tasks = sum(1 for x in today_due_tasks if x["status"] == "Completed")
daily_goal = 3
goal_percent = min(100, int((today_done_tasks / daily_goal) * 100))
active_streak = calculate_study_streak()

headline_parts = T["headline"].split("|", 1)
hero_first = headline_parts[0].strip()
hero_second = headline_parts[1].strip() if len(headline_parts) > 1 else "Keep moving forward."
hero_html = f"""
<div class="nova-topbar-tag nova-theme-tag">{T['icon']} &nbsp; {selected_theme.upper()} MODE</div>
<div class="nova-hero nova-hero-v2">
  <div class="nova-hero-copy">
    <div class="nova-eyebrow">✦ YOUR LEARNING, YOUR VIBE</div>
    <div class="nova-title">{hero_first}<br><span>{hero_second}</span></div>
    <div class="nova-subtitle">{T['sub']}</div>
    <div class="nova-pills"><span class="nova-pill">{T['pill1']}</span><span class="nova-pill">{T['pill2']}</span><span class="nova-pill">{T['pill3']}</span></div>
  </div>
  <div class="nova-hero-visual">
    <div class="nova-orbit nova-orbit-one"></div><div class="nova-orbit nova-orbit-two"></div>
    <span class="nova-spark s1">✦</span><span class="nova-spark s2">✧</span><span class="nova-spark s3">✳</span>
    <div class="nova-orbit-core nova-theme-symbol">{T['symbol']}</div>
    <div class="nova-float-card nova-float-top"><span>✧</span><div><b>{T['float1']}</b><small>{T['float1sub']}</small></div></div>
    <div class="nova-float-card nova-float-bottom"><span>↗</span><div><b>{T['float2']}</b><small>{T['float2sub']}</small></div></div>
  </div>
</div>
<div class="nova-hero-bottom">
  <div class="nova-goal-card">
    <div class="nova-goal-ring" style="--goal:{goal_percent}%"><span>{today_done_tasks}<small>/ {daily_goal}</small></span></div>
    <div><b>Today's task goal</b><small>{today_done_tasks} of {daily_goal} completed tasks due today</small></div>
  </div>
  <div class="nova-hero-stat"><strong>🔥 {active_streak}</strong><span>day study streak</span></div>
  <div class="nova-hero-stat"><strong>📚 {len([x for x in header_tasks if x['status'] == 'Pending'])}</strong><span>tasks in your queue</span></div>
</div>
<div class="nova-section-intro"><div><span class="nova-section-kicker">YOUR WORKSPACE</span><h2>Welcome back, learner</h2><p>Your goals, your pace, your own kind of progress.</p></div><div class="nova-date-chip">✦ &nbsp; {T['motivation']}</div></div>
"""
# Theme-based motivational quotes. The quotes are short and attributed to their speakers.
# The Next Quote control is kept inside the lightweight quote iframe, so it does not rerun Streamlit.
THEME_QUOTES = {
    "Clean Focus": [
        ("Dream, dream, dream. Dreams transform into thoughts and thoughts result in action.", "A.P.J. Abdul Kalam"),
        ("The important thing is not to stop questioning.", "Albert Einstein"),
        ("Well done is better than well said.", "Benjamin Franklin"),
        ("The secret of getting ahead is getting started.", "Mark Twain"),
    ],
    "Sports Fan": [
        ("Self-belief and hard work will always earn you success.", "Virat Kohli"),
        ("I can't accept not trying.", "Michael Jordan"),
        ("I work 120 per cent every day in my life.", "Virat Kohli"),
        ("Talent wins games, but teamwork and intelligence win championships.", "Michael Jordan"),
    ],
    "Music Fan": [
        ("The harder you work, the luckier you get.", "Ed Sheeran"),
        ("Instant success never comes.", "A.R. Rahman"),
        ("If you give a kid confidence, the sky is the limit.", "Ed Sheeran"),
        ("No matter what happens in life, be good to people.", "Taylor Swift"),
    ],
    "Movie / Cinema": [
        ("Celebrating life is success.", "Shah Rukh Khan"),
        ("It ain't about how hard you hit. It's about how hard you can get hit and keep moving forward.", "Rocky Balboa · Rocky"),
        ("Sometimes you gotta run before you can walk.", "Tony Stark · Iron Man"),
        ("Why do we fall? So we can learn to pick ourselves up.", "Alfred · Batman Begins"),
    ],
}

_quote_items = json.dumps(THEME_QUOTES[selected_theme], ensure_ascii=False)
components.html(
    f"""
    <div id="nova-quote-banner" role="region" aria-label="Daily motivational quote">
      <div class="nova-quote-topline">
        <span class="nova-quote-kicker">✦ DAILY SPARK · {selected_theme.upper()}</span>
        <span class="nova-quote-tag">ONE STEP. RIGHT NOW.</span>
      </div>
      <div class="nova-quote-main">
        <span class="nova-quote-mark">“</span>
        <div id="nova-quote-text">Loading your inspiration…</div>
      </div>
      <div class="nova-quote-bottom">
        <span id="nova-quote-author"></span>
        <span class="nova-quote-auto">✦ &nbsp; NEW INSPIRATION EVERY 6 SECONDS</span>
      </div>
    </div>
    <style>
      *{{box-sizing:border-box}}
      #nova-quote-banner{{width:100%;padding:17px 22px 15px;border:1px solid color-mix(in srgb,{T['accent']} 22%,#e7eaf2);border-left:5px solid {T['accent']};border-radius:18px;background:linear-gradient(115deg,#fff 0%,#fbfcff 72%,color-mix(in srgb,{T['accent']} 7%,#fff) 100%);box-shadow:0 13px 34px rgba(22,34,66,.075);font-family:Arial,sans-serif;min-height:112px;overflow:hidden;position:relative;}}
      #nova-quote-banner:after{{content:'✦';position:absolute;right:18px;top:12px;font-size:42px;color:{T['accent']};opacity:.09;pointer-events:none}}
      .nova-quote-topline,.nova-quote-bottom{{display:flex;align-items:center;justify-content:space-between;gap:12px}}
      .nova-quote-kicker{{font-size:10px;letter-spacing:1.7px;font-weight:900;color:{T['accent']}}}
      .nova-quote-tag{{font-size:9px;letter-spacing:1.1px;font-weight:900;color:#8792a7}}
      .nova-quote-main{{display:flex;align-items:flex-start;gap:9px;margin:8px 0 8px;min-height:34px;transition:opacity .22s ease;position:relative;z-index:1}}
      .nova-quote-mark{{font-family:Georgia,serif;font-size:35px;line-height:.9;color:{T['accent']};font-weight:900}}
      #nova-quote-text{{font-size:clamp(15px,1.8vw,20px);line-height:1.35;font-weight:800;letter-spacing:-.25px;color:#202b42;padding-top:2px}}
      #nova-quote-author{{font-size:11px;font-weight:800;color:#77839a}}
      .nova-quote-auto{{font-size:9px;letter-spacing:.8px;font-weight:900;color:{T['accent']};opacity:.8}}
      @media(max-width:520px){{#nova-quote-banner{{padding:14px 15px;min-height:110px}}.nova-quote-tag{{display:none}}#nova-quote-text{{font-size:15px}}}}
      @media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
    </style>
    <script>
      const novaQuotes = {_quote_items};
      let novaQuoteIndex = Math.floor(Math.random() * novaQuotes.length);
      const quoteText = document.getElementById('nova-quote-text');
      const quoteAuthor = document.getElementById('nova-quote-author');
      function showNovaQuote(){{
        const q = novaQuotes[novaQuoteIndex];
        const main = document.querySelector('.nova-quote-main');
        main.style.opacity = '0';
        window.setTimeout(() => {{
          quoteText.textContent = q[0];
          quoteAuthor.textContent = '— ' + q[1];
          main.style.opacity = '1';
        }}, 170);
        novaQuoteIndex = (novaQuoteIndex + 1) % novaQuotes.length;
      }}
      showNovaQuote();
      // Quotes rotate automatically; no click is needed.
      window.setInterval(showNovaQuote, 6000);
    </script>
    """,
    height=142,
    scrolling=False,
)


st.markdown(hero_html, unsafe_allow_html=True)


_active_reminders = get_notifications()
_reminder_count = len(get_tasks("Pending"))
for _reminder in _active_reminders:
    st.warning("🔔 " + _reminder["message"])

# Real navigation buttons (rather than Streamlit's compact horizontal tabs).
# The selected section is stored in session state, so each button opens its section.
NOVA_SECTIONS = [
    ("dashboard", "🏠  Dashboard"),
    ("add_task", "➕  Add Task"),
    ("schedule", "🗓️  Smart Schedule"),
    ("study_help", "🧠  Study & Exam Help"),
    ("quiz_history", "📈  Quiz History"),
    ("ai_agent", "🤖  AI Agent"),
    ("documents", "📚  My Documents"),
    ("memory", "🧠  Agent Memory"),
    ("reminders", f"🔔  Reminders  ·  {_reminder_count}"),
]
if "nova_active_section" not in st.session_state:
    st.session_state.nova_active_section = "dashboard"

st.markdown("<div class='nova-nav-heading'>YOUR STUDY SPACE <span>CHOOSE A SECTION</span></div>", unsafe_allow_html=True)
nav_columns = st.columns(3, gap="medium")
for nav_index, (nav_key, nav_label) in enumerate(NOVA_SECTIONS):
    with nav_columns[nav_index % 3]:
        st.button(
            nav_label,
            key=f"nova_nav_{nav_key}",
            use_container_width=True,
            type="primary" if st.session_state.nova_active_section == nav_key else "secondary",
            on_click=lambda section=nav_key: setattr(st.session_state, "nova_active_section", section),
        )

# Theme-aware styling for the large navigation buttons.
st.markdown(f"""
<style>
.nova-nav-heading {{ display:flex; justify-content:space-between; align-items:center; margin:1.1rem .15rem .7rem; color:{T['ink']}; font-size:.78rem; font-weight:950; letter-spacing:.13em; }}
.nova-nav-heading span {{ color:{T['muted']}; font-size:.62rem; letter-spacing:.12em; }}
div[class*="st-key-nova_nav_"] {{ margin-bottom:.25rem; }}
/* Medium-sized navigation tiles with high-contrast labels in BOTH states. */
div[class*="st-key-nova_nav_"] button {{
  min-height:58px !important; height:auto !important; width:100% !important;
  padding:.62rem .72rem !important; white-space:normal !important;
  line-height:1.2 !important; text-align:center !important;
  border-radius:14px !important;
  border:1px solid color-mix(in srgb,{T['accent']} 38%,#cbd5e1) !important;
  background:linear-gradient(135deg,#f0f4ff 0%,#e4eaff 100%) !important;
  color:#243451 !important; font-size:.88rem !important; font-weight:850 !important;
  opacity:1 !important; text-shadow:none !important;
  box-shadow:0 4px 11px rgba(24,35,65,.09),inset 0 1px 0 rgba(255,255,255,.95) !important;
  transition:transform .18s ease,box-shadow .18s ease,background .18s ease !important;
}}
div[class*="st-key-nova_nav_"] button p,
div[class*="st-key-nova_nav_"] button span,
div[class*="st-key-nova_nav_"] button div {{
  color:#243451 !important; opacity:1 !important;
  font-size:inherit !important; font-weight:850 !important;
}}
div[class*="st-key-nova_nav_"] button:hover {{
  transform:translateY(-2px) !important;
  background:linear-gradient(135deg,#e1e9ff,#d4defd) !important;
  border-color:{T['accent']} !important;
  box-shadow:0 8px 17px color-mix(in srgb,{T['accent']} 20%,transparent) !important;
}}
div[class*="st-key-nova_nav_"] button[kind="primary"] {{
  color:#fff !important; background:linear-gradient(120deg,{T['accent']},{T['accent2']}) !important;
  border:1px solid color-mix(in srgb,{T['accent2']} 75%,white) !important;
  box-shadow:0 5px 14px color-mix(in srgb,{T['accent']} 27%,transparent) !important;
}}
div[class*="st-key-nova_nav_"] button[kind="primary"] p,
div[class*="st-key-nova_nav_"] button[kind="primary"] span,
div[class*="st-key-nova_nav_"] button[kind="primary"] div {{ color:#fff !important; }}
@media(max-width:700px) {{
  div[class*="st-key-nova_nav_"] button {{ min-height:52px !important; padding:.55rem .4rem !important; font-size:.82rem !important; }}
}}
</style>
""", unsafe_allow_html=True)



# ---------------------------------------------------------
# 7. DASHBOARD
# ---------------------------------------------------------

if st.session_state.nova_active_section == "dashboard":
    # Theme-reactive browser focus timer. Timer runs in its own iframe so it
    # remains responsive without blocking Streamlit's Python process.
    st.markdown("### ⏱️ Focus room")
    st.caption("A quiet space to begin. Choose a session, press play, and give one thing your full attention.")
    timer_html = r"""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>
    *{box-sizing:border-box}body{margin:0;padding:0;background:transparent;font-family:Inter,Arial,sans-serif;color:__TEXT__}
    .room{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:22px 26px;min-height:260px;border-radius:22px;background:__BG__;border:1px solid rgba(255,255,255,.12);box-shadow:0 14px 35px rgba(10,20,50,.13)}
    .room:before{content:"";position:absolute;width:250px;height:250px;border-radius:50%;right:18%;top:-180px;background:__ACCENT__;opacity:.18;filter:blur(12px)}
    .left{position:relative;z-index:1;min-width:190px}.eyebrow{font-size:10px;letter-spacing:2px;font-weight:900;opacity:.7;text-transform:uppercase}.title{font-size:22px;font-weight:850;margin:8px 0 4px}.sub{font-size:12px;opacity:.68;max-width:230px;line-height:1.5}
    .dial{position:relative;display:grid;place-items:center;width:174px;height:174px;flex:0 0 174px;border-radius:50%;background:conic-gradient(__ACCENT__ var(--p,0%),rgba(255,255,255,.15) 0);box-shadow:0 0 34px color-mix(in srgb,__ACCENT__ 22%,transparent)}
    .dial:before{content:"";position:absolute;inset:9px;border-radius:50%;background:__BG__;border:1px solid rgba(255,255,255,.13)}
    .time{position:relative;z-index:1;text-align:center;font-size:37px;letter-spacing:-2px;font-weight:900;font-variant-numeric:tabular-nums}.mode{position:relative;z-index:1;margin-top:2px;text-align:center;font-size:9px;letter-spacing:2px;font-weight:900;opacity:.7}
    .controls{position:relative;z-index:1;display:flex;flex-direction:column;gap:9px;min-width:130px}.controls button,.controls select{font:700 12px Inter,Arial,sans-serif;border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:10px 12px;color:__TEXT__;background:rgba(255,255,255,.1);cursor:pointer}.controls button.primary{background:linear-gradient(110deg,__ACCENT__,__ACCENT2__);border:0;color:#fff}.controls button:hover{filter:brightness(1.12);transform:translateY(-1px)}.controls select{outline:none}.music-bars{display:flex;align-items:center;gap:4px;height:22px;margin-top:15px}.music-bars i{width:4px;border-radius:5px;background:__ACCENT2__;height:6px;animation:wave .8s ease-in-out infinite alternate}.music-bars i:nth-child(2n){animation-delay:.25s}.music-bars i:nth-child(3n){animation-delay:.45s}@keyframes wave{to{height:21px}}
    .room[data-theme="sports"]{border:2px solid rgba(255,255,255,.16);border-radius:13px}.room[data-theme="sports"] .time{font-family:monospace;font-size:40px}.room[data-theme="sports"] .dial{border-radius:18px}.room[data-theme="music"]{border-radius:28px}.room[data-theme="cinema"]{border:1px solid rgba(213,173,88,.45);border-radius:9px}.room[data-theme="cinema"] .dial{border-radius:10px}.room[data-theme="cinema"] .title{font-family:Georgia,serif;letter-spacing:.3px}
    @media(max-width:620px){.room{flex-wrap:wrap;justify-content:center;text-align:center;padding:18px}.left{width:100%}.sub{margin:auto}.controls{flex-direction:row;flex-wrap:wrap;justify-content:center;width:100%}.controls select{max-width:135px}.dial{width:150px;height:150px;flex-basis:150px}.time{font-size:32px}}
    </style></head><body><div class="room" data-theme="__THEME__"><div class="left"><div class="eyebrow">STUDYSPARK FOCUS SESSION</div><div class="title">__TITLE__</div><div class="sub">__SUB__</div><div class="music-bars"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="dial" id="dial"><div><div class="time" id="time">25:00</div><div class="mode" id="mode">FOCUS</div></div></div><div class="controls"><select id="preset" aria-label="Timer mode"><option value="1500">Focus · 25 min</option><option value="300">Short break · 5 min</option><option value="900">Long break · 15 min</option></select><button class="primary" id="toggle">▶ Start focus</button><button id="reset">↺ Reset timer</button></div></div><script>
    let total=1500,remaining=1500,interval=null;const timeEl=document.getElementById('time'),dial=document.getElementById('dial'),modeEl=document.getElementById('mode'),toggle=document.getElementById('toggle'),preset=document.getElementById('preset');
    function paint(){let m=Math.floor(remaining/60),s=remaining%60;timeEl.textContent=String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');dial.style.setProperty('--p',((total-remaining)/total*100)+'%')}
    function stop(){if(interval){clearInterval(interval);interval=null}toggle.textContent='▶ Resume session'}
    function start(){if(interval)return;toggle.textContent='Ⅱ Pause';interval=setInterval(()=>{remaining=Math.max(0,remaining-1);paint();if(remaining===0){stop();toggle.textContent='✓ Session complete';modeEl.textContent='WELL DONE'}} ,1000)}
    toggle.addEventListener('click',()=>{if(remaining===0){remaining=total;paint();modeEl.textContent='READY';toggle.textContent='▶ Start focus';return}interval?stop():start()});
    document.getElementById('reset').addEventListener('click',()=>{stop();remaining=total;paint();toggle.textContent='▶ Start focus';modeEl.textContent='READY'});
    preset.addEventListener('change',()=>{stop();total=Number(preset.value);remaining=total;modeEl.textContent=preset.options[preset.selectedIndex].text.split(' · ')[0].toUpperCase();toggle.textContent='▶ Start session';paint()});
    paint();
    </script></body></html>"""
    timer_replacements = {
        "__TEXT__": T["timer_text"], "__BG__": T["timer_bg"], "__ACCENT__": T["timer_accent"],
        "__ACCENT2__": T["timer_accent2"], "__THEME__": T["key"],
        "__TITLE__": {"clean":"Start with one clear goal.","sports":"THE NEXT PLAY IS YOURS.","music":"Find your study rhythm.","cinema":"NOW PLAYING: YOUR FUTURE."}[T["key"]],
        "__SUB__": {"clean":"25 minutes of calm, distraction-free progress.","sports":"Clock in. Lock in. Beat your personal best.","music":"A little focus, a little flow, a lot of progress.","cinema":"Your focus session is the main event."}[T["key"]],
    }
    for token, value in timer_replacements.items():
        timer_html = timer_html.replace(token, value)
    st.components.v1.html(timer_html, height=285, scrolling=False)
    st.caption("The timer runs locally in this browser panel. Completed sessions are not yet added to your study-history records.")

    tasks = get_tasks()
    pending = [
        task for task in tasks
        if task["status"] == "Pending"
    ]
    completed = [
        task for task in tasks
        if task["status"] == "Completed"
    ]
    overdue = [
        task for task in pending
        if date.fromisoformat(task["due_date"]) < date.today()
    ]

    col1, col2, col3 = st.columns(3)
    col1.metric("Pending tasks", len(pending))
    col2.metric("Completed tasks", len(completed))
    col3.metric("Overdue tasks", len(overdue))

    total_tasks = len(tasks)
    progress = (
        len(completed) / total_tasks
        if total_tasks > 0 else 0
    )

    st.subheader("📊 Your Study Progress")
    st.progress(progress)
    st.write(
        f"You have completed {len(completed)} out of "
        f"{total_tasks} tasks ({progress * 100:.1f}%)."
    )

    streak = calculate_study_streak()
    st.divider()
    st.subheader("🔥 Your Study Streak")
    st.metric("Consecutive Study Days", f"{streak} days")

    if streak > 0:
        st.success(
            f"Great work! You have maintained a {streak}-day streak!"
        )
    else:
        st.info("Complete a task today to start your study streak!")

    st.divider()
    st.subheader("Your tasks")

    if not tasks:
        st.info("You have no tasks yet. Open **Add task** to create your first task.")
    else:
        # Group task cards by subject, then rank each subject's tasks by urgency.
        subject_groups = {}
        for task in tasks:
            subject_groups.setdefault(task["subject"], []).append(task)

        for subject_name in sorted(subject_groups):
            subject_tasks = subject_groups[subject_name]
            subject_completed = sum(1 for item in subject_tasks if item["status"] == "Completed")
            subject_percent = int((subject_completed / len(subject_tasks)) * 100)
            st.markdown(
                f"#### 📘 {subject_name}  ·  {subject_percent}% complete"
            )

            for task in sorted(subject_tasks, key=priority_score, reverse=True):
                due = date.fromisoformat(task["due_date"])
                label = {
                    "High": "🔴",
                    "Medium": "🟡",
                    "Low": "🟢"
                }.get(task["priority"], "⚪")

                with st.container(border=True):
                    left, middle, right = st.columns([5, 2, 2])
                    left.markdown(f"**{label} {task['title']}**")
                    left.caption(
                        f"{task['estimated_hours']:g} hour(s) • {task['priority']} priority"
                    )
                    middle.write(f"Due: {due.strftime('%d %b %Y')}")
                    right.write(task["status"])

                    button_col1, button_col2 = st.columns(2)

                    if (
                        task["status"] == "Pending"
                        and button_col1.button(
                            "✓ Mark completed",
                            key=f"done_{task['id']}"
                        )
                    ):
                        update_status(task["id"], "Completed")
                        st.rerun()

                    if button_col2.button(
                        "Delete",
                        key=f"delete_{task['id']}"
                    ):
                        delete_task(task["id"])
                        st.rerun()

    st.divider()
    st.subheader("📅 Weekly Study Activity")

    weekly_data = get_weekly_activity()
    calendar_html = '<div class="nova-calendar">'
    for day_item in weekly_data:
        active_class = "active" if day_item["Activity"] else ""
        status_text = "Studied" if day_item["Activity"] else "Rest day"
        calendar_html += f'<div class="nova-calendar-day {active_class}"><b>{day_item["Date"]}</b><span class="dot"></span><small>{status_text}</small></div>'
    calendar_html += '</div>'
    st.markdown("#### Your consistency this week")
    st.markdown(calendar_html, unsafe_allow_html=True)
    st.bar_chart(
        weekly_data,
        x="Date",
        y="Activity"
    )

    active_days = sum(item["Activity"] for item in weekly_data)
    st.write(
        f"You studied on {active_days} out of the last 7 days."
    )

    st.divider()
    with st.container(border=True):
        st.markdown("### ✨ Ask StudySpark anything")
        st.caption("Get a quick explanation, ask for a study plan, or create a quiz from the dashboard.")
        quick_col, quick_btn_col = st.columns([5, 1.25], vertical_alignment="bottom")
        with quick_col:
            quick_prompt = st.text_input(
                "Your question", placeholder="e.g. Explain pointers with a simple example...",
                key="nova_dashboard_prompt", label_visibility="collapsed"
            )
        with quick_btn_col:
            ask_nova = st.button("Ask StudySpark ↗", key="nova_dashboard_ask", use_container_width=True)
        if ask_nova:
            if not quick_prompt.strip():
                st.warning("Type a question first.")
            else:
                save_chat_message("user", quick_prompt.strip())
                with st.spinner("StudySpark is thinking..."):
                    quick_answer, quick_error, quick_route = run_study_agent(quick_prompt.strip())
                if quick_answer:
                    save_chat_message("assistant", quick_answer)
                    st.session_state["nova_dashboard_reply"] = quick_answer
                    st.session_state["nova_dashboard_route"] = quick_route
                    st.rerun()
                else:
                    st.error(quick_error)
        if st.session_state.get("nova_dashboard_reply"):
            st.markdown("**StudySpark says:**")
            st.markdown(st.session_state["nova_dashboard_reply"])
            if st.session_state.get("nova_dashboard_route"):
                st.caption(f"Agent route: {st.session_state['nova_dashboard_route']}")
    st.divider()
    st.subheader("🧠 AI Study Performance Analyzer")
    st.write(
        "Ask AI to analyse your study progress and suggest improvements."
    )

    if st.button("Analyse My Study Performance"):
        with st.spinner("Analysing your performance..."):
            answer, error = analyse_study_performance()

        if answer:
            st.markdown(answer)
        else:
            st.error(error)


# ---------------------------------------------------------
# 8. ADD TASK
# ---------------------------------------------------------

if st.session_state.nova_active_section == "add_task":
    st.subheader("Add a task")

    with st.form("task_form", clear_on_submit=True):
        title = st.text_input(
            "Task name",
            placeholder="Example: Complete Python assignment"
        )
        subject = st.text_input(
            "Subject / category",
            placeholder="Example: Python"
        )
        due = st.date_input(
            "Deadline",
            value=date.today() + timedelta(days=1),
            min_value=date.today()
        )
        hours = st.number_input(
            "Estimated time (hours)",
            min_value=0.5,
            max_value=24.0,
            value=2.0,
            step=0.5
        )
        priority = st.selectbox(
            "Importance",
            ["High", "Medium", "Low"]
        )

        submitted = st.form_submit_button(
            "Save task",
            type="primary"
        )

        if submitted:
            if not title.strip() or not subject.strip():
                st.error("Please enter both a task name and subject.")
            else:
                add_task(
                    title.strip(),
                    subject.strip(),
                    due,
                    hours,
                    priority
                )
                st.success("Task saved!")
                st.rerun()


# ---------------------------------------------------------
# 9. SMART SCHEDULE AND PERSONAL PLANNER
# ---------------------------------------------------------

if st.session_state.nova_active_section == "schedule":
    st.subheader("Generate today's study schedule")
    st.write(
        "The scheduler considers deadline, importance and estimated effort."
    )

    available = st.slider(
        "How many hours can you study today?",
        1,
        12,
        4,
        key="schedule_available_hours"
    )

    pending_tasks = get_tasks("Pending")

    if st.button("Create my schedule", type="primary"):
        schedule, unused = build_schedule(
            pending_tasks,
            available
        )

        st.session_state["schedule"] = [
            (
                task["id"],
                task["title"],
                task["subject"],
                hours,
                task["due_date"],
                task["priority"]
            )
            for task, hours in schedule
        ]
        st.session_state["unused"] = unused

    if "schedule" in st.session_state:
        schedule = st.session_state["schedule"]

        if not schedule:
            st.info("No pending tasks to schedule. Add a task first.")
        else:
            start = datetime.strptime("09:00", "%H:%M")

            for i, item in enumerate(schedule, 1):
                (
                    task_id,
                    title,
                    subject,
                    hours,
                    due_date,
                    priority
                ) = item

                end = start + timedelta(hours=hours)

                with st.container(border=True):
                    st.markdown(f"**{i}. {title}** — {subject}")
                    st.write(
                        f"{start.strftime('%I:%M %p')} – "
                        f"{end.strftime('%I:%M %p')} | "
                        f"{hours:g} hour(s) | {priority} priority"
                    )
                    st.caption(
                        f"Deadline: "
                        f"{date.fromisoformat(due_date).strftime('%d %b %Y')}"
                    )

                start = end + timedelta(minutes=15)

            if st.session_state.get("unused", 0) > 0:
                st.caption(
                    f"You have {st.session_state['unused']:g} "
                    "study hour(s) left."
                )

            st.warning(
                "Tip: Take a 5–15 minute break between focused study blocks."
            )

    st.divider()
    st.subheader("🧠 AI Task Prioritisation")
    st.write(
        "Let Gemini analyse your pending tasks and recommend what you should do first."
    )

    if st.button("Analyse My Tasks with AI"):
        with st.spinner("AI is analysing your tasks..."):
            answer, error = ai_prioritize_tasks(
                get_tasks("Pending")
            )

        if answer:
            st.markdown(answer)
        else:
            st.error(error)

    st.divider()
    st.subheader("📅 Personalised Daily Study Planner")
    st.write("Tell your AI how you prefer to study.")

    preferences = load_study_preferences()

    st.session_state.setdefault(
        "learning_style",
        preferences.get("learning_style", "Practical examples")
    )
    st.session_state.setdefault(
        "session_length",
        preferences.get("session_length", 45)
    )
    st.session_state.setdefault(
        "study_goal",
        preferences.get("study_goal", "")
    )

    available_hours = st.number_input(
        "How many hours can you study today?",
        min_value=1,
        max_value=16,
        value=4,
        key="planner_available_hours"
    )

    learning_style = st.selectbox(
        "How do you prefer to learn?",
        [
            "Practical examples",
            "Reading and theory",
            "Video-based learning",
            "Practice questions",
            "A combination of everything"
        ],
        key="learning_style"
    )

    session_length = st.selectbox(
        "Preferred study session length (minutes)",
        [25, 30, 45, 60, 90],
        key="session_length"
    )

    study_goal = st.text_input(
        "What is your main study goal today?",
        key="study_goal"
    )

    if st.button("Save My Preferences"):
        save_study_preferences({
            "learning_style": learning_style,
            "session_length": session_length,
            "study_goal": study_goal
        })
        st.success("Your study preferences have been saved!")

    if st.button("Generate My Personalised Study Plan"):
        with st.spinner("Creating your personalised study plan..."):
            answer, error = generate_daily_plan(
                get_tasks("Pending"),
                available_hours,
                learning_style,
                session_length,
                study_goal
            )

        if answer:
            st.markdown(answer)
        else:
            st.error(error)


# ---------------------------------------------------------
# 10. STUDY HELP, FLASHCARDS AND QUIZ
# ---------------------------------------------------------

if st.session_state.nova_active_section == "study_help":
    st.subheader("Study and exam assistant")

    mode = st.radio(
        "What do you need help with?",
        [
            "Explain a topic",
            "Break an assignment into steps",
            "Create exam questions",
            "Make a revision plan"
        ],
        horizontal=True
    )

    subject = st.text_input(
        "Subject",
        placeholder="Example: Data Structures"
    )
    study_details = st.text_area(
        "Topic, assignment details or syllabus",
        placeholder="Describe what you need help with..."
    )
    level = st.selectbox(
        "Explanation level",
        ["Beginner", "Intermediate", "Exam-focused"]
    )

    if st.button("Ask study assistant", type="primary"):
        if not subject.strip() or not study_details.strip():
            st.error("Please enter a subject and some details.")
        else:
            instructions = {
                "Explain a topic": (
                    "Explain the topic clearly with a simple definition, "
                    "step-by-step explanation, an example, and a short recap."
                ),
                "Break an assignment into steps": (
                    "Turn the assignment into small actionable steps. "
                    "Include estimated effort and a checklist."
                ),
                "Create exam questions": (
                    "Create 8 exam practice questions of mixed difficulty, "
                    "then provide answers separately under an answer key."
                ),
                "Make a revision plan": (
                    "Create a realistic revision plan. Identify topics, "
                    "order them by importance, and include active recall and practice."
                )
            }

            prompt = f"""
You are a supportive personal study assistant.
Student level: {level}
Subject: {subject}
Request: {instructions[mode]}
Details: {study_details}
Use clear, accurate, student-friendly language.
If information is missing, state your assumptions.
"""

            with st.spinner("Preparing your study help..."):
                answer, error = ai_answer(prompt)

            if answer:
                st.markdown(answer)
            else:
                st.error(error)
                st.info(
                    "AI study help needs a working Gemini API key. "
                    "Task management and scheduling work without it."
                )

    st.divider()
    st.subheader("🗂️ AI Flashcard Generator")

    flashcard_topic = st.text_input(
        "Enter a topic for flashcards",
        placeholder="Example: C pointers",
        key="flashcard_topic"
    )

    if "flashcards" not in st.session_state:
        st.session_state.flashcards = []
    if "flashcard_results" not in st.session_state:
        st.session_state.flashcard_results = {}
    if "flashcard_index" not in st.session_state:
        st.session_state.flashcard_index = 0
    if "show_answer" not in st.session_state:
        st.session_state.show_answer = False

    if st.button("Generate Flashcards"):
        if not flashcard_topic.strip():
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Generating flashcards..."):
                answer, error = generate_flashcards(
                    flashcard_topic.strip()
                )

            if answer:
                try:
                    flashcards = parse_ai_json(answer)

                    if not isinstance(flashcards, list) or not flashcards:
                        raise ValueError("The response is not a non-empty list.")

                    for card in flashcards:
                        if "question" not in card or "answer" not in card:
                            raise ValueError("A flashcard is missing a question or answer.")

                    st.session_state.flashcards = flashcards
                    st.session_state.flashcard_results = {}
                    st.session_state.flashcard_index = 0
                    st.session_state.show_answer = False
                    st.rerun()

                except (json.JSONDecodeError, ValueError) as exc:
                    st.error(f"AI returned an invalid flashcard format: {exc}")
            else:
                st.error(error)

    if st.session_state.flashcards:
        index = st.session_state.flashcard_index
        total_cards = len(st.session_state.flashcards)
        card = st.session_state.flashcards[index]

        st.write(f"Flashcard {index + 1} of {total_cards}")
        st.progress((index + 1) / total_cards)

        known_count = sum(
            result == "Know"
            for result in st.session_state.flashcard_results.values()
        )
        revision_count = sum(
            result == "Don't Know"
            for result in st.session_state.flashcard_results.values()
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Cards", total_cards)
        col2.metric("I Know", known_count)
        col3.metric("Need Revision", revision_count)

        st.markdown("### Question")
        st.info(card["question"])

        if st.button("Show Answer", key="show_flashcard_answer"):
            st.session_state.show_answer = True
            st.rerun()

        if st.session_state.show_answer:
            st.markdown("### Answer")
            st.success(card["answer"])

            response_col1, response_col2 = st.columns(2)

            if response_col1.button("✅ I Know", key="flashcard_know"):
                st.session_state.flashcard_results[index] = "Know"
                st.rerun()

            if response_col2.button("❌ Don't Know", key="flashcard_dont_know"):
                st.session_state.flashcard_results[index] = "Don't Know"
                st.rerun()

            result = st.session_state.flashcard_results.get(index)
            if result:
                st.info(f"Your response: {result}")

            nav_col1, nav_col2 = st.columns(2)

            if nav_col1.button(
                "⬅️ Previous",
                key="flashcard_previous",
                disabled=(index == 0)
            ):
                st.session_state.flashcard_index -= 1
                st.session_state.show_answer = False
                st.rerun()

            if nav_col2.button(
                "Next ➡️",
                key="flashcard_next",
                disabled=(index == total_cards - 1)
            ):
                st.session_state.flashcard_index += 1
                st.session_state.show_answer = False
                st.rerun()

            if index == total_cards - 1:
                st.success("You are viewing the last flashcard.")

    st.divider()
    st.subheader("📝 AI Quiz Generator")

    quiz_topic = st.text_input(
        "Enter a topic for your quiz",
        placeholder="Example: Python functions",
        key="quiz_topic"
    )
    recommended_level, level_reason = adaptive_difficulty()
    quiz_level = st.selectbox(
        "Quiz difficulty",
        ["Beginner", "Intermediate", "Advanced"],
        index=["Beginner", "Intermediate", "Advanced"].index(recommended_level)
    )
    st.caption(f"Adaptive recommendation: {level_reason}")

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = []
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    if st.button("Generate Quiz"):
        if not quiz_topic.strip():
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Generating your quiz..."):
                answer, error = generate_quiz(quiz_topic.strip(), quiz_level)

            if answer:
                try:
                    quiz_data = parse_ai_json(answer)

                    if not isinstance(quiz_data, list) or not quiz_data:
                        raise ValueError("The response is not a non-empty list.")

                    for question in quiz_data:
                        if not all(
                            key in question
                            for key in ("question", "options", "answer", "explanation")
                        ):
                            raise ValueError("A question is missing required fields.")

                        if len(question["options"]) != 4:
                            raise ValueError("Each question must have four options.")

                        if question["answer"] not in question["options"]:
                            raise ValueError("A correct answer does not match its options.")

                    # Clear answers from the previous quiz.
                    for key in list(st.session_state.keys()):
                        if key.startswith("quiz_answer_"):
                            del st.session_state[key]

                    st.session_state.quiz_data = quiz_data
                    st.session_state.quiz_topic_saved = quiz_topic.strip()
                    st.session_state.quiz_submitted = False
                    st.session_state.pop("quiz_score", None)
                    st.rerun()

                except (json.JSONDecodeError, ValueError) as exc:
                    st.error(f"AI returned an invalid quiz format: {exc}")
            else:
                st.error(error)

    if st.session_state.quiz_data:
        st.write(
            f"Topic: **{st.session_state.get('quiz_topic_saved', quiz_topic)}**"
        )
        st.write(f"Total Questions: {len(st.session_state.quiz_data)}")

        if not st.session_state.quiz_submitted:
            for i, question in enumerate(st.session_state.quiz_data):
                st.markdown(
                    f"### Q{i + 1}. {question['question']}"
                )
                st.radio(
                    "Select your answer:",
                    question["options"],
                    index=None,
                    key=f"quiz_answer_{i}"
                )
                st.divider()

            if st.button("Submit Quiz", key="submit_quiz_button"):
                score = 0

                for i, question in enumerate(st.session_state.quiz_data):
                    selected = st.session_state.get(
                        f"quiz_answer_{i}"
                    )
                    if selected == question["answer"]:
                        score += 1

                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True

                save_quiz_result(
                    st.session_state.quiz_topic_saved,
                    score,
                    len(st.session_state.quiz_data)
                )
                st.rerun()

        if st.session_state.quiz_submitted:
            total = len(st.session_state.quiz_data)
            score = st.session_state.quiz_score
            percentage = (score / total) * 100 if total else 0

            st.divider()
            st.subheader("📊 Your Quiz Results")
            st.metric("Your Score", f"{score}/{total}")
            st.progress(percentage / 100)
            st.write(f"Accuracy: {percentage:.1f}%")

            st.subheader("📝 Answer Review")

            for i, question in enumerate(st.session_state.quiz_data):
                selected = st.session_state.get(
                    f"quiz_answer_{i}"
                )

                st.markdown(
                    f"**Q{i + 1}. {question['question']}**"
                )
                st.write(f"Your answer: {selected if selected else 'Not answered'}")
                st.write(f"Correct answer: {question['answer']}")

                if selected == question["answer"]:
                    st.success("Correct")
                else:
                    st.error("Incorrect")

                st.info(question["explanation"])
                st.divider()

            st.info(
                "Your result has been saved. Open the **Quiz history** tab "
                "to review previous attempts."
            )


# ---------------------------------------------------------
# 11. QUIZ HISTORY AND PERFORMANCE TRACKER
# ---------------------------------------------------------

if st.session_state.nova_active_section == "quiz_history":
    st.subheader("📈 Quiz History & Performance")

    history = get_quiz_history()

    if not history:
        st.info(
            "You have not completed any quizzes yet. "
            "Generate and submit a quiz to see your history here."
        )
    else:
        total_attempts = len(history)
        average_score = sum(
            item["percentage"] for item in history
        ) / total_attempts
        best_score = max(
            item["percentage"] for item in history
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Quiz Attempts", total_attempts)
        col2.metric("Average Accuracy", f"{average_score:.1f}%")
        col3.metric("Best Accuracy", f"{best_score:.1f}%")

        st.divider()
        st.subheader("Your previous attempts")

        chart_data = [
            {
                "Attempt": f"{item['topic']} ({item['id']})",
                "Accuracy": item["percentage"]
            }
            for item in reversed(history)
        ]

        st.bar_chart(
            chart_data,
            x="Attempt",
            y="Accuracy"
        )

        for item in history:
            with st.container(border=True):
                left, middle, right = st.columns([4, 2, 2])
                left.markdown(f"**{item['topic']}**")
                left.caption(
                    f"Date: {item['quiz_date']} • "
                    f"Attempt #{item['id']}"
                )
                middle.metric(
                    "Score",
                    f"{item['score']}/{item['total_questions']}"
                )
                right.metric(
                    "Accuracy",
                    f"{item['percentage']:.1f}%"
                )



# ---------------------------------------------------------
# 12. AI AGENT CHAT AND TOOL USE
# ---------------------------------------------------------

if st.session_state.nova_active_section == "ai_agent":
    st.subheader("🤖 Your Personal Study Agent")
    st.caption("An AI brain that routes requests to study tools, memory, planning and your uploaded knowledge.")

    st.info(
        "Try: 'What should I study first?', 'Explain pointers from my notes', "
        "'Make a plan for tomorrow', or 'Create a quiz on SQL joins'."
    )

    st.markdown("#### Confirm and create a task")
    st.caption("The agent can recommend tasks in chat. Nothing is saved until you confirm it here.")
    with st.form("agent_confirm_task_form", clear_on_submit=True):
        agent_task_title = st.text_input("Task title", key="agent_task_title")
        agent_task_subject = st.text_input("Subject", key="agent_task_subject")
        agent_task_due = st.date_input(
            "Deadline",
            value=date.today() + timedelta(days=1),
            min_value=date.today(),
            key="agent_task_due"
        )
        agent_task_hours = st.number_input(
            "Estimated hours", min_value=0.5, max_value=24.0,
            value=1.0, step=0.5, key="agent_task_hours"
        )
        agent_task_priority = st.selectbox(
            "Priority", ["High", "Medium", "Low"], key="agent_task_priority"
        )
        confirm_task = st.form_submit_button("Confirm and save task")
        if confirm_task:
            if not agent_task_title.strip() or not agent_task_subject.strip():
                st.error("Enter both a task title and subject.")
            else:
                add_task(
                    agent_task_title.strip(),
                    agent_task_subject.strip(),
                    agent_task_due,
                    agent_task_hours,
                    agent_task_priority
                )
                st.success("Confirmed. Your task has been saved.")
                st.rerun()

    for item in get_recent_chat(8):
        with st.chat_message(item["role"]):
            st.markdown(item["message"])

    user_message = st.chat_input("Ask your study agent...")
    if user_message:
        save_chat_message("user", user_message)

        # Explicit memory command gives the student control over what is saved.
        lower_message = user_message.lower().strip()
        if lower_message.startswith("remember that "):
            memory_text = user_message[len("remember that "):].strip()
            save_memory(memory_text)
            agent_reply = f"I saved this study preference/fact in your agent memory: **{memory_text}**"
            save_chat_message("assistant", agent_reply)
            st.rerun()

        with st.spinner("Agent is deciding which tool to use..."):
            answer, error, route = run_study_agent(user_message)

        if answer:
            agent_reply = f"**Tool selected:** `{route}`\n\n{answer}"
            save_chat_message("assistant", agent_reply)
            st.rerun()
        else:
            st.error(error)

    st.divider()
    st.subheader("Adaptive quiz level")
    level, reason = adaptive_difficulty()
    st.metric("Recommended difficulty", level)
    st.caption(reason)


# ---------------------------------------------------------
# 13. DOCUMENT UPLOAD AND RAG
# ---------------------------------------------------------

if st.session_state.nova_active_section == "documents":
    st.subheader("📚 Upload your study materials")
    st.write(
        "Upload PDFs, Word documents or text notes. The app extracts text, "
        "splits it into chunks, stores them in SQLite and retrieves relevant "
        "passages when you ask questions in the AI Agent tab."
    )

    uploaded = st.file_uploader(
        "Choose study material",
        type=["pdf", "txt", "md", "docx"],
        key="study_material_upload"
    )

    if uploaded and st.button("Process and save document"):
        try:
            extracted = extract_uploaded_text(uploaded)
            count = store_document(uploaded.name, extracted)
            if count:
                st.success(f"Processed {uploaded.name}: saved {count} text chunk(s).")
            else:
                st.warning("No new text chunks were saved. The document may be empty or already uploaded.")
        except Exception as exc:
            st.error(f"Could not process document: {exc}")

    st.divider()
    st.subheader("Your knowledge library")
    documents = get_document_names()
    if not documents:
        st.info("No documents uploaded yet.")
    else:
        for item in documents:
            left, right = st.columns([5, 1])
            left.write(f"**{item['filename']}** — {item['chunks']} chunk(s)")
            if right.button("Delete", key=f"delete_doc_{item['filename']}"):
                delete_document(item["filename"])
                st.rerun()

    st.caption(
        "RAG in this starter uses keyword-overlap retrieval. It is a working "
        "baseline; semantic embeddings/vector search can be added later for better retrieval."
    )


# ---------------------------------------------------------
# 14. LONG-TERM AGENT MEMORY
# ---------------------------------------------------------

if st.session_state.nova_active_section == "memory":
    st.subheader("🧠 What your agent remembers")
    st.write(
        "The agent uses these saved notes to personalise future answers. "
        "To save a memory from chat, type: `Remember that I prefer practical examples.`"
    )

    memories = get_memories(100)
    if not memories:
        st.info("No saved memories yet.")
    else:
        with db() as conn:
            memory_rows = conn.execute(
                "SELECT id, memory, created_at FROM memories ORDER BY id DESC"
            ).fetchall()

        for row in memory_rows:
            left, right = st.columns([5, 1])
            left.write(row["memory"])
            left.caption(row["created_at"][:10])
            if right.button("Forget", key=f"forget_memory_{row['id']}"):
                delete_memory(row["id"])
                st.rerun()

    new_memory = st.text_input("Add a memory manually")
    if st.button("Save memory"):
        if new_memory.strip():
            save_memory(new_memory)
            st.success("Memory saved.")
            st.rerun()

    if st.button("Clear all conversation history"):
        clear_chat_history()
        st.success("Conversation history cleared.")
        st.rerun()


# ---------------------------------------------------------
# 15. DEADLINE REMINDERS
# ---------------------------------------------------------

if st.session_state.nova_active_section == "reminders":
    st.subheader("🔔 Study reminders")
    st.write("These in-app reminders are generated from pending task deadlines.")
    reminders = get_notifications()

    if not reminders:
        st.success("No task deadlines due today or tomorrow.")
    else:
        for reminder in reminders:
            left, right = st.columns([5, 1])
            left.warning(reminder["message"])
            if right.button("Dismiss", key=f"dismiss_{reminder['id']}"):
                dismiss_notification(reminder["id"])
                st.rerun()

    st.caption(
        "These are in-app reminders shown when the application is open. "
        "They are not operating-system push notifications."
    )


# ---------------------------------------------------------
# 16. FOOTER
# ---------------------------------------------------------

st.divider()
st.caption(
    "Your tasks, study activity, documents, memory, reminders and quiz history are saved locally "
    "in study_assistant.db on this computer."
)
