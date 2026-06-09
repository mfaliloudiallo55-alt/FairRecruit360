import streamlit as st
import PyPDF2
import re

st.set_page_config(
    page_title="FairRecruit 360",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 FairRecruit 360")
st.subheader("KI-gestütztes Bewerber-Matching mit Fairness-Prüfung")

st.write("""
FairRecruit 360 ist ein Prototyp für ein KI-gestütztes Recruiting-Konzept.
Das Tool vergleicht eine Stellenbeschreibung mit einem hochgeladenen Lebenslauf
und berechnet einen Matching-Score.
""")

st.divider()

job_description = st.text_area(
    "📌 Stellenbeschreibung / Anforderungen eingeben",
    height=220,
    placeholder="Beispiel: Wir suchen einen Werkstudenten mit Python, Java, SQL, Deutsch B2, Teamfähigkeit und Erfahrung mit Datenbanken."
)

uploaded_file = st.file_uploader(
    "📄 Lebenslauf als PDF hochladen",
    type=["pdf"]
)

def extract_text_from_pdf(file):
    text = ""
    reader = PyPDF2.PdfReader(file)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + " "
    return text.lower()

def extract_keywords(text):
    text = text.lower()

    skills = [
        "python", "java", "javascript", "html", "css", "sql", "mysql",
        "postgresql", "excel", "powerbi", "power bi", "sap", "git",
        "github", "docker", "linux", "windows", "streamlit", "flutter",
        "firebase", "typescript", "angular", "react", "node", "php",
        "c#", "c++", "datenbanken", "database", "projektmanagement",
        "scrum", "kanban", "agile", "machine learning", "ki",
        "künstliche intelligenz", "data analytics", "analyse",
        "deutsch", "englisch", "französisch", "teamfähigkeit",
        "kommunikation", "bachelor", "master", "wirtschaftsinformatik",
        "informatik", "berufserfahrung", "praktikum"
    ]

    found = []
    for skill in skills:
        if skill in text:
            found.append(skill)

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

def get_recommendation(score):
    if score >= 75:
        return "🟢 Sehr guter Match – Einladung zum Interview empfohlen"
    elif score >= 55:
        return "🟡 Teilweiser Match – Manuelle Prüfung durch HR empfohlen"
    else:
        return "🔴 No Match – Anforderungen werden nicht ausreichend erfüllt"

if st.button("🔍 Matching starten"):
    if not job_description:
        st.warning("Bitte zuerst eine Stellenbeschreibung eingeben.")
    elif uploaded_file is None:
        st.warning("Bitte einen Lebenslauf als PDF hochladen.")
    else:
        cv_text = extract_text_from_pdf(uploaded_file)

        job_requirements = extract_keywords(job_description)
        cv_skills = extract_keywords(cv_text)

        score, matched, missing = calculate_score(job_requirements, cv_skills)

        st.divider()
        st.header("📊 Matching-Ergebnis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Matching Score", f"{score}%")

        with col2:
            st.write("### Empfehlung")
            st.write(get_recommendation(score))

        st.progress(int(score))

        st.subheader("✅ Gefundene Anforderungen")
        if matched:
            st.success(", ".join(matched))
        else:
            st.info("Keine Anforderungen gefunden.")

        st.subheader("❌ Fehlende Anforderungen")
        if missing:
            st.error(", ".join(missing))
        else:
            st.success("Alle Anforderungen wurden erfüllt.")

        st.subheader("📄 Erkannte Skills im Lebenslauf")
        if cv_skills:
            st.write(", ".join(cv_skills))
        else:
            st.write("Keine Skills erkannt.")

        st.subheader("⚖️ Fairness-Prüfung")
        st.info("""
        FairRecruit 360 bewertet nur fachliche Anforderungen.
        Merkmale wie Geschlecht, Alter, Herkunft, Religion oder Familienstand
        werden nicht für die Bewertung verwendet.
        """)

        st.subheader("🔒 Datenschutz-Hinweis")
        st.write("""
        Der hochgeladene Lebenslauf wird nur für diese Analyse verwendet
        und nicht dauerhaft gespeichert.
        """)

        st.subheader("👥 Human-in-the-Loop")
        st.write("""
        Die finale Entscheidung bleibt bei den HR-Mitarbeitenden.
        Das Tool dient nur als Unterstützung bei der Vorauswahl.
        """)