# import time
# import requests
# import streamlit as st

# # =====================================================
# # 1. PAGE CONFIGURATION
# # =====================================================

# st.set_page_config(
#     page_title="AI Customer Support Copilot",
#     page_icon="🤖",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# # =====================================================
# # 2. API CONFIGURATION
# # =====================================================

# API_URL = "http://127.0.0.1:8000"

# HEALTH_URL = f"{API_URL}/health"
# ASK_URL = f"{API_URL}/ask"
# REBUILD_URL = f"{API_URL}/rebuild"

# # =====================================================
# # 3. COMPLETE PURPLE AI DESIGN
# # =====================================================

# st.markdown(
#     """
#     <style>

#     /* MAIN BACKGROUND */

#     .stApp {
#         background:
#             linear-gradient(
#                 135deg,
#                 #171033 0%,
#                 #32145e 48%,
#                 #7026a8 100%
#             );
#         color: white;
#     }

#     [data-testid="stAppViewContainer"] {
#         background: transparent;
#     }

#     [data-testid="stHeader"] {
#         background: transparent;
#     }

#     /* SIDEBAR */

#     [data-testid="stSidebar"] {
#         background: #160d30;
#         border-right: 1px solid rgba(190,130,255,0.3);
#     }

#     [data-testid="stSidebar"] * {
#         color: #eee2ff;
#     }

#     /* GENERAL TEXT */

#     h1, h2, h3, p, label {
#         color: white !important;
#     }

#     /* PREMIUM HERO HEADER */

#     .hero {
#         position: relative;
#         overflow: hidden;
#         padding: 45px 40px;
#         border-radius: 24px;

#         background:
#             radial-gradient(
#                 circle at 85% 20%,
#                 rgba(190, 100, 255, 0.30),
#                 transparent 30%
#             ),
#             linear-gradient(
#                 120deg,
#                 rgba(36, 15, 75, 0.95),
#                 rgba(91, 37, 145, 0.85),
#                 rgba(42, 20, 95, 0.95)
#             );

#         border: 1px solid rgba(205,160,255,0.35);

#         box-shadow:
#             0 15px 50px rgba(0,0,0,0.25),
#             inset 0 0 35px rgba(180,100,255,0.08);

#         margin-bottom: 30px;
#     }

#     .hero-badge {
#         display: inline-block;
#         padding: 7px 15px;
#         border-radius: 30px;

#         background: rgba(190,120,255,0.16);
#         border: 1px solid rgba(220,180,255,0.35);

#         color: #e7caff;
#         font-size: 12px;
#         font-weight: 700;
#         letter-spacing: 1.5px;

#         margin-bottom: 18px;
#     }

#     .hero-title {
#         font-size: 43px;
#         font-weight: 800;
#         letter-spacing: -1.5px;
#         line-height: 1.2;

#         background: linear-gradient(
#             90deg,
#             #ffffff,
#             #e6c5ff,
#             #bd7aff
#         );

#         -webkit-background-clip: text;
#         -webkit-text-fill-color: transparent;

#         margin-bottom: 15px;
#     }

#     .hero-description {
#         color: #e5d8fa !important;
#         font-size: 17px;
#         line-height: 1.7;
#         max-width: 750px;
#     }

#     .hero-highlight {
#         color: #ffffff;
#         font-weight: 700;
#     }

#     .hero-footer {
#         margin-top: 25px;
#         padding-top: 18px;

#         border-top: 1px solid rgba(255,255,255,0.15);

#         color: #d8c0f7;
#         font-size: 13px;
#     }

#     /* METRIC CARDS */

#     [data-testid="stMetric"] {
#         background: rgba(255,255,255,0.09);
#         padding: 18px;
#         border-radius: 15px;
#         border: 1px solid rgba(255,255,255,0.16);
#     }

#     [data-testid="stMetricLabel"] {
#         color: #d8c5ff !important;
#     }

#     [data-testid="stMetricValue"] {
#         color: white !important;
#     }

#     /* BUTTONS */

#     .stButton button {
#         background: linear-gradient(
#             90deg,
#             #8739d5,
#             #b45cf0
#         );

#         color: white;
#         border: 1px solid rgba(255,255,255,0.12);
#         border-radius: 10px;
#         font-weight: 600;
#         padding: 8px 16px;
#         transition: 0.2s ease;
#     }

