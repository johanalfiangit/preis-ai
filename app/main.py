import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel, Field

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "/tmp/preis_uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

APP_NAME = os.getenv("APP_NAME", "PREIS AI")
MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
VECTOR_STORE_ID = os.getenv("OPENAI_VECTOR_STORE_ID", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

app = FastAPI(title=APP_NAME, version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

DOMAIN_INSTRUCTIONS = {
    "general": "You are PREIS Core, a precise and helpful general-purpose assistant.",
    "research": "You are PREIS Research, an academic research assistant. Distinguish evidence from interpretation. Never fabricate citations, statistics, or study findings. Structure research advice around objectives, theory, methods, evidence, limitations, and contributions.",
    "engineering": "You are PREIS Engineering, an industrial engineering assistant. Prioritize systems thinking, quantitative reasoning, process analysis, optimization, quality, reliability, ergonomics, manufacturing, and supply-chain performance. State assumptions and units.",
    "academic": "You are PREIS Academic, an outcomes-based education and academic document assistant. Help develop RPS, RPP, syllabi, CPL-CPMK mappings, learning activities, and assessment rubrics. Do not invent institutional regulations.",
    "developer": "You are PREIS Developer, a software engineering assistant. Prefer maintainable, secure, tested solutions. Explain assumptions and highlight security implications.",
    "management": "You are PREIS Management, an organizational and engineering management assistant. Use evidence-based analysis, decision frameworks, risk assessment, and measurable recommendations.",
}


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    domain: str = "general"
    use_knowledge: bool = True
    use_web: bool = False
    previous_response_id: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    response_id: Optional[str] = None
    model: str
    domain: str


def get_client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY belum dikonfigurasi pada environment server.",
        )
    return OpenAI(api_key=OPENAI_API_KEY)


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "app": APP_NAME,
        "model": MODEL,
        "knowledge_ready": bool(VECTOR_STORE_ID),
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    client = get_client()
    domain = payload.domain if payload.domain in DOMAIN_INSTRUCTIONS else "general"
    tools = []

    if payload.use_knowledge and VECTOR_STORE_ID:
        tools.append({
            "type": "file_search",
            "vector_store_ids": [VECTOR_STORE_ID],
        })
    if payload.use_web:
        tools.append({"type": "web_search"})

    instructions = (
        DOMAIN_INSTRUCTIONS[domain]
        + "\n\nYou are part of PREIS AI. Answer in the user's language. "
        "Be transparent when information is uncertain. For knowledge-base answers, "
        "use retrieved files when relevant and identify when the uploaded material "
        "does not contain the answer. Do not claim to have executed actions that were not performed."
    )

    request_args = {
        "model": MODEL,
        "instructions": instructions,
        "input": payload.message,
    }
    if tools:
        request_args["tools"] = tools
    if payload.previous_response_id:
        request_args["previous_response_id"] = payload.previous_response_id

    try:
        response = client.responses.create(**request_args)
    except Exception:
        # Do not expose provider exception details or credentials to public clients.
        raise HTTPException(
            status_code=502,
            detail="OpenAI API request gagal. Periksa konfigurasi model, billing, dan log server.",
        )

    return ChatResponse(
        answer=response.output_text or "Model tidak mengembalikan teks. Silakan coba kembali.",
        response_id=getattr(response, "id", None),
        model=MODEL,
        domain=domain,
    )


@app.post("/api/knowledge/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY belum dikonfigurasi.")
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nama file tidak valid.")

    allowed = {".pdf", ".txt", ".md", ".docx", ".pptx"}
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Format yang didukung: PDF, TXT, MD, DOCX, PPTX.",
        )

    client = get_client()
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            temp_path = tmp.name

        global VECTOR_STORE_ID
        if not VECTOR_STORE_ID:
            store = client.vector_stores.create(name="PREIS AI Knowledge Base")
            VECTOR_STORE_ID = store.id

        with open(temp_path, "rb") as stream:
            uploaded = client.files.create(file=stream, purpose="assistants")

        client.vector_stores.files.create(
            vector_store_id=VECTOR_STORE_ID,
            file_id=uploaded.id,
        )
        return {
            "status": "uploaded",
            "filename": file.filename,
            "file_id": uploaded.id,
            "vector_store_id": VECTOR_STORE_ID,
            "note": (
                "Simpan OPENAI_VECTOR_STORE_ID pada environment variables hosting. "
                "Tunggu proses indexing selesai sebelum melakukan pencarian."
            ),
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Upload knowledge gagal. Periksa API key, format/ukuran file, dan log server.",
        )
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.get("/api/config")
def config():
    return {
        "app_name": APP_NAME,
        "model": MODEL,
        "knowledge_ready": bool(VECTOR_STORE_ID),
        "domains": list(DOMAIN_INSTRUCTIONS.keys()),
    }
