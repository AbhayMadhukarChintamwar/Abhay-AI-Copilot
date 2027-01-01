import os
import time
import requests
import streamlit as st
from datetime import datetime

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Customer Support Copilot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. API CONFIGURATION
# =========================================================


def get_api_url():

    # Priority 1: Streamlit Cloud Secrets
    try:
        if "API_URL" in st.secrets:
            return str(st.secrets["API_URL"]).rstrip("/")
    except Exception:
        pass

    # Priority 2: Environment variable
    api_url = os.getenv("API_URL")

    if api_url:
        return api_url.rstrip("/")

    # Priority 3: Local FastAPI server
    return "http://127.0.0.1:8000"


API_URL = get_api_url()

HEALTH_URL = f"{API_URL}/health"
ASK_URL = f"{API_URL}/ask"
REBUILD_URL = f"{API_URL}/rebuild"

REQUEST_TIMEOUT = 60

# =========================================================
# 3. CUSTOM CSS
# =========================================================

st.markdown(
    """
<style>

.stApp {
    background: linear-gradient(135deg, #0f172a, #1e1b4b, #312e81);
    color: white;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1e1b4b);
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    text-align: center;
    color: #ffffff;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #c4b5fd;
    font-size: 16px;
    margin-bottom: 30px;
}

.metric-card {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    padding: 20px;
    border-radius: 15px;
    text-align: center;
}

.metric-value {
    font-size: 28px;
    font-weight: bold;
    color: #c4b5fd;
}

.metric-label {
    color: #ddd6fe;
    font-size: 14px;
}

.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #4f46e5);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 8px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #6d28d9, #4338ca);
    color: white;
    border: none;
}

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.07);
    border-radius: 15px;
    border: 1px solid rgba(255,255,255,0.08);
}

div[data-testid="stChatInput"] {
    border-radius: 12px;
}

</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# 4. SESSION STATE
# =========================================================

DEFAULTS = {
    "messages": [],
    "total_questions": 0,
    "total_latency": 0.0,
    "last_latency": 0.0,
    "pending_question": "",
    "api_status": False,
    "api_error": "",
    "records_loaded": 0,
    "last_checked": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# 5. API HEALTH CHECK
# =========================================================


def check_api():

    try:
        response = requests.get(HEALTH_URL, timeout=10)

        response.raise_for_status()

        data = response.json()

        st.session_state.api_status = True
        st.session_state.api_error = ""
        st.session_state.records_loaded = data.get("records_loaded", 0)
        st.session_state.last_checked = datetime.now()

        return data

    except requests.exceptions.ConnectionError:
        st.session_state.api_status = False
        st.session_state.api_error = (
            "Cannot connect to FastAPI. " "Please start your backend server."
        )

    except requests.exceptions.Timeout:
        st.session_state.api_status = False
        st.session_state.api_error = "API request timed out."

    except Exception as e:
        st.session_state.api_status = False
        st.session_state.api_error = str(e)

    return None


# =========================================================
# 6. ASK QUESTION FUNCTION
# =========================================================


def ask_question(question, top_k=3):

    payload = {"question": question, "top_k": top_k}

    try:

        start_time = time.time()

        response = requests.post(ASK_URL, json=payload, timeout=REQUEST_TIMEOUT)

        response.raise_for_status()

        data = response.json()

        latency = time.time() - start_time

        # Support common FastAPI response field names
        answer = (
            data.get("answer")
            or data.get("response")
            or data.get("result")
            or data.get("message")
        )

        if isinstance(answer, dict):
            answer = answer.get("answer", str(answer))

        if not answer:
            answer = "The API returned an empty answer."

        sources = data.get("sources") or data.get("documents") or []

        st.session_state.total_questions += 1
        st.session_state.total_latency += latency
        st.session_state.last_latency = latency

        return {
            "answer": str(answer),
            "sources": sources,
            "latency": latency,
            "success": True,
        }

    except requests.exceptions.ConnectionError:
        return {
            "answer": "Cannot connect to the FastAPI backend. Please check whether the backend is running.",
            "sources": [],
            "latency": 0,
            "success": False,
        }

    except requests.exceptions.Timeout:
        return {
            "answer": "The backend took too long to respond. Please try again.",
            "sources": [],
            "latency": 0,
            "success": False,
        }

    except requests.exceptions.HTTPError as e:
        error_message = "The backend returned an error."

        try:
            error_message = response.json().get("detail", error_message)
        except Exception:
            pass

        return {
            "answer": str(error_message),
            "sources": [],
            "latency": 0,
            "success": False,
        }

    except Exception as e:
        return {
            "answer": f"Unexpected error: {str(e)}",
            "sources": [],
            "latency": 0,
            "success": False,
        }


# =========================================================
# 7. REBUILD KNOWLEDGE BASE
# =========================================================


def rebuild_knowledge_base():

    try:

        response = requests.post(REBUILD_URL, timeout=REQUEST_TIMEOUT)

        response.raise_for_status()

        return True, response.json()

    except requests.exceptions.ConnectionError:
        return False, "Cannot connect to FastAPI backend."

    except requests.exceptions.Timeout:
        return False, "Rebuild request timed out."

    except Exception as e:
        return False, str(e)


# =========================================================
# 8. HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🤖 AI Customer Support Copilot</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle"> Grounded AI, Powered by Abhay, Driven by Care.</div>',
    unsafe_allow_html=True,
)

# =========================================================
# 9. SIDEBAR
# =========================================================

with st.sidebar:

    st.title("⚙️ Control Panel")

    st.markdown("---")

    st.subheader("🔌 Backend Status")

    if st.button("Check API Connection", use_container_width=True):
        check_api()

    if st.session_state.api_status:
        st.success("Backend Connected")
    else:
        st.error("Backend Disconnected")

        if st.session_state.api_error:
            st.caption(st.session_state.api_error)

    st.markdown("---")

    top_k = 4

    st.markdown("---")

    st.subheader("📚 Knowledge Base")

    st.metric("Loaded Records", st.session_state.records_loaded)

    if st.button("🔄 Reload Knowledge Base", use_container_width=True):

        with st.spinner("Rebuilding knowledge base..."):

            success, result = rebuild_knowledge_base()

        if success:
            st.success("Knowledge base rebuilt successfully!")
            check_api()
            st.rerun()
        else:
            st.error(str(result))

    st.markdown("---")

    st.subheader("💬 Conversation")

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.caption(" AI Customer Support Copilot ")

# =========================================================
# 10. INITIAL API CHECK
# =========================================================

if not st.session_state.last_checked:
    check_api()

# =========================================================
# 11. DASHBOARD METRICS
# =========================================================

average_latency = (
    st.session_state.total_latency / st.session_state.total_questions
    if st.session_state.total_questions > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.total_questions}</div>
            <div class="metric-label">Questions Asked</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.records_loaded}</div>
            <div class="metric-label">Knowledge Records</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.last_latency:.2f}s</div>
            <div class="metric-label">Last Response Time</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col4:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{average_latency:.2f}s</div>
            <div class="metric-label">Average Response Time</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# =========================================================
# 12. SUGGESTED QUESTIONS
# =========================================================
# =========================================================
# 12. RANDOM QUESTIONS FROM ALL DATASET CSV FILES
# =========================================================

import pandas as pd
import random
from pathlib import Path

st.subheader("💡 Suggested Questions")

# Get dataset folder relative to app.py
DATASET_DIR = Path(__file__).resolve().parent / "datasets"


@st.cache_data
def load_suggested_questions():

    all_questions = []
    loaded_files = []
    skipped_files = []

    # Find all CSV files, including subfolders
    csv_files = list(DATASET_DIR.rglob("*.csv"))

    for csv_file in csv_files:

        try:
            df = pd.read_csv(
                csv_file, encoding="utf-8-sig", engine="python", on_bad_lines="skip"
            )

            # Normalize column names
            df.columns = df.columns.astype(str).str.strip().str.lower()

            # Extract question column
            if "question" in df.columns:

                questions = df["question"].dropna().astype(str).str.strip()

                valid_questions = [
                    q
                    for q in questions
                    if len(q) >= 3 and q.lower() not in ["nan", "none"]
                ]

                all_questions.extend(valid_questions)

                loaded_files.append(
                    f"{csv_file.name}: {len(valid_questions)} questions"
                )

            else:
                skipped_files.append(f"{csv_file.name}: No question column")

        except Exception as e:

            skipped_files.append(f"{csv_file.name}: {str(e)}")

    # Remove duplicate questions
    all_questions = list(dict.fromkeys(all_questions))

    return all_questions, loaded_files, skipped_files


try:

    if not DATASET_DIR.exists():
        st.error(f"Dataset folder not found: {DATASET_DIR}")

    else:

        all_questions, loaded_files, skipped_files = load_suggested_questions()

        if all_questions:

            # Initialize suggestions
            if "suggestions" not in st.session_state:

                st.session_state.suggestions = random.sample(
                    all_questions, min(6, len(all_questions))
                )

            col1, col2 = st.columns([6, 1])

            # with col1:
            #     st.caption(f"Random questions from {len(loaded_files)} CSV files")

            with col2:

                if st.button("🔄 Refresh"):

                    st.session_state.suggestions = random.sample(
                        all_questions, min(5, len(all_questions))
                    )

                    st.rerun()

            suggestion_columns = st.columns(3)

            for index, question in enumerate(st.session_state.suggestions):

                with suggestion_columns[index % 3]:

                    if st.button(
                        question, key=f"suggestion_{index}", use_container_width=True
                    ):

                        st.session_state.pending_question = question
                        st.rerun()

        else:

            st.warning("No questions found in your CSV files.")

        # Dataset debugging information


except Exception as e:

    st.error(f"Error loading suggested questions: {e}")
# =========================================================
# 13. DISPLAY CHAT HISTORY
# =========================================================

st.subheader("💬 Customer Support Chat")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("latency") is not None:
                st.caption(f"Response time: {message['latency']:.2f} seconds")

            sources = message.get("sources", [])

            if sources:

                with st.expander("📚 View Sources"):

                    for index, source in enumerate(sources, start=1):

                        if isinstance(source, dict):
                            st.markdown(f"**Source {index}**")
                            st.write(
                                source.get("content") or source.get("text") or source
                            )
                        else:
                            st.write(source)

# =========================================================
# 14. CHAT INPUT
# =========================================================

chat_question = st.chat_input("Ask your customer support question...")

question = None

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = ""

elif chat_question:

    question = chat_question

# =========================================================
# 15. PROCESS QUESTION
# =========================================================

if question:

    question = question.strip()

    if len(question) < 3:

        st.warning("Please enter at least 3 characters.")

    elif len(question) > 1000:

        st.warning("Question cannot exceed 1000 characters.")

    else:

        st.session_state.messages.append({"role": "user", "content": question})

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching knowledge base and generating answer..."):

                result = ask_question(question, top_k)

            st.markdown(result["answer"])

            if result["success"]:

                st.caption(f"Response time: {result['latency']:.2f} seconds")

            if result["sources"]:

                with st.expander("📚 View Sources"):

                    for index, source in enumerate(result["sources"], start=1):

                        if isinstance(source, dict):
                            st.markdown(f"**Source {index}**")
                            st.write(
                                source.get("content") or source.get("text") or source
                            )
                        else:
                            st.write(source)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
                "latency": result["latency"],
            }
        )

        st.rerun()

# =========================================================
# 16. FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#c4b5fd;"> 
       Crafted with ❤️ by Abhay
        <br>
        AI Customer Support Copilot  |
        Intelligent Support. Genuine Care.
    </div>
    """,
    unsafe_allow_html=True,
)
