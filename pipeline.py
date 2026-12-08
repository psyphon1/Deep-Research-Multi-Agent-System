import math
import time
from urllib.parse import urlparse

from groq import RateLimitError
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from agents import critic_chain, llm, reviser_chain, writer_chain
from tools import format_results, search

STAGES = ["search", "pick", "write", "review"]
TOP_SOURCES = 5
MAX_RATE_LIMIT_WAITS = 6

# How many candidate pages to fetch per depth. The best TOP_SOURCES are kept.
DEPTHS = {
    "Quick": {"max_results": 6, "depth": "basic"},
    "Standard": {"max_results": 10, "depth": "basic"},
    "Deep": {"max_results": 15, "depth": "advanced"},
}

url_chain = ChatPromptTemplate.from_messages([
    ("system", "Extract the most relevant URL. Return only URL."),
    ("human", "{search_results}")
]) | llm | StrOutputParser()


def best_sources(results: list[dict], k: int = TOP_SOURCES) -> list[dict]:
    """Keep the k highest-scoring pages, at most one per site."""
    kept, seen = [], set()
    for r in sorted(results, key=lambda r: r.get("score") or 0, reverse=True):
        site = urlparse(r["url"]).netloc.removeprefix("www.")
        if site in seen:
            continue
        seen.add(site)
        kept.append(r)
        if len(kept) == k:
            break
    return kept


def _retry_after(exc: RateLimitError) -> float:
    try:
        return min(max(float(exc.response.headers.get("retry-after", 20)), 1), 90)
    except (TypeError, ValueError, AttributeError):
        return 20.0


def _stream(chain, inputs: dict, stage: str, state: dict, field: str):
    """Stream a chain into state[field].

    On a Groq rate limit, count down out loud (one "wait" event per second) and retry,
    so the UI never looks frozen.
    """
    for attempt in range(MAX_RATE_LIMIT_WAITS + 1):
        state[field] = ""
        try:
            for chunk in chain.stream(inputs):
                state[field] += chunk
                yield "progress", stage, state
            state.pop("wait_left", None)
            return
        except RateLimitError as exc:
            if attempt == MAX_RATE_LIMIT_WAITS:
                raise
            for left in range(math.ceil(_retry_after(exc)), 0, -1):
                state["wait_left"] = left
                yield "wait", stage, state
                time.sleep(1)
            state.pop("wait_left", None)
            yield "resume", stage, state


def iter_pipeline(topic: str, depth: str = "Standard"):
    """Run the pipeline step by step.

    Yields (event, stage, state). Events: "start", "progress", "wait", "resume", "done".
    """
    if not topic.strip():
        raise ValueError("Topic cannot be empty")
    opts = DEPTHS.get(depth, DEPTHS["Standard"])
    state = {"topic": topic, "depth": depth}

    # STEP 1: SEARCH, then keep the best pages
    yield "start", "search", state
    found = search(
        f"Find recent, reliable and detailed information about: {topic}",
        max_results=opts["max_results"], depth=opts["depth"],
    )
    if not found:
        raise ValueError("The web search returned no pages for this topic. Try different wording.")
    state["candidates"] = len(found)
    state["sources"] = best_sources(found)
    state["search_result"] = format_results(state["sources"])
    yield "done", "search", state

    # STEP 2: URL PICK
    yield "start", "pick", state
    yield from _stream(url_chain, {"search_results": state["search_result"][:800]}, "pick", state, "picked_url")
    state["picked_url"] = state["picked_url"].strip()
    yield "done", "pick", state

    # STEP 3: WRITE (streamed so the draft shows live)
    yield "start", "write", state
    yield from _stream(writer_chain, {"topic": topic, "research": state["search_result"]}, "write", state, "report")
    yield "done", "write", state

    # STEP 4: CRITIC
    yield from _review(state)


def iter_revision(previous: dict):
    """Rewrite a finished report with the critic's notes, then review it again."""
    state = dict(previous)
    state["report"] = ""
    yield "start", "write", state
    yield from _stream(reviser_chain, {
        "topic": previous["topic"],
        "research": previous["search_result"],
        "report": previous["report"],
        "feedback": previous["feedback"],
    }, "write", state, "report")
    state["revision"] = previous.get("revision", 0) + 1
    yield "done", "write", state
    yield from _review(state)


def _review(state: dict):
    yield "start", "review", state
    yield from _stream(critic_chain, {"report": state["report"]}, "review", state, "feedback")
    yield "done", "review", state


def run_search_pipeline(topic: str, depth: str = "Standard") -> dict:
    state = {}
    for _, _, state in iter_pipeline(topic, depth):
        pass
    return state
