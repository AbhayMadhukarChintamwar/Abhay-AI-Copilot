#
import os
import time
import random
from pathlib import Path
from datetime import datetime

import requests
import pandas as pd
import streamlit as st

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Customer Support Copilot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. API CONFIGURATION
# ============================================================


def get_api_url():

    # Streamlit Community Cloud Secrets
    try:
        api_url = st.secrets.get("API_URL", "")

        if api_url:
            return str(api_url).strip().rstrip("/")

    except Exception:
        pass

    # Environment variable
    api_url = os.getenv("API_URL", "")

    if api_url:
        return api_url.strip().rstrip("/")

    # Local development fallback
    return "http://127.0.0.1:8000"


API_URL = get_api_url()

HEALTH_URL = f"{API_URL}/health"
ASK_URL = f"{API_URL}/ask"
REBUILD_URL = f"{API_URL}/rebuild"

REQUEST_TIMEOUT = 60
HEALTH_TIMEOUT = 15


# ============================================================
# 3. SESSION STATE
# ============================================================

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
    "suggestions": [],
}

for key, value in DEFAULTS.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 4. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #0f172a,
            #1e1b4b,
            #312e81
        );
        color: white;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #111827,
            #1e1b4b
        );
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
        background: linear-gradient(
            90deg,
            #7c3aed,
            #4f46e5
        );
        color: white;
        border: none;
        border-radius: 10px;
        padding: 8px 18px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background: linear-gradient(
            90deg,
            #6d28d9,
            #4338ca
        );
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


# ============================================================
# 5. API HEALTH CHECK
# ============================================================


