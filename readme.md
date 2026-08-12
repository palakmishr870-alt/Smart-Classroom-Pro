# 🎓 Smart Classroom AI Assistant

> **A Production-Ready Multilingual AI Platform for Next-Generation Classrooms**  
> Powered by **Groq API** (`llama-3.3-70b-versatile`, `llama-3.2-11b-vision-instruct` & `whisper-large-v3-turbo`), **Edge-TTS**, and **Streamlit**.

---

## 🌟 Overview

The **Smart Classroom AI Assistant** bridges language barriers, automates lecture note-taking, transcribes live microphone audio & video files, extracts handwritten whiteboard math formulas into LaTeX, and enables anonymous real-time student-teacher communication across multiple languages (Hindi, Bangla, Arabic, English).

With built-in **Role-Based Access Control (Teacher vs. Student)**, teachers operate strictly in English to upload lectures, scan smart boards, update the interactive class timetable, broadcast pop concepts, answer student doubts in English, and publish AI-generated quizzes. Students receive **Full Text & Voice Dual Translation**, an **Interactive Classroom Timetable**, a **Classroom Shared Media Multi-Feed with Auto-Translated Captions**, neural text-to-speech (TTS) audio, anonymous doubt submission, practice quizzes, and a 24/7 grounded AI Context Tutor.

---

## 🔑 Key Features

### 👨‍🏫 Teacher Dashboard (Strictly English)
1. **Live Mic Capture & File Audio Transcription**: Record live microphone audio (`st.audio_input`) or upload audio/video files (`.mp3`, `.wav`, `.m4a`, `.mp4`, `.webm`). Auto-transcribes using Groq `whisper-large-v3-turbo` in English. Includes Caption/Note input fields for all uploads.
2. **Lecture Transcript & Smart Chapters**: Summarizes transcripts, generates timestamped smart chapters (e.g. `00:00 - Intro`, `04:15 - Kinetic Energy`), and extracts key concepts strictly in English using `llama-3.3-70b-versatile`.
3. **Smart Board Scanner (OCR & LaTeX Math)**: Uses `llama-3.2-11b-vision-instruct` to perform OCR on whiteboard/notebook photos, extract handwritten mathematical equations into clean LaTeX syntax (`$$...$$`), and provide step-by-step breakdowns in English.
4. **📅 Interactive Lecture Timetable Manager**: Add/edit class schedule entries stored in `st.session_state['timetable']` with subject name, start time, end time, duration, and status badges (`🔴 LIVE NOW`, `⏳ UPCOMING`, `✅ COMPLETED`).
5. **Push Concept / Question Broadcast**: Broadcast pop concepts, flashcards, or announcements directly to all active student feeds in real time.
6. **Student Doubt Inbox**: Receives student doubts posted in native languages (Hindi/Bangla/Arabic) auto-translated into English. Replying in English triggers AI to translate the response back into native text and neural audio.
7. **Automated Quiz Creator**: Generates 3-5 multiple-choice questions (MCQs) grounded in active lecture content with 1-click publishing.

### 🎓 Student Dashboard
1. **📄 Full Text & Voice Dual Translation**: Select Hindi, Bangla, Arabic, or English to view the complete translated text notes/transcript AND listen to the playable Neural TTS voice player (`edge-tts`) generated for that language.
2. **📅 Live Classroom Timetable**: View real-time class schedule entries, time slots, and live status badges (`🔴 LIVE NOW`, `⏳ UPCOMING`, `✅ COMPLETED`).
3. **📹 Shared Media & Board Multi-Feed with Captions**: View uploaded videos (`st.video`), audio (`st.audio`), scanned whiteboard photos (`st.image`), teacher captions auto-translated into student native languages, and extracted LaTeX math formulas (`st.latex`).
4. **Anonymous Multilingual Doubt Bridge**: Post questions anonymously in your native language without fear of judgment. Receive teacher responses translated into native text + playable audio.
5. **Interactive Quizzes**: Take published practice quizzes with real-time score feedback and detailed explanations.
6. **Grounded 24/7 AI Context Tutor**: Chat interface strictly grounded in current class context to help answer follow-up questions anytime.

---

## ⚡ Quick Demo Credentials

| Role | Username | Password |
| :--- | :--- | :--- |
| **Teacher** | `teacher` | `123` |
| **Student** | `student` | `123` |

*Note: Predefined credentials are explicitly displayed on the main login screen with 1-click quick login buttons.*

---

## 💎 Ultra-Modern SaaS Frontend & High-Contrast Readability
All text area inputs (`st.text_area`), text input boxes (`st.text_input`), and dropdown selectboxes (`st.selectbox`) are formatted with **pure white backgrounds (`#FFFFFF`)** and **bold dark text (`#111111`)** to ensure maximum visibility and legibility while typing across all screens.

---

## 🚀 Setup & Installation Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
```
*(Alternatively, enter your Groq API key directly in the application sidebar during runtime.)*

---

## 💻 How to Run

Launch the Streamlit application:
```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.
