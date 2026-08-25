import re
from datetime import date, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="German AI Job Market Intelligence", page_icon="🇩🇪", layout="wide")

ROLE_SKILLS = {
    "Data Scientist": ["Python", "SQL", "Machine Learning", "Pandas", "Scikit-learn", "AWS"],
    "Data Analyst": ["SQL", "Python", "Power BI", "Excel", "Tableau"],
    "ML Engineer": ["Python", "Machine Learning", "Docker", "AWS", "FastAPI", "PyTorch"],
    "Data Engineer": ["Python", "SQL", "Airflow", "AWS", "Spark", "Docker"],
    "AI Engineer": ["Python", "LLM", "LangChain", "PyTorch", "Docker", "FastAPI"],
    "Business Analyst": ["SQL", "Power BI", "Excel", "Tableau", "Python"],
}
CITIES = ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart", "Remote"]
LEVELS = ["Internship", "Working Student", "Junior", "Mid-level"]
LANGUAGES = ["English only", "German A2+", "German B1+", "German B2+"]
COMPANIES = ["Zalando", "Delivery Hero", "SAP", "Siemens", "Bosch", "N26", "HelloFresh",
             "Celonis", "DeepL", "MHP", "Flix", "Scout24", "Otto Group", "Enpal"]

@st.cache_data
def make_demo_data(n=180):
    rng = np.random.default_rng(42)
    rows = []
    today = date.today()
    for i in range(n):
        role = rng.choice(list(ROLE_SKILLS), p=[.23, .22, .17, .16, .12, .10])
        level = rng.choice(LEVELS, p=[.14, .22, .38, .26])
        city = rng.choice(CITIES, p=[.32, .18, .11, .10, .08, .08, .13])
        language = rng.choice(LANGUAGES, p=[.36, .12, .20, .32])
        base = {"Internship": 27000, "Working Student": 31000, "Junior": 51000, "Mid-level": 68000}[level]
        city_bonus = {"Munich": 6500, "Frankfurt": 5000, "Berlin": 2500}.get(city, 0)
        salary_min = int(round((base + city_bonus + rng.normal(0, 3500)) / 1000) * 1000)
        salary_max = salary_min + int(rng.choice([6000, 8000, 10000, 12000]))
        core = ROLE_SKILLS[role]
        skills = rng.choice(core, size=min(len(core), int(rng.integers(3, 6))), replace=False).tolist()
        rows.append({
            "Job Title": f"{level} {role}",
            "Company": str(rng.choice(COMPANIES)),
            "City": city,
            "Work Mode": str(rng.choice(["Hybrid", "On-site", "Remote"], p=[.56, .27, .17])),
            "Level": level,
            "Language": language,
            "Salary Min (€)": max(20000, salary_min),
            "Salary Max (€)": max(28000, salary_max),
            "Skills": ", ".join(skills),
            "Posted": today - timedelta(days=int(rng.integers(0, 45))),
        })
    return pd.DataFrame(rows)

def skill_counts(frame):
    return (
        frame["Skills"].str.split(", ").explode().value_counts()
        .rename_axis("Skill").reset_index(name="Jobs")
    )

