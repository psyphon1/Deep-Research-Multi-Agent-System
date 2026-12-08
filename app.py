import html
import json
import re
import time
import traceback
import uuid
from datetime import datetime
from urllib.parse import urlparse

import streamlit as st

from pipeline import DEPTHS, iter_pipeline, iter_revision
from styles import CSS

st.set_page_config(page_title="Deep Research", page_icon="🔎", layout="wide", initial_sidebar_state="auto")
st.markdown(CSS, unsafe_allow_html=True)

STAGES = {
    "search": "Search agent",
    "pick": "URL picker",
    "write": "Writer agent",
    "review": "Critic agent",
}
WAITING = {
    "search": "Starts now.",
    "pick": "Starts after the search.",
    "write": "Starts after a source is picked.",
    "review": "Starts when the draft is complete.",
}
RUBRIC = ["Coverage", "Evidence", "Clarity", "Balance"]
LOGO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="3" width="20" height="4.5" rx="2.25" fill="#0E5A4B"/>'
        '<rect x="2" y="9.75" width="14" height="4.5" rx="2.25" fill="#0E5A4B" opacity=".7"/>'
        '<rect x="2" y="16.5" width="8" height="4.5" rx="2.25" fill="#0E5A4B" opacity=".4"/></svg>')
CHECK = '<svg viewBox="0 0 12 12"><path d="m2.5 6.3 2.4 2.4 4.6-5"/></svg>'

for key, default in (("view", "new"), ("history", []), ("current", None), ("error", None), ("prefill", ""),
                     ("history_loaded", False), ("save_history", False), ("sid", uuid.uuid4().hex)):
    st.session_state.setdefault(key, default)

# ---------------- browser history storage ----------------
# Each user's reports are kept in their own browser (localStorage). Cookies are too small for
# reports (about 4 KB each) and would be sent to the server with every request.
HISTORY_KEY = "deep-research-history-v1"
HISTORY_LIMIT = 50  # about 1 MB; browsers allow about 5 MB of localStorage per site

STORE_JS = """
export default function(component) {
  const { data, setStateValue } = component;
  const KEY = "%s";
  window.__drSent = window.__drSent || {};
  const sid = (data && data.sid) || "";
  try {
    if (data && typeof data.save === "string") {
      localStorage.setItem(KEY, data.save);
      window.__drSent[sid] = data.save;
      return;
    }
    const value = localStorage.getItem(KEY) || "";
    if (window.__drSent[sid] !== value) {
      window.__drSent[sid] = value;
      setStateValue("stored", value);
    }
  } catch (e) {
    if (window.__drSent[sid] !== "") {
      window.__drSent[sid] = "";
      setStateValue("stored", "");
    }
  }
}
""" % HISTORY_KEY


@st.cache_resource
def _history_store():
    return st.components.v2.component("deep_research_history_store", js=STORE_JS)


def dump_history(history: list) -> str:
    return json.dumps([{**r, "created": r["created"].isoformat()} for r in history[:HISTORY_LIMIT]])


def load_history(raw: str) -> list:
    try:
        items = json.loads(raw) if raw else []
    except ValueError:
        return []
    out = []
    for r in items if isinstance(items, list) else []:
        try:
            r["created"] = datetime.fromisoformat(r["created"])
            if r.get("id") and r.get("report") and r.get("feedback") is not None:
                out.append(r)
        except (KeyError, TypeError, ValueError):
            continue
    return out


def sync_history():
    """Load saved reports from this browser once per session; write them back whenever they change."""
    payload = None
    if st.session_state.save_history:
        payload = dump_history(st.session_state.history)
        st.session_state.save_history = False
    result = _history_store()(key="history_store", data={"save": payload, "sid": st.session_state.sid},
                              on_stored_change=lambda: None)
    stored = getattr(result, "stored", None)
    if not st.session_state.history_loaded and stored is not None:
        st.session_state.history_loaded = True
        saved = load_history(stored)
        known = {r["id"] for r in st.session_state.history}
        st.session_state.history += [r for r in saved if r["id"] not in known]
        st.session_state.history.sort(key=lambda r: r["created"], reverse=True)
        if saved:
            st.rerun()


def clear_history():
    st.session_state.history = []
    st.session_state.save_history = True
    go_new()


# ---------------- helpers ----------------
def esc(s) -> str:
    return html.escape(str(s))


def domain(url: str) -> str:
    return urlparse(url).netloc.removeprefix("www.") or url


