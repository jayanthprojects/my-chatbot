# My AI Chatbot — complete starter folder

A development starter for a React PWA + FastAPI backend. It supports connecting multiple Google Drive accounts, discovering model-like files in Drive, using models served by Ollama, an optional OpenAI-compatible hosted fallback, and saving chat messages in SQLite.

## Before you start — Google OAuth security

Your uploaded OAuth file is a **Web application** client and its non-secret settings have been added to `backend/.env.example`:
- Client ID: already filled in
- JavaScript origin: `http://localhost:5173`
- Redirect URI: `http://localhost:8000/auth/google/callback`

**The client secret from the uploaded file was exposed in this chat. Revoke/rotate it in Google Cloud Console and create a new secret before using this project.** Do not put the secret in the frontend, a public Git repository, or a ZIP you share. Paste the newly generated secret only into your private `backend/.env` file.

In Google Cloud Console:
1. Enable the Google Drive API.
2. Configure OAuth consent screen / Google Auth Platform. Add the Google accounts you will test with under Test users while the app is in Testing.
3. In the Web OAuth client, keep the exact local origin and redirect URI above.
4. When deploying, add the production frontend origin and backend callback URL to the OAuth client too.

## Run locally on Windows

### 1. Backend setup
Open PowerShell in this project folder:

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and replace `PASTE_NEW_SECRET_HERE` with your **new** Google OAuth client secret.

Generate a Fernet encryption key:

```powershell
py -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Copy the output into `TOKEN_ENCRYPTION_KEY` in `backend/.env`. Keep `.env` private; it is excluded by `.gitignore`.

Start the API:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API health check: http://localhost:8000/health
API docs: http://localhost:8000/docs

### 2. Frontend setup
Open a second PowerShell window in the project folder:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. Use **Connect Google Drive** and repeat for each Google account. If Google asks, choose **Use another account**.

## Run a local AI model with Ollama

Install Ollama on the computer that runs the backend. Then, for example:

```powershell
ollama pull qwen2.5:3b
```

Keep Ollama running. The model must be installed/imported into Ollama. Finding a model file in Google Drive only discovers the file; Drive itself does not execute AI models.

## Deploying / uploading

This folder contains both frontend and backend source. The frontend can be built with `npm run build` and deployed to a static frontend host. The backend must be deployed separately to a Python-capable host with persistent storage. Configure environment variables in the host dashboard; do not upload `.env` or OAuth secrets. Update Google OAuth with the exact production JavaScript origin and backend callback URL.

Free hosting does not guarantee 24/7 GPU inference or unlimited model execution. A PWA can remain reachable while inference is unavailable. Do not expose the Ollama port publicly.

## Included API routes

- `GET /health`
- `GET /auth/google/start`
- `GET /auth/google/callback`
- `GET /api/drives`
- `GET /api/drives/{account_id}/files`
- `GET /api/models`
- `GET /api/ollama/models`
- `POST /api/chat`
- `GET /api/conversations/{conversation_id}`

## Current starter limitations

This is a development starter, not production-ready multi-user software. It does not yet implement complete project/file uploads, robust model downloading/loading from Drive, production user authentication, per-user data isolation, CSRF protection, rate limiting, token revocation UI, or production database migrations. Add these before public launch.
