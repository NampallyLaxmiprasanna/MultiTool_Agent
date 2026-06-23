import streamlit as st
from openai import OpenAI
import requests
from datetime import datetime
import time
import os

# ==================================
# PAGE CONFIG
# ==================================

st.set_page_config(
    page_title="Agent AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# ==================================
# CUSTOM CSS
# ==================================

st.markdown("""
<style>

/* Main Layout */
.main {
    padding-top: 1rem;
}

.block-container {
    max-width: 1000px;
}

/* Animated Title */
.main-title {
    text-align: center;
    font-size: 3rem;
    font-weight: 800;
    margin-bottom: 10px;
    transition: all 0.3s ease;
}

.main-title:hover {
    transform: scale(1.02);
}

/* Chat Cards */
.stChatMessage {
    border-radius: 18px;
    padding: 10px;
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.08);
    transition: all 0.3s ease;
}

.stChatMessage:hover {
    transform: translateY(-4px);
    box-shadow: 0px 10px 25px rgba(0,0,0,0.15);
}

/* Buttons */
.stButton > button {
    border-radius: 12px;
    width: 100%;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0px 10px 20px rgba(0,0,0,0.20);
}

/* Sidebar Tool Cards */
[data-testid="stSidebar"] .stAlert {
    border-radius: 12px;
    transition: all 0.3s ease;
}

[data-testid="stSidebar"] .stAlert:hover {
    transform: scale(1.03);
    box-shadow: 0px 10px 20px rgba(0,0,0,0.15);
}

/* Input Box */
textarea,
input {
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
}

textarea:hover,
input:hover {
    box-shadow: 0px 0px 15px rgba(100,149,237,0.35);
}

textarea:focus,
input:focus {
    box-shadow: 0px 0px 20px rgba(100,149,237,0.55) !important;
}

/* Code Blocks */
pre {
    border-radius: 12px !important;
    transition: all 0.3s ease;
}

pre:hover {
    transform: scale(1.01);
}

/* Status Widget */
[data-testid="stStatusWidget"] {
    border-radius: 16px;
    transition: all 0.3s ease;
}

[data-testid="stStatusWidget"]:hover {
    transform: translateY(-3px);
}

/* Smooth Scrolling */
html {
    scroll-behavior: smooth;
}

</style>
""", unsafe_allow_html=True)

# ==================================
# OLLAMA CLIENT
# ==================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL_NAME = "qwen2.5-coder:3b"

# ==================================
# TOOLS
# ==================================

@st.cache_data(ttl=300)
def get_weather(city):
    try:
        url = f"https://wttr.in/{city}?format=%C+%t"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            return f"🌤️ Weather in {city}: {response.text}"

        return "Unable to fetch weather."

    except Exception as e:
        return str(e)


def calculate(expression):
    try:
        result = eval(expression)
        return f"🧮 Result: {result}"
    except Exception as e:
        return f"Calculation Error: {e}"


def get_time():
    return datetime.now().strftime("🕒 %d-%m-%Y %H:%M:%S")


def run_command(command):
    try:
        output = os.popen(command).read()

        if not output.strip():
            return "Command executed successfully."

        return output

    except Exception as e:
        return str(e)

# ==================================
# SIDEBAR
# ==================================

with st.sidebar:
    st.title("⚙️ Agent Tools")

    st.success("Weather Tool")
    st.success("Calculator Tool")
    st.success("Time Tool")
    st.success("Command Tool")

    st.divider()

    st.write("Model")
    st.code(MODEL_NAME)

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ==================================
# HEADER
# ==================================

st.markdown("""
<div class="main-title">
🤖 Agent AI Assistant
</div>
""", unsafe_allow_html=True)

st.info(
    "🚀 Powered by Ollama • Weather • Calculator • Time • Command Execution"
)

st.markdown(
    """
Ask anything!

Available capabilities:
- Weather
- Calculator
- Time
- General AI Chat
- Command Execution
"""
)

# ==================================
# CHAT HISTORY
# ==================================

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==================================
# USER INPUT
# ==================================

prompt = st.chat_input("Type your question here...")

if prompt:

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    start_time = time.time()

    with st.chat_message("assistant"):

        status = st.status(
            "Agent Working...",
            expanded=True
        )

        lower_prompt = prompt.lower()

        response_text = ""

        try:

            # ==================
            # WEATHER TOOL
            # ==================

            if "weather" in lower_prompt:

                status.write("Using Weather Tool...")

                city = prompt.replace(
                    "weather", ""
                ).replace(
                    "in", ""
                ).strip()

                if city:
                    response_text = get_weather(city)
                else:
                    response_text = "Please specify a city."

            # ==================
            # TIME TOOL
            # ==================

            elif "time" in lower_prompt:

                status.write("Using Time Tool...")

                response_text = get_time()

            # ==================
            # CALCULATOR TOOL
            # ==================

            elif lower_prompt.startswith("calc"):

                status.write("Using Calculator Tool...")

                expression = prompt[4:].strip()

                response_text = calculate(expression)

            # ==================
            # COMMAND TOOL
            # ==================

            elif lower_prompt.startswith("run:"):

                status.write("Running Command...")

                command = prompt.replace(
                    "run:",
                    ""
                ).strip()

                response_text = run_command(command)

            # ==================
            # OLLAMA CHAT
            # ==================

            else:

                status.write("🧠 Understanding your question...")

                status.write("⚡ Generating response...")

                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[
                        {
                            "role": "system",
                            "content":
                            "You are a helpful AI assistant."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                response_text = (
                    response
                    .choices[0]
                    .message
                    .content
                )

            status.update(
                label="Completed",
                state="complete"
            )

        except Exception as e:
            response_text = f"Error: {str(e)}"

        st.markdown(response_text)

        elapsed = time.time() - start_time

        st.success(
    f"⚡ Response generated in {elapsed:.2f} seconds"
)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response_text
        }
    )

    st.markdown("---")

st.markdown(
    """
    <div style='text-align:center; padding:10px; color:#888;'>
        🤖 Agent AI Assistant <br>
        Powered by Ollama • Streamlit • Python
    </div>
    """,
    unsafe_allow_html=True
)