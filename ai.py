import os
import json
import base64
import io
import asyncio
import concurrent.futures
from PIL import Image
from dotenv import load_dotenv
from groq import Groq
import edge_tts

# Load environment variables from .env file
load_dotenv()

# Model Definitions
TEXT_MODEL = "llama-3.3-70b-versatile"
VISION_MODEL = "llama-3.2-11b-vision-instruct"
WHISPER_MODEL = "whisper-large-v3-turbo"

# Voice Map for Edge-TTS
VOICE_MAPPING = {
    "Hindi": "hi-IN-SwaraNeural",
    "hi": "hi-IN-SwaraNeural",
    "Bangla": "bn-BD-NabanitaNeural",
    "bn": "bn-BD-NabanitaNeural",
    "Arabic": "ar-SA-ZariyahNeural",
    "ar": "ar-SA-ZariyahNeural",
    "English": "en-US-AvaNeural",
    "en": "en-US-AvaNeural"
}

def get_groq_client(api_key: str = None) -> Groq:
    """
    Initialize and return the Groq client using provided key or environment variable.
    """
    key = api_key or os.getenv("GROQ_API_KEY")
    if not key:
        raise ValueError("GROQ API Key is missing. Please set GROQ_API_KEY in .env or enter it in the app sidebar.")
    return Groq(api_key=key)


# --- SAFE ASYNC RUNNER FOR STREAMLIT ---
def run_async_safe(coro):
    """
    Safely execute an async coroutine inside Streamlit without event loop conflicts.
    """
    def _run_in_new_loop():
        new_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(new_loop)
        try:
            return new_loop.run_until_complete(coro)
        finally:
            new_loop.close()

    try:
        running_loop = asyncio.get_running_loop()
    except RuntimeError:
        running_loop = None

    if running_loop and running_loop.is_running():
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_run_in_new_loop)
            return future.result()
    else:
        return _run_in_new_loop()


# --- EDGE-TTS AUDIO GENERATION ---
async def _async_generate_audio(text: str, voice: str) -> bytes:
    """Internal async helper to stream Edge-TTS audio to bytes."""
    communicate = edge_tts.Communicate(text, voice)
    audio_stream = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_stream.write(chunk["data"])
    return audio_stream.getvalue()


def generate_audio(text: str, language: str = "English") -> bytes:
    """
    Generate audio bytes for given text in specified language using Edge-TTS.
    """
    if not text or not text.strip():
        return b""
    voice = VOICE_MAPPING.get(language, VOICE_MAPPING.get(language.lower(), "en-US-AvaNeural"))
    cleaned_text = text[:1500].strip()
    try:
        return run_async_safe(_async_generate_audio(cleaned_text, voice))
    except Exception as e:
        print(f"Error generating Edge-TTS audio: {e}")
        return b""


# --- WHISPER AUDIO TRANSCRIPTION ---
def transcribe_audio_file(client: Groq, audio_file) -> str:
    """
    Transcribe audio file or recording using Groq Whisper API.
    """
    try:
        if hasattr(audio_file, "read"):
            file_bytes = audio_file.read()
            filename = getattr(audio_file, "name", "recorded_audio.wav")
        elif isinstance(audio_file, bytes):
            file_bytes = audio_file
            filename = "recorded_audio.wav"
        else:
            return ""

        transcription = client.audio.transcriptions.create(
            file=(filename, file_bytes),
            model=WHISPER_MODEL,
            response_format="text"
        )
        return str(transcription).strip()
    except Exception as e:
        print(f"Audio transcription error: {e}")
        return ""


# --- DYNAMIC TEXT TRANSLATOR ---
def translate_text(client: Groq, text: str, target_language: str) -> str:
    """
    Translate educational text notes or captions from English into the requested target language.
    """
    if not text or not text.strip() or target_language == "English":
        return text

    system_prompt = f"You are an expert educational translator. Translate the following English text into {target_language}. Keep formatting, LaTeX equations ($...$ or $$...$$), and clarity intact. Output only the translation."
    
    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ],
        temperature=0.2
    )
    return response.choices[0].message.content.strip()


# --- 1. LECTURE TRANSCRIPT & CHAPTER PROCESSING ---
def process_lecture_transcript(client: Groq, transcript: str, target_language: str = "English") -> dict:
    """
    Process lecture text into smart chapters, summary, and structured notes in English.
    """
    system_prompt = f"""You are an expert AI Smart Classroom Assistant.
Analyze the provided lecture transcript and output valid JSON only.

Return a JSON object with EXACTLY this structure:
{{
    "summary": "Concise high-level summary of the lecture in {target_language}",
    "translated_notes": "Detailed structured classroom notes in {target_language}",
    "raw_transcript": "The full original lecture transcript",
    "chapters": [
        {{
            "timestamp": "00:00",
            "title": "Short Chapter Title",
            "description": "Key concept discussed in this section"
        }}
    ],
    "key_concepts": ["Concept 1", "Concept 2", "Concept 3"]
}}

Important Instructions:
1. All summary, notes, and chapters MUST be written in {target_language}.
2. Output raw valid JSON only without markdown codeblocks."""

    user_prompt = f"Target Language: {target_language}\n\nLecture Transcript:\n{transcript}"

    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    
    content = response.choices[0].message.content.strip()
    data = json.loads(content)
    data["raw_transcript"] = transcript
    return data