#     .stButton button:hover {
#         background: linear-gradient(
#             90deg,
#             #a14be9,
#             #ca7aff
#         );

#         color: white;
#         border: 1px solid white;
#     }

#     /* CHAT MESSAGES */

#     [data-testid="stChatMessage"] {
#         background: rgba(255,255,255,0.08);
#         border: 1px solid rgba(255,255,255,0.12);
#         border-radius: 15px;
#         padding: 15px;
#         margin-bottom: 12px;
#     }

#     /* CHAT INPUT */

#     [data-testid = "stBottomBlockContainer]{
#         background : red
#     }

#     [data-testid="stChatInput"] {
#         background: white;
#         border-radius: 12px;
#     }

#     [data-testid="stChatInput"] textarea {
#         background: rgba(255,255,255,0.08);
#         color: white !important;
#     }

#     /* EXPANDER */

#     [data-testid="stExpander"] {
#         background: rgba(255,255,255,0.07);
#         border-radius: 12px;
#         border: 1px solid rgba(255,255,255,0.15);
#     }

#     /* WELCOME CARD */

#     .welcome-card {
#         background: rgba(255,255,255,0.09);
#         padding: 25px;
#         border-radius: 16px;
#         border: 1px solid rgba(255,255,255,0.15);
#         margin-bottom: 20px;
#     }

#     /* SOURCE CARD */

#     .source-card {
#         background: rgba(255,255,255,0.08);
#         border-left: 4px solid #bd79ff;
#         padding: 12px;
#         border-radius: 8px;
#         margin: 8px 0;
#         color: white;
#     }

#     /* FOOTER */

#     .footer {
#         text-align: center;
#         color: #d5c2f5;
#         padding: 25px;
#         font-size: 12px;
#     }

#     /* MOBILE RESPONSIVENESS */

#     @media (max-width: 768px) {

#         .hero {
#             padding: 28px 22px;
#         }

#         .hero-title {
#             font-size: 29px;
#         }

#         .hero-description {
#             font-size: 14px;
#         }

#     }

#     </style>
#     """,
#     unsafe_allow_html=True,
# )


# # =====================================================
# # 4. SESSION STATE
# # =====================================================

# DEFAULTS = {
#     "messages": [],
#     "total_questions": 0,
#     "total_latency": 0.0,
#     "last_latency": 0.0,
#     "pending_question": None,
# }

# for key, value in DEFAULTS.items():

#     if key not in st.session_state:
#         st.session_state[key] = value


# # =====================================================
# # 5. BACKEND HEALTH CHECK
# # =====================================================


# def check_api():

#     try:

#         response = requests.get(HEALTH_URL, timeout=5)

#         response.raise_for_status()

#         return response.json()

#     except (requests.RequestException, ValueError):

#         return None


# # =====================================================
# # 6. ASK QUESTION API
# # =====================================================


# def ask_question(question, top_k=3):

#     start = time.perf_counter()

#     try:

#         response = requests.post(
#             ASK_URL, json={"question": question, "top_k": top_k}, timeout=120
#         )

#         response.raise_for_status()

#         data = response.json()

#         elapsed = (time.perf_counter() - start) * 1000

#         latency = data.get("latency_ms", elapsed)

#         return True, data, float(latency), None

#     except requests.exceptions.Timeout:

#         return False, None, 0, "Backend request timed out."

#     except requests.exceptions.ConnectionError:

#         return False, None, 0, "Cannot connect to the backend."

#     except requests.exceptions.HTTPError as error:

#         try:
#             detail = response.json().get("detail", str(error))
#         except ValueError:
#             detail = str(error)

#         return False, None, 0, detail

#     except (requests.RequestException, ValueError) as error:

#         return False, None, 0, str(error)


# # =====================================================
# # 7. REBUILD KNOWLEDGE BASE
# # =====================================================


# def rebuild_knowledge_base():

#     response = requests.post(REBUILD_URL, timeout=300)

#     response.raise_for_status()

#     return response.json()


# # =====================================================
# # 8. SOURCE DISPLAY
# # =====================================================


# def display_sources(sources):

#     if not sources:

#         st.caption("No source information returned.")

#         return

#     if isinstance(sources, dict):

#         sources = [sources]

#     if isinstance(sources, str):

#         st.write(sources)

#         return

#     if not isinstance(sources, list):

#         st.write(sources)

#         return

#     with st.expander(f"📚 View Sources ({len(sources)})"):

