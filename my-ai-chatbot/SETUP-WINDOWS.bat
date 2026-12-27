@echo off
 echo My AI Chatbot setup helper
 echo This creates backend\.env from the example if it does not exist.
 if not exist backend\.env copy backend\.env.example backend\.env
 echo.
 echo Next: edit backend\.env, paste your NEW rotated Google client secret,
 echo and generate/paste TOKEN_ENCRYPTION_KEY using the command in README.md.
 pause
