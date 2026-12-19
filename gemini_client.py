
from google import genai
from config import GOOGLE_API_KEY, GEMINI_MODEL, validate_config

validate_config()

client = genai.Client(api_key=GOOGLE_API_KEY)


def generate_response(prompt, temperature=0.4):
    """
    Generate an answer using Google Gemini API.
    """

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config={
                "temperature": temperature,
                "max_output_tokens": 1500
            }
        )

        if response.text:
            return response.text

        return "Sorry, I could not generate a response."

    except Exception as e:
        return f"Gemini API Error: {str(e)}"


def ask_gemini(question):
    prompt = f"""
    You are an intelligent AI Campus Life Assistant.

    Help students with:
    - College information
    - Academic activities
    - Campus facilities
    - Hostel information
    - Library facilities
    - Transportation
    - Events and clubs
    - Student services

    Answer clearly and politely.

    Student Question:
    {question}

    Provide a helpful answer.
    """

    return generate_response(prompt)
