import streamlit as st
import pandas as pd
import re
import pdfplumber
from sentence_transformers import SentenceTransformer, util
import plotly.express as px
import plotly.graph_objects as go

st.title("AI CV Analyzer")

# Cached functions
@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

@st.cache_data
def load_skills():
    df = pd.read_csv("data/top_skills.csv", encoding='latin1')
    return df['job_skills'].tolist()

@st.cache_data
def compute_embedding(text):
    return model.encode(text)

# Load cached resources
model = load_model()
skills_db = load_skills()

# Functions
def extract_text(pdf_file):
    all_text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            txt = page.extract_text()
            if txt:
                all_text += txt + "\n"
    return all_text

def clean_text(txt):
    txt = re.sub(r"[^a-zA-Z ]", " ", txt)
    return txt.lower()

def extract_skills(text):
    text = text.lower()
    found_skills = []
    
    for skill in skills_db:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text):
            found_skills.append(skill)
            
    return found_skills


# UI
with st.sidebar:
    st.header("Inputs")

    if "jd_text" not in st.session_state:
        st.session_state.jd_text = ""
    if "reset_count" not in st.session_state:
        st.session_state.reset_count = 0

    if st.button("Reset inputs"):
        st.session_state.jd_text = ""
        st.session_state.reset_count += 1

    jd_text = st.text_area(
        "Paste Job Description",
        height=200,
        key="jd_text",
    )
    uploaded_file = st.file_uploader(
        "Upload your CV (PDF)", type="pdf", key=f"upload_{st.session_state.reset_count}"
    )

    st.markdown("---")
    st.header("Scoring weights")
    semantic_weight = st.slider("Semantic similarity weight", 0, 100, 70, 5)
    skill_weight = 100 - semantic_weight
    st.write(f"Skill match weight: {skill_weight}%")

    st.markdown("---")
    st.caption(
        "Note: Streamlit's uploader UI may show 200MB, but this app enforces a 2MB upload limit and a 20-page maximum."
    )

if not (uploaded_file and jd_text):
    st.markdown(
        """
        ## How to use
        1. Paste the **Job Description** into the box.
        2. Upload a **PDF resume/CV**.
        3. Adjust the score weighting if desired.
        4. Review the ATS score, matched skills, and missing skills.
        """
    )

if uploaded_file and jd_text:
    if not jd_text.strip():
        st.error("Please paste a job description.")
        st.stop()

    if not uploaded_file:
        st.error("Please upload a CV.")
        st.stop()

    # Check file size (max 2MB)
    if uploaded_file.size > 2 * 1024 * 1024:
        st.error("File size exceeds 2MB. Please upload a smaller PDF.")
        st.stop()

    # Check page count (max 20 pages)
    with pdfplumber.open(uploaded_file) as pdf_check:
        if len(pdf_check.pages) > 20:
            st.error("PDF has more than 20 pages. Please upload a shorter document.")
            st.stop()

    try:
        with st.spinner("Processing..."):
            cv_text = extract_text(uploaded_file)
            cv_text = clean_text(cv_text)

            jd_text = clean_text(jd_text)

            cv_embedding = compute_embedding(cv_text)
            jd_embedding = compute_embedding(jd_text)

            semantic_score = round((util.cos_sim(cv_embedding, jd_embedding).item() * 100), 2)

            cv_skills = extract_skills(cv_text)
            jd_skills = extract_skills(jd_text)

            matched = set(cv_skills) & set(jd_skills)
            missing = set(jd_skills) - set(cv_skills)

            skill_score = round((len(matched) / len(jd_skills) * 100), 2) if jd_skills else 0.0

            final_score = round(
                (semantic_score * (semantic_weight / 100))
                + (skill_score * (skill_weight / 100)),
                2,
            )

            def render_tags(skills, color):
                if not skills:
                    return "_None_"
                tags = "".join(
                    [
                        f'<span style="display:inline-block; margin:2px 4px; padding:4px 10px; border-radius:12px; background:{color}; color:#000; font-size:0.9em;">{s}</span>'
                        for s in sorted(skills)
                    ]
                )
                return tags

            # Score display (styled like the attached screenshot)
            score_color = "#2eb82e" if final_score >= 70 else "#ffa500" if final_score >= 50 else "#e63946"
            st.markdown("<div style='text-align:center;'>", unsafe_allow_html=True)
            st.markdown("<div style='font-size:1.5rem; font-weight:600; margin-bottom:0.25rem;'>Your Score</div>", unsafe_allow_html=True)
            st.markdown(
                f"<div style='font-size:4rem; font-weight:800; color:{score_color}; margin:0;'>{final_score}/100</div>",
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

            # Highlight semantic similarity + skill match
            col1, col2 = st.columns(2)
            col1.metric("Semantic similarity", f"{semantic_score}%")
            col2.metric("Skill match", f"{skill_score}%")

            st.markdown("---")
            st.subheader("Skill Details")
            col3, col4 = st.columns(2)
            col3.markdown(f"**Matched skills ({len(matched)})**")
            col3.markdown(render_tags(matched, "#b3ffb3"), unsafe_allow_html=True)
            col4.markdown(f"**Missing skills ({len(missing)})**")
            col4.markdown(render_tags(missing, "#ffcccc"), unsafe_allow_html=True)

            # Skill match overview chart (bottom)
            st.markdown("---")
            st.subheader("Skill match overview")
            skills_df = pd.DataFrame({
                'Category': ['Matched Skills', 'Missing Skills'],
                'Count': [len(matched), len(missing)]
            })
            fig_pie_skills = px.pie(
                skills_df,
                values='Count',
                names='Category',
                color='Category',
                color_discrete_map={'Matched Skills': 'green', 'Missing Skills': 'red'},
                hole=0.4,
            )
            st.plotly_chart(fig_pie_skills)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")