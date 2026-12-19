
import streamlit as st

from document_processor import process_pdf
from rag import add_documents, campus_chat
from gemini_client import ask_gemini
from utils import clean_filename, validate_pdf, format_response


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Campus Life Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.main-title {
    text-align: center;
    font-size: 38px;
    font-weight: bold;
    color: #4A90E2;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    font-size: 17px;
    color: gray;
    margin-bottom: 25px;
}

.stChatMessage {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🎓 AI Campus Life Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your smart companion for campus life and student support'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🎓 Campus Assistant")

    st.write("Your AI-powered student support system.")

    st.divider()

    # PDF Upload
    st.subheader("📄 Upload Campus Documents")

    uploaded_files = st.file_uploader(
        "Upload campus PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "📚 Process Documents",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning("Please upload PDF documents first.")

        else:

            total_chunks = 0

            progress = st.progress(0)

            for index, uploaded_file in enumerate(uploaded_files):

                filename = clean_filename(uploaded_file.name)

                try:

                    chunks = process_pdf(
                        uploaded_file.getvalue()
                    )

                    if not chunks:

                        st.warning(
                            f"No readable text found in {filename}"
                        )

                    else:

                        count = add_documents(
                            chunks,
                            filename
                        )

                        total_chunks += count

                        st.success(
                            f"{filename}: {count} chunks added"
                        )

                except Exception as e:

                    st.error(
                        f"Error processing {filename}: {str(e)}"
                    )

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

            st.success(
                f"Document processing completed! "
                f"Total chunks added: {total_chunks}"
            )

    st.divider()

    # Features
    st.subheader("✨ Campus Features")

    st.markdown("""
    - 📚 Academic Information
    - 🏠 Hostel Information
    - 🍽️ Canteen Information
    - 🚌 Transportation
    - 🏫 Campus Facilities
    - 🎉 Events and Activities
    - 📖 Library Information
    - 👨‍🎓 Student Support
    - 📝 Examination Information
    """)

    st.divider()

    # Settings
    st.subheader("⚙️ Settings")

    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.rerun()

    st.caption("LLM Provider: Google Gemini API")
    st.caption("Powered by Gemini + RAG")


# ==========================================
# MAIN CHAT INTERFACE
# ==========================================

st.subheader("💬 Chat with Your Campus Assistant")

st.write(
    "Ask questions about your college, campus facilities, "
    "hostel, academics, library, events and student life."
)


# ==========================================
# SUGGESTED QUESTIONS
# ==========================================

st.markdown("### 💡 Suggested Questions")

suggestions = [
    "What are the library facilities?",
    "What are the hostel rules?",
    "How can I get academic information?",
    "What campus facilities are available?"
]

columns = st.columns(4)

for index, question in enumerate(suggestions):

    with columns[index]:

        if st.button(
            question,
            use_container_width=True
        ):

            st.session_state.selected_question = question


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# PROCESS USER QUESTION
# ==========================================

user_question = st.chat_input(
    "Ask anything about campus life..."
)

if "selected_question" in st.session_state:

    user_question = st.session_state.selected_question

    del st.session_state.selected_question


if user_question:

    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):

        with st.spinner("🤖 Gemini is thinking..."):

            try:

                answer = campus_chat(user_question)

                answer = format_response(answer)

            except Exception as e:

                answer = (
                    "Sorry, something went wrong while "
                    f"processing your question: {str(e)}"
                )

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# ==========================================
# GENERAL GEMINI CHAT
# ==========================================

st.divider()

with st.expander("🌐 Ask a General Student-Life Question"):

    st.write(
        "Ask general questions that do not require "
        "your uploaded campus documents."
    )

    general_question = st.text_input(
        "Enter your question",
        key="general_question"
    )

    if st.button("Ask Gemini", key="general_ask"):

        if general_question.strip():

            with st.spinner("Gemini is generating an answer..."):

                try:

                    response = ask_gemini(general_question)

                    st.markdown(response)

                except Exception as e:

                    st.error(f"Gemini API Error: {str(e)}")

        else:

            st.warning("Please enter a question.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center; color:gray;">
    🎓 AI Campus Life Assistant<br>
    Powered by Google Gemini API<br>
    Helping students make campus life easier.
</div>
""", unsafe_allow_html=True)
