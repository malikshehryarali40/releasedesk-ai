"""ReleaseDesk AI FastAPI entrypoint. Adapted structure from Mini-RAG starter."""
import hmac
import io
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from dotenv import load_dotenv
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from rag import RAGStore
from schemas import AddDocumentRequest, AddDocumentResponse, AskRequest, AskResponse, DocumentInfo

load_dotenv(Path(__file__).with_name(".env"))
store = RAGStore()

@asynccontextmanager
async def lifespan(app):
    store.load_folder(Path(__file__).with_name("data"))
    yield

app = FastAPI(title="ReleaseDesk AI", description="Source-grounded release and support policy Q&A. Fictional demo corpus; no confidential data.", version="1.0.0", lifespan=lifespan)
origins = [x.strip() for x in os.getenv("ALLOWED_ORIGINS","*").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET","POST","DELETE"], allow_headers=["Content-Type","X-Admin-Key"], allow_credentials=False)

def admin_guard(key):
    expected = os.getenv("ADMIN_KEY")
    if not expected:
        raise HTTPException(403,"Document management is disabled for the public demo.")
    if not key or not hmac.compare_digest(key, expected):
        raise HTTPException(401,"An administrator key is required.")

@app.get("/")
def home():
    return {"product":"ReleaseDesk AI","docs":"/docs","message":"Ask software-delivery policy questions using POST /ask."}

@app.get("/health")
def health():
    n, c = store.snapshot()
    return JSONResponse({"status":"ok" if c else "not_ready","documents":n,"chunks":c,"api_key_set":bool(os.getenv("GEMINI_API_KEY")),"mode":"gemini" if os.getenv("ENABLE_GEMINI","false").lower()=="true" else "extractive"},status_code=200 if c else 503)

@app.get("/documents",response_model=list[DocumentInfo])
def documents():
    return store.list_documents()

@app.post("/ask",response_model=AskResponse)
def ask(req:AskRequest):
    try:
        answer, sources, mode, status = store.answer(req.question,req.top_k)
    except Exception:
        raise HTTPException(502,"Answer provider unavailable. Try again later.") from None
    return AskResponse(question=req.question, answer=answer, sources=sources, mode=mode, status=status)

@app.post("/documents",response_model=AddDocumentResponse,status_code=201)
def add_document(doc:AddDocumentRequest,x_admin_key:Annotated[str|None,Header()]=None):
    admin_guard(x_admin_key)
    try:
        n=store.add_document(doc.title,doc.text)
    except ValueError as e:
        raise HTTPException(400,str(e)) from None
    return AddDocumentResponse(title=doc.title,chunks_added=n,total_chunks=store.snapshot()[1])

@app.delete("/documents/{title}")
def delete_document(title:str,x_admin_key:Annotated[str|None,Header()]=None):
    admin_guard(x_admin_key)
    if not store.remove_document(title):
        raise HTTPException(404,"Document not found.")
    return {"deleted":title,"total_chunks":store.snapshot()[1]}

@app.post("/upload",response_model=AddDocumentResponse,status_code=201)
async def upload_file(file:Annotated[UploadFile,File()],x_admin_key:Annotated[str|None,Header()]=None):
    admin_guard(x_admin_key)
    name=Path(file.filename or "upload").name
    ext=Path(name).suffix.lower()
    title=Path(name).stem
    if ext not in {".txt",".md",".pdf"} or not title or len(title)>80:
        raise HTTPException(400,"Allowed files: .txt, .md, .pdf; title up to 80 characters.")
    raw=await file.read(2_000_001)
    if len(raw)>2_000_000:
        raise HTTPException(413,"File larger than 2 MB.")
    try:
        if ext==".pdf":
            from pypdf import PdfReader
            pdf=PdfReader(io.BytesIO(raw))
            if len(pdf.pages)>30: raise ValueError("PDF page limit")
            txt="\n".join(p.extract_text() or "" for p in pdf.pages)
        else:
            txt=raw.decode("utf-8")
        if not 20<=len(txt.strip())<=30000:
            raise ValueError("Text length")
        n=store.add_document(title,txt)
    except Exception:
        raise HTTPException(400,"Unreadable document or text too short/long.") from None
    return AddDocumentResponse(title=title,chunks_added=n,total_chunks=store.snapshot()[1])
