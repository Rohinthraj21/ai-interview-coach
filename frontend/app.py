import streamlit as st
import requests

BACKEND = "https://ai-interview-coach-backend-mwiq.onrender.com"

st.set_page_config(page_title="AI Interview Coach", page_icon="🎙️")
st.title("🎙️ AI Interview Coach")

# --- Session State Init ---
if "started" not in st.session_state:
    st.session_state.started = False
if "question" not in st.session_state:
    st.session_state.question = ""
if "finished" not in st.session_state:
    st.session_state.finished = False
if "feedback" not in st.session_state:
    st.session_state.feedback = ""

# --- Step 1: Upload Resume ---
st.header("Step 1 — Upload Your Resume")
uploaded_file = st.file_uploader("Upload PDF resume", type="pdf")

if uploaded_file:
    with st.spinner("Reading resume..."):
        res = requests.post(
            f"{BACKEND}/upload",
            files={"file": (uploaded_file.name, uploaded_file, "application/pdf")}
        )
    if res.status_code == 200:
        st.success(res.json()["message"])
    else:
        st.error("Failed to upload resume. Is the backend running?")

# --- Step 2: Choose Role ---
st.header("Step 2 — Choose Target Role")
role = st.text_input("Enter the role you're applying for (e.g. Software Engineer)")

if st.button("🚀 Start Interview") and role:
    with st.spinner("Starting interview..."):
        res = requests.post(f"{BACKEND}/start", data={"role": role})
    if res.status_code == 200:
        st.session_state.question = res.json()["question"]
        st.session_state.started = True
        st.session_state.finished = False
    else:
        st.error("Failed to start. Make sure the backend is running.")

# --- Step 3: Interview ---
if st.session_state.started and not st.session_state.finished:
    st.header("Step 3 — Interview in Progress")
    st.info(f"**Interviewer:** {st.session_state.question}")

    answer = st.text_area("Your Answer", key="answer_box", height=150)

    if st.button("📨 Submit Answer") and answer:
        with st.spinner("Getting next question..."):
            res = requests.post(f"{BACKEND}/answer", data={"answer": answer})
        if res.status_code == 200:
            data = res.json()
            if "final" in data:
                st.session_state.finished = True
                st.session_state.feedback = data["final"]
                st.rerun()
            else:
                st.session_state.question = data["reply"]
                st.rerun()
        else:
            st.error("Something went wrong. Check backend.")

# --- Step 4: Final Feedback ---
if st.session_state.finished:
    st.header("Step 4 — Interview Complete 🎉")
    st.success("Here is your performance report:")
    st.markdown(st.session_state.feedback)

    if st.button("🔄 Start Over"):
        requests.post(f"{BACKEND}/reset")
        st.session_state.started = False
        st.session_state.finished = False
        st.session_state.question = ""
        st.session_state.feedback = ""
        st.rerun()