def detect_skills(text):
    vocabulary = sorted({s for skills in ROLE_SKILLS.values() for s in skills})
    return [skill for skill in vocabulary if re.search(rf"\b{re.escape(skill)}\b", text, re.I)]

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 3rem}
.hero {padding: 1.7rem 2rem; border-radius: 18px; color: white;
background: linear-gradient(120deg,#111827,#1d4ed8 60%,#0f766e); margin-bottom: 1rem}
.hero h1 {margin:0; font-size:2.25rem}.hero p {margin:.45rem 0 0;color:#dbeafe}
[data-testid="stMetric"] {background:#f8fafc;border:1px solid #e2e8f0;padding:14px;border-radius:14px}
.small-note {color:#64748b;font-size:.85rem}
</style>
<div class="hero">
<h1>🇩🇪 German AI Job Market Intelligence</h1>
<p>Explore demand, salaries, skills, language requirements and your personal job fit.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("Market filters")
    uploaded = st.file_uploader("Upload job data (CSV)", type="csv", help="Optional. Required columns are documented in the README.")
    source = pd.read_csv(uploaded) if uploaded else make_demo_data()
    cities = st.multiselect("City", sorted(source["City"].dropna().unique()), default=[])
    roles = st.multiselect("Role contains", list(ROLE_SKILLS), default=[])
    levels = st.multiselect("Experience level", LEVELS, default=[])
    languages = st.multiselect("Language requirement", sorted(source["Language"].dropna().unique()), default=[])
    modes = st.multiselect("Work mode", sorted(source["Work Mode"].dropna().unique()), default=[])
    keyword = st.text_input("Keyword", placeholder="e.g. Python, LLM, Power BI")

df = source.copy()
if cities: df = df[df["City"].isin(cities)]
if roles: df = df[df["Job Title"].str.contains("|".join(map(re.escape, roles)), case=False, na=False)]
if levels: df = df[df["Level"].isin(levels)]
if languages: df = df[df["Language"].isin(languages)]
if modes: df = df[df["Work Mode"].isin(modes)]
if keyword:
    mask = df.astype(str).apply(lambda col: col.str.contains(keyword, case=False, na=False)).any(axis=1)
    df = df[mask]

if df.empty:
    st.warning("No jobs match these filters. Remove one or more filters.")
    st.stop()

salary_min = pd.to_numeric(df["Salary Min (€)"], errors="coerce")
salary_max = pd.to_numeric(df["Salary Max (€)"], errors="coerce")
salary_mid = (salary_min + salary_max) / 2
english_share = df["Language"].eq("English only").mean() * 100
remote_share = df["Work Mode"].eq("Remote").mean() * 100
fresh_jobs = (pd.to_datetime(df["Posted"]).dt.date >= date.today() - timedelta(days=7)).sum()

a,b,c,d = st.columns(4)
a.metric("Matching jobs", f"{len(df):,}")
b.metric("Median salary", f"€{salary_mid.median():,.0f}" if salary_mid.notna().any() else "Not disclosed")
c.metric("English-only roles", f"{english_share:.0f}%")
d.metric("Posted in 7 days", f"{fresh_jobs:,}")

tabs = st.tabs(["Market overview", "Skills & salary", "Your job fit", "Job explorer"])

with tabs[0]:
    left, right = st.columns(2)
    city_df = df["City"].value_counts().rename_axis("City").reset_index(name="Jobs")
    left.plotly_chart(px.bar(city_df, x="Jobs", y="City", orientation="h", title="Jobs by location",
                             color="Jobs", color_continuous_scale="Blues").update_layout(yaxis={"categoryorder":"total ascending"}),
                      use_container_width=True)
    lang_df = df["Language"].value_counts().rename_axis("Requirement").reset_index(name="Jobs")
    right.plotly_chart(px.pie(lang_df, names="Requirement", values="Jobs", hole=.55,
                              title="Language requirements", color_discrete_sequence=px.colors.qualitative.Safe),
                       use_container_width=True)
    trend = (df.assign(Week=pd.to_datetime(df["Posted"]).dt.to_period("W").apply(lambda x: x.start_time))
               .groupby("Week").size().reset_index(name="Jobs"))
    st.plotly_chart(px.line(trend, x="Week", y="Jobs", markers=True, title="Recent posting trend"),
                    use_container_width=True)

with tabs[1]:
    left, right = st.columns(2)
    skills = skill_counts(df).head(12)
    left.plotly_chart(px.bar(skills, x="Jobs", y="Skill", orientation="h", title="Most requested skills",
                             color="Jobs", color_continuous_scale="Teal").update_layout(yaxis={"categoryorder":"total ascending"}),
                      use_container_width=True)
    salary = df.assign(**{"Average Salary (€)": salary_mid}).dropna(subset=["Average Salary (€)"])
    if salary.empty:
        right.info("Most live listings do not publish salary figures.")
    else:
        salary = salary.groupby("Level", as_index=False)["Average Salary (€)"].median()
        right.plotly_chart(px.bar(salary, x="Level", y="Average Salary (€)", title="Median salary by level",
                                  color="Level", text_auto=",.0f"), use_container_width=True)
    st.info("Live descriptions are analysed automatically. Language and skill labels are model-free keyword inferences; verify each original listing.")

with tabs[2]:
    st.subheader("Personal job-fit scorer")
    target = st.selectbox("Target role", list(ROLE_SKILLS))
    profile = st.text_area("Paste your skills or CV summary",
        value="Python, SQL, Pandas, scikit-learn, Power BI, FastAPI, AWS, Docker",
        height=110)
    required = ROLE_SKILLS[target]
    found = detect_skills(profile)
    matched = [s for s in required if s in found]
    missing = [s for s in required if s not in found]
    score = round(100 * len(matched) / len(required))
    st.progress(score / 100, text=f"{score}% skill match for {target}")
    x,y = st.columns(2)
    x.success("Matched: " + (", ".join(matched) or "None detected"))
    y.warning("Develop next: " + (", ".join(missing) or "No core gaps"))
    suitable = df[df["Job Title"].str.contains(target, case=False, na=False)].copy()
    if found and not suitable.empty:
        suitable["Fit Score"] = suitable["Skills"].apply(
            lambda s: round(100 * len(set(s.split(", ")) & set(found)) / max(1, len(set(s.split(", ")))))
        )
        st.dataframe(suitable.sort_values("Fit Score", ascending=False).head(10), use_container_width=True, hide_index=True)

with tabs[3]:
    st.subheader("Filtered opportunities")
    display_columns = [x for x in ["Job Title", "Company", "City", "Work Mode", "Level", "Language", "Skills", "Description", "Posted", "Apply URL", "Source"] if x in df.columns]
    st.dataframe(
        df.sort_values("Posted", ascending=False)[display_columns],
        use_container_width=True, hide_index=True,
        column_config={"Apply URL": st.column_config.LinkColumn("Application link", display_text="Open job")}
    )
    st.download_button("Download filtered jobs", df.to_csv(index=False).encode("utf-8"),
                       "german_ai_jobs_filtered.csv", "text/csv", use_container_width=True)

st.markdown('<p class="small-note">Portfolio edition • Built with Streamlit, pandas and Plotly • Built-in records are reproducible demo data.</p>', unsafe_allow_html=True)
