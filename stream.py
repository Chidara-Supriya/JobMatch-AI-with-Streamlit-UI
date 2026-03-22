import streamlit as st
import sqlite3
from main import run_command

# =============================
# Page Config
# =============================
st.set_page_config(page_title="JobMatch AI", layout="wide")

# =============================
# Custom CSS (Human-like clean design)
# =============================
st.markdown("""
<style>
/* Background */
body {
    background: linear-gradient(135deg, #f5f7fa, #e4ecf7);
}

/* Title */
.main-title {
    font-size: 42px;
    font-weight: 700;
    color: #1f2937;
}

/* Card */
.card {
    background: white;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0px 8px 20px rgba(0,0,0,0.08);
    margin-bottom: 20px;
}

/* Buttons */
.stButton>button {
    background: linear-gradient(90deg, #4f46e5, #7c3aed);
    color: white;
    border-radius: 10px;
    height: 45px;
    font-weight: 600;
    border: none;
}

.stButton>button:hover {
    background: linear-gradient(90deg, #4338ca, #6d28d9);
}

/* Section headings */
.section-title {
    font-size: 22px;
    font-weight: 600;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# =============================
# Header
# =============================
st.markdown('<div class="main-title">JobMatch AI Dashboard</div>', unsafe_allow_html=True)
st.markdown("Smart, clean, and human-friendly resume screening system")

# =============================
# Sidebar
# =============================
st.sidebar.markdown("## Job Role")
job_description = st.sidebar.text_area(
    "Describe the role",
    "Python Backend Developer (FastAPI, PostgreSQL, APIs)"
)

# =============================
# Layout Columns
# =============================
col1, col2 = st.columns(2)

# =============================
# Single Candidate
# =============================
with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Evaluate Candidate</div>', unsafe_allow_html=True)

    candidate = st.text_input("Candidate details", placeholder="Rahul Sharma, Python Developer")

    if st.button("Evaluate"):
        with st.spinner("Analyzing candidate..."):
            command = f"Evaluate {candidate} for role: {job_description}"
            run_command(command)
        st.success("Evaluation completed")

    st.markdown('</div>', unsafe_allow_html=True)

# =============================
# Bulk Upload
# =============================
with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Bulk Resume Upload</div>', unsafe_allow_html=True)

    files = st.file_uploader(
        "Upload resumes (.txt)",
        type=["txt"],
        accept_multiple_files=True
    )

    if files and st.button("Process All"):
        with st.spinner("Processing resumes..."):
            for file in files:
                content = file.read().decode("utf-8")
                command = f"Evaluate candidate: {content} for role: {job_description}"
                run_command(command)
        st.success(f"Processed {len(files)} resumes")

    st.markdown('</div>', unsafe_allow_html=True)

# =============================
# Database Section
# =============================
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="section-title">Candidate Database</div>', unsafe_allow_html=True)

conn = sqlite3.connect("jobmatch.db")
cursor = conn.cursor()
cursor.execute("SELECT name, score, strengths, gaps, evaluation_date FROM candidates ORDER BY score DESC")
rows = cursor.fetchall()
conn.close()

if rows:
    st.dataframe(rows, use_container_width=True)
else:
    st.info("No candidates evaluated yet")

st.markdown('</div>', unsafe_allow_html=True)

# =============================
# Top Candidates
# =============================
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="section-title">Top Candidates</div>', unsafe_allow_html=True)

conn = sqlite3.connect("jobmatch.db")
cursor = conn.cursor()
cursor.execute("SELECT name, score FROM candidates ORDER BY score DESC LIMIT 5")
top = cursor.fetchall()
conn.close()

if top:
    for i, t in enumerate(top, 1):
        st.write(f"**{i}. {t[0]}** — {t[1]}/100")
else:
    st.info("No rankings yet")

st.markdown('</div>', unsafe_allow_html=True)

# =============================
# Footer
# =============================
st.markdown("---")
st.caption("Designed with a human touch ✨ | JobMatch AI")