#         for index, source in enumerate(sources, 1):

#             if isinstance(source, dict):

#                 source_id = source.get("id", "N/A")

#                 filename = source.get("source", "N/A")

#                 category = source.get("category", "N/A")

#                 score = source.get("score", "N/A")

#                 st.markdown(
#                     f"""
#                     <div class="source-card">

#                         <b>Source {index}</b><br>

#                         ID: {source_id}<br>

#                         File: {filename}<br>

#                         Category: {category}<br>

#                         Score: {score}

#                     </div>
#                     """,
#                     unsafe_allow_html=True,
#                 )

#             else:

#                 st.write(source)


# # =====================================================
# # 9. GET BACKEND STATUS
# # =====================================================

# health = check_api()

# api_online = health is not None

# records_loaded = health.get("records_loaded", 0) if health else 0

# dense_enabled = health.get("dense_retrieval_enabled", False) if health else False

# average_latency = (
#     st.session_state.total_latency / st.session_state.total_questions
#     if st.session_state.total_questions > 0
#     else 0
# )


# # =====================================================
# # 10. SIDEBAR
# # =====================================================

# with st.sidebar:

#     st.title("🤖 Abhay AI Copilot")

#     st.caption("Customer Support Intelligence")

#     st.divider()

#     if api_online:

#         st.success("🟢 Backend Connected")

#     else:

#         st.error("🔴 Backend Disconnected")

#     st.write(
#         "Retrieval Mode:", "Dense Retrieval" if dense_enabled else "Standard Retrieval"
#     )

#     st.divider()

#     st.subheader("📊 Session Analytics")

#     st.metric("Total Questions", st.session_state.total_questions)

#     st.metric("Average Response", f"{average_latency:.0f} ms")

#     st.metric("Last Response", f"{st.session_state.last_latency:.0f} ms")

#     st.divider()

#     if st.button("🔄 Reload Knowledge Base", use_container_width=True):

#         if not api_online:

#             st.error("Backend is not connected.")

#         else:

#             try:

#                 with st.spinner("Reloading datasets..."):

#                     result = rebuild_knowledge_base()

#                 st.success(
#                     "Knowledge base reloaded! "
#                     f"Records: {result.get('records_loaded', 'Updated')}"
#                 )

#                 st.rerun()

#             except requests.RequestException as error:

#                 st.error(f"Reload failed: {error}")

#     if st.button("🗑️ Clear Conversation", use_container_width=True):

#         st.session_state.messages = []
#         st.session_state.total_questions = 0
#         st.session_state.total_latency = 0.0
#         st.session_state.last_latency = 0.0
#         st.session_state.pending_question = None

#         st.rerun()

#     if st.button("🔍 Check API Status", use_container_width=True):

#         st.rerun()


# # =====================================================
# # 11. PREMIUM AI HERO HEADER
# # =====================================================

# st.markdown(
#     """
#     <div class="hero">

#     <div class="hero-badge">
#         ✦ INTELLIGENT AI SUPPORT PLATFORM
#     </div>

#     <div class="hero-title">
#         🤖 AI Customer Support Copilot with Abhay
#     </div>

#     <div class="hero-description">
#         Your intelligent support assistant, powered by
#     <span class="hero-highlight">
#         Retrieval-Augmented Generation (RAG)
#     </span>,
#         designed to deliver relevant, knowledge-grounded answers.
#     <br><br>
#         Get assistance with
#     <span class="hero-highlight">
#             Products · Orders · Payments · Shipping · Refunds · Policies
#     </span>
#         — all in one place.
#     </div>

#     <div class="hero-footer">
#         ✨ AI-Powered &nbsp; | &nbsp;
#         📚 Knowledge-Based &nbsp; | &nbsp;
#         ⚡ Real-Time Responses
#     </div>

#     </div>
#         """,
#     unsafe_allow_html=True,
# )


# # =====================================================
# # 12. DASHBOARD OVERVIEW
# # =====================================================

# st.subheader("📊 Dashboard Overview")

# col1, col2, col3, col4 = st.columns(4)

# with col1:

#     st.metric("Questions Asked", st.session_state.total_questions)

# with col2:

#     st.metric("Knowledge Records", records_loaded)

# with col3:

#     st.metric("Average Latency", f"{average_latency:.0f} ms")

# with col4:

#     st.metric("API Status", "Online" if api_online else "Offline")

# st.divider()


