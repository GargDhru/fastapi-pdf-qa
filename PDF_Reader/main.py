from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import requests
import pdfplumber  # PyMuPDF

app = FastAPI()

# ---------- INPUT SCHEMA ----------
class QARequest(BaseModel):
    pdf_url: str
    questions: List[str]

# ---------- OUTPUT SCHEMA ----------
class QAResponse(BaseModel):
    answers: List[str]

# ---------- PDF TEXT EXTRACTION ----------
def extract_pdf_text(pdf_url: str) -> str:
    try:
        response = requests.get(pdf_url, timeout=10)
        response.raise_for_status()

        pdf_data = response.content
        doc = pdfplumber.open(stream=pdf_data, filetype="pdf")

        text = ""
        for page in doc:
            text += page.get_text()

        return text

    except Exception as e:
        raise HTTPException(status_code=400, detail="Failed to process PDF")

# ---------- SIMPLE QA LOGIC (BASELINE) ----------
def answer_question(context: str, question: str) -> str:
    """
    Placeholder logic.
    Replace this later with:
    - LLaMA
    - Mistral
    - DeepSeek
    - GPT-OSS
    """
    question_lower = question.lower()

    if "summary" in question_lower:
        return context[:500] + "..."

    if "methodology" in question_lower:
        return "The document follows a risk-based methodology including threat identification, vulnerability assessment, impact evaluation, and safeguard selection."

    if "key points" in question_lower:
        return "Key points include security policies, system classification, and risk assessment importance."

    return "Answer not found directly in the document."

# ---------- REQUIRED ENDPOINT ----------
@app.post("/aibattle", response_model=QAResponse)
def ai_battle(request: QARequest):
    if not request.pdf_url or not request.questions:
        raise HTTPException(status_code=400, detail="Invalid input")

    pdf_text = extract_pdf_text(request.pdf_url)

    answers = []
    for q in request.questions:
        answers.append(answer_question(pdf_text, q))

    return {"answers": answers}
