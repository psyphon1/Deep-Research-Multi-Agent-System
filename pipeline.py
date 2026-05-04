from agents import writer_chain, critic_chain, llm
from tools import web_search
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def run_search_pipeline(topic: str) -> dict:
    if not topic.strip():
        raise ValueError("Topic cannot be empty")

    state = {}

    # STEP 1: SEARCH
    state["search_result"] = web_search.invoke(
        f"Find recent, reliable and detailed information about: {topic}"
    )

    # STEP 2: URL PICK (still useful for sources)
    url_picker_prompt = ChatPromptTemplate.from_messages([
        ("system", "Extract the most relevant URL. Return only URL."),
        ("human", "{search_results}")
    ])

    url_chain = url_picker_prompt | llm | StrOutputParser()

    state["picked_url"] = url_chain.invoke({
        "search_results": state["search_result"][:800]
    }).strip()

    # STEP 3: WRITE (only search data)
    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": state["search_result"]
    })

    # STEP 4: CRITIC
    state["feedback"] = critic_chain.invoke({
        "report": state["report"]
    })

    return state    