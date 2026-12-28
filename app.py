import streamlit as st
import re
import textwrap
from io import BytesIO
from pypdf import PdfReader
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# PAGE SETTINGS
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background: #f4f5fb;
}
.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #24264b;
}
.subtitle {
    color: #6b6d83;
    font-size: 16px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e5e5ef;
}
section[data-testid="stSidebar"] {
    background: #20213f;
}
section[data-testid="stSidebar"] * {
    color: white !important;
}
.stButton button, .stDownloadButton button {
    background: #6258d9;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 22px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
st.sidebar.title("📄 Resume AI")
st.sidebar.write("Your career assistant")
st.sidebar.markdown("---")
st.sidebar.write("🏠 Dashboard")
st.sidebar.write("📊 Resume Analysis")
st.sidebar.write("💡 Career Suggestions")
st.sidebar.markdown("---")
st.sidebar.caption("Version 2.0")

# HEADER
st.markdown(
    '<p class="main-title">AI Resume Analyzer</p>',
    unsafe_allow_html=True
)
st.markdown(
    '<p class="subtitle">Analyze your CV and discover how well it matches your dream job.</p>',
    unsafe_allow_html=True
)

# SKILLS DATABASE
SKILLS = [
    "Python", "Java", "C", "C++", "C#", "JavaScript",
    "HTML", "CSS", "SQL", "React", "Node.js",
    "Machine Learning", "Deep Learning",
    "Artificial Intelligence", "Data Analysis",
    "Excel", "Power BI", "Git", "GitHub",
    "Communication", "Teamwork",
    "Problem Solving", "Leadership",
    "Microsoft Office", "Networking"
]

# EXTRACT RESUME TEXT
def extract_text(file):
    if file.name.lower().endswith(".pdf"):
        reader = PdfReader(file)
        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif file.name.lower().endswith(".docx"):
        document = Document(file)
        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    return ""

# FIND SKILLS
def find_skills(text):
    found = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)

    return found

# RESUME QUALITY SCORE
def calculate_resume_quality(text):
    sections = {
        "Contact Information": [
            "email", "phone", "contact"
        ],
        "Education": [
            "education", "degree", "university"
        ],
        "Experience": [
            "experience", "internship", "work"
        ],
        "Skills": [
            "skills", "technical skills"
        ],
        "Projects": [
            "projects", "project"
        ]
    }

    score = 0
    found_sections = []

    for section, keywords in sections.items():
        if any(
            word in text.lower()
            for word in keywords
        ):
            score += 20
            found_sections.append(section)

    return score, found_sections

# PDF REPORT
def create_pdf(
    score,
    quality_score,
    resume_skills,
    matched,
    missing,
    found_sections
):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, y, "Resume Analysis Report")
    y -= 45

    pdf.setFont("Helvetica", 12)
    pdf.drawString(
        50, y, f"Skill Match: {score:.1f}%"
    )
    y -= 25

    pdf.drawString(
        50, y, f"Resume Quality Score: {quality_score}/100"
    )
    y -= 40

    sections = [
        ("Resume Sections Found", found_sections),
        ("Skills Found in Resume", resume_skills),
        ("Matching Skills", matched),
        ("Skills to Improve", missing)
    ]

    for heading, items in sections:
        if y < 90:
            pdf.showPage()
            y = height - 60

        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(50, y, heading)
        y -= 22

        pdf.setFont("Helvetica", 11)

        content = ", ".join(items) if items else "None found"

        for line in textwrap.wrap(content, width=80):
            if y < 60:
                pdf.showPage()
                y = height - 60
                pdf.setFont("Helvetica", 11)

            pdf.drawString(55, y, line)
            y -= 18

        y -= 18

    pdf.save()
    buffer.seek(0)

    return buffer

# UPLOAD SECTION
st.markdown("---")

left, right = st.columns(2)

with left:
    st.subheader("📤 Upload Your Resume")

    uploaded_file = st.file_uploader(
        "Choose your CV (PDF or DOCX)",
        type=["pdf", "docx"]
    )

    if uploaded_file:
        st.success(
            f"Uploaded: {uploaded_file.name}"
        )

