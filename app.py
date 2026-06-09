import streamlit as st
import PyPDF2
import pandas as pd
import re

st.set_page_config(
    page_title="FairRecruit 360",
    page_icon="🤖",
    layout="wide"
)

# Feste Stellenbeschreibung
JOB_TITLE = "Werkstudent Softwareentwicklung"

JOB_DESCRIPTION = """
Wir suchen einen Werkstudenten im Bereich Softwareentwicklung.

Anforderungen:
- Python
- Java
- SQL
- Deutsch
- Git
- Teamfähigkeit
"""

SKILL_SYNONYMS = {
    "python": ["python"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "html": ["html"],
    "css": ["css"],
    "sql": ["sql", "mysql", "postgresql", "datenbank", "datenbanken", "database"],
    "git": ["git", "github", "gitlab"],
    "sap": ["sap"],
    "excel": ["excel", "ms excel"],
    "power bi": ["power bi", "powerbi"],
    "docker": ["docker"],
    "linux": ["linux"],
    "streamlit": ["streamlit"],
    "flutter": ["flutter"],
    "firebase": ["firebase"],
    "php": ["php"],
    "c#": ["c#", "c sharp"],
    "machine learning": ["machine learning", "ml", "ki", "künstliche intelligenz"],
    "data analytics": ["data analytics", "datenanalyse", "analyse"],
    "projektmanagement": ["projektmanagement", "projektarbeit", "projekt"],
    "scrum": ["scrum", "agile", "kanban"],
    "deutsch": ["deutsch", "german", "b1", "b2", "c1", "c2"],
    "englisch": ["englisch", "english"],
    "französisch": ["französisch", "french"],
    "teamfähigkeit": ["teamfähigkeit", "teamarbeit", "teamorientiert", "team", "zusammenarbeit"],
    "kommunikation": ["kommunikation", "kommunikationsfähigkeit", "kommunikativ"],
    "bachelor": ["bachelor", "b.sc", "bachelorstudium"],
    "master": ["master", "m.sc", "masterstudium"],
    "wirtschaftsinformatik": ["wirtschaftsinformatik"],
    "informatik": ["informatik", "computer science"],
    "praktikum": ["praktikum", "praxissemester", "praktische erfahrung"],
    "berufserfahrung": ["berufserfahrung", "arbeitserfahrung", "work experience"]
}

def extract_text_from_pdf(file):
    text = ""
    try:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    except Exception:
        text = ""
    return text.lower()

def extract_skills(text):
    text = text.lower()
    found = []

    for main_skill, synonyms in SKILL_SYNONYMS.items():
        for synonym in synonyms:
            if synonym.lower() in text:
                found.append(main_skill)
                break

    return sorted(list(set(found)))

def calculate_score(requirements, cv_skills):
    if len(requirements) == 0:
        return 0, [], []

    matched = []
    missing = []

    for req in requirements:
        if req in cv_skills:
            matched.append(req)
        else:
            missing.append(req)

    score = round((len(matched) / len(requirements)) * 100, 2)
    return score, matched, missing

def get_status(score):
    if score >= 75:
        return "🟢 Match"
    elif score >= 55:
        return "🟡 Teilweiser Match"
    else:
        return "🔴 No Match"

def get_recommendation(score):
    if score >= 75:
        return "Einladung zum Interview empfohlen"
    elif score >= 55:
        return "Manuelle Prüfung durch HR empfohlen"
    else:
        return "Anforderungen nicht ausreichend erfüllt"

st.title("🤖 FairRecruit 360")
st.subheader("Recruiter-Dashboard für KI-gestütztes Bewerber-Matching")

st.write("""
FairRecruit 360 ist ein Prototyp für ein KI-gestütztes Recruiting-Konzept.
Das Tool vergleicht mehrere Lebensläufe automatisch mit einer festen Stellenbeschreibung
und erstellt eine Ranking-Liste.
""")

st.divider()

st.header("📌 Aktuelle Stelle")
st.info(f"**{JOB_TITLE}**")
st.write(JOB_DESCRIPTION)

job_requirements = extract_skills(JOB_DESCRIPTION)

st.subheader("🎯 Erkannte Anforderungen aus der Stellenbeschreibung")
st.write(", ".join(job_requirements))

st.divider()

uploaded_files = st.file_uploader(
    "📄 Lebensläufe als PDF hochladen",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    results = []

    for uploaded_file in uploaded_files:
        cv_text = extract_text_from_pdf(uploaded_file)
        cv_skills = extract_skills(cv_text)
        score, matched, missing = calculate_score(job_requirements, cv_skills)

        results.append({
            "Datei": uploaded_file.name,
            "Matching Score": score,
            "Status": get_status(score),
            "Empfehlung": get_recommendation(score),
            "Gefundene Anforderungen": ", ".join(matched) if matched else "-",
            "Fehlende Anforderungen": ", ".join(missing) if missing else "-",
            "Erkannte Skills": ", ".join(cv_skills) if cv_skills else "-"
        })

    df = pd.DataFrame(results)
    df = df.sort_values(by="Matching Score", ascending=False).reset_index(drop=True)
    df.index = df.index + 1

    st.header("📊 Ranking der Bewerber")
    st.dataframe(df, use_container_width=True)

    best_candidate = df.iloc[0]

    st.subheader("🏆 Beste Empfehlung")
    st.success(
        f"**{best_candidate['Datei']}** erreicht "
        f"**{best_candidate['Matching Score']}%** – "
        f"{best_candidate['Empfehlung']}."
    )

    st.subheader("📋 Detailanalyse")

    for index, row in df.iterrows():
        with st.expander(f"{index}. {row['Datei']} – {row['Matching Score']}%"):
            st.write(f"**Status:** {row['Status']}")
            st.write(f"**Empfehlung:** {row['Empfehlung']}")
            st.write("**✅ Gefundene Anforderungen:**")
            st.write(row["Gefundene Anforderungen"])
            st.write("**❌ Fehlende Anforderungen:**")
            st.write(row["Fehlende Anforderungen"])
            st.write("**📄 Erkannte Skills:**")
            st.write(row["Erkannte Skills"])

    st.divider()

    st.subheader("⚖️ Fairness-Prüfung")
    st.info("""
    FairRecruit 360 bewertet ausschließlich fachliche Anforderungen aus der Stellenbeschreibung.
    Merkmale wie Geschlecht, Alter, Herkunft, Religion oder Familienstand werden nicht für das Matching verwendet.
    """)

    st.subheader("🔒 Datenschutz-Hinweis")
    st.write("""
    Die hochgeladenen Lebensläufe werden nur für diese Analyse verwendet und nicht dauerhaft gespeichert.
    """)

    st.subheader("👥 Human-in-the-Loop")
    st.write("""
    Die finale Entscheidung bleibt bei den HR-Mitarbeitenden.
    Das Tool dient nur als Unterstützung bei der Bewerbervorauswahl.
    """)

else:
    st.warning("Bitte mindestens einen Lebenslauf hochladen.")
