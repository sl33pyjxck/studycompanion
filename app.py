import os
import shutil
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Streamlit Page Setup - MUST BE FIRST call
st.set_page_config(
    page_title="Study Companion - Learn Smarter with AI-Powered Notes",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from frontend.ui import inject_ui_elements, render_header
from utils.helpers import ensure_directory_exists, generate_session_id
from utils.pdf_loader import extract_text_from_pdf
from utils.image_loader import extract_text_from_image
from utils.validators import validate_extracted_text
from rag.ingest import ingest_document_text, save_vector_store
from config.settings import get_api_key, has_system_api_key, sanitize_html
from rag.generator import (
    generate_flashcards,
    generate_mcqs,
    generate_short_answers,
    generate_summary
)
from auth.database import init_db
from auth.auth_ui import render_login_page
from admin.admin_ui import render_admin_dashboard

# Project paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
ensure_directory_exists(UPLOADS_DIR)

# Load environment variables from .env file (if present)
load_dotenv()

# Inject premium design CSS and floating educational animations
inject_ui_elements()

# Initialize session states
if "session_id" not in st.session_state:
    st.session_state["session_id"] = generate_session_id()
if "vector_store" not in st.session_state:
    st.session_state["vector_store"] = None
if "uploaded_files_log" not in st.session_state:
    st.session_state["uploaded_files_log"] = []
if "extracted_text" not in st.session_state:
    st.session_state["extracted_text"] = ""
if "generation_results" not in st.session_state:
    st.session_state["generation_results"] = {}
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user" not in st.session_state:
    st.session_state["user"] = None
if "admin_mode" not in st.session_state:
    st.session_state["admin_mode"] = False
if "user_api_key" not in st.session_state:
    st.session_state["user_api_key"] = None
if "api_key_valid" not in st.session_state:
    st.session_state["api_key_valid"] = False

# Initialize authentication database
init_db()

# Authentication gate
if not st.session_state["authenticated"]:
    render_login_page()
    st.stop()

# Render Landing Header (only for authenticated users)
render_header()

# API key check: system key > user-provided key
if not has_system_api_key() and not st.session_state["user_api_key"]:
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            "<div class='study-card'><h3 style='margin-top:0;'>🔑 Enter Your Groq API Key</h3>"
            "<p style='color: #94a3b8;'>No API key is configured on this server. "
            "Enter your own Groq API key to use the app. "
            "Get one free at <code>console.groq.com/keys</code>.</p>",
            unsafe_allow_html=True
        )
        with st.form("user_api_key_form"):
            user_key = st.text_input(
                "Groq API Key",
                type="password",
                placeholder="gsk_..."
            )
            if st.form_submit_button("Set API Key", width='stretch'):
                if user_key and user_key.startswith("gsk_"):
                    st.session_state["user_api_key"] = user_key
                    st.session_state["api_key_valid"] = True
                    st.rerun()
                else:
                    st.error("Invalid API key format. It should start with 'gsk_'.")
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

if has_system_api_key():
    st.session_state["api_key_valid"] = True

