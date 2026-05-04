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
@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information.
    Returns formatted results with title, URL, and snippet.
    """
    results = tavily.search(query=query, max_results=5)

    output = []
    for r in results["results"]:
        output.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content']}\n"
        )

    return "\n---\n".join(output)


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