with right:
    st.subheader("💼 Target Job")

    job_description = st.text_area(
        "Paste the job description",
        height=150,
        placeholder="Paste the job requirements here..."
    )

st.markdown("---")

# ANALYZE BUTTON
if st.button(
    "🔍 Analyze Resume",
    type="primary",
    use_container_width=True
):

    if not uploaded_file:
        st.warning("Please upload your resume.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        try:
            resume_text = extract_text(uploaded_file)

            if not resume_text.strip():
                st.error("Could not read the resume.")

            else:
                resume_skills = find_skills(resume_text)
                job_skills = find_skills(job_description)

                quality_score, found_sections = (
                    calculate_resume_quality(resume_text)
                )

                if not job_skills:
                    st.warning(
                        "No recognized skills found in the job description. "
                        "Please enter relevant skills."
                    )

                else:
                    matched = [
                        skill for skill in job_skills
                        if skill in resume_skills
                    ]

                    missing = [
                        skill for skill in job_skills
                        if skill not in resume_skills
                    ]

                    score = (
                        len(matched) / len(job_skills) * 100
                    )

                    # DASHBOARD
                    st.markdown("---")
                    st.header("📊 Analysis Dashboard")

                    c1, c2, c3, c4 = st.columns(4)

                    c1.metric(
                        "Skill Match",
                        f"{score:.1f}%"
                    )

                    c2.metric(
                        "Resume Quality",
                        f"{quality_score}/100"
                    )

                    c3.metric(
                        "Matched Skills",
                        len(matched)
                    )

                    c4.metric(
                        "Skills to Improve",
                        len(missing)
                    )

                    st.subheader("Skill Match Progress")
                    st.progress(score / 100)

                    st.subheader("Resume Quality Progress")
                    st.progress(quality_score / 100)

                    # SKILL RESULTS
                    a, b = st.columns(2)

                    with a:
                        st.subheader("✅ Matching Skills")

                        if matched:
                            for skill in matched:
                                st.success(skill)
                        else:
                            st.info(
                                "No matching skills found."
                            )

                    with b:
                        st.subheader("📚 Skills to Improve")

                        if missing:
                            for skill in missing:
                                st.warning(skill)
                        else:
                            st.success(
                                "All detected skills matched!"
                            )

                    # RESUME SECTIONS
                    st.markdown("---")
                    st.subheader("📋 Resume Sections")

                    for section in [
                        "Contact Information",
                        "Education",
                        "Experience",
                        "Skills",
                        "Projects"
                    ]:
                        if section in found_sections:
                            st.success(f"✓ {section}")
                        else:
                            st.warning(f"Add or review: {section}")

                    # SUGGESTIONS
                    st.markdown("---")
                    st.subheader("💡 Career Suggestions")

                    if missing:
                        st.write(
                            "Consider learning these skills and "
                            "adding relevant practical projects "
                            "to your portfolio: "
                            + ", ".join(missing)
                        )
                    else:
                        st.write(
                            "Your CV contains all the skills "
                            "detected in this job description."
                        )

                    if quality_score < 100:
                        st.write(
                            "Review your resume sections and make "
                            "sure your education, experience, "
                            "skills, projects and contact details "
                            "are clearly included."
                        )

                    else:
                        st.write(
                            "All five resume section categories "
                            "were detected."
                        )

                    # DOWNLOAD REPORT
                    report = create_pdf(
                        score,
                        quality_score,
                        resume_skills,
                        matched,
                        missing,
                        found_sections
                    )

                    st.markdown("---")

                    st.download_button(
                        "📥 Download PDF Report",
                        data=report,
                        file_name="Resume_Analysis_Report.pdf",
                        mime="application/pdf"
                    )

                    st.caption(
                        "This is a keyword-based analysis. "
                        "Scores are estimates and do not guarantee "
                        "job suitability or resume quality."
                    )

        except Exception as error:
            st.error(f"An error occurred: {error}")