import streamlit as st
import pandas as pd
import time
import os
from utils import extract_text_from_pdf, send_email_with_attachment
from agents import configure_gemini, parse_resume, generate_cover_letter, generate_interview_questions, discover_jobs

# 1. Page Configuration
st.set_page_config(page_title="TOPS AI Job Agent", layout="wide", page_icon="🌊")

# 2. Inject CSS
def local_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except Exception:
        pass

local_css("style.css")

# 3. Session State Initialization
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'jobs_identified' not in st.session_state:
    st.session_state.jobs_identified = 0
if 'successful_dispatches' not in st.session_state:
    st.session_state.successful_dispatches = 0
if 'api_fallbacks' not in st.session_state:
    st.session_state.api_fallbacks = 0

# 4. Header
st.markdown("""
<div style="text-align: center; margin-bottom: 2rem;">
    <h1 style='color: #1a237e; font-weight: 800; margin-bottom: 0.5rem;'>🌊 TOPS Agentic Ecosystem</h1>
    <p style='color: #455a64; font-size: 1.2rem; font-weight: 400;'>Autonomous Resume Parsing, Job Discovery & Cover Letter Dispatch</p>
</div>
""", unsafe_allow_html=True)

# 5. Live Analytics Suite Container
metric_container = st.empty()

