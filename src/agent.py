import os
import sqlite3
from datetime import datetime
from google import genai
from google.genai import types
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig

DB_PATH = "gym_notes.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_tag TEXT,
            video_id TEXT,
            notes TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def fetch_transcript(video_id: str, proxy_user: str = None, proxy_pass: str = None) -> str:
    if proxy_user and proxy_pass:
        ytt_api = YouTubeTranscriptApi(
            proxy_config=WebshareProxyConfig(
                proxy_username=proxy_user,
                proxy_password=proxy_pass,
            )
        )
    else:
        ytt_api = YouTubeTranscriptApi()

    fetched = ytt_api.fetch(video_id.strip())
    return " ".join(snippet.text for snippet in fetched)

def generate_notes(api_key: str, transcript_text: str) -> str:
    client = genai.Client(api_key=api_key.strip())
    prompt = f"""
    Convert the following YouTube video transcript into clean, structured technical study notes.
    Use clear Markdown headings (#, ##, ###) including:
    - Executive Summary
    - Core Concepts & Architecture
    - Key Definitions & Takeaways
    Do not use LaTeX math formatting.

    Transcript:
    {transcript_text}
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text

def save_notes(session_tag: str, video_id: str, notes: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO study_notes (session_tag, video_id, notes, created_at) VALUES (?, ?, ?, ?)",
        (session_tag, video_id, notes, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_all_notes():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT session_tag, video_id, notes, created_at FROM study_notes ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def run_pipeline(api_key: str, video_id: str, session_tag: str, manual_transcript: str = "", proxy_user: str = None, proxy_pass: str = None):
    try:
        if not api_key or not api_key.strip():
            return False, "Missing Gemini API Key."

        if manual_transcript and manual_transcript.strip():
            transcript = manual_transcript.strip()
            source_id = video_id.strip() if video_id.strip() else "manual_transcript"
        else:
            if not video_id or not video_id.strip():
                return False, "Enter a YouTube Video ID or paste a transcript below."
            transcript = fetch_transcript(video_id, proxy_user, proxy_pass)
            source_id = video_id.strip()

        notes = generate_notes(api_key, transcript)
        save_notes(session_tag or "default_session", source_id, notes)
        return True, notes
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e)}"
