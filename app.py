import os
import json
import io
from datetime import datetime
import streamlit as st
from PIL import Image, ImageDraw
import ai

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Smart Classroom AI Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM GLASSMORPHISM & HIGH CONTRAST CSS STYLING ---
st.markdown("""
<style>
    /* Dark Theme Core Styling */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }

    /* HIGH CONTRAST INPUT & DROPDOWN READABILITY FIX */
    .stTextInput input, 
    .stTextArea textarea, 
    .stSelectbox select,
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > input {
        background-color: #FFFFFF !important;
        color: #111111 !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
        border: 2px solid #6366f1 !important;
        font-size: 1rem !important;
    }

    /* Popover/Dropdown Menu Items Readability */
    div[data-baseweb="popover"] div,
    div[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] {
        background-color: #FFFFFF !important;
        color: #111111 !important;
        font-weight: 600 !important;
    }

    /* Placeholder text visibility */
    .stTextArea textarea::placeholder,
    .stTextInput input::placeholder {
        color: #64748b !important;
        font-weight: 500 !important;
    }

    /* Label formatting for high contrast readability */
    .stTextInput label, .stTextArea label, .stSelectbox label, .stFileUploader label, .stAudioInput label {
        color: #f8fafc !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        margin-bottom: 4px !important;
    }

    /* Glassmorphism Card Style (14px rounded corners) */
    .glass-card {
        background: rgba(30, 41, 59, 0.75);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 14px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Demo Credentials Banner Box */
    .demo-credentials-box {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(168, 85, 247, 0.2) 100%);
        border: 2px dashed #818cf8;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 20px;
        text-align: center;
    }

    /* Broadcast & Timetable Card Styling */
    .broadcast-card {
        background: linear-gradient(135deg, rgba(236, 72, 153, 0.2) 0%, rgba(168, 85, 247, 0.2) 100%);
        border-left: 6px solid #ec4899;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
    }

    .timetable-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 10px;
    }

    /* Gradient Headers */
    .gradient-header {
        background: linear-gradient(90deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.2rem;
        margin-bottom: 0.5rem;
    }

    .sub-gradient-header {
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        font-size: 1.4rem;
    }

    /* Status Badges */
    .badge-live {
        background-color: rgba(239, 68, 68, 0.25);
        color: #fca5a5;
        border: 1px solid #ef4444;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }

    .badge-upcoming {
        background-color: rgba(245, 158, 11, 0.25);
        color: #fcd34d;
        border: 1px solid #f59e0b;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }

    .badge-completed {
        background-color: rgba(16, 185, 129, 0.25);
        color: #6ee7b7;
        border: 1px solid #10b981;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }

    .timestamp-chip {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        color: #ffffff;
        padding: 4px 10px;
        border-radius: 8px;
        font-family: monospace;
        font-weight: bold;
        font-size: 0.9rem;
    }

    .doubt-card {
        background: rgba(15, 23, 42, 0.6);
        border-left: 4px solid #a855f7;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
    }

    .reply-card {
        background: rgba(16, 185, 129, 0.15);
        border-left: 4px solid #10b981;
        border-radius: 8px;
        padding: 14px;
        margin-top: 10px;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
</style>
""", unsafe_allow_html=True)


# --- INITIALIZE SESSION STATE ---
def init_session_state():
    if "users" not in st.session_state:
        st.session_state["users"] = {
            "teacher": {"password": "123", "role": "Teacher", "name": "Prof. Alan Turing"},
            "student": {"password": "123", "role": "Student", "name": "Alex Student"}
        }

    if "authenticated_user" not in st.session_state:
        st.session_state["authenticated_user"] = None
    if "user_role" not in st.session_state:
        st.session_state["user_role"] = None
    if "user_name" not in st.session_state:
        st.session_state["user_name"] = None

    # Lecture Timetable State
    if "timetable" not in st.session_state:
        st.session_state["timetable"] = [
            {"id": 1, "subject": "Physics 101: Classical Mechanics", "start": "09:00 AM", "end": "10:00 AM", "duration": "60 mins", "status": "🔴 LIVE NOW"},
            {"id": 2, "subject": "Mathematics: Calculus & Derivatives", "start": "10:30 AM", "end": "11:30 AM", "duration": "60 mins", "status": "⏳ UPCOMING"},
            {"id": 3, "subject": "Computer Science: Data Structures", "start": "01:00 PM", "end": "02:15 PM", "duration": "75 mins", "status": "⏳ UPCOMING"}
        ]

    # Shared Classroom Media Gallery State
    if "media_gallery" not in st.session_state:
        st.session_state["media_gallery"] = []
    if "lecture_data" not in st.session_state:
        st.session_state["lecture_data"] = None
    if "board_data" not in st.session_state:
        st.session_state["board_data"] = None

    if "doubts" not in st.session_state:
        st.session_state["doubts"] = []
    if "published_quizzes" not in st.session_state:
        st.session_state["published_quizzes"] = []
    if "broadcasts" not in st.session_state:
        st.session_state["broadcasts"] = []
    if "tutor_chat" not in st.session_state:
        st.session_state["tutor_chat"] = []
    if "student_lang" not in st.session_state:
        st.session_state["student_lang"] = "Hindi"
    if "student_translated_cache" not in st.session_state:
        st.session_state["student_translated_cache"] = {}