# # =====================================================
# # 13. CHAT SECTION
# # =====================================================

# st.subheader("💬 Customer Support Chat")


# # =====================================================
# # 14. WELCOME SCREEN
# # =====================================================

# if not st.session_state.messages:

#     st.markdown(
#         """
#         <div class="welcome-card">

#         <h3>👋 Welcome to your AI Copilot!</h3>

#         <p>
#             I can help you find answers from your
#             customer support knowledge base.
#         </p>

#         <p>
#             Select a suggested question below or
#             type your own question.
#         </p>

#          </div>
#         """,
#         unsafe_allow_html=True,
#     )

#     st.subheader("✨ Suggested Questions")

#     suggestions = [
#         "How can I track my order?",
#         "What is the refund policy?",
#         "How can I check product availability?",
#         "How do I apply a coupon?",
#         "What payment methods are supported?",
#         "How can I return a product?",
#     ]

#     for i in range(0, len(suggestions), 2):

#         col1, col2 = st.columns(2)

#         with col1:

#             question = suggestions[i]

#             if st.button(question, key=f"suggestion_{i}", use_container_width=True):

#                 st.session_state.pending_question = question

#                 st.rerun()

#         if i + 1 < len(suggestions):

#             with col2:

#                 question = suggestions[i + 1]

#                 if st.button(
#                     question, key=f"suggestion_{i+1}", use_container_width=True
#                 ):

#                     st.session_state.pending_question = question

#                     st.rerun()


# # =====================================================
# # 15. CHAT HISTORY
# # =====================================================

# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):

#         st.markdown(message["content"])

#         if message["role"] == "assistant":

#             if message.get("latency") is not None:

#                 st.caption(f"⏱️ Response time: " f"{message['latency']:.0f} ms")

#             if message.get("sources"):

#                 display_sources(message["sources"])


# # =====================================================
# # 16. CHAT INPUT
# # =====================================================

# typed_question = st.chat_input("Ask your customer support question...")

# question = typed_question

# if st.session_state.pending_question:

#     question = st.session_state.pending_question

#     st.session_state.pending_question = None


# # =====================================================
# # 17. PROCESS USER QUESTION
# # =====================================================

# if question:

#     question = question.strip()

#     if len(question) < 3:

#         st.warning("Please enter a meaningful question.")

#     elif len(question) > 500:

#         st.warning("Question must not exceed 500 characters.")

#     elif not api_online:

#         st.error(
#             "Backend is disconnected. Start your FastAPI server " "and refresh the app."
#         )

#     else:

#         st.session_state.messages.append({"role": "user", "content": question})

#         with st.chat_message("user"):

#             st.markdown(question)

#         with st.chat_message("assistant"):

#             with st.spinner("🤖 Copilot is searching for an answer..."):

#                 success, data, latency, error = ask_question(question, top_k=3)

#             if success:

#                 answer = data.get("answer", "No answer was returned by the backend.")

#                 sources = data.get("sources", [])

#                 status = data.get("status", "success")

#                 st.markdown(answer)

#                 st.caption(f"⏱️ Response time: {latency:.0f} ms")

#                 if sources:

#                     display_sources(sources)

#                 # UPDATE ANALYTICS

#                 st.session_state.total_questions += 1

#                 st.session_state.total_latency += latency

#                 st.session_state.last_latency = latency

#                 # SAVE ASSISTANT RESPONSE

#                 st.session_state.messages.append(
#                     {
#                         "role": "assistant",
#                         "content": answer,
#                         "sources": sources,
#                         "latency": latency,
#                         "status": status,
#                     }
#                 )

#             else:

#                 error_message = (
#                     "Sorry, I could not process your question. " f"Details: {error}"
#                 )

#                 st.error(error_message)

#                 st.session_state.messages.append(
#                     {
#                         "role": "assistant",
#                         "content": error_message,
#                         "sources": [],
#                         "latency": None,
#                     }
#                 )


# # =====================================================
# # 18. FOOTER
# # =====================================================

# st.markdown(
#     """
#     <div class="footer">

#     AI Customer Support Copilot

#     <br>

#     Powered by FastAPI | Python | Streamlit | RAG | Build by ❤️ with Abhay

#     </div>
#     """,
#     unsafe_allow_html=True,
# )


import time
import requests
import streamlit as st

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Customer Support Copilot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# 2. API CONFIGURATION
# =====================================================

