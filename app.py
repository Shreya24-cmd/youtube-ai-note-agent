import streamlit as st
from src.agent import run_pipeline, get_all_notes

st.set_page_config(page_title="AI YouTube Note-Taking Agent", page_icon="🎥", layout="wide")

st.title("🎥 AI YouTube Note-Taking Agent")
st.write("Extract full video transcripts and synthesize technical notes with Gemini directly in your dashboard.")

api_key = st.text_input("Enter Gemini API Key", type="password")
video_id = st.text_input("YouTube Video ID (e.g., -moW9jvvMr4)")
session_tag = st.text_input("Session Tag / Name", value="default_session")

with st.expander("Optional: Paste Transcript Manually (Use if YouTube blocks cloud IP)"):
    manual_transcript = st.text_area("Paste raw video transcript here", height=150)

# Optional Webshare residential proxy credentials from Streamlit Secrets
proxy_user = st.secrets.get("WEBSHARE_USER", None) if hasattr(st, "secrets") else None
proxy_pass = st.secrets.get("WEBSHARE_PASS", None) if hasattr(st, "secrets") else None

if st.button("Run AI Note Agent"):
    with st.spinner("Processing transcript and generating notes..."):
        success, result = run_pipeline(
            api_key=api_key,
            video_id=video_id,
            session_tag=session_tag,
            manual_transcript=manual_transcript,
            proxy_user=proxy_user,
            proxy_pass=proxy_pass,
        )
    if success:
        st.success("Notes generated and saved!")
    else:
        st.error(f"Error: {result}")
        if "RequestBlocked" in result or "IpBlocked" in result:
            st.info("YouTube blocked Streamlit Cloud's shared server IP. Open 'Optional: Paste Transcript Manually' above, paste the transcript from YouTube, and click Run.")

st.divider()
st.header("📝 Synthesized Study Notes")

records = get_all_notes()
if records:
    options = [f"{r[0]} ({r[1]} - {r[3]})" for r in records]
    selected_idx = st.selectbox("Select a session to view:", range(len(options)), format_func=lambda i: options[i])
    selected = records[selected_idx]
    st.caption(f"Source: YouTube Video {selected[1]} | Saved At: {selected[3]}")
    st.markdown(selected[2])
else:
    st.info("No notes saved yet. Run the agent above to generate your first session!")
