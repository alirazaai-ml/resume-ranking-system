"""
Resume Screening Dashboard - Streamlit Web Application.

Main entry point for the resume screening system with modern UI.
"""

import sys
from pathlib import Path
import base64
import tempfile

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from datetime import datetime
import pandas as pd
import logging

from src.model import ResumeScraper
from src.parser import ResumeParser
from src.visualization import VisualizationEngine
from src.config import (
    DEFAULT_RESUME_FOLDER,
    DEFAULT_JOB_DESCRIPTION_FOLDER,
    OUTPUT_DIR,
    PAGE_TITLE,
    PAGE_ICON,
    LAYOUT,
    DEFAULT_TOP_K,
    MAX_TOP_K,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    ACCENT_COLOR,
    SUCCESS_COLOR,
    WARNING_COLOR,
    ERROR_COLOR,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state="expanded",
)

# Custom CSS for professional styling
custom_css = f"""
<style>
    :root {{
        --primary-color: {PRIMARY_COLOR};
        --secondary-color: {SECONDARY_COLOR};
        --accent-color: {ACCENT_COLOR};
        --success-color: {SUCCESS_COLOR};
        --warning-color: {WARNING_COLOR};
        --error-color: {ERROR_COLOR};
    }}
    
    [data-testid="stMetricValue"] {{
        font-size: 2rem;
        color: {ACCENT_COLOR};
        font-weight: bold;
    }}
    
    .stTabs [data-baseweb="tab-list"] button {{
        color: {SECONDARY_COLOR};
    }}
    
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {{
        color: {ACCENT_COLOR};
        border-bottom: 3px solid {ACCENT_COLOR};
    }}
    
    .css-1d391kg {{
        padding: 1.5rem;
    }}
    
    .css-eczf16h1 {{
        background-color: #f8fafc;
    }}
    
    [data-testid="stDataFrame"] {{
        font-size: 0.9rem;
    }}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ============================================================================
# INITIALIZATION
# ============================================================================

@st.cache_resource
def initialize_scraper():
    """Initialize the resume scraper."""
    return ResumeScraper()

scraper = initialize_scraper()

# Session state initialization
if "screening_done" not in st.session_state:
    st.session_state.screening_done = False
if "results" not in st.session_state:
    st.session_state.results = None
if "mode" not in st.session_state:
    st.session_state.mode = "preset"

# ============================================================================
# HEADER
# ============================================================================

st.markdown("""
<div style='text-align: center; margin-bottom: 2rem;'>
    <h1 style='color: #0f2d5c; font-size: 2.5rem; margin-bottom: 0.5rem;'>
        📄 Resume Screening System
    </h1>
    <p style='color: #64748b; font-size: 1.1rem; margin: 0;'>
        AI-Powered Candidate Matching & Ranking
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# SIDEBAR CONFIGURATION
# ============================================================================

with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    # Mode selection
    st.markdown("### Selection Mode")
    mode = st.radio(
        "Choose screening mode:",
        ["Preset Screening", "Custom Upload"],
        key="mode_selection",
        help="Preset: Uses resumes from project folder\nCustom: Upload your own files"
    )
    
    st.divider()
    
    # Top K selection
    st.markdown("### Results Settings")
    top_k = st.slider(
        "Number of top results to display:",
        min_value=1,
        max_value=MAX_TOP_K,
        value=DEFAULT_TOP_K,
        step=1,
        help="How many top candidates to show in results"
    )
    
    st.divider()
    
    # Scoring settings
    st.markdown("### Scoring")
    min_score = st.slider(
        "Minimum score threshold:",
        min_value=0.0,
        max_value=1.0,
        value=0.1,
        step=0.05,
        help="Resumes below this score will be filtered out"
    )
    
    st.divider()
    
    # Display options
    st.markdown("### Display Options")
    show_statistics = st.checkbox("Show Statistics", value=True)
    show_distribution = st.checkbox("Show Score Distribution", value=True)
    show_trend = st.checkbox("Show Score Trend", value=True)
    show_snippets = st.checkbox("Show Text Snippets", value=True)
    
    st.divider()
    
    # Info section
    st.markdown("### 📊 Status")
    if st.session_state.screening_done:
        st.success("✅ Screening completed!")
        if st.session_state.results:
            st.info(f"📁 {len(st.session_state.results['rankings'])} candidates processed")
    else:
        st.info("⏳ Waiting for screening to start...")

