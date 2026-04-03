"""
Resume Intelligence Dashboard - Streamlit App
Production-grade multi-resume ranking and insights system
"""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.parser import ResumeParser
from core.models import EmbeddingModel, QualityPredictor
from core.features import FeatureExtractor
from core.scoring import ResumeScorer

# Page config
st.set_page_config(
    page_title="Resume Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .score-excellent { color: #28a745; font-weight: bold; }
    .score-good { color: #17a2b8; font-weight: bold; }
    .score-fair { color: #ffc107; font-weight: bold; }
    .score-poor { color: #dc3545; font-weight: bold; }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def initialize_models():
    """Initialize ML models (cached)"""
    with st.spinner("Loading AI models (first run may take a moment)..."):
        embedding_model = EmbeddingModel()
        feature_extractor = FeatureExtractor(embedding_model)
        scorer = ResumeScorer(embedding_model, feature_extractor)
        quality_predictor = QualityPredictor()
        parser = ResumeParser()

    return embedding_model, feature_extractor, scorer, quality_predictor, parser


def get_score_color(score: float, max_score: float) -> str:
    pct = (score / max_score) * 100 if max_score > 0 else 0
    if pct >= 80:
        return "score-excellent"
    if pct >= 60:
        return "score-good"
    if pct >= 40:
        return "score-fair"
    return "score-poor"


def display_overview(scored_resumes: List[Dict], role_title: str) -> None:
    st.header(f"📊 Overview: {role_title}")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Resumes", len(scored_resumes))
    with col2:
        avg_score = sum(sr["scores"]["overall_score"] for sr in scored_resumes) / len(
            scored_resumes
        )
        st.metric("Average Score", f"{avg_score:.1f}")
    with col3:
        top_score = max(sr["scores"]["overall_score"] for sr in scored_resumes)
        st.metric("Top Score", f"{top_score:.1f}")
    with col4:
        qualified = sum(1 for sr in scored_resumes if sr["scores"]["overall_score"] >= 60)
        st.metric("Qualified (60+)", qualified)

    st.subheader("Score Distribution")
    scores = [sr["scores"]["overall_score"] for sr in scored_resumes]
    fig = px.histogram(
        x=scores,
        nbins=20,
        labels={"x": "Overall Score", "y": "Count"},
        title="Score Distribution",
    )
    st.plotly_chart(fig, use_container_width=True)


def display_rankings(
    scored_resumes: List[Dict],
    preferred_location: Optional[str],
    must_have_skills: Optional[List[str]],
) -> None:
    st.header("🏆 Candidate Rankings")
    sorted_resumes = sorted(
        scored_resumes,
        key=lambda x: x["scores"]["overall_score"],
        reverse=True,
    )
    data = []
    for rank, sr in enumerate(sorted_resumes, 1):
        resume = sr["resume"]
        scores = sr["scores"]
        loc = resume.get("location") or "N/A"
        if preferred_location and preferred_location.strip():
            loc_match = preferred_location.lower() in (loc or "").lower()
        else:
            loc_match = True
        data.append(
            {
                "Rank": rank,
                "Name": resume["name"],
                "Score": f"{scores['overall_score']:.1f}",
                "Location": loc,
                "Email": resume.get("email") or "N/A",
                "Pref. location match": "✓" if loc_match else "—",
            }
        )
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Rankings (CSV)",
        data=csv,
        file_name="resume_rankings.csv",
        mime="text/csv",
    )


def display_city_insights(scored_resumes: List[Dict]) -> None:
    st.header("🌍 City Insights")
    city_data: Dict[str, List[float]] = {}
    for sr in scored_resumes:
        city = sr["resume"].get("location") or "Unknown"
        city_data.setdefault(city, []).append(sr["scores"]["overall_score"])

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Candidates by City")
        city_counts = {c: len(v) for c, v in city_data.items()}
        if city_counts:
            fig = px.pie(
                names=list(city_counts.keys()),
                values=list(city_counts.values()),
                title="Geographic Distribution",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No location data extracted.")

    with col2:
        st.subheader("Avg score by city")
        rows = [
            {"City": c, "Avg score": sum(vals) / len(vals), "N": len(vals)}
            for c, vals in city_data.items()
        ]
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)


def display_skills_heatmap(
    scored_resumes: List[Dict],
    jd_text: str,
    feature_extractor: FeatureExtractor,
) -> None:
    st.header("🔧 Skills Heatmap")
    names = [sr["resume"]["name"] for sr in scored_resumes]
    all_skills: set = set()
    per_resume: List[List[str]] = []
    for sr in scored_resumes:
        skills = feature_extractor.extract_skills(sr["resume"].get("text") or "")
        per_resume.append(skills)
        all_skills.update(skills)
    jd_skills = set(feature_extractor.extract_skills(jd_text))
    focus = sorted(jd_skills | all_skills)[:25]
    if not focus:
        st.info("No skills matched against taxonomy. Add more skills in data/skills_taxonomy.json.")
        return
    mat = []
    for skills in per_resume:
        row = [1.0 if s in skills else 0.0 for s in focus]
        mat.append(row)
    fig = go.Figure(
        data=go.Heatmap(
            z=mat,
            x=focus,
            y=names,
            colorscale="Blues",
        )
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), height=max(400, len(names) * 28))
    st.plotly_chart(fig, use_container_width=True)


def display_highlights(scored_resumes: List[Dict]) -> None:
    st.header("✨ Top Highlights")
    top = sorted(
        scored_resumes,
        key=lambda x: x["scores"]["overall_score"],
        reverse=True,
    )[:5]
    for sr in top:
        imp = sr["scores"].get("explanation", {}).get("impact", {})
        with st.expander(
            f"{sr['resume']['name']} — Score: {sr['scores']['overall_score']:.1f}"
        ):
            st.write(
                f"Quant metrics in resume: {imp.get('percent_metrics', 0)} "
                f"· Bullet-like lines: {imp.get('bullets', 0)}"
            )
            st.caption("Impact subscore reflects %, $, bullets, and strong verbs.")


def display_english_analysis(scored_resumes: List[Dict]) -> None:
    st.header("📝 English & Writing Quality")
    rows = []
    for sr in scored_resumes:
        wq = sr["scores"].get("explanation", {}).get("writing", {})
        rows.append(
            {
                "Name": sr["resume"]["name"],
                "Words": wq.get("words", 0),
                "Readability (0–1)": round(wq.get("readability", 0), 3),
                "Length fit": round(wq.get("length_ok", 0), 3),
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True)


def display_design_analysis(scored_resumes: List[Dict]) -> None:
    st.header("🎨 Design & Formatting")
    rows = []
    for sr in scored_resumes:
        d = sr["scores"].get("explanation", {}).get("design", {})
        rows.append(
            {
                "Name": sr["resume"]["name"],
                "Structure (0–1)": round(d.get("structure", 0), 3),
                "Lines": d.get("lines", 0),
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True)


def display_candidate_profiles(scored_resumes: List[Dict]) -> None:
    st.header("👤 Candidate Profiles")
    for sr in sorted(
        scored_resumes,
        key=lambda x: x["scores"]["overall_score"],
        reverse=True,
    ):
        r = sr["resume"]
        with st.expander(f"{r['name']} — {r.get('email') or 'No email'}"):
            st.write("**Location:**", r.get("location") or "N/A")
            st.write("**Filename:**", r.get("filename"))
            comp = sr["scores"]["components"]
            st.json(
                {
                    "overall": round(sr["scores"]["overall_score"], 2),
                    "components": {k: round(v, 2) for k, v in comp.items()},
                }
            )


def main() -> None:
    st.markdown(
        '<p class="main-header">📊 Resume Intelligence Dashboard</p>',
        unsafe_allow_html=True,
    )
    st.markdown("**AI-Powered Resume Analysis & Ranking System**")
    st.markdown("---")

    embedding_model, feature_extractor, scorer, quality_predictor, parser = initialize_models()

    st.sidebar.header("⚙️ Configuration")
    st.sidebar.subheader("📁 Upload Resumes")
    upload_option = st.sidebar.radio("Upload method:", ["Multiple Files", "ZIP Archive"])

    uploaded_files: List[tuple] = []
    parsed_zip: Optional[List[Dict[str, Any]]] = None

    if upload_option == "Multiple Files":
        files = st.sidebar.file_uploader(
            "Upload PDF/DOCX files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
        )
        if files:
            uploaded_files = [(f.name, f.read()) for f in files]
    else:
        zip_file = st.sidebar.file_uploader("Upload ZIP archive", type=["zip"])
        if zip_file:
            raw = zip_file.read()
            parsed_zip = parser.parse_zip(raw)
            st.session_state["zip_parsed_cache"] = parsed_zip
            for p in parsed_zip:
                uploaded_files.append((p["filename"], None))
        elif "zip_parsed_cache" in st.session_state:
            parsed_zip = st.session_state["zip_parsed_cache"]
            for p in parsed_zip:
                uploaded_files.append((p["filename"], None))

    st.sidebar.subheader("💼 Job Details")
    role_title = st.sidebar.text_input("Role Title", "Senior ML Engineer")
    jd_text = st.sidebar.text_area(
        "Job Description",
        placeholder="Paste the full job description here...",
        height=200,
    )

    st.sidebar.subheader("🔍 Optional Filters")
    must_have_skills: List[str] = []
    experience_range: Optional[tuple] = None
    preferred_location = ""

    with st.sidebar.expander("Must-Have Skills"):
        must_have_input = st.text_area(
            "Enter required skills (one per line)",
            placeholder="python\nmachine learning\ntensorflow",
        )
        must_have_skills = [s.strip() for s in must_have_input.splitlines() if s.strip()]

    with st.sidebar.expander("Experience Range"):
        exp_col1, exp_col2 = st.columns(2)
        min_exp = exp_col1.number_input("Min years", 0, 30, 3)
        max_exp = exp_col2.number_input("Max years", 0, 30, 8)
        use_exp_filter = st.checkbox("Apply experience filter")
        experience_range = (float(min_exp), float(max_exp)) if use_exp_filter else None

    with st.sidebar.expander("Location Preference"):
        preferred_location = st.text_input("Preferred city (optional)")

    st.sidebar.subheader("⚖️ Scoring Weights")
    with st.sidebar.expander("Adjust Component Weights"):
        w_jd = st.slider("JD Relevance", 0, 50, 35)
        w_skill = st.slider("Skill Match", 0, 40, 25)
        w_exp = st.slider("Experience Fit", 0, 25, 15)
        w_english = st.slider("English Quality", 0, 20, 10)
        w_impact = st.slider("Impact/Highlights", 0, 20, 10)
        w_design = st.slider("Design/Format", 0, 15, 5)
        total_weight = w_jd + w_skill + w_exp + w_english + w_impact + w_design
        st.info(f"Total: {total_weight} points")
        scorer.set_weights(
            {
                "jd_relevance": w_jd,
                "skill_match": w_skill,
                "experience_fit": w_exp,
                "english_quality": w_english,
                "impact_score": w_impact,
                "design_score": w_design,
            }
        )

    analyze_button = st.sidebar.button(
        "🚀 Analyze Resumes", type="primary", use_container_width=True
    )

    if not uploaded_files:
        st.info("👈 Upload resumes and configure settings in the sidebar to begin")
        st.subheader("📋 How It Works")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                """
            **1. Upload & Configure**
            - Upload resumes (PDF/DOCX)
            - Provide job description
            - Set filters & weights
            """
            )
        with col2:
            st.markdown(
                """
            **2. AI Analysis**
            - NLP-based parsing
            - Semantic similarity (embeddings)
            - Skill extraction & matching
            """
            )
        with col3:
            st.markdown(
                """
            **3. Actionable Insights**
            - Explainable rankings
            - City/skill analytics
            - Highlight extraction
            """
            )
        st.subheader("🎯 Scoring Components")
        scoring_df = pd.DataFrame(
            {
                "Component": [
                    "JD Relevance",
                    "Skill Match",
                    "Experience Fit",
                    "English Quality",
                    "Impact/Highlights",
                    "Design/Format",
                ],
                "Default Weight": [35, 25, 15, 10, 10, 5],
                "Description": [
                    "Semantic similarity to job description using embeddings",
                    "Embedding-based skill matching with must-have prioritization",
                    "Years of experience fit with date extraction",
                    "Readability metrics and length signals",
                    "Quantified achievements and impact detection",
                    "Resume structure and formatting evaluation",
                ],
            }
        )
        st.dataframe(scoring_df, use_container_width=True)
        return

    if not jd_text.strip():
        st.warning("⚠️ Please provide a job description in the sidebar")
        return

    if analyze_button or "analysis_results" in st.session_state:
        if analyze_button:
            with st.spinner(f"📄 Parsing {len(uploaded_files)} resumes..."):
                if upload_option == "ZIP Archive" and parsed_zip is not None:
                    parsed_resumes = parsed_zip
                elif upload_option == "ZIP Archive" and "zip_parsed_cache" in st.session_state:
                    parsed_resumes = st.session_state["zip_parsed_cache"]
                else:
                    parsed_resumes = []
                    for filename, content in uploaded_files:
                        result = parser.parse_file(content, filename)
                        parsed_resumes.append(result)

            with st.spinner("🧮 Scoring resumes against JD..."):
                scored_resumes = []
                for resume in parsed_resumes:
                    if resume.get("error"):
                        st.warning(
                            f"⚠️ Error parsing {resume.get('filename')}: {resume['error']}"
                        )
                        continue
                    scores = scorer.score_resume(
                        resume,
                        jd_text,
                        role_title,
                        must_have_skills if must_have_skills else None,
                        experience_range,
                    )
                    scored_resumes.append({"resume": resume, "scores": scores})

            if len(scored_resumes) >= 5:
                with st.spinner("🤖 Training quality predictor..."):
                    resumes_list = [sr["resume"] for sr in scored_resumes]
                    scores_list = [sr["scores"] for sr in scored_resumes]
                    quality_predictor.train_pseudo_labeled(resumes_list, scores_list)

            st.session_state.analysis_results = scored_resumes
            st.session_state.jd_text = jd_text
            st.session_state.role_title = role_title

        scored_resumes = st.session_state.analysis_results
        jd_for_tabs = st.session_state.get("jd_text", jd_text)
        role_for_tabs = st.session_state.get("role_title", role_title)

        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(
            [
                "📊 Overview",
                "🏆 Rankings",
                "🌍 City Insights",
                "🔧 Skills Heatmap",
                "✨ Highlights",
                "📝 English & Writing",
                "🎨 Design Analysis",
                "👤 Candidate Profiles",
            ]
        )

        with tab1:
            display_overview(scored_resumes, role_for_tabs)
        with tab2:
            display_rankings(scored_resumes, preferred_location, must_have_skills)
        with tab3:
            display_city_insights(scored_resumes)
        with tab4:
            display_skills_heatmap(scored_resumes, jd_for_tabs, feature_extractor)
        with tab5:
            display_highlights(scored_resumes)
        with tab6:
            display_english_analysis(scored_resumes)
        with tab7:
            display_design_analysis(scored_resumes)
        with tab8:
            display_candidate_profiles(scored_resumes)


if __name__ == "__main__":
    main()
