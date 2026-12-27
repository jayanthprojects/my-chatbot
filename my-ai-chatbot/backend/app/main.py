import json, secrets, uuid
from urllib.parse import urlencode
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from . import config
from .db import connect, init_db
from .security import encrypt_text
from .google_drive import list_accounts, list_drive_files, model_candidates
from .inference import ollama_tags, ollama_chat, hosted_chat

SCOPES = ["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/drive.readonly"]
app = FastAPI(title="My AI Chatbot API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[config.FRONTEND_URL], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()

def make_flow(state=None):
    if not config.GOOGLE_CLIENT_ID or not config.GOOGLE_CLIENT_SECRET:
        raise RuntimeError("Configure Google Web OAuth client credentials in backend/.env")
    cfg = {"web": {
        "client_id": config.GOOGLE_CLIENT_ID, "client_secret": config.GOOGLE_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": [config.GOOGLE_REDIRECT_URI]
    }}
    flow = Flow.from_client_config(cfg, scopes=SCOPES, state=state)
    flow.redirect_uri = config.GOOGLE_REDIRECT_URI
    return flow

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/auth/google/start")
def google_start():
    try:
        state = secrets.token_urlsafe(32)
        with connect() as con:
            con.execute("INSERT INTO oauth_states(state) VALUES (?)", (state,))
        flow = make_flow(state)
        url, _ = flow.authorization_url(access_type="offline", include_granted_scopes="true", prompt="consent select_account")
        return RedirectResponse(url)
    except Exception as exc:
        raise HTTPException(500, str(exc))

@app.get("/auth/google/callback")
def google_callback(code: str, state: str):
    with connect() as con:
        row = con.execute("SELECT state FROM oauth_states WHERE state=?", (state,)).fetchone()
        if not row:
            raise HTTPException(400, "Invalid or expired OAuth state")
        con.execute("DELETE FROM oauth_states WHERE state=?", (state,))
    try:
        flow = make_flow(state)
        flow.fetch_token(code=code)
        creds = flow.credentials
        service = build("drive", "v3", credentials=creds, cache_discovery=False)
        email = service.about().get(fields="user(emailAddress)").execute().get("user", {}).get("emailAddress", "Google account")
        account_id = str(uuid.uuid4())
        with connect() as con:
            con.execute("INSERT INTO google_accounts(id,email,encrypted_credentials) VALUES (?,?,?)",
                        (account_id, email, encrypt_text(creds.to_json())))
        return RedirectResponse(config.FRONTEND_URL + "?" + urlencode({"drive_connected": "1", "account": email}))
    except Exception as exc:
        raise HTTPException(400, f"Google authorization failed: {exc}")

@app.get("/api/drives")
def drives():
    return {"accounts": list_accounts()}

@app.get("/api/drives/{account_id}/files")
def drive_files(account_id: str):
    try:
        return {"files": list_drive_files(account_id)}
    except KeyError:
        raise HTTPException(404, "Drive account not found")
    except Exception as exc:
        raise HTTPException(400, f"Drive request failed: {exc}")

@app.get("/api/models")
def models():
    output = []
    for account in list_accounts():
        try:
            for f in model_candidates(list_drive_files(account["id"])):
                output.append({"id": f["id"], "name": f["name"], "drive_account": account["email"], "size": f.get("size"), "webViewLink": f.get("webViewLink")})
        except Exception:
            continue
    return {"models": output, "note": "Discovery only. Model files must be loaded into a compatible inference runtime."}

@app.get("/api/ollama/models")
async def local_models():
    try:
        return {"available": True, "models": await ollama_tags()}
    except Exception as exc:
        return {"available": False, "models": [], "detail": str(exc)}

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=20000)
    conversation_id: str | None = None
    preferred_model: str | None = None
    allow_hosted_fallback: bool = False

@app.post("/api/chat")
async def chat(body: ChatRequest):
    cid = body.conversation_id or str(uuid.uuid4())
    with connect() as con:
        con.execute("INSERT OR IGNORE INTO conversations(id) VALUES (?)", (cid,))
        rows = con.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id", (cid,)).fetchall()
    messages = [{"role": "system", "content": "You are a helpful assistant. Be clear and accurate."}]
    messages += [{"role": r["role"], "content": r["content"]} for r in rows]
    messages.append({"role": "user", "content": body.message})
    answer, model, route = None, None, None
    if body.preferred_model:
        try:
            answer = await ollama_chat(body.preferred_model, messages)
            model, route = body.preferred_model, "personal_ollama"
        except Exception:
            pass
    if answer is None and body.allow_hosted_fallback:
        try:
            answer = await hosted_chat(messages)
            model, route = config.HOSTED_AI_MODEL, "hosted_fallback"
        except Exception as exc:
            raise HTTPException(503, f"No AI route available: {exc}")
    if answer is None:
        raise HTTPException(503, "No AI model is currently available. Your conversation is retained in the browser; retry when a model is online.")
    with connect() as con:
        con.execute("INSERT INTO messages(conversation_id,role,content,model) VALUES (?,?,?,?)", (cid, "user", body.message, model))
        con.execute("INSERT INTO messages(conversation_id,role,content,model) VALUES (?,?,?,?)", (cid, "assistant", answer, model))
        con.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (cid,))
    return {"conversation_id": cid, "answer": answer, "model": model, "route": route}

@app.get("/api/conversations/{conversation_id}")
def conversation(conversation_id: str):
    with connect() as con:
        rows = con.execute("SELECT role,content,model,created_at FROM messages WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
    return {"messages": [dict(r) for r in rows]}
