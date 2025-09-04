import requests
import io
from langchain_core.tools import tool
from langchain.text_splitter import RecursiveCharacterTextSplitter
from ..models.llm_model_service import GetLLMModel
import pdfplumber
from typing import List

def download_pdf(pdf_url: str) -> io.BytesIO:
    """Download PDF from URL into a byte stream."""
    response = requests.get(pdf_url)
    response.raise_for_status()
    return io.BytesIO(response.content)

def extract_text_pdf_stream(pdf_stream: io.BytesIO) -> List[str]:
    """Extract text per page using pdfplumber."""
    texts = []
    with pdfplumber.open(pdf_stream) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            texts.append(text)
    return texts

def chunk_text(text: str, chunk_size=2000, overlap=200) -> List[str]:
    """Split long text into manageable chunks with overlap."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
    return splitter.split_text(text)

def process_chunks(chunks: List[str], llm) -> List[str]:
    """Invoke LLM for each chunk and return results."""
    results = []
    for i, chunk in enumerate(chunks):
        prompt = f"Extract key information from the following text:\n{chunk}"
        result = llm.invoke(prompt)
        results.append(result)
    return results

@tool(description="Extract data from pdf")
def extract_text_from_pdf(pdf_path: str, state: dict) -> List[str]:
    llm = GetLLMModel.get_llm_model(state["llm_model"])
    pdf_stream = download_pdf(pdf_path)
    page_texts = extract_text_pdf_stream(pdf_stream)
    
    all_results = []
    for i, page_text in enumerate(page_texts):
        if page_text.strip():
            chunks = chunk_text(page_text)
            results = process_chunks(chunks, llm)
            all_results.extend(results)
    return all_results