def render_metrics():
    with metric_container.container():
        st.markdown("<h3 style='margin-bottom: 1rem; color: #0b1a5e;'>Live Operations Analytics</h3>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        col1.metric("🔍 Jobs Identified", st.session_state.jobs_identified)
        col2.metric("🚀 Successful Dispatches", st.session_state.successful_dispatches)
        col3.metric("⚠️ Fallbacks/Skips", st.session_state.api_fallbacks)
        st.markdown("<br/>", unsafe_allow_html=True)

render_metrics()

# 6. Sidebar & Security
st.sidebar.header("Configuration")

# Secret-First Approach
api_key = ''
try:
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

if not api_key:
    api_key = st.sidebar.text_input("Gemini API Key", type="password")

if api_key:
    configure_gemini(api_key)

sender_email = st.sidebar.text_input("Sender Email")
app_password = st.sidebar.text_input("Email App Password", type="password")

st.sidebar.markdown("---")
st.sidebar.subheader("Manual Overrides")
manual_role_input = st.sidebar.text_input("Force Job Role (Optional)")
preferred_location = st.sidebar.text_input("Preferred Location", value="Remote")

# Layout for Workflow and Logs
col_main, col_logs = st.columns([2, 1])

with col_main:
    # 7. Main Workflow
    st.markdown("<h3 style='color: #0b1a5e;'>📄 Upload Candidate Resume</h3>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf", label_visibility="collapsed")
    st.markdown("<br/>", unsafe_allow_html=True)
    start_btn = st.button("🚀 Start Agentic Workflow", use_container_width=True)
    content_area = st.empty()

with col_logs:
    # 8. Execution Logs Window
    st.markdown("<h3 style='color: #0b1a5e;'>⚡ Execution Terminal</h3>", unsafe_allow_html=True)
    log_container_placeholder = st.empty()

def render_logs():
    log_html = "<div class='glass-container execution-log'><ul>"
    # Display newest logs at the bottom by iterating normally, 
    # but we reverse to show newest on top.
    for log in reversed(st.session_state.logs):
        log_html += f"<li>{log}</li>"
    log_html += "</ul></div>"
    log_container_placeholder.markdown(log_html, unsafe_allow_html=True)

def add_log(message):
    st.session_state.logs.append(f"[{time.strftime('%H:%M:%S')}] {message}")
    render_logs()
    
render_logs()

if start_btn:
    if not api_key or not sender_email or not app_password:
        st.error("Please provide Gemini API Key, Sender Email, and App Password.")
    elif not uploaded_file:
        st.error("Please upload a PDF resume.")
    else:
        st.session_state.logs = []
        st.session_state.jobs_identified = 0
        st.session_state.successful_dispatches = 0
        st.session_state.api_fallbacks = 0
        render_metrics()
        
        # Step 1: Intelligent Parsing
        with content_area.container():
            with st.spinner("Processing Resume..."):
                add_log("Extracting text from PDF...")
                uploaded_file.seek(0)
                resume_text = extract_text_from_pdf(uploaded_file)
                pdf_bytes = uploaded_file.getvalue()
                pdf_filename = uploaded_file.name
                
                add_log("Parsing resume via Gemini...")
                try:
                    parsed_data = parse_resume(resume_text)
                    if manual_role_input:
                        parsed_data['role'] = manual_role_input
                        add_log(f"Role overridden by user: {manual_role_input}")
                    
                    add_log(f"Identified Role: {parsed_data.get('role', 'Unknown')}")
                except Exception as e:
                    add_log(f"Error parsing resume: {str(e)}")
                    st.session_state.api_fallbacks += 1
                    render_metrics()
                    st.stop()

            # Step 2: Simulated Discovery
            with st.spinner("Discovering Opportunities..."):
                add_log("Simulating job discovery...")
                jobs = discover_jobs(parsed_data.get('role', 'Software Engineer'), preferred_location)
                st.session_state.jobs_identified = len(jobs)
                render_metrics()
                add_log(f"Found {len(jobs)} matched jobs in {preferred_location}.")
                
            # Step 3: The Dispatch Loop
            applied_roles = []
            for index, job in enumerate(jobs):
                company = job['company']
                title = job['title']
                email = job['email']
                applied_roles.append(title)
                
                add_log(f"({index+1}/{len(jobs)}) Generating cover letter for {title} at {company}...")
                
                try:
                    cover_letter = generate_cover_letter(parsed_data, company, title)
                except Exception as e:
                    add_log(f"API Error during cover letter gen: {str(e)}. Using fallback.")
                    st.session_state.api_fallbacks += 1
                    render_metrics()
                    cover_letter = f"Dear Hiring Manager,\n\nI am applying for the {title} position at {company}. With my background in {parsed_data.get('skills', 'software development')}, I am confident I can bring value to your team.\n\nBest regards,\nCandidate"
                    
                add_log(f"({index+1}/{len(jobs)}) Dispatching email to {company}...")
                
                # Send Email
                success, message = send_email_with_attachment(
                    sender_email=sender_email,
                    app_password=app_password,
                    recipient_email=email,
                    subject=f"Application for {title} - {parsed_data.get('role', 'Candidate')}",
                    body=cover_letter,
                    pdf_byte_content=pdf_bytes,
                    filename=pdf_filename
                )
                
                if success:
                    st.session_state.successful_dispatches += 1
                    add_log(f"({index+1}/{len(jobs)}) Successfully dispatched to {company}.")
                else:
                    add_log(f"({index+1}/{len(jobs)}) Failed to dispatch: {message}")
                    if "Authentication Error" in message:
                        st.error("SMTP Authentication Error: Please check your App Password.")
                        break
                
                render_metrics()
                
                if index < len(jobs) - 1:
                    add_log(f"Rate Limiting: Sleeping for 20 seconds...")
                    sleep_bar = st.progress(0)
                    for i in range(20):
                        time.sleep(1)
                        sleep_bar.progress((i + 1) * 5)
                    sleep_bar.empty()

            # Step 4: Post-Process Value
            with st.spinner("Generating Interview Questions..."):
                add_log("Generating tailored interview preparation questions...")
                try:
                    questions = generate_interview_questions(applied_roles)
                    add_log("Interview questions generated successfully.")
                except Exception as e:
                    add_log(f"Failed to generate questions: {str(e)}")
                    st.session_state.api_fallbacks += 1
                    render_metrics()
                    questions = "Error generating questions. Please try again later."
                
                st.success("Workflow Complete!")
                st.markdown("### Tailored Interview Preparation")
                st.markdown(questions)
