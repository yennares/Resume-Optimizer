"""
LLM Utilities Module
-------------------
This module provides utility functions for the Resume Optimizer application,
handling file operations and interactions with the Groq LLM API with OpenAI fallback.

Functions:
    - getFileContent: Read and return contents of a file
    - getLLMResponse: Interact with Groq API (with OpenAI fallback) to get AI responses
    - getUploadedFileText: Process uploaded files and extract text content

Author: Raja
Date: 2025
"""

from groq import Groq
from openai import OpenAI
import os
from dotenv import load_dotenv
import PyPDF2
from typing import Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables and initialize clients
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Initialize clients
groq_client = None
openai_client = None

if GROQ_API_KEY:
    groq_client = Groq(api_key=GROQ_API_KEY)
    logger.info("Groq client initialized successfully")

if OPENAI_API_KEY:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)
    logger.info("OpenAI client initialized successfully")

def getFileContent(file_path: str) -> Optional[str]:
    """
    Read and return the contents of a file.

    Args:
        file_path (str): Path to the file to be read

    Returns:
        Optional[str]: Contents of the file as a string, or None if error occurs
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            file_contents = file.read()
        return file_contents
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        return None

def getLLMResponse(system_prompt: str, user_prompt: str, use_openai: bool = False) -> str:
    """
    Generate a response using LLM API (Groq with OpenAI fallback).

    Args:
        system_prompt (str): The system instructions for the LLM
        user_prompt (str): The user's input/query
        use_openai (bool): Force use of OpenAI instead of Groq

    Returns:
        str: The generated response from the LLM

    Note:
        Uses streaming to handle responses efficiently.
        Falls back to OpenAI if Groq fails or is not available.
    """
    # Try Groq first (unless OpenAI is explicitly requested)
    if not use_openai and groq_client:
        try:
            logger.info("Using Groq API for LLM response")
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                model="llama-3.1-8b-instant",  # "llama-3.3-70b-versatile" for better accuracy
                stream=True,
            )
            response_parts = []
            for chunk in chat_completion:
                if chunk.choices[0].delta.content:
                    response_parts.append(chunk.choices[0].delta.content)
            full_response = ''.join(response_parts)
            logger.info("Successfully received response from Groq")
            return full_response
        except Exception as e:
            logger.warning(f"Groq API failed: {str(e)}. Attempting OpenAI fallback...")

    # Fall back to OpenAI
    if openai_client:
        try:
            logger.info("Using OpenAI API for LLM response")
            chat_completion = openai_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                model="gpt-4o-mini",  # Cost-effective model; use "gpt-4o" for better quality
                stream=True,
            )
            response_parts = []
            for chunk in chat_completion:
                if chunk.choices[0].delta.content:
                    response_parts.append(chunk.choices[0].delta.content)
            full_response = ''.join(response_parts)
            logger.info("Successfully received response from OpenAI")
            return full_response
        except Exception as e:
            logger.error(f"OpenAI API also failed: {str(e)}")
            return f"Sorry, all AI services are currently unavailable. Please check your API keys and try again.\n\nGroq Error: Check logs\nOpenAI Error: {str(e)}"

    # No API available
    return "Error: No LLM API configured. Please set GROQ_API_KEY or OPENAI_API_KEY in your .env file."


# Legacy function for backward compatibility
def getGroqResponse(system_prompt: str, user_prompt: str) -> str:
    """
    Legacy function - redirects to getLLMResponse.
    Kept for backward compatibility.
    """
    return getLLMResponse(system_prompt, user_prompt)


def getUploadedFileText(uploaded_file) -> Tuple[Optional[str], Optional[str]]:
    """
    Process an uploaded file and extract its text content.

    Args:
        uploaded_file: Streamlit's UploadedFile object

    Returns:
        Tuple[Optional[str], Optional[str]]: A tuple containing:
            - The extracted text content (None if failed)
            - The format of the file ('txt', 'pdf', 'html', or 'markdown')

    Supported formats:
        - Plain text (.txt)
        - PDF documents
        - HTML files
        - Markdown files
    """
    if uploaded_file is None:
        logger.warning("No file uploaded")
        return None, None

    try:
        file_type = uploaded_file.type
        logger.info(f"Processing uploaded file of type: {file_type}")

        if file_type == "text/plain" or file_type == "text/markdown":  # Text or Markdown file
            content = uploaded_file.read().decode("utf-8")
            return content, "txt"

        elif file_type == "application/pdf":  # PDF file
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            if not text.strip():
                logger.error("PDF appears to be empty or text extraction failed")
                return None, None

            return text, "pdf"

        elif file_type in ["text/html"]:  # HTML
            content = uploaded_file.read().decode("utf-8")
            return content, "html"

        else:
            logger.error(f"Unsupported file type: {file_type}")
            return None, None

    except Exception as e:
        logger.error(f"Error processing uploaded file: {str(e)}")
        return None, None
