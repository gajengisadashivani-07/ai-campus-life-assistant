
import re


def clean_filename(filename):
    """
    Make uploaded filenames safe.
    """

    filename = filename.strip()

    filename = re.sub(
        r"[^a-zA-Z0-9_.-]",
        "_",
        filename
    )

    return filename


def validate_pdf(filename):
    """
    Check whether the uploaded file is a PDF.
    """

    return filename.lower().endswith(".pdf")


def format_response(response):
    """
    Format AI-generated responses.
    """

    if not response:
        return "Sorry, something went wrong."

    return response.strip()
