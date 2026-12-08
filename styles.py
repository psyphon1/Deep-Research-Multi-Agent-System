"""Visual layer for the Streamlit app: one stylesheet, injected once per run."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Newsreader:opsz,wght@6..72,400..600&display=swap');

:root {
  --canvas: #E7E9E3; --win: #FBFBF8; --rail: #F1F2EC; --ink: #171B1F; --mute: #5C646D; --faint: #8A929A;
  --line: #DCDFD8; --accent: #0E5A4B; --accent-soft: #DDEBE5; --warn: #9A5A08; --warn-soft: #F5E7CF;
  --sans: "Geist", system-ui, sans-serif; --serif: "Newsreader", Georgia, serif;
}

/* ---------- app chrome ---------- */
.stApp { background: var(--win); color: var(--ink); font-family: var(--sans); -webkit-font-smoothing: antialiased; }
.stApp, .stApp p, .stApp li, .stApp button, .stApp input, .stApp textarea { font-family: var(--sans); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"], footer { display: none !important; }
[data-testid="stHeaderActionElements"] { display: none !important; }
.block-container { max-width: 1180px; padding: 2.2rem 2.5rem 4rem; }
@media (max-width: 640px) { .block-container { padding: 3.2rem 1rem 3rem; } }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 { color: var(--ink); }
button:focus-visible, a:focus-visible, textarea:focus-visible { outline: 2px solid var(--accent) !important; outline-offset: 2px; }

/* ---------- rail (sidebar) ---------- */
[data-testid="stSidebar"] { background: var(--rail); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { background: var(--rail); }
[data-testid="stSidebarUserContent"] { padding: 1.1rem .9rem; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .1rem; }
.brand { display: flex; align-items: center; gap: 10px; padding: 0 8px 18px; font-weight: 600; font-size: 15px; letter-spacing: -.01em; }
.brand svg { width: 24px; height: 24px; }
[data-testid="stSidebar"] .stButton button {
  width: 100%; justify-content: flex-start; background: transparent; border: 1px solid transparent; box-shadow: none;
  color: var(--mute); padding: 7px 10px; min-height: 0; border-radius: 8px; font-size: 14px;
}
[data-testid="stSidebar"] .stButton button > div { justify-content: flex-start; width: 100%; min-width: 0; }
[data-testid="stSidebar"] .stButton button:hover { background: #E6E8E1; color: var(--ink); border-color: transparent; }
[data-testid="stSidebar"] .stButton button p { font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: left; }
[data-testid="stSidebar"] [class*="st-key-hist_"] button p { font-size: 13px; }
.stMarkdown p.rail-h, .st-key-history_store { height: 0; min-height: 0; overflow: hidden; margin: 0; }
.rail-h { font-size: 12px; font-weight: 500; color: var(--faint); padding: 18px 10px 6px; margin: 0; }
.rail-empty { font-size: 13px; color: var(--faint); padding: 2px 10px; }

/* ---------- buttons ---------- */
.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {
  min-height: 34px; padding: 0 14px; border-radius: 8px; border: 1px solid var(--line); background: #fff;
  color: var(--ink); font-weight: 500; box-shadow: none;
}
.stButton button p, .stDownloadButton button p, [data-testid="stFormSubmitButton"] button p { font-size: 13px; font-weight: 500; }
.stButton button:hover, .stDownloadButton button:hover { border-color: #BFC4BB; color: var(--ink); background: #fff; }
button[kind="primary"], button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--accent) !important; border-color: var(--accent) !important; color: #fff !important;
}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover { background: #0B4A3E !important; }
.st-key-start button { min-height: 42px; padding: 0 18px; }
.st-key-start button p { font-size: 14px; }

/* ---------- chips ---------- */
.chip { display: inline-flex; align-items: center; gap: 6px; height: 24px; padding: 0 10px; border-radius: 99px;
  font-size: 12px; font-weight: 500; background: var(--accent-soft); color: var(--accent); white-space: nowrap; }
.chip.warn { background: var(--warn-soft); color: var(--warn); }
.chip i { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }

/* ---------- top bar ---------- */
.st-key-topbar, .st-key-runbar { border-bottom: 1px solid var(--line); padding-bottom: 14px; margin-bottom: 6px; }
.stMarkdown p.topic-title, .topic-title { font-size: 16px; font-weight: 600; letter-spacing: -.01em; margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* ---------- new research ---------- */
.new-h1 { font: 500 clamp(34px, 5vw, 46px)/1.08 var(--serif) !important; letter-spacing: -.02em; max-width: 560px; margin: 2.2rem 0 0 !important; padding: 0 !important; }
.stMarkdown p.lede, .lede { margin-top: 14px; color: var(--mute); font-size: 16px; max-width: 500px; line-height: 1.5; }
.st-key-ask { border: 1px solid #BFC4BB; border-radius: 12px; background: #fff; padding: 14px 18px 12px; margin-top: 12px;
  box-shadow: 0 1px 0 rgba(23, 27, 31, .04); }
.st-key-ask [data-testid="stForm"] { border: 0; padding: 0; }
.st-key-ask [data-testid="stTextAreaRootElement"], .st-key-ask [data-baseweb="textarea"], .st-key-ask [data-baseweb="textarea"] div, .st-key-ask [data-baseweb="base-input"] { border: 0 !important; background: transparent !important; box-shadow: none !important; }
.st-key-ask textarea { font-size: 18px !important; line-height: 1.4; padding: 2px 0 !important; color: var(--ink); background: transparent !important; resize: none; }
.st-key-ask textarea::placeholder { color: var(--faint); opacity: 1; }
.st-key-askrow { border-top: 1px solid var(--line); padding-top: 12px; }
.st-key-askrow [data-testid="stButtonGroup"] button p { font-size: 13px; }
.stMarkdown p.sec-h, .sec-h { font-size: 13px; font-weight: 600; margin: 34px 0 6px; }
.st-key-recent [data-testid="stHorizontalBlock"] { border-top: 1px solid var(--line); padding: 4px 0; align-items: center; }
.st-key-recent .stButton button { border: 0; background: transparent; padding: 0; justify-content: flex-start; min-height: 30px; }
.st-key-recent .stButton button p { font-size: 14px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: left; }
.st-key-recent .stButton button:hover p { text-decoration: underline; }
.rmeta { color: var(--mute); font-size: 13px; text-align: right; }
.rscore { font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; font-size: 14px; }

.stMarkdown p.how-h, .how-h { font-size: 13px; font-weight: 600; margin: 2.6rem 0 0; }
.how { position: relative; margin-top: 14px; padding-left: 26px; }
.how:before { content: ""; position: absolute; left: 5px; top: 8px; bottom: 30px; width: 1px; background: #C3C8BF; }
.how div { position: relative; margin-bottom: 22px; }
.how div:before { content: ""; position: absolute; left: -26px; top: 5px; width: 11px; height: 11px; border-radius: 50%; background: var(--win); border: 1.5px solid var(--accent); }
.how b { display: block; font-size: 14px; font-weight: 600; }
.how span { font-size: 13px; color: var(--mute); display: block; margin-top: 2px; line-height: 1.4; }

/* ---------- running ---------- */
.elapsed { display: flex; align-items: baseline; justify-content: space-between; margin: 10px 0 22px; }
.elapsed b { font: 500 34px var(--serif); letter-spacing: -.01em; font-variant-numeric: tabular-nums; }
.elapsed span { font-size: 13px; color: var(--mute); }
.step { position: relative; padding: 0 0 26px 32px; }
.step:before { content: ""; position: absolute; left: 8px; top: 20px; bottom: -2px; width: 2px; background: var(--line); }
.step:last-child:before { display: none; }
.step.done:before { background: var(--accent); }
.step .dot { position: absolute; left: 0; top: 1px; width: 18px; height: 18px; border-radius: 50%; border: 2px solid var(--line); background: var(--win); display: grid; place-items: center; }
.step.done .dot { background: var(--accent); border-color: var(--accent); }
.step.done .dot svg { width: 10px; height: 10px; stroke: #fff; fill: none; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round; }
.step.live .dot { border-color: var(--accent); }
.step.live .dot:after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); animation: beat 1.2s ease-in-out infinite; }
.step.fail .dot { border-color: var(--warn); background: var(--warn-soft); }
@keyframes beat { 50% { opacity: .35; } }
@media (prefers-reduced-motion: reduce) { .step.live .dot:after { animation: none; } }
.step b { font-size: 14.5px; font-weight: 600; display: flex; justify-content: space-between; gap: 8px; }
.step b em { font-style: normal; font-weight: 400; color: var(--faint); font-size: 12.5px; font-variant-numeric: tabular-nums; }
.step p { font-size: 13px; color: var(--mute); margin: 3px 0 0; line-height: 1.4; }
.step.wait b { color: var(--faint); }
.step.fail p { color: var(--warn); }

.draft-hd { display: flex; align-items: center; justify-content: space-between; margin: 10px 0 12px; font-size: 13px; color: var(--mute); }
.st-key-paper { border: 1px solid var(--line) !important; border-radius: 12px; background: #fff; padding: 26px 34px; overflow-x: hidden !important; scrollbar-width: none; }
.st-key-paper::-webkit-scrollbar, .st-key-paper *::-webkit-scrollbar { display: none; }
@keyframes blink { 50% { opacity: 0; } }

/* loading skeleton */
.sk { display: flex; flex-direction: column; gap: 12px; margin-bottom: 18px; }
.sk-title, .sk-line, .sk-chip { display: block; border-radius: 6px; background: linear-gradient(90deg, #EEF0EA 0%, #E2E5DE 40%, #EEF0EA 80%); background-size: 300% 100%; animation: shimmer 1.4s ease-in-out infinite; }
.sk-title { height: 26px; width: 62%; margin-bottom: 10px; }
.sk-line { height: 13px; }
.sk-line[style="width:0%"] { background: none; height: 6px; animation: none; }
.sk-chip { height: 30px; border-radius: 8px; }
@keyframes shimmer { from { background-position: 100% 0; } to { background-position: -50% 0; } }
.bar { height: 3px; border-radius: 3px; background: var(--line); margin-top: 10px; overflow: hidden; position: relative; }
.bar i { position: absolute; top: 0; bottom: 0; width: 35%; border-radius: 3px; background: var(--accent); animation: slide 1.3s ease-in-out infinite; }
.step.waiting .bar i { background: var(--warn); animation-duration: 2.4s; }
.step.waiting .dot { border-color: var(--warn); }
.step.waiting p { color: var(--warn); }
@keyframes slide { from { left: -35%; } to { left: 100%; } }
@media (prefers-reduced-motion: reduce) { .sk-title, .sk-line, .sk-chip, .bar i { animation: none; } .bar i { left: 0; width: 100%; opacity: .5; } }
@media (max-width: 640px) { .st-key-paper { padding: 18px; } }
.st-key-paper h1 { font: 500 26px/1.2 var(--serif) !important; padding: 0 0 8px !important; }
.st-key-paper h2, .st-key-paper h3 { font: 600 15px var(--sans) !important; margin: 18px 0 6px !important; padding: 0 !important; }
.st-key-paper p, .st-key-paper li { font: 400 17px/1.6 var(--serif) !important; color: #262B31; max-width: 640px; }
.stMarkdown p.paper-empty, .paper-empty { color: var(--faint); font: 400 17px/1.6 var(--serif); }
.srcs-h { font-size: 13px; font-weight: 600; margin: 14px 0 8px; display: flex; justify-content: space-between; }
.srcs-h span { font-weight: 400; color: var(--mute); }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.src { display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 12px 0 6px; border: 1px solid var(--line); border-radius: 8px; font-size: 13px; background: #fff; color: var(--ink) !important; text-decoration: none !important; }
.fav { width: 18px; height: 18px; border-radius: 5px; display: grid; place-items: center; font-size: 10px; font-weight: 700; color: var(--accent); background: var(--accent-soft); text-transform: uppercase; }

.notice { background: #fff; border: 1px solid var(--line); border-left: 3px solid var(--warn); border-radius: 8px; padding: 14px 16px; margin: 16px 0; font-size: 14px; }
.notice b { display: block; margin-bottom: 2px; }

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 26px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { padding: 10px 0 9px; background: transparent; }
.stTabs [data-baseweb="tab"] p { font-size: 14px; color: var(--mute); }
.stTabs [aria-selected="true"] p { color: var(--ink); font-weight: 500; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--ink); height: 2px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- report ---------- */
.meta { font-size: 13px; color: var(--mute); margin: 18px 0 12px; }
.art-h1 { font: 500 clamp(30px, 4vw, 40px)/1.1 var(--serif) !important; letter-spacing: -.02em; max-width: 640px; padding: 0 !important; margin: 0 0 6px !important; }
.st-key-article h2, .st-key-article h3 { font: 600 15px var(--sans) !important; margin: 26px 0 8px !important; padding: 0 !important; letter-spacing: 0; }
.st-key-article p, .st-key-article li { font: 400 17.5px/1.62 var(--serif) !important; color: #242A30; max-width: 660px; }
.st-key-article li { margin-bottom: 4px; }
.toc { border-left: 1px solid var(--line); padding: 18px 0 0 24px; }
@media (max-width: 640px) { .toc { border-left: 0; border-top: 1px solid var(--line); padding: 18px 0 0; } }
.toc h6 { font-size: 13px; font-weight: 600; margin: 0 0 10px; padding: 0; }
.toc a { display: block; font-size: 13.5px; color: var(--mute) !important; text-decoration: none !important; padding: 5px 0 5px 12px; border-left: 2px solid transparent; margin-left: -13px; }
.toc a:hover { color: var(--ink) !important; border-color: var(--accent); }
.facts { margin-top: 30px; }
.facts dl { display: grid; grid-template-columns: 1fr auto; gap: 9px 8px; font-size: 13px; margin: 0; }
.facts dt { color: var(--mute); }
.facts dd { font-weight: 500; text-align: right; margin: 0; }

/* ---------- review ---------- */
.score { display: flex; gap: 14px; align-items: flex-end; margin-top: 22px; }
.score b { font: 500 92px/0.85 var(--serif); letter-spacing: -.03em; }
.score span { font-size: 15px; color: var(--mute); padding-bottom: 4px; }
.stMarkdown p.verdict, .verdict { margin-top: 16px; font-size: 15.5px; line-height: 1.5; max-width: 440px; }
.rub { margin-top: 22px; }
.rub div { display: grid; grid-template-columns: 110px 1fr 34px; gap: 12px; align-items: center; padding: 7px 0; font-size: 14px; }
.rub .tr { height: 6px; border-radius: 6px; background: var(--line); overflow: hidden; }
.rub .tr i { display: block; height: 100%; background: var(--accent); }
.rub .tr i.lo { background: var(--warn); }
.rub em { font-style: normal; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; }
.works { margin-top: 26px; }
.works h3, .gaps h3, .tbl h3 { font: 600 13px var(--sans) !important; margin: 0 0 10px !important; padding: 0 !important; }
.works ul { margin: 0 0 0 18px; padding: 0; }
.works li { font-size: 14px; color: var(--mute); margin-bottom: 6px; line-height: 1.45; }
.gaps { margin-top: 22px; }
.gap { border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin-bottom: 10px; background: #fff; }
.gap b { font-size: 14px; font-weight: 600; display: block; }
.gap p { font-size: 13.5px; color: var(--mute); margin: 5px 0 0; line-height: 1.45; }

/* ---------- sources / history tables ---------- */
.tbl { margin-top: 22px; overflow-x: auto; }
.tbl table { width: 100%; border-collapse: collapse; font-size: 13.5px; border: 0; }
.tbl th { font-weight: 500; color: var(--mute); text-align: left; padding: 8px 10px 8px 0; border: 0; border-bottom: 1px solid var(--line); font-size: 12.5px; background: transparent; }
.tbl td { padding: 9px 10px 9px 0; border: 0; border-bottom: 1px solid var(--line); vertical-align: top; }
.tbl td a { color: var(--ink) !important; text-decoration: none !important; }
.tbl td a:hover { text-decoration: underline !important; }
.tbl .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.tbl .d { color: var(--mute); white-space: nowrap; }
</style>
"""
