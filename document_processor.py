
from io import BytesIO
from pypdf import PdfReader

from config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_pdf_text(pdf_file):
    """
    Extract text from an uploaded PDF.
    """

    try:
        reader = PdfReader(BytesIO(pdf_file))

        pages = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)

    except Exception as e:
        raise ValueError(f"PDF extraction failed: {e}")


def split_text(text):
    """
    Divide text into overlapping chunks.
    """

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + CHUNK_SIZE

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def process_pdf(pdf_file):
    text = extract_pdf_text(pdf_file)

    if not text.strip():
        return []

    return split_text(text)