# ============================================================================
# MAIN CONTENT - MODE SELECTION
# ============================================================================

if mode == "Preset Screening":
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1d5fa8 0%, #2c7be5 100%); 
                padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 2rem;'>
        <h3 style='color: white; margin: 0;'>🚀 Preset Screening</h3>
        <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>
            Automatically screen existing resumes in the project
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📂 Resumes Folder")
        resume_count = len(list(DEFAULT_RESUME_FOLDER.glob("*")))
        st.metric("Available Resumes", resume_count)
    
    with col2:
        st.markdown("#### 📋 Job Description")
        job_files = list(DEFAULT_JOB_DESCRIPTION_FOLDER.glob("*"))
        st.metric("Job Files Found", len(job_files))
    
    st.divider()
    
    # Start screening button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        start_button = st.button(
            "🎯 Start Screening",
            use_container_width=True,
            type="primary",
            help="Begin screening with preset data"
        )
    
    with col2:
        refresh_button = st.button(
            "🔄 Refresh",
            use_container_width=True,
            help="Reload files from folders"
        )
    
    if start_button or refresh_button:
        with st.spinner("Loading resumes and job description..."):
            try:
                # Load resumes
                if not scraper.load_resumes_from_folder(DEFAULT_RESUME_FOLDER):
                    st.error("❌ Failed to load resumes. Please check the resumes folder.")
                    st.stop()
                
                # Load job description
                job_files = list(DEFAULT_JOB_DESCRIPTION_FOLDER.glob("*"))
                if not job_files:
                    st.error("❌ No job description found. Please add a job description file.")
                    st.stop()
                
                # Try to load the first job description
                if not scraper.load_job_description_from_file(job_files[0]):
                    st.error("❌ Failed to load job description.")
                    st.stop()
                
                # Perform screening
                with st.spinner("Performing screening and ranking..."):
                    if scraper.screen_resumes(top_k=top_k, min_score=min_score):
                        st.session_state.screening_done = True
                        
                        # Get detailed results
                        detailed_results = {}
                        for rank, resume_name, score in scraper.rankings:
                            detailed_results[resume_name] = scraper.get_detailed_result(
                                resume_name,
                                top_keywords=15
                            )
                        
                        # Export to CSV
                        csv_path = VisualizationEngine.export_to_csv(
                            scraper.rankings,
                            detailed_results
                        )
                        
                        st.session_state.results = {
                            "rankings": scraper.rankings,
                            "detailed": detailed_results,
                            "statistics": scraper.get_statistics(),
                            "csv_path": csv_path,
                        }
                        
                        st.success("✅ Screening completed successfully!")
                    else:
                        st.error("❌ Screening failed. Please try again.")
            
            except Exception as e:
                logger.error(f"Error during screening: {str(e)}")
                st.error(f"❌ An error occurred: {str(e)}")


