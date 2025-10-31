import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")

st.title("Ask Chatbot!")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).markdown(msg["content"])

# Get user input
user_input = st.chat_input("Ask something...")

if user_input:
    # Append user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.chat_message("user").markdown(user_input)

    try:
        # Send request to backend
        response = requests.post(f"{BACKEND_URL}/api/v1/chat/", json={"message": user_input})
        
        if response.status_code == 200:
            data = response.json()

            # Support backend returning dict with "answer" and optional "sources"
            answer = data.get("answer") if isinstance(data, dict) else data

            # Append assistant response to chat history and display it
            st.session_state.messages.append({"role": "assistant", "content": answer})
            st.chat_message("assistant").markdown(answer)

            # Optionally display sources if provided
            sources = data.get("sources", None) if isinstance(data, dict) else []
            if sources:
                st.markdown("**Sources:**")
                if isinstance(sources, str):
                    sources = [sources]
                for src in sources:
                    st.markdown(f"• {src}")

        else:
            st.error(f"Error from backend: {response.text}")

    except Exception as e:
        st.error(f"Request failed: {e}")
