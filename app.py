"""
Resume Optimizer Application
-----------------------------
A Streamlit web application that uses AI to optimize resumes for specific job descriptions.
Supports Groq and OpenAI APIs with automatic fallback.

Author: Raja
Date: 2025
"""

import os
import streamlit as st
from markdown import markdown
from utils.llm_utils import getUploadedFileText, getLLMResponse, getFileContent
import base64

# Constants
PROMPTS_DIR = "prompts"
SYSTEM_PROMPT_FILE = os.path.join(PROMPTS_DIR, "system.txt")
USER_PROMPT_FILE = os.path.join(PROMPTS_DIR, "user.txt")
STYLE_FILE = "style.css"

# Page configuration
st.set_page_config(
    page_title="Resume Optimizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Header
st.header("Resume Optimizer 🧐 📊", divider="rainbow")
st.markdown("""
**Unlock the power of Generative AI**

Our platform allows you to optimize your Resume to be easily picked up by ATS (Applicant Tracking Systems)
based on custom job descriptions.
""")


# Sidebar for model selection
with st.sidebar:
    st.header("Settings")
    use_openai = st.checkbox(
        "Use OpenAI instead of Groq",
        value=False,
        help="Check this to use OpenAI API instead of Groq (falls back automatically on error)"
    )
    st.markdown("---")
    st.markdown("### About")
    st.markdown("""
    This tool uses AI to optimize your resume for specific job descriptions.

    **Supported formats:**
    - PDF
    - TXT
    - HTML
    """)

# File upload
uploaded_file = st.file_uploader(
    "📄 Upload your resume (PDF, TXT, HTML):",
    type=["pdf", "txt", "html"],
    help="Upload your current resume in PDF, TXT, or HTML format"
)

# Initialize session state
if "resume_content" not in st.session_state:
    st.session_state.resume_content = None
if "file_format" not in st.session_state:
    st.session_state.file_format = None
if "response_string" not in st.session_state:
    st.session_state.response_string = None

# Process uploaded file
if uploaded_file is not None:
    content, file_format = getUploadedFileText(uploaded_file)
    if content is not None and content.strip():
        st.session_state.resume_content = content
        st.session_state.file_format = file_format
        st.success(f"✅ File processed successfully! ({len(content)} characters extracted)")
    else:
        st.error("❌ Failed to extract text from the file. Please ensure the file is not empty or corrupted.")
        st.session_state.resume_content = None
else:
    st.info("👆 Please upload your resume to get started")

# Input fields
col1, col2 = st.columns([1, 2])

with col1:
    job_title = st.text_input(
        "💼 Job Title",
        placeholder="e.g., Senior Software Engineer",
        help="Enter the job title you're applying for"
    )

with col2:
    job_post = st.text_area(
        "📋 Job Description",
        placeholder="Paste the complete job description here...",
        height=150,
        help="Paste the full job posting including requirements and qualifications"
    )

# Validation helper
def validate_inputs():
    """Validate all required inputs"""
    errors = []

    if not st.session_state.resume_content:
        errors.append("Please upload a resume")

    if not job_title or not job_title.strip():
        errors.append("Please enter a job title")

    if not job_post or not job_post.strip():
        errors.append("Please enter a job description")

    if len(job_post.strip()) < 50:
        errors.append("Job description seems too short (minimum 50 characters)")

    return errors

# Process button
st.markdown("---")
if st.button("🚀 Optimize Resume", type="primary", use_container_width=True):
    # Validate inputs
    validation_errors = validate_inputs()

    if validation_errors:
        for error in validation_errors:
            st.error(f"❌ {error}")
    else:
        with st.spinner("🤖 AI is optimizing your resume... This may take 30-60 seconds..."):
            try:
                # Load prompts and CSS
                css = getFileContent(STYLE_FILE)
                system_prompt = getFileContent(SYSTEM_PROMPT_FILE)
                user_prompt = getFileContent(USER_PROMPT_FILE)

                # Check if files loaded successfully
                if not all([css, system_prompt, user_prompt]):
                    st.error("❌ Failed to load prompt templates. Please check that all required files exist.")
                else:
                    # Replace placeholders
                    system_prompt = system_prompt.replace("{{css}}", css)
                    user_prompt = user_prompt.replace("{{resume}}", st.session_state.resume_content)
                    user_prompt = user_prompt.replace("{{job_title}}", job_title.strip())
                    user_prompt = user_prompt.replace("{{job_post}}", job_post.strip())

                    # Get LLM response
                    response_string = getLLMResponse(system_prompt, user_prompt, use_openai=use_openai)

                    # Check for errors in response
                    if response_string.startswith("Error:") or response_string.startswith("Sorry,"):
                        st.error(f"❌ {response_string}")
                    else:
                        # Clean up any markdown code blocks that the LLM might have added
                        response_string = response_string.strip()
                        if response_string.startswith("```html"):
                            response_string = response_string[7:]  # Remove ```html
                        elif response_string.startswith("```"):
                            response_string = response_string[3:]  # Remove ```

                        if response_string.endswith("```"):
                            response_string = response_string[:-3]  # Remove trailing ```

                        response_string = response_string.strip()

                        st.session_state.response_string = response_string
                        st.success("✅ Resume optimized successfully!")

            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {str(e)}")

# Display optimized resume
if st.session_state.response_string:
    st.markdown("---")
    st.subheader("📄 Optimized Resume Preview")

    # Display HTML preview in an iframe for better rendering
    st.components.v1.html(st.session_state.response_string, height=800, scrolling=True)

    st.markdown("---")
    st.subheader("⬇️ Download Options")

    # Create columns for download buttons
    col1, col2 = st.columns(2)

    with col1:
        # HTML Download
        file_download_name_html = f"resume_{job_title.replace(' ', '_') if job_title else 'optimized'}.html"
        st.download_button(
            label="📄 Download as HTML",
            data=st.session_state.response_string,
            file_name=file_download_name_html,
            mime="text/html",
            use_container_width=True,
            help="Download the formatted resume as an HTML file"
        )

    with col2:
        # JavaScript-based solution to open HTML in new window for PDF printing
        pdf_button_html = f"""
        <button onclick="openPrintWindow()" style="
            width: 100%;
            padding: 0.5rem 1rem;
            background-color: #ff4b4b;
            color: white;
            border: none;
            border-radius: 0.5rem;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 500;
        ">
            🖨️ Print as PDF
        </button>
        <script>
        function openPrintWindow() {{
            var printWindow = window.open('', '_blank');
            printWindow.document.write(`{st.session_state.response_string.replace('`', '\\`')}`);
            printWindow.document.close();
            setTimeout(function() {{
                printWindow.focus();
                printWindow.print();
            }}, 500);
        }}
        </script>
        """
        st.components.v1.html(pdf_button_html, height=60)

    st.info("💡 **How to get PDF:**\n- Click 'Print as PDF' button to open print dialog\n- Select 'Save as PDF' or 'Microsoft Print to PDF' as destination\n- Click Save")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
        Made with ❤️ for job seekers | Powered by Groq & OpenAI
    </div>
    """,
    unsafe_allow_html=True
)