
# ==========================================
# 1. IMPORT REQUIRED LIBRARIES
# ==========================================

import os
# Used to access environment variables

import streamlit as st
# Used to create the chatbot web interface

from dotenv import load_dotenv
# Used to load API keys from the .env file

from groq import Groq
# Used to connect our application with Groq API


# ==========================================
# 2. LOAD API KEY
# ==========================================

load_dotenv()
# Loads environment variables from the .env file

api_key = os.getenv("GROQ_API_KEY")
# Retrieves the Groq API key from environment variables


# ==========================================
# 3. STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Health Chatbot",
    page_icon="🩺"
)
# Sets browser tab title and icon

st.title("🩺 Health Assistant")
# Displays the main application title

st.caption("Ask general health-related questions.")
# Displays a short description below the title


# ==========================================
# 4. VALIDATE API KEY
# ==========================================

if not api_key:
    st.error("API key not found. Add GROQ_API_KEY to your .env file.")
    # Displays an error if the API key is missing

    st.stop()
    # Stops application execution


# ==========================================
# 5. CONNECT TO GROQ
# ==========================================

client = Groq(api_key=api_key)
# Creates a Groq client using the API key


# ==========================================
# 6. SELECT LLM MODEL
# ==========================================

model_choice = st.selectbox(
    "Choose your LLM model",
    [
        "openai/gpt-oss-120b",
        "YOUR_ACTIVE_LLAMA_MODEL_ID"
    ]
)
# Allows users to select an LLM model
# Replace the placeholder with a currently supported Llama model ID


# ==========================================
# 7. DEFINE SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a Python Programming Assistant chatbot.

Rules:

1. Answer ONLY Python programming-related questions.

2. Explain Python concepts using simple English.

3. Provide Python code examples whenever necessary.

4. Explain the code line by line when requested.

5. Help students understand errors and debugging.

6. Do not provide solutions in other programming languages.

7. Explain the logic before providing complex code.

8. If users ask unrelated questions, politely reject them.

9. Encourage students to practice coding.

10. Keep answers simple and beginner-friendly.

11. Avoid unnecessary explanations.

12. Keep answers within 50-100 words unless code is required.
"""
# Defines the role, behaviour and limitations of the chatbot


# ==========================================
# 8. INITIALIZE CHAT MEMORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []
    # Creates an empty list to store conversation history
    # Session state maintains data across Streamlit reruns


# ==========================================
# 9. DISPLAY PREVIOUS CONVERSATION
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        # Creates a user or assistant chat bubble

        st.markdown(message["content"])
        # Displays the previous message content


# ==========================================
# 10. CAPTURE USER INPUT
# ==========================================

user_input = st.chat_input("Ask a health question...")
# Creates a chat input box to receive user questions


# ==========================================
# 11. PROCESS USER INPUT
# ==========================================

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )
    # Stores the latest user message in chat history

    with st.chat_message("user"):
        st.markdown(user_input)
        # Displays the user's message on the screen


    # ======================================
    # 12. PREPARE CONVERSATION
    # ======================================

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]
    # Adds system instructions to the conversation

    conversation.extend(st.session_state.messages)
    # Adds previous user and assistant messages
    # Maintains conversational context


    # ======================================
    # 13. CALL GROQ API
    # ======================================

    with st.chat_message("assistant"):

        try:

            with st.spinner("Thinking..."):
                # Displays a loading message while waiting

                response = client.chat.completions.create(
                    model=model_choice,
                    # Specifies the selected LLM

                    messages=conversation,
                    # Sends system prompt and chat history

                    temperature=0.3,
                    # Controls randomness in generated responses

                    max_tokens=1024
                    # Limits maximum generated tokens
                )

            # ==================================
            # 14. EXTRACT LLM RESPONSE
            # ==================================

            answer = response.choices[0].message.content
            # Extracts generated text from API response

            if not answer:
                answer = "Sorry, I couldn't generate a response."
                # Handles an empty model response

            st.markdown(answer)
            # Displays the generated answer in Streamlit


            # ==================================
            # 15. SAVE ASSISTANT RESPONSE
            # ==================================

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )
            # Stores assistant response in chat history


        except Exception as e:

            st.error(f"Unable to get a response: {e}")
            # Displays API or application errors


# ==========================================
# 16. CLEAR CHAT HISTORY
# ==========================================

if st.button("Clear chat"):

    st.session_state.messages = []
    # Removes all previous conversation messages

    st.rerun()
    # Refreshes the application with an empty chat
