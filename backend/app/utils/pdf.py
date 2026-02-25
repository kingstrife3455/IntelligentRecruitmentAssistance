import io
from fastapi import UploadFile
import pypdf

async def parse_pdf(file: UploadFile) -> str:
    """
    Parses a PDF file uploaded via FastAPI and returns the text content.
    """
    content = await file.read()
    # Reset cursor for safety, though read() usually consumes it
    # file.file.seek(0) 
    
    # Use pypdf to read the bytes
    pdf_reader = pypdf.PdfReader(io.BytesIO(content))
    text = ""
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
            
    if not text.strip():
        # Fallback for scanned PDFs or empty files
        return "ERROR: Could not extract text from PDF. The file might be an image scan or empty."
        
    return text
