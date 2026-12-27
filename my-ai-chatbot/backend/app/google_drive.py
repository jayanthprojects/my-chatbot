import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from .db import connect
from .security import decrypt_text

def get_credentials(account_id):
    with connect() as con:
        row = con.execute("SELECT encrypted_credentials FROM google_accounts WHERE id=?", (account_id,)).fetchone()
    if not row:
        raise KeyError("Google account not found")
    return Credentials.from_authorized_user_info(json.loads(decrypt_text(row["encrypted_credentials"])))

def list_accounts():
    with connect() as con:
        rows = con.execute("SELECT id,email,created_at FROM google_accounts ORDER BY created_at").fetchall()
    return [dict(r) for r in rows]

def list_drive_files(account_id, page_size=100):
    service = build("drive", "v3", credentials=get_credentials(account_id), cache_discovery=False)
    result = service.files().list(
        pageSize=min(max(page_size, 1), 1000), q="trashed = false", orderBy="name",
        fields="nextPageToken,files(id,name,mimeType,size,modifiedTime,webViewLink)"
    ).execute()
    return result.get("files", [])

def model_candidates(files):
    extensions = (".gguf", ".safetensors", ".bin", ".pt", ".pth", ".onnx")
    return [f for f in files if f.get("name", "").lower().endswith(extensions)]
