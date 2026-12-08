from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

# LLM
# Retries are handled in pipeline.py so the UI can show rate-limit waits instead of freezing.
base_llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
    temperature=0,
    reasoning_effort="none",
    max_retries=0,
)


def sized(max_tokens: int) -> ChatGroq:
    return base_llm.model_copy(update={"max_tokens": max_tokens})


# Output budgets per call. Groq's free tier caps qwen at 1000 output tokens per minute,
# so picker + writer + critic must fit under that for a run to finish without waiting.
llm = sized(40)            # URL picker: returns one URL
writer_llm = sized(620)    # writer and reviser
critic_llm = sized(300)    # critic

# ---------------- WRITER ----------------
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clean, professional reports without including any URLs or links in the content."),
    ("human", """Write a detailed research report.

Topic: {topic}

Research:
{research}

Structure:
- Introduction
- Key Findings (min 3)
- Conclusion

Do not include any URLs, links, or source references in the report body. Keep it clean and focused on the content.
Keep the whole report under 420 words so it is never cut off.
""")
])

writer_chain = writer_prompt | writer_llm | StrOutputParser()

# ---------------- CRITIC ----------------
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict research critic."),
    ("human", """Evaluate this report:

{report}

Reply in exactly this format, with every score a number from 0 to 10:

Score: X/10

Coverage: X/10
Evidence: X/10
Clarity: X/10
Balance: X/10

Strengths:
- ...

Weaknesses:
- **Short title**: what is missing or wrong, and how to fix it.

Verdict:
One or two sentences on how far a reader can trust this report.

Be concise: at most 3 strengths and 3 weaknesses, one sentence each.""")
])

critic_chain = critic_prompt | critic_llm | StrOutputParser()

# ---------------- REVISER ----------------
reviser_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clean, professional reports without including any URLs or links in the content."),
    ("human", """Revise this research report using the critic's notes.

Topic: {topic}

Research:
{research}

Current report:
{report}

Critic's notes:
{feedback}

Fix the weaknesses the critic raised where the research supports a fix. Do not add facts that are not in the research.
Keep the structure: Introduction, Key Findings (min 3), Conclusion.
Do not include any URLs, links, or source references. Keep it under 420 words. Return only the revised report.
""")
])

reviser_chain = reviser_prompt | writer_llm | StrOutputParser()