# --- 2. SMART BOARD SCANNER (VISION OCR & MATH EXTRACTION) ---
def encode_image_to_base64(image_pil: Image.Image) -> str:
    """Convert PIL Image to base64 data string."""
    buffered = io.BytesIO()
    if image_pil.mode in ("RGBA", "P"):
        image_pil = image_pil.convert("RGB")
    image_pil.save(buffered, format="JPEG", quality=90)
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def process_smartboard_image(client: Groq, image_pil: Image.Image, target_language: str = "English") -> dict:
    """
    Extract text, mathematical formulas in LaTeX, and structured notes from a whiteboard/notebook image in English.
    """
    base64_image = encode_image_to_base64(image_pil)
    data_url = f"data:image/jpeg;base64,{base64_image}"

    system_prompt = f"""You are an advanced AI Smart Board & Notebook Scanner.
Analyze the uploaded whiteboard or notebook image and output raw valid JSON only.

Return a JSON object with EXACTLY this structure:
{{
    "extracted_text": "Complete raw extracted text from the image",
    "latex_formulas": [
        "\\mathbf{{F}} = m \\mathbf{{a}}",
        "E = mc^2"
    ],
    "translated_notes": "Structured notes extracted from board in {target_language}",
    "explanation": "Clear step-by-step breakdown of diagrams, equations, or concepts visible on the board in {target_language}"
}}

Important Instructions:
1. Ensure all mathematical equations or handwritten formulas are accurately transcribed into valid LaTeX syntax (e.g. \\frac{{a}}{{b}}, \\int_{{0}}^{{\\infty}}, \\sqrt{{x}}).
2. All notes and explanations MUST be in {target_language}.
3. Output raw valid JSON only without markdown codeblocks."""

    response = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Perform OCR, extract LaTeX math formulas, and explain in {target_language}."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": data_url
                        }
                    }
                ]
            }
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content.strip()
    return json.loads(content)


# --- 3. ANONYMOUS DOUBT BRIDGE TRANSLATION ---
def translate_student_doubt_to_english(client: Groq, doubt_text: str, source_language: str) -> dict:
    """
    Translate student doubt from native language (Hindi/Bangla/Arabic) to English for the teacher.
    """
    system_prompt = """You are a bilingual classroom translation assistant.
Translate the student's doubt from their native language into clear, polite English for the teacher.

Return JSON with structure:
{
    "translated_english": "English translation of the doubt",
    "topic_category": "Physics/Math/General/etc."
}
Output raw valid JSON only."""

    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Source Language: {source_language}\nStudent Doubt: {doubt_text}"}
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content.strip())


def translate_teacher_reply_to_student(client: Groq, teacher_reply_en: str, target_language: str) -> dict:
    """
    Translate teacher's English reply back into student's native language and generate localized audio.
    """
    system_prompt = f"""You are a classroom translation assistant.
Translate the teacher's English response into {target_language}.

Return JSON:
{{
    "translated_text": "Response translated into {target_language}"
}}
Output raw valid JSON only."""

    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Teacher Reply in English: {teacher_reply_en}"}
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    data = json.loads(response.choices[0].message.content.strip())
    translated_text = data.get("translated_text", teacher_reply_en)

    audio_bytes = generate_audio(translated_text, target_language)
    
    return {
        "translated_text": translated_text,
        "audio_bytes": audio_bytes
    }


# --- 4. AUTOMATED QUIZ GENERATOR ---
def generate_quiz(client: Groq, context_text: str, num_questions: int = 3) -> list:
    """
    Generate multiple-choice quiz questions based strictly on lecture context.
    """
    system_prompt = f"""You are an educational assessment expert.
Generate {num_questions} Multiple-Choice Questions (MCQs) based strictly on the provided lecture context.

Return JSON with format:
{{
    "quiz": [
        {{
            "id": 1,
            "question": "Question text?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Exact text of correct option",
            "explanation": "Why this answer is correct"
        }}
    ]
}}
Output raw valid JSON only."""

    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Lecture Context:\n{context_text}"}
        ],
        temperature=0.4,
        response_format={"type": "json_object"}
    )
    res = json.loads(response.choices[0].message.content.strip())
    return res.get("quiz", [])


# --- 5. 24/7 AI CONTEXT TUTOR ---
def ask_context_tutor(client: Groq, query: str, context_text: str, chat_history: list = None, preferred_language: str = "English") -> str:
    """
    Answer student's follow-up questions strictly grounded in lecture context.
    """
    if not context_text or not context_text.strip():
        return f"No live lecture content has been uploaded yet today. Please ask your teacher to process a lecture or scan a board first!"

    messages = [
        {
            "role": "system",
            "content": f"""You are the 24/7 AI Smart Classroom Tutor.
STRICT INSTRUCTION: You must answer the student's question ONLY using the provided live lecture context below.
If the answer is NOT mentioned or covered in the context, you MUST politely state: "This topic was not covered in today's class lecture context."

Respond in the student's preferred language ({preferred_language}).
Keep explanations concise, encouraging, and clear. Format mathematical expressions using LaTeX ($$ ... $$ or $ ... $).

LIVE LECTURE CONTEXT:
{context_text}"""
        }
    ]

    if chat_history:
        for msg in chat_history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": query})

    response = client.chat.completions.create(
        model=TEXT_MODEL,
        messages=messages,
        temperature=0.2
    )
    return response.choices[0].message.content.strip()
