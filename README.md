# 🔍 Deep-Research-Multi-Agent-System

An automated AI-powered research pipeline that searches the web, analyzes sources, writes structured reports, and critiques them — all in one click.

---

## 🧠 How It Works

The system runs a **4-stage multi-agent pipeline**:

```
User Topic → [Search Agent] → [URL Picker] → [Writer Agent] → [Critic Agent] → Report + Review
```

1. **Search** — Uses Tavily to find recent, reliable web results for your topic
2. **Analyze** — An LLM selects the most relevant URL from search results
3. **Write** — A writer agent generates a structured research report (Introduction → Key Findings → Conclusion)
4. **Review** — A critic agent scores and critiques the report for quality

---

## 🗂️ Project Structure

```
Deep-Research-Multi-Agent-System/
├── app.py           # Streamlit frontend UI
├── pipeline.py      # Orchestrates the 4-step research pipeline
├── agents.py        # Writer and Critic LangChain agent definitions
├── tools.py         # Web search (Tavily) and web scrape tools
├── .env             # API keys (not committed)
└── requirements.txt
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io/) |
| LLM | [Groq](https://groq.com/) — `llama-3.1-8b-instant` |
| Agents | [LangChain](https://www.langchain.com/) |
| Search | [Tavily API](https://tavily.com/) |
| Scraping | BeautifulSoup + Requests |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Deep-Research-Multi-Agent-System.git
cd Deep-Research-Multi-Agent-System
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

> Get your keys at [console.groq.com](https://console.groq.com) and [app.tavily.com](https://app.tavily.com)

### 4. Run the App

```bash
streamlit run app.py
```

---

## 🖥️ UI Overview

- **Sidebar** — Enter a research topic, run or regenerate a report, or clear results
- **Report Tab** — Clean markdown report with download options (`.md` / `.txt`)
- **Review Tab** — Critic score, strengths, weaknesses, and verdict
- **Raw Data Tab** — Full search results and selected source URL

---

## 📦 Requirements

```
streamlit
langchain
langchain-core
langchain-groq
tavily-python
beautifulsoup4
requests
python-dotenv
```

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙌 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.