init_session_state()


# --- HELPER TO GET GROQ CLIENT ---
def get_client(sidebar_api_key=""):
    key = sidebar_api_key.strip() or os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        st.error("🔑 Groq API Key missing! Please set GROQ_API_KEY in your .env file or enter it in the sidebar.")
        st.stop()
    return ai.get_groq_client(key)


# --- SAMPLE WHITEBOARD GENERATOR ---
def create_sample_whiteboard():
    img = Image.new("RGB", (900, 500), color=(245, 247, 250))
    draw = ImageDraw.Draw(img)
    for y in range(0, 500, 40):
        draw.line([(0, y), (900, y)], fill=(225, 232, 240), width=1)
    for x in range(0, 900, 40):
        draw.line([(x, 0), (x, 500)], fill=(225, 232, 240), width=1)
    
    draw.text((40, 40), "Class: Physics 101 - Newton's Laws & Energy", fill=(15, 23, 42))
    draw.text((40, 100), "1. Force Equation: F = m * a", fill=(30, 58, 138))
    draw.text((40, 160), "2. Kinetic Energy: K = (1/2) * m * v^2", fill=(124, 45, 18))
    draw.text((40, 220), "3. Work Done Integral: W = integral(F dx)", fill=(15, 118, 110))
    draw.text((40, 290), "Einstein Mass-Energy Equivalence: E = m * c^2", fill=(157, 23, 77))
    draw.text((40, 360), "Key Note: Mass is in kg, acceleration is in m/s^2.", fill=(30, 41, 59))
    return img


