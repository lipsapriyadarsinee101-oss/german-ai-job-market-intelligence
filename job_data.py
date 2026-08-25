"""Live German data/AI job ingestion and lightweight description analysis."""
import html
import re
from datetime import datetime
from typing import Iterable

import pandas as pd
import requests
import streamlit as st

API_URL = "https://www.arbeitnow.com/api/job-board-api"
ROLE_PATTERNS = {
    "Data Scientist": r"data scientist|wissenschaftler.*daten",
    "Data Analyst": r"data analyst|datenanalyst|analytics analyst",
    "ML Engineer": r"machine learning|ml engineer",
    "Data Engineer": r"data engineer|dateningenieur|analytics engineer",
    "AI Engineer": r"ai engineer|artificial intelligence|ki.?entwickler|llm engineer",
    "Business Analyst": r"business analyst|geschäftsanalyst",
}
SKILLS = [
    "Python", "SQL", "Power BI", "Tableau", "Excel", "Pandas", "NumPy",
    "Scikit-learn", "TensorFlow", "PyTorch", "AWS", "Azure", "GCP",
    "Docker", "Kubernetes", "Spark", "Airflow", "Kafka", "FastAPI",
    "LLM", "LangChain", "Snowflake", "Databricks",
]

def clean_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()

def infer_role(title: str, description: str) -> str | None:
    text = f"{title} {description}".lower()
    for role, pattern in ROLE_PATTERNS.items():
        if re.search(pattern, text, re.I):
            return role
    return None

def infer_level(text: str) -> str:
    low = text.lower()
    if re.search(r"intern|praktik|trainee", low): return "Internship"
    if re.search(r"working student|werkstudent", low): return "Working Student"
    if re.search(r"junior|entry.level|graduate|berufseinsteiger", low): return "Junior"
    if re.search(r"senior|lead|principal|head of", low): return "Senior"
    return "Mid-level"

def infer_language(text: str) -> str:
    low = text.lower()
    if re.search(r"german.{0,30}(c1|fluent|native)|deutsch.{0,30}(c1|fließend|muttersprache)", low):
        return "German C1+"
    if re.search(r"german.{0,30}b2|deutsch.{0,30}b2", low): return "German B2+"
    if re.search(r"german.{0,30}b1|deutsch.{0,30}b1", low): return "German B1+"
    if re.search(r"german.{0,30}a2|deutsch.{0,30}a2", low): return "German A2+"
    if re.search(r"no german|required language.{0,20}english|english.{0,30}(required|fluent)", low):
        return "English only"
    return "Not specified"

def extract_skills(text: str) -> list[str]:
    aliases = {"Scikit-learn": r"scikit.?learn|sklearn", "Power BI": r"power\s*bi",
               "AWS": r"\baws\b|amazon web services", "GCP": r"\bgcp\b|google cloud",
               "LLM": r"\bllms?\b|large language model"}
    found = []
    for skill in SKILLS:
        pattern = aliases.get(skill, rf"\b{re.escape(skill)}\b")
        if re.search(pattern, text, re.I): found.append(skill)
    return found

def _normalise(items: Iterable[dict]) -> pd.DataFrame:
    rows = []
    for item in items:
        description = clean_html(item.get("description", ""))
        title = clean_html(item.get("title", ""))
        role = infer_role(title, description)
        location = clean_html(item.get("location", "")) or "Germany"
        germany = bool(re.search(r"germany|deutschland|berlin|munich|münchen|hamburg|frankfurt|cologne|köln|stuttgart|düsseldorf|remote", location, re.I))
        if not role or not germany: continue
        text = f"{title} {description}"
        rows.append({
            "Job Title": title, "Role": role,
            "Company": clean_html(item.get("company_name", "Not specified")),
            "City": location, "Work Mode": "Remote" if item.get("remote") else "On-site/Hybrid",
            "Level": infer_level(text), "Language": infer_language(text),
            "Salary Min (€)": pd.NA, "Salary Max (€)": pd.NA,
            "Skills": ", ".join(extract_skills(text)) or "Not specified",
            "Description": description,
            "Posted": datetime.fromtimestamp(item.get("created_at", 0)).date() if item.get("created_at") else pd.NaT,
            "Apply URL": item.get("url", ""), "Source": "Arbeitnow",
        })
    return pd.DataFrame(rows)

@st.cache_data(ttl=3600, show_spinner=False)
def load_live_jobs(max_pages: int = 12) -> pd.DataFrame:
    """Fetch current listings. Cached for one hour to respect the public API."""
    jobs = []
    url = API_URL
    for _ in range(max_pages):
        response = requests.get(url, timeout=20, headers={"User-Agent": "German-AI-Job-Market-Portfolio/1.0"})
        response.raise_for_status()
        payload = response.json()
        jobs.extend(payload.get("data", []))
        next_url = (payload.get("links") or {}).get("next")
        if not next_url: break
        url = next_url
    result = _normalise(jobs)
    if not result.empty:
        result = result.drop_duplicates(subset=["Job Title", "Company", "Apply URL"])
    return result
