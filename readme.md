
<div align="center">

# 🛰️ Signal Room
### A Multi-Agent Research Desk

*Four specialized AI agents — Search, Read, Draft, and Review — working in sequence to turn a single topic into a sourced, critiqued research report.*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-Agents-1C3C3C?style=flat-square)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-2E7D32?style=flat-square)](https://www.langchain.com/langgraph)
[![Groq](https://img.shields.io/badge/Groq-Llama_3.3_70B-F55036?style=flat-square)](https://groq.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)](#license)

</div>

---

## Overview

**Signal Room** is a small newsroom, simulated in code. Instead of one large language model trying to search, read, write, and edit all at once, the work is split across **four specialized agents**, each with a narrow job and the right tool for it — mirroring how a real editorial team operates:

| Stage | Agent | Job |
|---|---|---|
| `01` | **Search Agent** | Scans the open web (via Tavily) for recent, relevant sources on the topic |
| `02` | **Reader Agent** | Picks the most promising link and scrapes it for deeper, unlisted context |
| `03` | **Writer Chain** | Synthesizes the search results and scraped content into a structured, sourced report |
| `04` | **Critic Chain** | Independently reviews the draft for accuracy, clarity, and completeness — and scores it |

The result isn't just a generated paragraph — it's a **pipeline with a paper trail**: every claim in the final report can be traced back to a real search result or scraped page, and every report ships with an honest, structured critique instead of unchecked output.

The whole process is orchestrated with **LangChain + LangGraph agents** running on **Groq's Llama 3.3 70B**, and is fully observable through a custom-built **Streamlit control-room UI** that shows each agent handing off work to the next in real time.

---

## ✨ Features

- 🔎 **Live web search** grounded in real, recent sources (Tavily API)
- 📄 **Deep-content scraping** so the report isn't limited to search snippets
- ✍️ **Structured report generation** — Introduction, Key Findings, Conclusion, Sources — written only from gathered research, never invented facts
- 🧐 **Independent critic pass** that scores the report out of 10 and lists concrete strengths and gaps
- 🛰️ **"Signal Room" dashboard** — a dark, control-room-style Streamlit UI with a live animated pipeline tracker, a running agent transcript console, and a styled report + review layout
- 📥 **One-click export** of the final report as Markdown
- 🧩 **Modular by design** — swap the LLM, the search tool, or a single agent without touching the rest of the pipeline

---

## 🏗️ Architecture

```
                 ┌────────────────┐
   topic  ─────▶ │  Search Agent  │  → web_search (Tavily)
                 └───────┬────────┘
                         ▼
                 ┌────────────────┐
                 │  Reader Agent  │  → scrape_url (requests + BeautifulSoup)
                 └───────┬────────┘
                         ▼
                 ┌────────────────┐
                 │  Writer Chain  │  → structured Markdown report
                 └───────┬────────┘
                         ▼
                 ┌────────────────┐
                 │  Critic Chain  │  → score, strengths, gaps, verdict
                 └───────┬────────┘
                         ▼
                 Final report + review
```

Each stage's output becomes the next stage's input — the pipeline is intentionally linear and inspectable, not a black box.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangChain `create_agent`, LangGraph |
| LLM | Groq — Llama 3.3 70B Versatile |
| Web search | Tavily Search API |
| Scraping | `requests` + `BeautifulSoup4` |
| UI | Streamlit (custom HTML/CSS) |
| Config | `python-dotenv` |

---

## 📁 Project Structure

```
signal-room/
├── app.py              # Streamlit UI — the control-room dashboard
├── pipeline.py          # CLI entry point that runs the full agent pipeline
├── agents.py            # Agent + chain definitions (search, reader, writer, critic)
├── tools.py              # LangChain tools: web_search, scrape_url
├── requirements.txt
├── .env                  # API keys (not committed)
└── screenshots/          # UI, terminal, and code screenshots used in this README
```

---

## ⚙️ Setup

**1. Clone the repository**
```bash
git clone https://github.com/<your-username>/signal-room.git
cd signal-room
```

**2. Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Add your API keys**

Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

---

## ▶️ Usage

**Run the UI (recommended)**
```bash
streamlit run app.py
```
Enter a topic in the sidebar and press **Run pipeline** — watch the four agents light up the pipeline tracker as they work, then review the final report and the critic's score alongside it.

**Run from the terminal**
```bash
python pipeline.py
```

---

## 🖥️ Screenshots

### The Dashboard

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 144837.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 144854.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 144909.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 145004.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 145053.png" width="90%">
</p>

### Pipeline in Action

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154010.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154027.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154118.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154136.png" width="90%">
</p>

### Final Report & Editorial Review

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154157.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154221.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154252.png" width="90%">
</p>

### Terminal & Codebase

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154311.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154409.png" width="90%">
</p>

<p align="center">
  <img src="screenshots/Screenshot 2026-07-06 154445.png" width="90%">
</p>

> *Section headers and grouping above are placeholders — feel free to rename them or re-order the images to match what each screenshot actually shows.*

---

## 🗺️ Roadmap

- [ ] Support multiple search providers (e.g., Serper, Bing)
- [ ] Multi-source scraping instead of a single top link
- [ ] Persist past reports to a local database
- [ ] Export reports as PDF/DOCX directly from the UI
- [ ] Add a fact-verification agent before the critic pass

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

Built with LangChain, LangGraph, Groq, and Streamlit.

</div>

