from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from extractor import extract_from_text

app = FastAPI(
    title="Messy → Clean Data Pipeline",
    description="Extract structured data from messy documents",
    version="1.0.0"
)

@app.get("/")
def root():
    return {
        "service": "Data Extraction Pipeline",
        "docs": "/docs",
        "endpoints": ["/extract/text", "/extract/file", "/health"]
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/extract/text")
async def extract_text(text: str = Form(...), schema: str = Form("invoice")):
    if schema not in ("invoice", "contact", "generic"):
        raise HTTPException(400, "schema must be invoice | contact | generic")
    result = extract_from_text(text, schema=schema)
    return JSONResponse(content=result)

@app.post("/extract/file")
async def extract_file(file: UploadFile = File(...), schema: str = Form("invoice")):
    if schema not in ("invoice", "contact", "generic"):
        raise HTTPException(400, "schema must be invoice | contact | generic")
    
    content = await file.read()
    try:
        text = content.decode("utf-8", errors="ignore")
    except Exception:
        raise HTTPException(400, "Could not read file as text")
    
    result = extract_from_text(text, schema=schema)
    return JSONResponse(content=result)