# ==========================================
# AUTHENTICATION SYSTEM (LOGIN / SIGNUP)
# ==========================================
def render_auth_page():
    st.markdown("<h1 class='gradient-header' style='text-align: center;'>🎓 Smart Classroom AI Assistant</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #cbd5e1; font-size: 1.15rem; font-weight: 500;'>Full Text & Voice Dual Translation • Interactive Timetable • Media Multi-Feed</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2.2, 1])
    with col2:
        st.markdown("""
        <div class='demo-credentials-box'>
            <h4 style='margin:0; color:#cbd5e1;'>⚡ Predefined Hackathon Demo Credentials</h4>
            <p style='margin:6px 0 0 0; color:#f8fafc; font-size:1.05rem;'>
                <b>👨‍🏫 Teacher Role:</b> Username: <code style='color:#a5b4fc; background:rgba(0,0,0,0.4); padding:2px 6px; border-radius:4px;'>teacher</code> | Password: <code style='color:#a5b4fc; background:rgba(0,0,0,0.4); padding:2px 6px; border-radius:4px;'>123</code><br>
                <b>🎓 Student Role:</b> Username: <code style='color:#6ee7b7; background:rgba(0,0,0,0.4); padding:2px 6px; border-radius:4px;'>student</code> | Password: <code style='color:#6ee7b7; background:rgba(0,0,0,0.4); padding:2px 6px; border-radius:4px;'>123</code>
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        tab_login, tab_signup = st.tabs(["🔒 Account Login", "✨ Register New Account"])

        with tab_login:
            st.subheader("Login to Smart Classroom")
            login_username = st.text_input("Username", key="login_user", placeholder="Enter username (e.g. teacher or student)")
            login_password = st.text_input("Password", type="password", key="login_pass", placeholder="Enter password (e.g. 123)")
            
            if st.button("🚀 Sign In", use_container_width=True, type="primary"):
                user_db = st.session_state["users"]
                if login_username in user_db and user_db[login_username]["password"] == login_password:
                    st.session_state["authenticated_user"] = login_username
                    st.session_state["user_role"] = user_db[login_username]["role"]
                    st.session_state["user_name"] = user_db[login_username]["name"]
                    st.success(f"Logged in as {st.session_state['user_name']} ({st.session_state['user_role']})!")
                    st.rerun()
                else:
                    st.error("Invalid username or password!")

            st.markdown("---")
            st.markdown("<p style='text-align:center; font-weight:bold; color:#a5b4fc;'>⚡ Quick 1-Click Demo Login:</p>", unsafe_allow_html=True)
            pcol1, pcol2 = st.columns(2)
            if pcol1.button("👨‍🏫 Demo as Teacher", use_container_width=True):
                st.session_state["authenticated_user"] = "teacher"
                st.session_state["user_role"] = "Teacher"
                st.session_state["user_name"] = "Prof. Alan Turing"
                st.rerun()
            if pcol2.button("🎓 Demo as Student", use_container_width=True):
                st.session_state["authenticated_user"] = "student"
                st.session_state["user_role"] = "Student"
                st.session_state["user_name"] = "Alex Student"
                st.rerun()

        with tab_signup:
            st.subheader("Create a New Account")
            new_name = st.text_input("Full Name", key="signup_name")
            new_username = st.text_input("Choose Username", key="signup_user")
            new_password = st.text_input("Choose Password", type="password", key="signup_pass")
            new_role = st.selectbox("Select Role", ["Student", "Teacher"], key="signup_role")

            if st.button("✨ Create Account", use_container_width=True):
                if not new_username or not new_password or not new_name:
                    st.warning("Please fill in all fields.")
                elif new_username in st.session_state["users"]:
                    st.error("Username already exists!")
                else:
                    st.session_state["users"][new_username] = {
                        "password": new_password,
                        "role": new_role,
                        "name": new_name
                    }
                    st.session_state["authenticated_user"] = new_username
                    st.session_state["user_role"] = new_role
                    st.session_state["user_name"] = new_name
                    st.success("Account created successfully!")
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# MAIN APPLICATION CONTROLLER
# ==========================================
def main():
    if not st.session_state["authenticated_user"]:
        render_auth_page()
        return

    # --- SIDEBAR CONTROLS ---
    with st.sidebar:
        st.markdown("### 🎓 Smart Classroom Pro")
        st.markdown(f"🟢 **LIVE CLASSROOM ACTIVE**")
        st.markdown(f"**User:** {st.session_state['user_name']}")
        role_tag = "👨‍🏫 Teacher (English)" if st.session_state["user_role"] == "Teacher" else "🎓 Student Hub"
        st.markdown(f"**Role:** `{role_tag}`")
        
        st.markdown("---")
        sidebar_key = st.text_input("Groq API Key (Optional Override)", type="password", help="Leave blank if set in .env")
        
        if st.session_state["user_role"] == "Student":
            st.markdown("---")
            st.markdown("#### 🌐 Student Target Language")
            st.session_state["student_lang"] = st.selectbox(
                "Select Native Language for Dual Text & Voice",
                ["Hindi", "Bangla", "Arabic", "English"],
                index=["Hindi", "Bangla", "Arabic", "English"].index(st.session_state.get("student_lang", "Hindi"))
            )

        st.markdown("---")
        if st.button("🚪 Log Out", use_container_width=True):
            st.session_state["authenticated_user"] = None
            st.session_state["user_role"] = None
            st.session_state["user_name"] = None
            st.rerun()

    if st.session_state["user_role"] == "Teacher":
        render_teacher_dashboard(sidebar_key)
    else:
        render_student_dashboard(sidebar_key)


# ==========================================
# TEACHER DASHBOARD (STRICTLY ENGLISH)
# ==========================================
def render_teacher_dashboard(sidebar_key):
    st.markdown("<h2 class='gradient-header'>👨‍🏫 Teacher Command Center (English Only)</h2>", unsafe_allow_html=True)
    st.markdown("Upload lectures, record mic audio, scan smart boards, update lecture timetable, and broadcast pop concepts to students.")
    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎙️ 1. Live Lecture & Board Scanner",
        "📅 2. Lecture Timetable Manager",
        "📢 3. Broadcast Concept to Class",
        "💬 4. Student Doubt Inbox",
        "📝 5. Quiz Creator & Publisher"
    ])

    client = get_client(sidebar_key)

    # --- TAB 1: LIVE LECTURE & BOARD SCANNER ---
    with tab1:
        col_lec, col_board = st.columns(2)

        # Column A: Live Mic Recording & Audio Upload
        with col_lec:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='sub-gradient-header'>🎙️ Mic Recording & Transcript Upload</h3>", unsafe_allow_html=True)
            
            recorded_audio = st.audio_input("Record Live Classroom Microphone Audio:")
            uploaded_audio = st.file_uploader("Upload Audio/Video File (.mp3, .wav, .mp4)", type=["mp3", "wav", "m4a", "mp4", "webm"])

            transcript_caption = st.text_input("Teacher Caption / Note for Audio/Video:", placeholder="E.g., Physics 101 Lecture on Newton's Second Law", key="transcript_caption_input")

            transcript_input = st.text_area(
                "Or Paste / Edit Lecture Transcript (English):",
                height=130,
                placeholder="Welcome class! Today we will learn about Newton's Second Law of Motion...",
                key="teacher_transcript_input"
            )

            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("⚡ Process & Publish (English)", use_container_width=True, type="primary"):
                    text_to_process = transcript_input.strip()

                    audio_source = recorded_audio or uploaded_audio
                    if audio_source:
                        with st.spinner("Transcribing audio using Groq Whisper API..."):
                            transcribed_text = ai.transcribe_audio_file(client, audio_source)
                            if transcribed_text:
                                text_to_process = transcribed_text
                                st.info(f"Transcribed Audio: {transcribed_text[:120]}...")
                            
                            # Store in shared media gallery
                            if hasattr(audio_source, "read"):
                                audio_source.seek(0)
                                media_bytes = audio_source.read()
                                is_video = getattr(audio_source, "name", "").endswith((".mp4", ".webm"))
                                st.session_state["media_gallery"].insert(0, {
                                    "type": "video" if is_video else "audio",
                                    "content": media_bytes,
                                    "caption_en": transcript_caption.strip() or "Classroom Lecture Audio/Video Record",
                                    "time": datetime.now().strftime("%H:%M:%S")
                                })

                    if not text_to_process:
                        st.warning("Please record mic audio, upload a file, or type a transcript.")
                    else:
                        with st.spinner("Groq AI processing transcript & chapters in English..."):
                            try:
                                data = ai.process_lecture_transcript(client, text_to_process, target_language="English")
                                st.session_state["lecture_data"] = data
                                st.success("Lecture published strictly in English!")
                            except Exception as e:
                                st.error(f"Error processing lecture: {e}")

            with col_btn2:
                if st.button("📋 Load Physics Demo Preset", use_container_width=True):
                    demo_text = """Welcome to Physics 101. Today we are exploring Classical Mechanics and Newton's Laws. 
First, let us examine Newton's Second Law of Motion: Force equals mass multiplied by acceleration, or F = m * a.
Next, at timestamp 04:15, we define Kinetic Energy as K = 0.5 * m * v^2, representing work needed to accelerate a body of a given mass.
Finally, at timestamp 09:30, we touch upon Einstein's Mass-Energy Equivalence formula: E = m * c^2, showing that energy and mass are interchangeable."""
                    with st.spinner("Loading demo physics lecture..."):
                        data = ai.process_lecture_transcript(client, demo_text, target_language="English")
                        st.session_state["lecture_data"] = data
                        st.success("Sample Physics Lecture Loaded!")
                        st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

        # Column B: Whiteboard Scanner & Shared Media
        with col_board:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='sub-gradient-header'>📷 Smart Board Scanner (Vision OCR)</h3>", unsafe_allow_html=True)
            
            uploaded_img = st.file_uploader("Upload Whiteboard or Notebook Image", type=["jpg", "jpeg", "png"])
            board_caption = st.text_input("Teacher Caption / Note for Board Image:", placeholder="E.g., Whiteboard equations for Newton's 2nd Law & Energy", key="board_caption_input")
            
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                if st.button("🔍 Scan & Publish Board (English)", use_container_width=True, type="primary"):
                    if uploaded_img is None:
                        st.warning("Please upload an image first.")
                    else:
                        image_pil = Image.open(uploaded_img)
                        st.session_state["media_gallery"].insert(0, {
                            "type": "image",
                            "content": image_pil,
                            "caption_en": board_caption.strip() or "Whiteboard Notes & LaTeX Equations",
                            "time": datetime.now().strftime("%H:%M:%S")
                        })
                        with st.spinner("Groq Vision AI scanning board and extracting LaTeX math..."):
                            try:
                                board_res = ai.process_smartboard_image(client, image_pil, target_language="English")
                                st.session_state["board_data"] = board_res
                                st.success("Board photo & LaTeX published!")
                            except Exception as e:
                                st.error(f"Vision OCR Error: {e}")

            with col_b2:
                if st.button("🖼️ Load Sample Board Preset", use_container_width=True):
                    sample_img = create_sample_whiteboard()
                    st.session_state["media_gallery"].insert(0, {
                        "type": "image",
                        "content": sample_img,
                        "caption_en": "Sample Whiteboard Diagram: Newton's Laws & Mass-Energy Equivalence",
                        "time": datetime.now().strftime("%H:%M:%S")
                    })
                    with st.spinner("Groq Vision AI processing sample whiteboard..."):
                        try:
                            board_res = ai.process_smartboard_image(client, sample_img, target_language="English")
                            st.session_state["board_data"] = board_res
                            st.success("Sample Board & LaTeX Published!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Vision OCR Error: {e}")

            st.markdown("</div>", unsafe_allow_html=True)

        # AI Outputs Preview (English)
        if st.session_state["lecture_data"] or st.session_state["board_data"]:
            st.markdown("---")
            st.markdown("<h3 class='sub-gradient-header'>📊 Active English AI Outputs</h3>", unsafe_allow_html=True)
            
            out_col1, out_col2 = st.columns(2)
            with out_col1:
                if st.session_state["lecture_data"]:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("#### 🎯 Lecture Summary (English)")
                    st.write(st.session_state["lecture_data"].get("summary", ""))
                    st.write("**Key Concepts:**", ", ".join(st.session_state["lecture_data"].get("key_concepts", [])))
                    
                    st.markdown("#### ⏱️ Smart Chapters")
                    for ch in st.session_state["lecture_data"].get("chapters", []):
                        st.markdown(f"<span class='timestamp-chip'>{ch.get('timestamp','00:00')}</span> **{ch.get('title','')}** - {ch.get('description','')}", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)

            with out_col2:
                if st.session_state["board_data"]:
                    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                    st.markdown("#### 🧮 Whiteboard LaTeX Formulas")
                    st.write("**Extracted Text:**", st.session_state["board_data"].get("extracted_text", ""))
                    for f in st.session_state["board_data"].get("latex_formulas", []):
                        st.latex(f)
                    st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 2: LECTURE TIMETABLE MANAGER ---
    with tab2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>📅 Interactive Lecture Timetable & Schedule Manager</h3>", unsafe_allow_html=True)
        st.write("Add new classes or update live status badges. Changes immediately reflect on Student Dashboards.")

        col_t1, col_t2 = st.columns([1.5, 1])

        with col_t1:
            st.markdown("#### 📋 Current Class Schedule")
            for entry in st.session_state["timetable"]:
                badge_style = "badge-live" if "LIVE" in entry["status"] else ("badge-upcoming" if "UPCOMING" in entry["status"] else "badge-completed")
                st.markdown(f"""
                <div class='timetable-card'>
                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                        <h4 style='margin:0;'>{entry['subject']}</h4>
                        <span class='{badge_style}'>{entry['status']}</span>
                    </div>
                    <p style='margin:6px 0 0 0; color:#cbd5e1;'>⏰ <b>Time:</b> {entry['start']} - {entry['end']} ({entry['duration']})</p>
                </div>
                """, unsafe_allow_html=True)

        with col_t2:
            st.markdown("#### ➕ Add New Schedule Entry")
            new_sub = st.text_input("Subject Name:", placeholder="E.g. Physics 101", key="tt_sub")
            new_start = st.text_input("Start Time:", placeholder="E.g. 02:00 PM", key="tt_start")
            new_end = st.text_input("End Time:", placeholder="E.g. 03:00 PM", key="tt_end")
            new_dur = st.text_input("Duration:", placeholder="E.g. 60 mins", key="tt_dur")
            new_status = st.selectbox("Status Badge:", ["🔴 LIVE NOW", "⏳ UPCOMING", "✅ COMPLETED"], key="tt_status")

            if st.button("✨ Save Schedule Entry", use_container_width=True, type="primary"):
                if new_sub and new_start and new_end:
                    st.session_state["timetable"].append({
                        "id": len(st.session_state["timetable"]) + 1,
                        "subject": new_sub,
                        "start": new_start,
                        "end": new_end,
                        "duration": new_dur or "60 mins",
                        "status": new_status
                    })
                    st.success("Schedule entry added!")
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 3: BROADCAST CONCEPT ---
    with tab3:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>📢 Push Concept / Question to Class</h3>", unsafe_allow_html=True)

        b_title = st.text_input("Broadcast Title:", placeholder="E.g., ⚡ Key Concept: Newton's 2nd Law", key="b_title_input")
        b_content = st.text_area("Broadcast Content / Pop Question:", placeholder="E.g., Remember F = m * a. What happens if force doubles?", height=120, key="b_content_input")

        if st.button("🚀 Push to Student Live Feed", type="primary"):
            if not b_title.strip() or not b_content.strip():
                st.warning("Please enter title and content.")
            else:
                timestamp_str = datetime.now().strftime("%H:%M:%S")
                new_broadcast = {
                    "time": timestamp_str,
                    "title": b_title.strip(),
                    "content": b_content.strip(),
                    "teacher": st.session_state["user_name"]
                }
                st.session_state["broadcasts"].insert(0, new_broadcast)
                st.success("Broadcast pushed!")
                st.rerun()

        st.markdown("---")
        st.markdown("#### 📜 Active Broadcast History")
        if not st.session_state["broadcasts"]:
            st.info("No active broadcasts pushed yet.")
        else:
            for b in st.session_state["broadcasts"]:
                st.markdown(f"<div class='broadcast-card'><b>[{b['time']}] {b['title']}</b> (by {b['teacher']})<br>{b['content']}</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 4: DOUBT INBOX ---
    with tab4:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>💬 Anonymous Student Doubts Inbox</h3>", unsafe_allow_html=True)

        doubts = st.session_state["doubts"]
        if not doubts:
            st.info("No student doubts submitted yet.")
        else:
            for idx, d in enumerate(doubts):
                st.markdown("<div class='doubt-card'>", unsafe_allow_html=True)
                st.markdown(f"**From:** {d['student_alias']} | **Native Language:** {d['native_lang']}")
                st.markdown(f"**Original Doubt:** *\"{d['doubt_raw']}\"*")
                st.markdown(f"**🇬🇧 Translated English:** **{d['doubt_en']}**")
                
                if d.get("reply_en"):
                    st.markdown(f"<div class='reply-card'>**Your Reply:** {d['reply_en']}<br>**Translated ({d['native_lang']}):** {d['reply_translated']}</div>", unsafe_allow_html=True)
                else:
                    reply_input = st.text_input("Write reply in English:", key=f"t_reply_{idx}")
                    if st.button(f"📤 Send Answer to {d['student_alias']}", key=f"btn_r_{idx}"):
                        if reply_input.strip():
                            with st.spinner(f"Translating into {d['native_lang']} & generating TTS audio..."):
                                res = ai.translate_teacher_reply_to_student(client, reply_input, d['native_lang'])
                                doubts[idx]["reply_en"] = reply_input
                                doubts[idx]["reply_translated"] = res["translated_text"]
                                doubts[idx]["reply_audio"] = res["audio_bytes"]
                                st.session_state["doubts"] = doubts
                                st.success("Answer sent!")
                                st.rerun()

                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 5: QUIZ PUBLISHER ---
    with tab5:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>📝 Automated Quiz Generator & Publisher</h3>", unsafe_allow_html=True)

        lecture_context = ""
        if st.session_state["lecture_data"]:
            lecture_context += st.session_state["lecture_data"].get("summary", "") + "\n" + st.session_state["lecture_data"].get("translated_notes", "")
        if st.session_state["board_data"]:
            lecture_context += "\n" + st.session_state["board_data"].get("extracted_text", "")

        if not lecture_context.strip():
            st.warning("Please process a lecture or scan a board first.")
        else:
            if st.button("⚡ Generate AI Quiz from Lecture", type="primary"):
                with st.spinner("Groq AI generating MCQs..."):
                    quiz = ai.generate_quiz(client, lecture_context, num_questions=3)
                    st.session_state["draft_quiz"] = quiz
                    st.success("Generated 3 Quiz Questions!")

            if "draft_quiz" in st.session_state and st.session_state["draft_quiz"]:
                st.markdown("#### 📋 Draft Questions Preview")
                for q in st.session_state["draft_quiz"]:
                    st.markdown(f"**Q{q['id']}: {q['question']}**")
                    for opt in q["options"]:
                        st.write(f"- {opt}")
                    st.info(f"**Correct Answer:** {q['answer']} | **Explanation:** {q['explanation']}")
                    st.markdown("---")

                if st.button("🚀 Publish Quiz to Students", type="primary"):
                    st.session_state["published_quizzes"] = st.session_state["draft_quiz"]
                    st.success("Quiz published!")

        st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# STUDENT DASHBOARD
# ==========================================
def render_student_dashboard(sidebar_key):
    st.markdown("<h2 class='gradient-header'>🎓 Student Learning Hub</h2>", unsafe_allow_html=True)
    lang = st.session_state.get("student_lang", "Hindi")
    st.markdown(f"Dual Text & Voice Translation in **{lang}** • Interactive Timetable • Classroom Media Multi-Feed")
    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        f"🌐 1. Full Text & Voice Dual Notes ({lang})",
        "📅 2. Classroom Schedule & Timetable",
        "📹 3. Shared Media & Board Multi-Feed",
        "🙋 4. Anonymous Doubt Bridge",
        "✍️ 5. Quiz & Grounded AI Tutor"
    ])

    client = get_client(sidebar_key)

    # --- TAB 1: FULL TEXT & VOICE DUAL TRANSLATION ---
    with tab1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(f"<h3 class='sub-gradient-header'>📄 Full Text & Voice Dual Translation ({lang})</h3>", unsafe_allow_html=True)
        
        lecture = st.session_state["lecture_data"]

        if not lecture:
            st.info("⏳ Waiting for teacher to process and publish today's lecture.")
        else:
            raw_text = lecture.get("raw_transcript", "") or lecture.get("summary", "")
            
            # Cache translated text for performance
            cache_key = f"translated_{lang}"
            if cache_key not in st.session_state["student_translated_cache"]:
                with st.spinner(f"Translating full text notes into {lang}..."):
                    translated_paragraph = ai.translate_text(client, raw_text, lang)
                    st.session_state["student_translated_cache"][cache_key] = translated_paragraph

            translated_paragraph = st.session_state["student_translated_cache"].get(cache_key, raw_text)

            col_text, col_voice = st.columns([1.5, 1])

            with col_text:
                st.markdown(f"#### 📝 Complete Translated Text Notes ({lang})")
                st.write(translated_paragraph)

            with col_voice:
                st.markdown("#### 🔊 Localized Neural Voice Player (`edge-tts`)")
                st.write(f"Listen to the complete notes read aloud in **{lang}**:")
                
                audio_cache_key = f"audio_{lang}"
                if audio_cache_key not in st.session_state["student_translated_cache"]:
                    if st.button(f"⚡ Generate Voice Audio in {lang}", type="primary"):
                        with st.spinner(f"Synthesizing Neural Speech in {lang}..."):
                            audio_bytes = ai.generate_audio(translated_paragraph, lang)
                            st.session_state["student_translated_cache"][audio_cache_key] = audio_bytes
                            st.rerun()
                
                if audio_cache_key in st.session_state["student_translated_cache"]:
                    st.audio(st.session_state["student_translated_cache"][audio_cache_key], format="audio/mp3")

            st.markdown("---")
            if lecture.get("chapters"):
                st.markdown("#### ⏱️ Lecture Smart Chapters Timeline")
                for ch in lecture.get("chapters", []):
                    st.markdown(f"<span class='timestamp-chip'>{ch.get('timestamp','00:00')}</span> **{ch.get('title','')}** - {ch.get('description','')}", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 2: CLASSROOM SCHEDULE & TIMETABLE ---
    with tab2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>📅 Today's Live Classroom Timetable & Schedule</h3>", unsafe_allow_html=True)
        
        for entry in st.session_state["timetable"]:
            badge_style = "badge-live" if "LIVE" in entry["status"] else ("badge-upcoming" if "UPCOMING" in entry["status"] else "badge-completed")
            st.markdown(f"""
            <div class='timetable-card'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <h4 style='margin:0; color:#f8fafc;'>{entry['subject']}</h4>
                    <span class='{badge_style}'>{entry['status']}</span>
                </div>
                <p style='margin:6px 0 0 0; color:#cbd5e1;'>⏰ <b>Schedule:</b> {entry['start']} - {entry['end']} ({entry['duration']})</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 3: SHARED MEDIA & BOARD MULTI-FEED ---
    with tab3:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(f"<h3 class='sub-gradient-header'>📹 Classroom Media Gallery & Board Multi-Feed ({lang})</h3>", unsafe_allow_html=True)
        st.write(f"View shared images, videos, audio recordings, and auto-translated captions in **{lang}**.")

        media_list = st.session_state["media_gallery"]
        board = st.session_state["board_data"]

        if not media_list and not board:
            st.info("No media or whiteboard photo uploaded yet.")
        else:
            m_col1, m_col2 = st.columns(2)

            with m_col1:
                st.markdown("#### 🖼️ Media Stream & Captions")
                for item in media_list:
                    caption_en = item.get("caption_en", "")
                    
                    # Auto-translate caption to student language if needed
                    cap_key = f"cap_{lang}_{hash(caption_en)}"
                    if cap_key not in st.session_state["student_translated_cache"]:
                        st.session_state["student_translated_cache"][cap_key] = ai.translate_text(client, caption_en, lang)
                    
                    translated_caption = st.session_state["student_translated_cache"][cap_key]

                    st.markdown(f"**[{item['time']}] Teacher Caption (English):** *\"{caption_en}\"*")
                    st.markdown(f"**🌐 Translated Caption ({lang}):** **{translated_caption}**")

                    if item["type"] == "image":
                        st.image(item["content"], use_column_width=True)
                    elif item["type"] == "video":
                        st.video(item["content"])
                    elif item["type"] == "audio":
                        st.audio(item["content"], format="audio/mp3")

                    st.markdown("---")

            with m_col2:
                st.markdown("#### 🧮 Smart Board OCR & LaTeX Math")
                if board:
                    st.write("**Extracted Text:**", board.get("extracted_text", ""))
                    st.markdown("**Recognized LaTeX Formulas:**")
                    for eq in board.get("latex_formulas", []):
                        st.latex(eq)
                    st.markdown("**Explanation:**")
                    st.write(board.get("explanation", ""))
                else:
                    st.caption("No board OCR data uploaded yet.")

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 4: ANONYMOUS DOUBT BRIDGE ---
    with tab4:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h3 class='sub-gradient-header'>🙋 Anonymous Multilingual Doubt Bridge</h3>", unsafe_allow_html=True)
        st.write(f"Post your doubt in **{lang}**. When answered, you will receive text + playable voice response in **{lang}**!")

        doubt_input = st.text_area(f"Type your doubt in {lang}:", placeholder="E.g., यह न्यूटन का दूसरा नियम कैसे काम करता है?", key="student_doubt_input")
        
        if st.button("🚀 Post Doubt Anonymously", type="primary"):
            if not doubt_input.strip():
                st.warning("Please type a doubt first.")
            else:
                with st.spinner("Translating doubt for teacher..."):
                    res = ai.translate_student_doubt_to_english(client, doubt_input, lang)
                    new_doubt = {
                        "id": len(st.session_state["doubts"]) + 1,
                        "student_alias": f"Anonymous Student #{100 + len(st.session_state['doubts']) + 1}",
                        "native_lang": lang,
                        "doubt_raw": doubt_input,
                        "doubt_en": res.get("translated_english", doubt_input),
                        "reply_en": None,
                        "reply_translated": None,
                        "reply_audio": None
                    }
                    st.session_state["doubts"].append(new_doubt)
                    st.success("Doubt posted anonymously!")
                    st.rerun()

        st.markdown("---")
        st.markdown("#### 📬 Your Doubt Feed")
        doubts = st.session_state["doubts"]
        if not doubts:
            st.caption("No doubts posted yet.")
        else:
            for d in reversed(doubts):
                st.markdown("<div class='doubt-card'>", unsafe_allow_html=True)
                st.markdown(f"**Question ({d['native_lang']}):** {d['doubt_raw']}")
                if d.get("reply_translated"):
                    st.markdown(f"<div class='reply-card'>**👨‍🏫 Teacher Answer:** {d['reply_translated']}</div>", unsafe_allow_html=True)
                    if d.get("reply_audio"):
                        st.audio(d["reply_audio"], format="audio/mp3")
                else:
                    st.warning("⏳ Waiting for teacher response...")
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 5: QUIZ & CONTEXTUAL TUTOR ---
    with tab5:
        q_tab1, q_tab2 = st.tabs(["✍️ Practice Quiz", "🤖 Grounded 24/7 AI Tutor"])

        with q_tab1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='sub-gradient-header'>✍️ Active Practice Quiz</h3>", unsafe_allow_html=True)

            quizzes = st.session_state["published_quizzes"]
            if not quizzes:
                st.info("No active quiz published by the teacher right now.")
            else:
                score = 0
                with st.form("student_quiz_form"):
                    user_answers = {}
                    for idx, q in enumerate(quizzes):
                        st.markdown(f"**Q{idx+1}: {q['question']}**")
                        user_answers[q['id']] = st.radio("Select Answer:", q['options'], key=f"q_ans_{q['id']}")
                        st.markdown("---")

                    submit_quiz = st.form_submit_button("Submit Quiz Answers", type="primary")

                if submit_quiz:
                    for q in quizzes:
                        selected = user_answers.get(q['id'])
                        if selected == q['answer']:
                            score += 1
                            st.success(f"Q{q['id']}: Correct! ({q['explanation']})")
                        else:
                            st.error(f"Q{q['id']}: Incorrect. Correct answer: **{q['answer']}**. {q['explanation']}")
                    st.metric("Your Final Score", f"{score} / {len(quizzes)}")

            st.markdown("</div>", unsafe_allow_html=True)

        with q_tab2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<h3 class='sub-gradient-header'>🤖 Grounded 24/7 AI Classroom Tutor</h3>", unsafe_allow_html=True)
            st.write(f"Ask questions about today's lecture. The AI tutor responds strictly based **ONLY** on active class context in **{lang}**!")

            context_str = ""
            if st.session_state["lecture_data"]:
                context_str += st.session_state["lecture_data"].get("summary", "") + "\n" + st.session_state["lecture_data"].get("translated_notes", "")
            if st.session_state["board_data"]:
                context_str += "\n" + st.session_state["board_data"].get("extracted_text", "")

            for msg in st.session_state["tutor_chat"]:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

            user_query = st.chat_input(f"Ask a question in {lang}...")
            if user_query:
                st.session_state["tutor_chat"].append({"role": "user", "content": user_query})
                with st.chat_message("user"):
                    st.write(user_query)

                with st.chat_message("assistant"):
                    with st.spinner("AI Tutor searching live lecture context..."):
                        ans = ai.ask_context_tutor(client, user_query, context_str, st.session_state["tutor_chat"], preferred_language=lang)
                        st.write(ans)
                        st.session_state["tutor_chat"].append({"role": "assistant", "content": ans})

            st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
