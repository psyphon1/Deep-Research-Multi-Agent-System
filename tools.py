from langchain.tools import tool
from tavily import TavilyClient
from bs4 import BeautifulSoup
import requests
import os
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# Social and video sites rarely make good research sources.
LOW_SIGNAL_DOMAINS = ["youtube.com", "facebook.com", "instagram.com", "tiktok.com", "x.com",
                      "twitter.com", "pinterest.com", "reddit.com", "quora.com"]


def search(query: str, max_results: int = 5, depth: str = "basic") -> list[dict]:
    """Search with Tavily and return structured results: title, url, content, score."""
    results = tavily.search(query=query, max_results=max_results, search_depth=depth,
                            exclude_domains=LOW_SIGNAL_DOMAINS)
    return [
        {
            "title": r.get("title") or r["url"],
            "url": r["url"],
            "content": r.get("content", ""),
            "score": r.get("score"),
        }
        for r in results.get("results", [])
    ]


def format_results(results: list[dict]) -> str:
    """Format search results as the plain text the LLM prompts expect."""
    return "\n---\n".join(
        f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content']}\n" for r in results
    )


@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information.
    Returns formatted results with title, URL, and snippet.
    """
    return format_results(search(query))


@tool
def web_scrape(url: str) -> str:
    """
    Scrape a webpage and return cleaned readable text content.
    Removes scripts, styles, and navigation elements.
    """
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        return soup.get_text()[:3000]

    except Exception as e:
        return f"Error scraping: {e}"