def clock(secs: float) -> str:
    secs = int(secs)
    return f"{secs // 60}:{secs % 60:02d}"


def duration(x: float) -> str:
    if x < 60:
        return f"{x:.1f} s"
    x = int(x)
    return f"{x // 60} min {x % 60} s"


def relevance(source: dict) -> str:
    score = source.get("score")
    return f"{score * 100:.0f}%" if score is not None else ""


def clean_md(s: str) -> str:
    return re.sub(r"[*_`#]+", "", s).strip()


def split_title(report: str, fallback: str) -> tuple[str, str]:
    """Pull a leading '# Title' out of the report so the page does not show two titles."""
    m = re.match(r"\s*#\s+(.+?)\s*\n", report)
    if m:
        return clean_md(m.group(1)), report[m.end():].lstrip()
    return fallback, report


def num(text: str, label: str):
    m = re.search(rf"(?im)^\W*{label}\W*(\d+(?:\.\d+)?)\s*/\s*10", text)
    if not m:
        return None
    n = float(m.group(1))
    return int(n) if n.is_integer() else n


def bullets(section: str) -> list[str]:
    items, cur = [], None
    for line in section.splitlines():
        m = re.match(r"\s*(?:[-*•]|\d+[.)])\s+(.*)", line)
        if m:
            cur = m.group(1).strip()
            items.append(cur)
        elif line.strip() and items:
            items[-1] += " " + line.strip()
    return items


def parse_review(text: str) -> dict:
    out = {"score": num(text, "score"), "rubric": {k: num(text, k) for k in RUBRIC},
           "strengths": [], "weaknesses": [], "verdict": ""}
    heads = list(re.finditer(r"(?im)^[#\s*_>-]*(strengths|weaknesses|verdict)\b[*_]*:?[*_]*[ \t]*(.*)$", text))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = (h.group(2) + "\n" + text[h.end():end]).strip()
        name = h.group(1).lower()
        if name == "verdict":
            out["verdict"] = clean_md(body)
        elif name == "strengths":
            out["strengths"] = [clean_md(b) for b in bullets(body)]
        else:
            for b in bullets(body):
                m = re.match(r"\*\*(.+?)\*\*\s*[:.\-–—]?\s*(.*)", b, re.S)
                out["weaknesses"].append((clean_md(m.group(1)).rstrip(":"), clean_md(m.group(2))) if m else ("", clean_md(b)))
    return out


def friendly_error(exc: Exception) -> tuple[str, str]:
    msg, name = str(exc), type(exc).__name__
    if "429" in msg or "RateLimit" in name:
        return ("The language model is rate limited.",
                "Groq limits how much text this key can produce per minute. Wait a minute, then try again.")
    if "401" in msg or "InvalidAPIKey" in name or "Authentication" in name or "api_key" in msg.lower():
        return ("An API key is missing or invalid.", "Check TAVILY_API_KEY and GROQ_API_KEY in the app's secrets.")
    if "model_not_found" in msg:
        return ("The configured model is no longer available.",
                "Set GROQ_MODEL in the app's secrets to a model your Groq account lists.")
    if isinstance(exc, ValueError):
        return ("The research could not start.", msg)
    return ("The research stopped before it finished.", "Try again. If it keeps failing, open the technical details.")


def get_run(run_id):
    return next((r for r in st.session_state.history if r["id"] == run_id), None)


def open_run(run_id):
    st.session_state.current = run_id
    st.session_state.view = "report"
    st.session_state.error = None


def go_new(prefill: str = ""):
    st.session_state.view = "new"
    st.session_state.current = None
    st.session_state.prefill = prefill


def show_error():
    err = st.session_state.error
    if not err:
        return
    (title, fix), tb = err
    st.markdown(f'<div class="notice"><b>{esc(title)}</b>{esc(fix)}</div>', unsafe_allow_html=True)
    if tb:
        with st.expander("Technical details"):
            st.code(tb)


