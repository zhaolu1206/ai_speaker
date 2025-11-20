import json, os, tempfile, time
from fastapi import FastAPI, UploadFile, File, Request, HTTPException
from pydantic import BaseModel
from llm_manager import LLMManager
from tts_manager import TTSManager
from asr_manager import ASRManager
from roles import RolesManager

APP_DIR = os.path.dirname(__file__)
CFG_PATH = os.path.join(APP_DIR, "config.json")

def load_config():
    with open(CFG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

app = FastAPI(title="OpenSmartSpeaker Backend")
cfg = load_config()
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", cfg.get("admin_token","changeme_replace"))

llm = LLMManager(cfg.get("api_keys", {}))
tts = TTSManager(cfg.get("api_keys", {}))
asr = ASRManager(cfg.get("api_keys", {}))
roles = RolesManager(cfg.get("roles", []))

def require_admin(request: Request):
    token = request.headers.get("x-admin-token")
    if token != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="unauthorized")

@app.get("/api/config")
def api_get_config():
    return load_config()

@app.post("/api/config")
async def api_set_config(request: Request):
    require_admin(request)
    body = await request.json()
    cfg = load_config()
    cfg.update(body)
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return {"ok": True}

class ChatReq(BaseModel):
    role_id: str
    text: str
    tts: str = None

@app.post("/api/chat")
async def api_chat(req: ChatReq):
    cfg = load_config()
    role = roles.get(req.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="role not found")
    reply = await llm.query(role, req.text)
    tts_engine = req.tts or role.get("tts") or cfg.get("default_tts")
    audio_path = await tts.synthesize(reply, provider=tts_engine)
    return {"reply": reply, "audio_path": audio_path}

@app.post("/api/upload_keyword")
async def upload_keyword(file: UploadFile = File(...)):
    dest_dir = os.path.join(APP_DIR, "keywords")
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, file.filename)
    with open(dest, "wb") as f:
        f.write(await file.read())
    return {"ok": True, "path": dest}