elif mode == "Custom Upload":
    st.markdown("""
    <div style='background: linear-gradient(135deg, #2c7be5 0%, #5a8fd1 100%); 
                padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 2rem;'>
        <h3 style='color: white; margin: 0;'>📤 Custom Upload</h3>
        <p style='color: rgba(255,255,255,0.9); margin: 0.5rem 0 0 0;'>
            Upload your own resumes and job description
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📄 Upload Resumes")
        uploaded_resumes = st.file_uploader(
            "Choose resume files (PDF, DOCX, TXT)",
            type=["pdf", "docx", "txt", "doc"],
            accept_multiple_files=True,
            help="Select one or more resume files"
        )
    
    with col2:
        st.markdown("#### 💼 Job Description")
        job_input_mode = st.radio(
            "Job description input:",
            ["Upload File", "Paste Text"],
            horizontal=True,
            help="Provide job description via file or text"
        )
    
    job_text = None
    
    if job_input_mode == "Upload File":
        uploaded_job = st.file_uploader(
            "Choose job description file",
            type=["pdf", "docx", "txt", "doc"],
            help="Upload job description file"
        )
        if uploaded_job:
            try:
                job_bytes = uploaded_job.getvalue()
                job_text = ResumeParser.extract_text_from_bytes(job_bytes, uploaded_job.name)

                if uploaded_job.type == "application/pdf":
                    pdf_base64 = base64.b64encode(job_bytes).decode("utf-8")
                    st.markdown(
                        f"<iframe src='data:application/pdf;base64,{pdf_base64}' width='100%' height='350px' style='border:1px solid #dbe4f0; border-radius:8px;'></iframe>",
                        unsafe_allow_html=True,
                    )
            except Exception as e:
                st.error(f"Error reading job file: {str(e)}")
    else:
        job_text = st.text_area(
            "Paste job description",
            height=150,
            placeholder="Enter job description here...",
            help="Paste the job description text directly"
        )
    
    st.divider()
    
    # Start screening button
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        start_upload = st.button(
            "🎯 Start Screening",
            use_container_width=True,
            type="primary",
            help="Begin screening with uploaded files"
        )
    
    if start_upload:
        # Validate inputs
        if not uploaded_resumes:
            st.error("❌ Please upload at least one resume.")
            st.stop()
        
        if not job_text or len(job_text.strip()) < 50:
            st.error("❌ Please provide a job description (at least 50 characters).")
            st.stop()
        
        with st.spinner("Processing uploaded files..."):
            try:
                # Parse uploaded resumes
                resumes_dict = {}
                parser = ResumeParser()
                
                for resume_file in uploaded_resumes:
                    file_bytes = resume_file.getvalue()
                    text = parser.extract_text_from_bytes(file_bytes, resume_file.name)

                    if text:
                        resumes_dict[resume_file.name] = text

                    if resume_file.type == "application/pdf":
                        preview_base64 = base64.b64encode(file_bytes).decode("utf-8")
                        with st.expander(f"Preview: {resume_file.name}"):
                            st.markdown(
                                f"<iframe src='data:application/pdf;base64,{preview_base64}' width='100%' height='350px' style='border:1px solid #dbe4f0; border-radius:8px;'></iframe>",
                                unsafe_allow_html=True,
                            )
                
                if not resumes_dict:
                    st.error("❌ Failed to extract text from resumes.")
                    st.stop()
                
                # Load into scraper
                scraper.reset()
                scraper.load_resumes_from_dict(resumes_dict)
                scraper.load_job_description_from_text(job_text)
                
                # Perform screening
                with st.spinner("Performing screening and ranking..."):
                    if scraper.screen_resumes(top_k=top_k, min_score=min_score):
                        st.session_state.screening_done = True
                        
                        # Get detailed results
                        detailed_results = {}
                        for rank, resume_name, score in scraper.rankings:
                            detailed_results[resume_name] = scraper.get_detailed_result(
                                resume_name,
                                top_keywords=15
                            )
                        
                        # Export to CSV
                        csv_path = VisualizationEngine.export_to_csv(
                            scraper.rankings,
                            detailed_results
                        )
                        
                        st.session_state.results = {
                            "rankings": scraper.rankings,
                            "detailed": detailed_results,
                            "statistics": scraper.get_statistics(),
                            "csv_path": csv_path,
                        }
                        
                        st.success("✅ Screening completed successfully!")
                    else:
                        st.error("❌ Screening failed.")
            
            except Exception as e:
                logger.error(f"Error during upload screening: {str(e)}")
                st.error(f"❌ An error occurred: {str(e)}")

# ============================================================================
# RESULTS SECTION
# ============================================================================

if st.session_state.screening_done and st.session_state.results:
    results = st.session_state.results
    rankings = results["rankings"]
    detailed = results["detailed"]
    statistics = results["statistics"]
    csv_path = results["csv_path"]
    
    st.divider()
    
    # Statistics Summary
    if show_statistics and statistics:
        st.markdown("## 📊 Summary Statistics")
        
        stats_summary = VisualizationEngine.create_statistics_summary(statistics)
        
        cols = st.columns(len(stats_summary))
        for idx, (label, value) in enumerate(stats_summary.items()):
            with cols[idx]:
                st.metric(label, value)
    
    st.divider()
    
    # Results Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Rankings",
        "📊 Visualizations",
        "🔍 Details",
        "💾 Export"
    ])
    
    # TAB 1: Rankings
    with tab1:
        st.markdown("### Top Candidates")
        
        # Create display table
        table_data = VisualizationEngine.format_result_table(rankings[:top_k], detailed)
        
        # Display with custom formatting
        display_df = pd.DataFrame(table_data)
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn("Rank", width=50),
                "Resume": st.column_config.TextColumn("Resume", width=200),
                "Score (%)": st.column_config.TextColumn("Score", width=100),
                "Keywords": st.column_config.TextColumn("Top Keywords", width=250),
                "Count": st.column_config.NumberColumn("Keyword Count", width=100),
                "Snippet": st.column_config.TextColumn("Text Preview", width=300),
            }
        )
    
    # TAB 2: Visualizations
    with tab2:
        viz_col1, viz_col2 = st.columns(2)
        
        if show_distribution:
            with viz_col1:
                st.markdown("### Score Distribution")
                scores_dict = {name: score for _, name, score in rankings}
                fig = VisualizationEngine.create_score_distribution_chart(scores_dict, bins=10)
                st.plotly_chart(fig, use_container_width=True)
        
        if show_trend:
            with viz_col2:
                st.markdown("### Score Trend")
                fig = VisualizationEngine.create_score_trend_chart(rankings)
                st.plotly_chart(fig, use_container_width=True)
        
        # Top candidates bar chart
        st.markdown("### Top Candidates Comparison")
        fig = VisualizationEngine.create_top_candidates_chart(rankings, top_k=min(10, len(rankings)))
        st.plotly_chart(fig, use_container_width=True)
    
    # TAB 3: Details
    with tab3:
        st.markdown("### Detailed Candidate Analysis")
        
        # Select resume to view details
        resume_names = [name for _, name, _ in rankings[:top_k]]
        selected_resume = st.selectbox(
            "Select a resume to view details:",
            resume_names,
            help="Choose a resume to see detailed matching information"
        )
        
        if selected_resume:
            detail = detailed[selected_resume]
            
            # Display detailed info
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Rank", detail.get("rank", "N/A"))
            with col2:
                st.metric("Score", detail.get("score_percentage", "N/A"))
            with col3:
                st.metric("Keywords Matched", detail.get("matched_count", 0))
            
            st.divider()
            
            # Matched keywords
            st.markdown("#### 🎯 Matched Keywords & Frequency")
            if detail.get("matched_keywords"):
                keyword_df = pd.DataFrame(
                    [{"Keyword": k, "Count": v} for k, v in detail["matched_keywords"].items()],
                    columns=["Keyword", "Count"]
                ).sort_values("Count", ascending=False)
                st.dataframe(keyword_df, use_container_width=True, hide_index=True)
            else:
                st.info("No matching keywords found.")
            
            # Contributing features
            st.markdown("#### 💡 Top Contributing Features")
            if detail.get("contributing_features"):
                features_df = pd.DataFrame(
                    [{"Feature": f, "Score": f"{s:.4f}"} for f, s in detail["contributing_features"]],
                    columns=["Feature", "Score"]
                )
                st.dataframe(features_df, use_container_width=True, hide_index=True)
            
            # Text snippets
            if show_snippets and detail.get("snippets"):
                st.markdown("#### 📝 Text Snippets")
                for i, snippet in enumerate(detail["snippets"][:3], 1):
                    st.info(f"**Snippet {i}:**\n\n{snippet}")
            
            # Full resume preview
            with st.expander("📄 Full Resume Preview"):
                preview = VisualizationEngine.get_resume_preview(
                    detail.get("raw_text", ""),
                    max_length=1000
                )
                st.text_area(
                    "Resume Content:",
                    value=preview,
                    height=300,
                    disabled=True
                )
    
    # TAB 4: Export
    with tab4:
        st.markdown("### Export Results")
        
        if csv_path and csv_path.exists():
            with open(csv_path, "rb") as f:
                csv_data = f.read()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    label="📥 Download CSV Results",
                    data=csv_data,
                    file_name=csv_path.name,
                    mime="text/csv",
                    use_container_width=True,
                    help="Download ranking results as CSV file"
                )
            
            with col2:
                st.info(f"📁 File: {csv_path.name}\n\n💾 Saved to: outputs/")
            
            st.divider()
            
            # Display CSV preview
            st.markdown("### CSV Preview")
            df_preview = pd.read_csv(csv_path)
            st.dataframe(df_preview, use_container_width=True, hide_index=True)
        else:
            st.warning("⚠️ No CSV file generated. Please run screening again.")
    
    st.divider()
    
    # Reset button
    if st.button("🔄 Start New Screening", use_container_width=True):
        st.session_state.screening_done = False
        st.session_state.results = None
        scraper.reset()
        st.rerun()

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #64748b; font-size: 0.9rem; margin-top: 2rem;'>
    <p>Resume Screening System v1.0 | Powered by Streamlit & Machine Learning</p>
    <p>© 2024 AI Project</p>
</div>
""", unsafe_allow_html=True)