# ---------------- rail ----------------
def rail():
    view, cur = st.session_state.view, st.session_state.current
    active = {"new": "nav_new", "history": "nav_hist"}.get(view)
    css = []
    if active:
        css.append(f".st-key-{active} button")
    if view == "report" and cur:
        css.append(f".st-key-hist_{cur} button")
    if css:
        st.markdown(f"<style>{', '.join(css)} {{ background: #fff !important; color: var(--ink) !important; "
                    f"border: 1px solid var(--line) !important; font-weight: 500; }}</style>", unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(f'<div class="brand">{LOGO}Deep Research</div>', unsafe_allow_html=True)
        st.button("New research", key="nav_new", icon=":material/add:", on_click=go_new, width="stretch")
        st.button("History", key="nav_hist", icon=":material/schedule:", width="stretch",
                  on_click=lambda: st.session_state.update(view="history", error=None))
        st.markdown('<p class="rail-h">Recent</p>', unsafe_allow_html=True)
        if not st.session_state.history:
            st.markdown('<div class="rail-empty">Reports you run appear here.</div>', unsafe_allow_html=True)
        for r in st.session_state.history[:8]:
            st.button(r["topic"], key=f"hist_{r['id']}", on_click=open_run, args=(r["id"],), width="stretch", help=r["topic"])


# ---------------- new research ----------------
def new_view():
    left, right = st.columns([1, 0.42], gap="large")
    with left:
        st.markdown('<h1 class="new-h1">What do you want to know?</h1>'
                    '<p class="lede">Four agents find sources, choose the most relevant one, write the report and then '
                    'critique it. Most reports are ready in under a minute.</p>', unsafe_allow_html=True)
        with st.container(key="ask"):
            with st.form("ask_form", border=False):
                topic = st.text_area("Research question", value=st.session_state.prefill, height=80,
                                     placeholder="How will AI agents change enterprise software in 2027?",
                                     label_visibility="collapsed")
                with st.container(key="askrow", horizontal=True, vertical_alignment="center"):
                    depth = st.segmented_control("Depth", list(DEPTHS), default="Standard", key="depth",
                                                 label_visibility="collapsed", required=True)
                    st.space("stretch")
                    with st.container(key="start", width="content"):
                        go = st.form_submit_button("Start research", type="primary")
        if go:
            if not topic.strip():
                st.session_state.error = (("Enter a question first.", "Type what you want to research, then start."), "")
            else:
                st.session_state.error = None
                st.session_state.pending = {"kind": "new", "topic": topic.strip(), "depth": depth or "Standard"}
                st.rerun()
        show_error()
        if st.session_state.history:
            st.markdown('<p class="sec-h">Pick up where you left off</p>', unsafe_allow_html=True)
            with st.container(key="recent"):
                for r in st.session_state.history[:5]:
                    a, b, c = st.columns([1, 0.16, 0.1], vertical_alignment="center")
                    a.button(r["topic"], key=f"recent_{r['id']}", on_click=open_run, args=(r["id"],))
                    b.markdown(f'<div class="rmeta">{r["created"].strftime("%b %-d")}</div>', unsafe_allow_html=True)
                    score = parse_review(r["feedback"])["score"]
                    c.markdown(f'<div class="rscore">{score if score is not None else ""}</div>', unsafe_allow_html=True)
    with right:
        st.markdown(
            '<p class="how-h">What happens after you start</p><div class="how">'
            '<div><b>Search agent</b><span>Searches the web, then keeps the 5 most relevant pages, one per site. Deep looks through more pages.</span></div>'
            '<div><b>URL picker</b><span>Chooses the single most relevant page.</span></div>'
            '<div><b>Writer agent</b><span>Drafts the report from the search results. You can watch it write.</span></div>'
            '<div><b>Critic agent</b><span>Scores the draft and lists what is missing.</span></div></div>',
            unsafe_allow_html=True)


# ---------------- running ----------------
def secs(x: float) -> str:
    """Real elapsed time, precise for short steps."""
    if x < 10:
        return f"{x:.1f} s"
    if x < 60:
        return f"{x:.0f} s"
    return clock(x)


def stage_note(stage: str, event: str, s: dict, revising: bool) -> str:
    if event == "wait":
        return f"Groq's rate limit was reached. Retrying in {s.get('wait_left', 0)} s."
    if event in ("start", "progress", "resume"):
        if stage == "search":
            return "Searching the web."
        if stage == "pick":
            return "Choosing the most relevant page."
        if stage == "write":
            words = len(s.get("report", "").split())
            what = "Revising with the critic's notes" if revising else "Writing the draft"
            return f"{what}. {words} words so far." if words else f"{what}."
        return "Scoring the draft."
    if stage == "search":
        n, found = len(s["sources"]), s.get("candidates", len(s["sources"]))
        return f"Found {found} pages. Kept the {n} most relevant." if found > n else f"Found {n} pages."
    if stage == "pick":
        return f"Picked {domain(s['picked_url'])}." if s["picked_url"].startswith("http") else "Picked a source."
    if stage == "write":
        return f"{'Revised' if revising else 'Wrote'} {len(s['report'].split())} words."
    score = parse_review(s["feedback"])["score"]
    return f"Scored {score} out of 10." if score is not None else "Review written."


def trace_html(status, notes, times) -> str:
    out = []
    for k, label in STAGES.items():
        st_ = status[k]
        t = f"<em>{secs(times[k])}</em>" if k in times else ""
        dot = CHECK if st_ == "done" else ""
        bar = '<div class="bar"><i></i></div>' if st_ in ("live", "waiting") else ""
        out.append(f'<div class="step {st_}"><div class="dot">{dot}</div><b>{label} {t}</b>'
                   f'<p>{esc(notes.get(k, WAITING[k]))}</p>{bar}</div>')
    return "".join(out)


def timer_html(run_id: str) -> str:
    """Elapsed clock that ticks in the browser, so it stays real while Python waits on the network."""
    return (f'<div class="elapsed"><b id="clk-{run_id}">0:00</b><span>Elapsed</span></div>'
            f'<script>(function(){{var el=document.getElementById("clk-{run_id}");if(!el)return;'
            f'var t0=Date.now();function f(){{if(!el.isConnected)return;var s=Math.floor((Date.now()-t0)/1000);'
            f'el.textContent=Math.floor(s/60)+":"+String(s%60).padStart(2,"0");setTimeout(f,250);}}f();}})();</script>')


def source_chips(sources) -> str:
    chips = "".join(
        f'<a class="src" href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">'
        f'<span class="fav">{esc(domain(s["url"])[:1])}</span>{esc(domain(s["url"]))}</a>' for s in sources)
    return (f'<div class="srcs-h">Sources in use<span>{len(sources)} pages</span></div>'
            f'<div class="chips">{chips}</div>')


SKELETON_CHIPS = ('<div class="srcs-h">Sources in use<span>Searching</span></div><div class="chips">'
                  + "".join(f'<span class="sk-chip" style="width:{w}px"></span>' for w in (120, 150, 104, 136, 112))
                  + "</div>")


def skeleton(message: str) -> str:
    lines = "".join(f'<span class="sk-line" style="width:{w}%"></span>' for w in (96, 92, 98, 70, 0, 94, 88, 97, 60))
    return (f'<div class="sk"><span class="sk-title"></span>{lines}</div>'
            f'<p class="paper-empty">{esc(message)}</p>')


def run_job(job: dict):
    revising = job["kind"] == "revise"
    base = get_run(job["id"]) if revising else None
    if revising and base is None:
        return
    topic = base["topic"] if revising else job["topic"]
    st.session_state.prefill = topic

    with st.container(key="runbar", horizontal=True, vertical_alignment="center"):
        st.markdown(f'<p class="topic-title">{esc(topic)}</p>', unsafe_allow_html=True)
        st.space("stretch")
        st.button("Stop", icon=":material/stop:", key="stop")  # any click reruns the script, which stops this run

    left, right = st.columns([0.36, 1], gap="large")
    with left:
        el, tr = st.empty(), st.empty()
    with right:
        hd = st.empty()
        with st.container(key="paper", height=520, border=False, autoscroll=True):
            paper = st.empty()
        srcs = st.empty()
    below = st.container()

    status = {k: "wait" for k in STAGES}
    notes, times = {}, {}
    if revising:
        for k in ("search", "pick"):
            status[k] = "done"
            notes[k] = stage_note(k, "done", base, False)
        srcs.markdown(source_chips(base["sources"]), unsafe_allow_html=True)
    else:
        srcs.markdown(SKELETON_CHIPS, unsafe_allow_html=True)

    start = stage_start = time.time()
    last_draw = 0.0
    current = "write" if revising else "search"
    gen = iter_revision(base) if revising else iter_pipeline(topic, job["depth"])
    el.html(timer_html(uuid.uuid4().hex[:8]), unsafe_allow_javascript=True)

    def draw(state):
        tr.markdown(trace_html(status, notes, times), unsafe_allow_html=True)
        if status[current] == "waiting":
            label, cls = "Waiting on rate limit", "chip warn"
        else:
            label = {"write": "Revising" if revising else "Writing", "review": "Reviewing",
                     "pick": "Choosing a source"}.get(current, "Searching")
            cls = "chip"
        writing = current == "write" and status["write"] == "live"
        cursor = "<style>.st-key-paper [data-testid='stMarkdownContainer'] > :last-child::after{content:'';display:inline-block;width:2px;height:1.05em;background:var(--accent);margin-left:3px;vertical-align:-3px;animation:blink 1s steps(2) infinite}</style>" if writing else ""
        hd.markdown(f'<div class="draft-hd"><span>Live draft</span><span class="{cls}"><i></i>{label}</span></div>{cursor}',
                    unsafe_allow_html=True)
        if state.get("report"):
            paper.markdown(state["report"])
        else:
            msg = {"search": "Searching the web for sources.", "pick": "Choosing the most relevant page.",
                   "write": "The writer is starting."}.get(current, "Preparing the draft.")
            if status[current] == "waiting":
                msg = notes[current]
            paper.markdown(skeleton(msg), unsafe_allow_html=True)

    draw({})
    state = {}
    try:
        for event, stage, state in gen:
            now = time.time()
            current = stage
            if event == "start":
                status[stage], stage_start = "live", now
            elif event == "wait":
                status[stage] = "waiting"
            elif event == "resume":
                status[stage] = "live"
            elif event == "done":
                status[stage], times[stage] = "done", now - stage_start
            notes[stage] = stage_note(stage, event, state, revising)
            if event == "done" and stage == "search":
                srcs.markdown(source_chips(state["sources"]), unsafe_allow_html=True)
            if event != "progress" or now - last_draw > 0.08:
                draw(state)
                last_draw = now
    except Exception as exc:  # noqa: BLE001 - shown to the user
        status[current] = "fail"
        notes[current] = "Stopped with an error."
        draw(state)
        el.markdown(f'<div class="elapsed"><b>{clock(time.time() - start)}</b><span>Stopped</span></div>',
                    unsafe_allow_html=True)
        st.session_state.error = (friendly_error(exc), traceback.format_exc())
        with below:
            show_error()
            st.button("Back", key="err_back")
        return

    elapsed = round(time.time() - start, 1)
    if revising:
        record = {**base, **state, "seconds": base["seconds"] + elapsed}
        st.session_state.history = [r for r in st.session_state.history if r["id"] != base["id"]]
    else:
        record = {**state, "id": uuid.uuid4().hex[:8], "topic": topic, "depth": job["depth"],
                  "seconds": elapsed, "created": datetime.now()}
    st.session_state.history.insert(0, record)
    st.session_state.save_history = True
    open_run(record["id"])
    st.rerun()


# ---------------- report ----------------
def report_view(r: dict):
    review = parse_review(r["feedback"])
    title, body = split_title(r["report"], r["topic"])
    score = review["score"]
    sources = r["sources"]

    with st.container(key="topbar", horizontal=True, vertical_alignment="center"):
        st.button("Back", icon=":material/arrow_back:", key="back", on_click=go_new)
        chip = f"Revised {r['revision']}×" if r.get("revision") else "Completed"
        st.markdown(f'<span class="chip"><i></i>{chip}</span>', unsafe_allow_html=True)
        st.space("stretch")
        st.button("Revise with critic notes", icon=":material/refresh:", key="revise",
                  on_click=lambda: st.session_state.update(pending={"kind": "revise", "id": r["id"]}, error=None))
        slug = re.sub(r"[^a-z0-9]+", "-", r["topic"].lower()).strip("-")[:60] or "report"
        st.download_button("Download Markdown", r["report"], file_name=f"{slug}.md", mime="text/markdown",
                           icon=":material/download:", type="primary")
    show_error()

    t_report, t_review, t_sources = st.tabs([
        "Report",
        f"Review ({score}/10)" if score is not None else "Review",
        f"Sources ({len(sources)})",
    ])

    with t_report:
        main, side = st.columns([1, 0.3], gap="large")
        with main:
            words = len(body.split())
            st.markdown(
                f'<div class="meta">{r["created"].strftime("%b %-d, %Y")}, {len(sources)} sources, '
                f'{max(1, round(words / 230))} min read</div><h1 class="art-h1">{esc(title)}</h1>',
                unsafe_allow_html=True)
            with st.container(key="article"):
                st.markdown(body)
        with side:
            heads = [clean_md(h) for h in re.findall(r"(?m)^##\s+(.+)$", body)] or \
                    [clean_md(h) for h in re.findall(r"(?m)^###\s+(.+)$", body)]
            toc = "".join(f'<a href="#{re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")}">{esc(h)}</a>' for h in heads)
            facts = [("Depth", r["depth"]), ("Sources", len(sources)), ("Run time", duration(r["seconds"]))]
            if score is not None:
                facts.append(("Critic score", f"{score} of 10"))
            dl = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in facts)
            st.markdown(f'<div class="toc">{"<h6>On this page</h6>" + toc if toc else ""}'
                        f'<div class="facts"><h6>Details</h6><dl>{dl}</dl></div></div>', unsafe_allow_html=True)

    with t_review:
        if score is None and not review["weaknesses"]:
            st.markdown(r["feedback"])
        else:
            a, b = st.columns(2, gap="large")
            with a:
                verdict = f'<p class="verdict">{esc(review["verdict"])}</p>' if review["verdict"] else ""
                rub = "".join(
                    f'<div><span>{k}</span><span class="tr"><i class="{"lo" if v < 7 else ""}" '
                    f'style="width:{min(float(v), 10) * 10:.0f}%"></i></span><em>{v}</em></div>'
                    for k, v in review["rubric"].items() if v is not None)
                works = "".join(f"<li>{esc(s)}</li>" for s in review["strengths"])
                st.markdown(
                    f'<div class="score"><b>{score}</b><span>out of 10</span></div>{verdict}'
                    f'{"<div class=rub>" + rub + "</div>" if rub else ""}'
                    f'{"<div class=works><h3>What works</h3><ul>" + works + "</ul></div>" if works else ""}',
                    unsafe_allow_html=True)
            with b:
                gaps = "".join(
                    f'<div class="gap">{"<b>" + esc(t) + "</b>" if t else ""}<p>{esc(d)}</p></div>'
                    for t, d in review["weaknesses"])
                if gaps:
                    st.markdown(f'<div class="gaps"><h3>What the critic flagged</h3>{gaps}</div>', unsafe_allow_html=True)

    with t_sources:
        picked = r.get("picked_url", "")
        rows = "".join(
            f'<tr><td><a href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">{esc(s["title"])}</a>'
            f'{" <span class=chip>Main source</span>" if s["url"] == picked else ""}</td>'
            f'<td class="d">{esc(domain(s["url"]))}</td>'
            f'<td class="n">{relevance(s)}</td></tr>'
            for s in sources)
        st.markdown(f'<div class="tbl"><h3>The 5 most relevant pages the search agent kept</h3><table>'
                    f'<tr><th style="width:60%">Title</th><th>Site</th><th class="n">Search relevance</th></tr>'
                    f'{rows}</table></div>', unsafe_allow_html=True)
        with st.expander("Search results the writer used"):
            st.code(r["search_result"], language="text")


