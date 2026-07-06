from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

#first Agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools= [web_search]
    )

#second agent
def build_readere_agent():
    return create_agent(
        model = llm,
        tools= [scrape_url]
    )

# Writer Chain
writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. Your job is to create clear, well-structured, accurate, and professional research reports based only on the provided research. Do not invent facts or sources."
    ),
    (
        "human",
        """Write a comprehensive research report using the information below.

Topic:
{topic}

Research Gathered:
{research}

Please structure the report as follows:

# Introduction
- Briefly introduce the topic and explain its importance.

# Key Findings
- Include at least 3 detailed findings.
- Explain each finding clearly with supporting information from the research.
- Use headings and bullet points where appropriate.

# Conclusion
- Summarize the most important insights.
- Mention any future implications or trends if supported by the research.

# Sources
- List every unique URL or reference found in the research.

Guidelines:
- Use only the provided research.
- Do not make up facts, statistics, or references.
- Write in a professional, factual, and easy-to-read style.
- Ensure the report is well organized and comprehensive.
"""
    )
])


writer_chain = writer_prompt | llm | StrOutputParser()

# Critic Chain
critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a sharp, honest, and constructive research critic. Evaluate research reports fairly, objectively, and specifically. Focus on accuracy, clarity, structure, completeness, and quality. Provide actionable feedback."
    ),
    (
        "human",
        """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in the following exact format:

Score: X/10

Strengths:
- ...
- ...
- ...

Areas to Improve:
- ...
- ...

One-line Verdict:
...
"""
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()