import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://fastapi-app:8000")

st.set_page_config(page_title="AI Meeting Minutes Generator", layout="wide")

st.title("📝 AI Meeting Minutes Generator")

tab1, tab2 = st.tabs(["📤 Upload Meeting", "📚 Past Meetings"])

# ---------------- TAB 1: UPLOAD ----------------
with tab1:
    st.header("Upload Meeting Audio")

    title = st.text_input("Meeting Title", "Team Meeting")
    uploaded_file = st.file_uploader("Upload audio", type=["wav", "mp3", "m4a"])

    if st.button("Generate Minutes"):
        if not uploaded_file:
            st.warning("Please upload an audio file")
        else:
            with st.spinner("Processing meeting..."):
                files = {"file": uploaded_file}
                response = requests.post(
                    f"{BACKEND_URL}/upload-audio",
                    params={"title": title},
                    files=files
                )

                if response.status_code == 200:
                    data = response.json()
                    st.success("✅ Minutes generated")

                    st.subheader("Summary")
                    st.write(data["summary"])

                    st.subheader("Decisions")
                    st.write(data["decisions"])

                    st.subheader("Action Items")
                    st.write(data["action_items"])
                else:
                    st.error("Failed to generate minutes")

# ---------------- TAB 2: PAST MEETINGS ----------------
with tab2:
    st.header("Past Meetings")

    response = requests.get(f"{BACKEND_URL}/meetings")

    if response.status_code != 200:
        st.error("Could not fetch meetings")
    else:
        meetings = response.json()

        if not meetings:
            st.info("No meetings found")
        else:
            for meeting in meetings:
                with st.expander(f"📌 {meeting['title']}"):
                    meeting_id = meeting["meeting_id"]

                    detail = requests.get(
                        f"{BACKEND_URL}/meeting/{meeting_id}"
                    ).json()

                    st.subheader("Transcript")
                    st.write(detail.get("transcript"))

                    st.subheader("Summary")
                    st.write(detail.get("summary"))

                    st.subheader("Decisions")
                    st.write(detail.get("decisions"))

                    st.subheader("Action Items")
                    st.write(detail.get("action_items"))