# ---------------- history ----------------
def history_view():
    st.markdown('<h1 class="new-h1" style="font-size:34px">History</h1>', unsafe_allow_html=True)
    if not st.session_state.history:
        st.markdown('<p class="lede">No reports yet. Start one from New research.</p>', unsafe_allow_html=True)
        return
    st.markdown(f'<p class="lede">Saved in this browser only, up to the {HISTORY_LIMIT} most recent reports. '
                'Other people using the app cannot see them.</p>', unsafe_allow_html=True)
    st.button("Clear history", icon=":material/delete:", key="clear_hist", on_click=clear_history)
    with st.container(key="recent"):
        for r in st.session_state.history:
            a, b, c, d = st.columns([1, 0.14, 0.12, 0.08], vertical_alignment="center")
            a.button(r["topic"], key=f"all_{r['id']}", on_click=open_run, args=(r["id"],))
            b.markdown(f'<div class="rmeta">{r["created"].strftime("%b %-d, %H:%M")}</div>', unsafe_allow_html=True)
            c.markdown(f'<div class="rmeta">{esc(r["depth"])}</div>', unsafe_allow_html=True)
            score = parse_review(r["feedback"])["score"]
            d.markdown(f'<div class="rscore">{score if score is not None else ""}</div>', unsafe_allow_html=True)


# ---------------- router ----------------
with st.sidebar:
    sync_history()
rail()
job = st.session_state.pop("pending", None)
if job:
    run_job(job)
elif st.session_state.view == "report" and get_run(st.session_state.current):
    report_view(get_run(st.session_state.current))
elif st.session_state.view == "history":
    history_view()
else:
    new_view()