# Sidebar configurations
with st.sidebar:
    user = st.session_state["user"]
    st.markdown(f"**👤 {user['username']}** &nbsp;&nbsp; [`{user['email']}`]")
    if user.get("is_admin"):
        if st.button("🛠️ Admin Dashboard", width='stretch', key="admin_btn"):
            st.session_state["admin_mode"] = True
            st.rerun()
    if st.button("📚 Study Companion", width='stretch', key="home_btn"):
        st.session_state["admin_mode"] = False
        st.rerun()
    if st.button("🚪 Logout", key="logout_btn"):
        for key in ["authenticated", "user", "session_id", "vector_store", "uploaded_files_log", "extracted_text", "generation_results", "admin_mode", "active_tab", "user_api_key", "api_key_valid"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    st.markdown("---")
    st.markdown("### ⚙️ Study Settings")
    difficulty = st.selectbox(
        "Select Difficulty Level",
        options=["Easy", "Medium", "Hard"],
        index=1,
        help="Controls the depth and complexity of generated study resources."
    )
    
    st.markdown("---")
    st.markdown("### 📋 Uploaded Documents")
    if st.session_state["uploaded_files_log"]:
        for f in st.session_state["uploaded_files_log"]:
            st.markdown(f"- ✅ {f}")
    else:
        st.markdown("*No active documents loaded.*")
        
    # Option to clear session index
    if st.session_state["vector_store"] is not None:
        st.markdown("---")
        if st.button("Reset Ingestion Pipeline"):
            st.session_state["vector_store"] = None
            st.session_state["uploaded_files_log"] = []
            st.session_state["extracted_text"] = ""
            st.session_state["generation_results"] = {}
            st.success("Ingestion pipeline successfully reset!")
            st.rerun()

# Admin Dashboard mode
if st.session_state["admin_mode"]:
    render_admin_dashboard()
    st.stop()

# Document Upload Section
if st.session_state["vector_store"] is None:
    st.markdown(
        """
        <div class='study-card'>
            <h3 style='margin-top:0;'>📥 Upload Study Material</h3>
            <p style='color: #94a3b8; font-size: 0.95rem;'>
                Upload your study PDFs or images (PNG, JPG, JPEG) to generate quizzes, flashcards, and summaries.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    uploaded_files = st.file_uploader(
        "Choose PDF or Image files",
        type=["pdf", "png", "jpg", "jpeg"],
        accept_multiple_files=True
    )
    
    if uploaded_files and st.session_state["api_key_valid"]:
        if st.button("Process & Generate Study Space", width='stretch'):
            accumulated_text = ""
            errors = []
            
            for file in uploaded_files:
                # Save file locally
                file_path = os.path.join(UPLOADS_DIR, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                    
                file_ext = os.path.splitext(file.name)[1].lower()
                
                # Reading and extraction
                with st.spinner(f"Reading file: {file.name}..."):
                    try:
                        if file_ext == ".pdf":
                            text = extract_text_from_pdf(file_path)
                        else:
                            text = extract_text_from_image(file_path)
                            
                        # Validate extracted content quality
                        if not validate_extracted_text(text):
                            errors.append(f"{file.name}: Uploaded content not valid. Could not extract meaningful text.")
                            # Cleanup file
                            if os.path.exists(file_path):
                                os.remove(file_path)
                            continue
                            
                        accumulated_text += text + "\n"
                        st.session_state["uploaded_files_log"].append(file.name)
                    except Exception as e:
                        errors.append(f"Error processing {file.name}: {str(e)}")
                        if os.path.exists(file_path):
                            os.remove(file_path)
            
            # Error and empty checks
            if errors:
                for error in errors:
                    st.error(error)
                st.error("Document ingestion stopped. Please upload high-quality text documents or images.")
            elif not accumulated_text.strip():
                st.error("No valid text could be processed from the uploaded files.")
            else:
                # Proceed to Vector DB creation
                with st.spinner("Creating study vectors..."):
                    try:
                        # Ingest documents
                        vector_store = ingest_document_text(
                            accumulated_text,
                            doc_id=st.session_state["session_id"]
                        )
                        # Save local index
                        save_vector_store(vector_store, folder_name=st.session_state["session_id"])
                        
                        # Store in session state
                        st.session_state["vector_store"] = vector_store
                        st.session_state["extracted_text"] = accumulated_text
                        st.success("Study vectors successfully indexed! Generating your dashboard...")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to initialize vector database: {str(e)}")

# Active Study companion Dashboard
else:
    # 4 Large Student-Friendly Cards/Buttons
    st.markdown("### 🎓 Choose a study mode below:")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            """
            <div class='study-card' style='text-align: center;'>
                <span style='font-size: 2.5rem;'>🎴</span>
                <h4>Flashcards</h4>
                <p style='color: #94a3b8; font-size: 0.85rem; height: 45px;'>Study key concepts with question-and-answer flipcards.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Generate Flashcards", key="btn_flash", width='stretch'):
            st.session_state["active_tab"] = "Flashcards"
            
    with col2:
        st.markdown(
            """
            <div class='study-card' style='text-align: center;'>
                <span style='font-size: 2.5rem;'>❓</span>
                <h4>MCQs</h4>
                <p style='color: #94a3b8; font-size: 0.85rem; height: 45px;'>Test your knowledge with multiple-choice questions.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Generate MCQs", key="btn_mcq", width='stretch'):
            st.session_state["active_tab"] = "MCQs"
            
    with col3:
        st.markdown(
            """
            <div class='study-card' style='text-align: center;'>
                <span style='font-size: 2.5rem;'>📝</span>
                <h4>Short Answers</h4>
                <p style='color: #94a3b8; font-size: 0.85rem; height: 45px;'>Practice conceptual answers using detailed study questions.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Generate Short Qs", key="btn_short", width='stretch'):
            st.session_state["active_tab"] = "Short Answers"
            
    with col4:
        st.markdown(
            """
            <div class='study-card' style='text-align: center;'>
                <span style='font-size: 2.5rem;'>📑</span>
                <h4>Summary</h4>
                <p style='color: #94a3b8; font-size: 0.85rem; height: 45px;'>Review comprehensive structured notes summarized automatically.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Generate Summary", key="btn_summary", width='stretch'):
            st.session_state["active_tab"] = "Summary"

    # Display active generation workspace
    if "active_tab" in st.session_state:
        mode = st.session_state["active_tab"]
        st.markdown(f"---")
        st.markdown(f"### ✨ Generation Mode: {mode} ({difficulty})")
        
        vector_store = st.session_state["vector_store"]
        
        # Generation Switchboard
        if mode == "Flashcards":
            cache_key = f"flash_{difficulty}"
            if cache_key not in st.session_state["generation_results"]:
                with st.spinner("Generating flashcards..."):
                    try:
                        results = generate_flashcards(vector_store, difficulty, api_key=st.session_state.get("user_api_key"))
                        st.session_state["generation_results"][cache_key] = results
                    except Exception as e:
                        st.error(f"Error during flashcard generation: {str(e)}")
                        
            if cache_key in st.session_state["generation_results"]:
                cards = st.session_state["generation_results"][cache_key]
                for idx, card in enumerate(cards):
                    with st.expander(f"🎴 Flashcard {idx+1}: {card.get('question')}"):
                        st.markdown(f"**Answer:** {card.get('answer')}")
                        
        elif mode == "MCQs":
            cache_key = f"mcq_{difficulty}"
            if cache_key not in st.session_state["generation_results"]:
                with st.spinner("Generating MCQs..."):
                    try:
                        results = generate_mcqs(vector_store, difficulty, api_key=st.session_state.get("user_api_key"))
                        st.session_state["generation_results"][cache_key] = results
                    except Exception as e:
                        st.error(f"Error during MCQ generation: {str(e)}")
                        
            if cache_key in st.session_state["generation_results"]:
                mcqs = st.session_state["generation_results"][cache_key]
                for idx, q in enumerate(mcqs):
                    st.markdown(f"**Q{idx+1}. {q.get('question')}**")
                    options = q.get('options', [])
                    
                    # Display options as radio select
                    ans = st.radio(
                        "Choose option:",
                        options=options,
                        key=f"mcq_ans_{idx}_{difficulty}",
                        index=None
                    )
                    
                    if ans:
                        if ans == q.get('correct_answer'):
                            st.success("🎉 Correct Answer!")
                        else:
                            st.error(f"❌ Incorrect. Correct answer: {q.get('correct_answer')}")
                    st.markdown("---")
                    
        elif mode == "Short Answers":
            cache_key = f"short_{difficulty}"
            if cache_key not in st.session_state["generation_results"]:
                with st.spinner("Generating short answer questions..."):
                    try:
                        results = generate_short_answers(vector_store, difficulty, api_key=st.session_state.get("user_api_key"))
                        st.session_state["generation_results"][cache_key] = results
                    except Exception as e:
                        st.error(f"Error during short answer generation: {str(e)}")
                        
            if cache_key in st.session_state["generation_results"]:
                questions = st.session_state["generation_results"][cache_key]
                for idx, q in enumerate(questions):
                    st.markdown(f"**Q{idx+1}: {q.get('question')}**")
                    user_ans = st.text_area("Your response:", key=f"user_ans_{idx}_{difficulty}")
                    if st.button("Reveal Model Answer", key=f"reveal_{idx}_{difficulty}"):
                        st.info(f"**Model Answer:** {q.get('ideal_answer')}")
                    st.markdown("---")
                    
        elif mode == "Summary":
            cache_key = f"summary_{difficulty}"
            if cache_key not in st.session_state["generation_results"]:
                with st.spinner("Summarizing notes..."):
                    try:
                        results = generate_summary(vector_store, difficulty, api_key=st.session_state.get("user_api_key"))
                        st.session_state["generation_results"][cache_key] = results
                    except Exception as e:
                        st.error(f"Error during summary generation: {str(e)}")
                        
            if cache_key in st.session_state["generation_results"]:
                summary_text = st.session_state["generation_results"][cache_key]
                st.markdown(
                    f"<div class='study-card'>{sanitize_html(summary_text)}</div>",
                    unsafe_allow_html=True
                )