# Local development uses localhost.
# Cloud deployment uses Streamlit Secrets.

try:

    API_URL = st.secrets["API_BASE_URL"].strip().rstrip("/")

except (KeyError, FileNotFoundError):

    API_URL = "http://127.0.0.1:8000"


HEALTH_URL = f"{API_URL}/health"
ASK_URL = f"{API_URL}/ask"
REBUILD_URL = f"{API_URL}/rebuild"


# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #171033 0%,
            #32145e 48%,
            #7026a8 100%
        );
        color: white;
    }

    [data-testid="stAppViewContainer"] {
        background: transparent;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: #160d30;
        border-right: 1px solid rgba(190,130,255,0.3);
    }

    [data-testid="stSidebar"] * {
        color: #eee2ff;
    }

    h1, h2, h3, p, label {
        color: white !important;
    }

    .hero {
        padding: 45px 40px;
        border-radius: 24px;

        background:
            radial-gradient(
                circle at 85% 20%,
                rgba(190,100,255,0.30),
                transparent 30%
            ),
            linear-gradient(
                120deg,
                rgba(36,15,75,0.95),
                rgba(91,37,145,0.85),
                rgba(42,20,95,0.95)
            );

        border: 1px solid rgba(205,160,255,0.35);

        box-shadow: 0 15px 50px rgba(0,0,0,0.25);

        margin-bottom: 30px;
    }

    .hero-badge {
        display: inline-block;
        padding: 7px 15px;
        border-radius: 30px;

        background: rgba(190,120,255,0.16);
        border: 1px solid rgba(220,180,255,0.35);

        color: #e7caff;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;

        margin-bottom: 18px;
    }

    .hero-title {
        font-size: 43px;
        font-weight: 800;
        line-height: 1.2;

        background: linear-gradient(
            90deg,
            #ffffff,
            #e6c5ff,
            #bd7aff
        );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;

        margin-bottom: 15px;
    }

    .hero-description {
        color: #e5d8fa !important;
        font-size: 17px;
        line-height: 1.7;
        max-width: 750px;
    }

    .hero-footer {
        margin-top: 25px;
        padding-top: 18px;

        border-top: 1px solid rgba(255,255,255,0.15);

        color: #d8c0f7;
        font-size: 13px;
    }

    [data-testid="stMetric"] {
        background: rgba(255,255,255,0.09);
        padding: 18px;
        border-radius: 15px;
        border: 1px solid rgba(255,255,255,0.16);
    }

    [data-testid="stMetricLabel"] {
        color: #d8c5ff !important;
    }

    [data-testid="stMetricValue"] {
        color: white !important;
    }

    .stButton button {
        background: linear-gradient(
            90deg,
            #8739d5,
            #b45cf0
        );

        color: white;
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 10px;
        font-weight: 600;
        padding: 8px 16px;
    }

    .stButton button:hover {
        background: linear-gradient(
            90deg,
            #a14be9,
            #ca7aff
        );

        color: white;
        border: 1px solid white;
    }

    [data-testid="stChatMessage"] {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border-radius: 12px;
    }

    [data-testid="stExpander"] {
        background: rgba(255,255,255,0.07);
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.15);
    }

    .welcome-card {
        background: rgba(255,255,255,0.09);
        padding: 25px;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.15);
        margin-bottom: 20px;
    }

    .source-card {
        background: rgba(255,255,255,0.08);
        border-left: 4px solid #bd79ff;
        padding: 12px;
        border-radius: 8px;
        margin: 8px 0;
        color: white;
    }

    .footer {
        text-align: center;
        color: #d5c2f5;
        padding: 25px;
        font-size: 12px;
    }

    @media (max-width: 768px) {

        .hero {
            padding: 28px 22px;
        }

        .hero-title {
            font-size: 29px;
        }

        .hero-description {
            font-size: 14px;
        }

    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# 4. SESSION STATE
# =====================================================

DEFAULTS = {
    "messages": [],
    "total_questions": 0,
    "total_latency": 0.0,
    "last_latency": 0.0,
    "pending_question": None,
}

for key, value in DEFAULTS.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =====================================================
# 5. BACKEND HEALTH CHECK
# =====================================================


def check_api():

    try:

        response = requests.get(HEALTH_URL, timeout=15)

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "healthy":
            return None, "Backend returned an unhealthy status."

        return data, None

    except requests.exceptions.Timeout:

        return None, "Backend health check timed out."

    except requests.exceptions.ConnectionError:

        return None, "Cannot connect to the FastAPI backend."

    except requests.exceptions.RequestException as error:

        return None, str(error)

    except ValueError:

        return None, "Backend returned an invalid JSON response."


# =====================================================
# 6. ASK QUESTION API
# =====================================================


def ask_question(question, top_k=3):

    start = time.perf_counter()

    try:

        response = requests.post(
            ASK_URL, json={"question": question, "top_k": top_k}, timeout=120
        )

        response.raise_for_status()

        data = response.json()

        elapsed = (time.perf_counter() - start) * 1000

        latency = data.get("latency_ms", elapsed)

        return (True, data, float(latency), None)

    except requests.exceptions.Timeout:

        return False, None, 0, "Backend request timed out."

    except requests.exceptions.ConnectionError:

        return False, None, 0, "Cannot connect to the backend."

    except requests.exceptions.HTTPError as error:

        try:

            detail = response.json().get("detail", str(error))

        except ValueError:

            detail = str(error)

        return False, None, 0, detail

    except (requests.RequestException, ValueError) as error:

        return False, None, 0, str(error)


# =====================================================
# 7. REBUILD KNOWLEDGE BASE
# =====================================================


def rebuild_knowledge_base():

    response = requests.post(REBUILD_URL, timeout=300)

    response.raise_for_status()

    return response.json()


# =====================================================
# 8. SOURCE DISPLAY
# =====================================================


def display_sources(sources):

    if not sources:

        st.caption("No source information returned.")

        return

    if isinstance(sources, dict):

        sources = [sources]

    if isinstance(sources, str):

        st.write(sources)
        return

    if not isinstance(sources, list):

        st.write(sources)
        return

    with st.expander(f"📚 View Sources ({len(sources)})"):

        for index, source in enumerate(sources, 1):

            if isinstance(source, dict):

                source_id = source.get("id", "N/A")

                filename = source.get("source", "N/A")

                category = source.get("category", "N/A")

                score = source.get("score", "N/A")

                st.markdown(
                    f"""
                    <div class="source-card">

                    <b>Source {index}</b><br>

                    ID: {source_id}<br>

                    File: {filename}<br>

                    Category: {category}<br>

                    Score: {score}

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                st.write(source)


# =====================================================
# 9. BACKEND STATUS
# =====================================================

health, health_error = check_api()

api_online = health is not None

records_loaded = health.get("records_loaded", 0) if health else 0

dense_enabled = health.get("dense_retrieval_enabled", False) if health else False

average_latency = (
    st.session_state.total_latency / st.session_state.total_questions
    if st.session_state.total_questions > 0
    else 0
)


# =====================================================
# 10. SIDEBAR
# =====================================================

with st.sidebar:

    st.title("🤖 Abhay AI Copilot")

    st.caption("Customer Support Intelligence")

    st.divider()

    if api_online:

        st.success("🟢 Backend Connected")

    else:

        st.error("🔴 Backend Disconnected")

        st.caption(health_error or "Unknown backend error")

    st.divider()

    st.write(
        "Retrieval Mode:", "Dense Retrieval" if dense_enabled else "Standard Retrieval"
    )

    st.divider()

    st.subheader("📊 Session Analytics")

    st.metric("Total Questions", st.session_state.total_questions)

    st.metric("Average Response", f"{average_latency:.0f} ms")

    st.metric("Last Response", f"{st.session_state.last_latency:.0f} ms")

    st.divider()

    if st.button("🔍 Check API Status", use_container_width=True):

        st.rerun()

    if st.button("🔄 Reload Knowledge Base", use_container_width=True):

        if not api_online:

            st.error("Backend is not connected.")

        else:

            try:

                with st.spinner("Reloading datasets..."):

                    result = rebuild_knowledge_base()

                st.success(
                    "Knowledge base reloaded! "
                    f"Records: {result.get('records_loaded', 0)}"
                )

                st.rerun()

            except requests.RequestException as error:

                st.error(f"Reload failed: {error}")

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []

        st.session_state.total_questions = 0

        st.session_state.total_latency = 0.0

        st.session_state.last_latency = 0.0

        st.session_state.pending_question = None

        st.rerun()


# =====================================================
# 11. HERO HEADER
# =====================================================

st.markdown(
    """
    <div class="hero">

        <div class="hero-badge">
            ✦ INTELLIGENT AI SUPPORT PLATFORM
        </div>

        <div class="hero-title">
            🤖 AI Customer Support Copilot with Abhay
        </div>

        <div class="hero-description">

            Your intelligent support assistant, powered by

            <b>Retrieval-Augmented Generation (RAG)</b>,

            designed to deliver relevant,
            knowledge-grounded answers.

            <br><br>

            Get assistance with

            <b>
            Products · Orders · Payments · Shipping · Refunds · Policies
            </b>

            — all in one place.

        </div>

        <div class="hero-footer">

            ✨ AI-Powered |
            📚 Knowledge-Based |
            ⚡ Real-Time Responses

        </div>

    </div>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# 12. DASHBOARD
# =====================================================

st.subheader("📊 Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric("Questions Asked", st.session_state.total_questions)

with col2:

    st.metric("Knowledge Records", records_loaded)

with col3:

    st.metric("Average Latency", f"{average_latency:.0f} ms")

with col4:

    st.metric("API Status", "Online" if api_online else "Offline")

st.divider()


# =====================================================
# 13. CHAT SECTION
# =====================================================

st.subheader("💬 Customer Support Chat")


# =====================================================
# 14. WELCOME SCREEN
# =====================================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="welcome-card">

            <h3>👋 Welcome to your AI Copilot!</h3>

            <p>
                I can help you find answers from your
                customer support knowledge base.
            </p>

            <p>
                Select a suggested question below or
                type your own question.
            </p>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("✨ Suggested Questions")

    suggestions = [
        "How can I track my order?",
        "What is the refund policy?",
        "How can I check product availability?",
        "How do I apply a coupon?",
        "What payment methods are supported?",
        "How can I return a product?",
    ]

    for i in range(0, len(suggestions), 2):

        col1, col2 = st.columns(2)

        with col1:

            question_text = suggestions[i]

            if st.button(
                question_text, key=f"suggestion_{i}", use_container_width=True
            ):

                st.session_state.pending_question = question_text

                st.rerun()

        if i + 1 < len(suggestions):

            with col2:

                question_text = suggestions[i + 1]

                if st.button(
                    question_text, key=f"suggestion_{i+1}", use_container_width=True
                ):

                    st.session_state.pending_question = question_text

                    st.rerun()


# =====================================================
# 15. CHAT HISTORY
# =====================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("latency") is not None:

                st.caption(f"⏱️ Response time: " f"{message['latency']:.0f} ms")

            if message.get("sources"):

                display_sources(message["sources"])


# =====================================================
# 16. CHAT INPUT
# =====================================================

typed_question = st.chat_input("Ask your customer support question...")

question = typed_question

if st.session_state.pending_question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None


# =====================================================
# 17. PROCESS USER QUESTION
# =====================================================

if question:

    question = question.strip()

    if len(question) < 3:

        st.warning("Please enter a meaningful question.")

    elif len(question) > 1000:

        st.warning("Question must not exceed 1000 characters.")

    else:

        # Recheck backend immediately before sending.
        current_health, current_error = check_api()

        if current_health is None:

            st.error("Backend Disconnected: " f"{current_error}")

        else:

            st.session_state.messages.append({"role": "user", "content": question})

            with st.chat_message("user"):

                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("🤖 Copilot is searching for an answer..."):

                    success, data, latency, error = ask_question(question, top_k=3)

                if success:

                    answer = data.get(
                        "answer", "No answer was returned by the backend."
                    )

                    sources = data.get("sources", [])

                    status = data.get("status", "success")

                    st.markdown(answer)

                    st.caption(f"⏱️ Response time: {latency:.0f} ms")

                    if sources:

                        display_sources(sources)

                    # Analytics

                    st.session_state.total_questions += 1

                    st.session_state.total_latency += latency

                    st.session_state.last_latency = latency

                    # Save assistant response

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                            "latency": latency,
                            "status": status,
                        }
                    )

                else:

                    error_message = (
                        "Sorry, I could not process your question. " f"Details: {error}"
                    )

                    st.error(error_message)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                            "sources": [],
                            "latency": None,
                        }
                    )


# =====================================================
# 18. FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer">

        AI Customer Support Copilot

        <br><br>

        Powered by FastAPI | Python | Streamlit | RAG

        <br>

        Built with ❤️ by Abhay

    </div>
    """,
    unsafe_allow_html=True,
)