def check_api():

    try:

        response = requests.get(
            HEALTH_URL,
            timeout=HEALTH_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        st.session_state.api_status = True
        st.session_state.api_error = ""

        st.session_state.records_loaded = data.get(
            "records_loaded",
            st.session_state.records_loaded,
        )

        st.session_state.last_checked = datetime.now()

        return data

    except requests.exceptions.ConnectionError:

        error = (
            "Cannot connect to FastAPI backend. "
            "Check your Render deployment and API_URL."
        )

    except requests.exceptions.Timeout:

        error = (
            "Backend health check timed out. " "Your Render service may be starting."
        )

    except requests.exceptions.HTTPError as e:

        error = f"Backend HTTP error: {e}"

    except requests.exceptions.RequestException as e:

        error = f"API connection error: {e}"

    except ValueError:

        error = "Backend returned an invalid JSON response."

    except Exception as e:

        error = f"Unexpected error: {str(e)}"

    st.session_state.api_status = False
    st.session_state.api_error = error
    st.session_state.last_checked = datetime.now()

    return None


# ============================================================
# 6. ASK QUESTION API
# ============================================================


def ask_question(question, top_k=4):

    payload = {
        "question": question,
        "top_k": top_k,
    }

    try:

        start_time = time.time()

        response = requests.post(
            ASK_URL,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        latency = time.time() - start_time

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

        st.session_state.api_status = True
        st.session_state.api_error = ""

        return {
            "answer": str(answer),
            "sources": sources,
            "latency": latency,
            "success": True,
        }

    except requests.exceptions.ConnectionError:

        error = (
            "Cannot connect to the FastAPI backend. "
            "Please check your Render service."
        )

    except requests.exceptions.Timeout:

        error = "The backend took too long to respond. " "Please try again."

    except requests.exceptions.HTTPError:

        error = "Backend returned an HTTP error."

        try:
            error_data = response.json()
            error = error_data.get("detail", error)

        except Exception:
            error = response.text[:500] or error

    except ValueError:

        error = "Backend returned an invalid JSON response."

    except Exception as e:

        error = f"Unexpected error: {str(e)}"

    return {
        "answer": error,
        "sources": [],
        "latency": 0,
        "success": False,
    }


# ============================================================
# 7. REBUILD KNOWLEDGE BASE
# ============================================================


def rebuild_knowledge_base():

    try:

        response = requests.post(
            REBUILD_URL,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        return True, response.json()

    except requests.exceptions.ConnectionError:

        return False, "Cannot connect to FastAPI backend."

    except requests.exceptions.Timeout:

        return False, "Knowledge base rebuild timed out."

    except requests.exceptions.HTTPError:

        try:
            return False, response.json().get(
                "detail",
                response.text[:500],
            )
        except Exception:
            return False, response.text[:500]

    except Exception as e:

        return False, str(e)


# ============================================================
# 8. LOAD CSV DATASET
# ============================================================

# Expected repository structure:
#
# A_Grounded_Support_Copilot/
# |
# |-- backend/
# |   |-- datasets/
# |
# |-- frontend/
#     |-- visual_app.py

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "backend" / "datasets"


@st.cache_data(show_spinner=False)
def load_suggested_questions():

    all_questions = []
    loaded_files = []
    skipped_files = []

    if not DATASET_DIR.exists():

        return [], [], [f"Dataset folder not found: {DATASET_DIR}"]

    csv_files = list(DATASET_DIR.rglob("*.csv"))

    for csv_file in csv_files:

        try:

            df = pd.read_csv(
                csv_file,
                encoding="utf-8-sig",
                engine="python",
                on_bad_lines="skip",
            )

            df.columns = df.columns.astype(str).str.strip().str.lower()

            if "question" not in df.columns:

                skipped_files.append(f"{csv_file.name}: No question column")

                continue

            questions = df["question"].dropna().astype(str).str.strip()

            valid_questions = [
                q for q in questions if len(q) >= 3 and q.lower() not in ["nan", "none"]
            ]

            all_questions.extend(valid_questions)

            loaded_files.append(f"{csv_file.name}: {len(valid_questions)} questions")

        except Exception as e:

            skipped_files.append(f"{csv_file.name}: {str(e)}")

    all_questions = list(dict.fromkeys(all_questions))

    return all_questions, loaded_files, skipped_files


# ============================================================
# 9. DISPLAY TITLE
# ============================================================

st.markdown(
    '<div class="main-title">' "🤖 AI Customer Support Copilot" "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">' "Grounded AI, Powered by Abhay, Driven by Care." "</div>",
    unsafe_allow_html=True,
)


# ============================================================
# 10. SIDEBAR
# ============================================================

with st.sidebar:

    st.title("⚙️ Control Panel")

    st.markdown("---")

    st.subheader("🔌 Backend Status")

    if st.button(
        "Check API Connection",
        use_container_width=True,
    ):

        with st.spinner("Checking backend..."):
            check_api()

    if st.session_state.api_status:

        st.success("Backend Connected")

    else:

        st.error("Backend Disconnected")

        if st.session_state.api_error:
            st.caption(st.session_state.api_error)

    st.caption(f"API URL: {API_URL}")

    if st.session_state.last_checked:

        st.caption(
            "Last checked: " + st.session_state.last_checked.strftime("%H:%M:%S")
        )

    st.markdown("---")

    top_k = 4

    st.subheader("📚 Knowledge Base")

    st.metric(
        "Loaded Records",
        st.session_state.records_loaded,
    )

    if st.button(
        "🔄 Reload Knowledge Base",
        use_container_width=True,
    ):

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

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True,
    ):

        st.session_state.messages = []
        st.rerun()

    st.markdown("---")

    st.caption("AI Customer Support Copilot")


# ============================================================
# 11. INITIAL API CHECK
# ============================================================

if st.session_state.last_checked is None:

    with st.spinner("Connecting to backend..."):
        check_api()


# ============================================================
# 12. METRICS
# ============================================================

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
            <div class="metric-value">
                {st.session_state.total_questions}
            </div>
            <div class="metric-label">
                Questions Asked
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {st.session_state.records_loaded}
            </div>
            <div class="metric-label">
                Knowledge Records
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {st.session_state.last_latency:.2f}s
            </div>
            <div class="metric-label">
                Last Response Time
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col4:

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">
                {average_latency:.2f}s
            </div>
            <div class="metric-label">
                Average Response Time
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")


# ============================================================
# 13. SUGGESTED QUESTIONS
# ============================================================

st.subheader("💡 Suggested Questions")

try:

    if not DATASET_DIR.exists():

        st.error(f"Dataset folder not found: {DATASET_DIR}")

    else:

        all_questions, loaded_files, skipped_files = load_suggested_questions()

        if all_questions:

            if not st.session_state.suggestions:

                st.session_state.suggestions = random.sample(
                    all_questions,
                    min(6, len(all_questions)),
                )

            col1, col2 = st.columns([6, 1])

            with col2:

                if st.button("🔄 Refresh"):

                    st.session_state.suggestions = random.sample(
                        all_questions,
                        min(6, len(all_questions)),
                    )

                    st.rerun()

            suggestion_columns = st.columns(3)

            for index, question in enumerate(st.session_state.suggestions):

                with suggestion_columns[index % 3]:

                    if st.button(
                        question,
                        key=f"suggestion_{index}",
                        use_container_width=True,
                    ):

                        st.session_state.pending_question = question
                        st.rerun()

        else:

            st.warning(
                "No questions found in your CSV files. "
                "Check whether your CSV files contain a question column."
            )

        if skipped_files:

            with st.expander("Dataset loading information"):

                for item in skipped_files:
                    st.write(item)

except Exception as e:

    st.error(f"Error loading suggested questions: {e}")


# ============================================================
# 14. CUSTOMER SUPPORT CHAT
# ============================================================

st.subheader("💬 Customer Support Chat")


# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("latency") is not None:

                st.caption(f"Response time: {message['latency']:.2f} seconds")

            sources = message.get("sources", [])

            if sources:

                with st.expander("📚 View Sources"):

                    for index, source in enumerate(
                        sources,
                        start=1,
                    ):

                        if isinstance(source, dict):

                            st.markdown(f"**Source {index}**")

                            st.write(
                                source.get("content") or source.get("text") or source
                            )

                        else:

                            st.write(source)


# ============================================================
# 15. CHAT INPUT
# ============================================================

chat_question = st.chat_input("Ask your customer support question...")

question = None


if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = ""

elif chat_question:

    question = chat_question


# ============================================================
# 16. PROCESS USER QUESTION
# ============================================================

if question:

    question = question.strip()

    if len(question) < 3:

        st.warning("Please enter at least 3 characters.")

    elif len(question) > 1000:

        st.warning("Question cannot exceed 1000 characters.")

    else:

        # Save user question

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):

            st.markdown(question)

        # Generate assistant response

        with st.chat_message("assistant"):

            with st.spinner("Searching knowledge base and generating answer..."):

                result = ask_question(
                    question,
                    top_k,
                )

            st.markdown(result["answer"])

            if result["success"]:

                st.caption(f"Response time: {result['latency']:.2f} seconds")

            else:

                st.warning("The question could not be processed successfully.")

            if result["sources"]:

                with st.expander("📚 View Sources"):

                    for index, source in enumerate(
                        result["sources"],
                        start=1,
                    ):

                        if isinstance(source, dict):

                            st.markdown(f"**Source {index}**")

                            st.write(
                                source.get("content") or source.get("text") or source
                            )

                        else:

                            st.write(source)

        # Save assistant response

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
                "latency": result["latency"],
            }
        )

        st.rerun()


# ============================================================
# 17. FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#c4b5fd;
    ">
        Crafted with ❤️ by Abhay
        <br>
        AI Customer Support Copilot |
        Intelligent Support. Genuine Care.
    </div>
    """,
    unsafe_allow_html=True,
)
