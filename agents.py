from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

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
""")
])

writer_chain = writer_prompt | llm | StrOutputParser()

# ---------------- CRITIC ----------------
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict research critic."),
    ("human", """Evaluate this report:

{report}

Format:

Score: X/10

Strengths:
- ...

Weaknesses:
- ...

Verdict:
...""")
])

critic_chain = critic_prompt | llm | StrOutputParser()