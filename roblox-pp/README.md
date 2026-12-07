# ROBLOX PP

Starter project for a Thai-language Roblox AI chat website.

## Important
- The website sends chat requests through the Python backend. The Bearer token is kept on the server and is **never placed in browser JavaScript**.
- The integration uses the API details supplied so far:
  - `POST https://ai.zeinstore.xyz/api/chat`
  - JSON fields: `chatId`, `messages`, `attachments`, `model`, `targetClientId`
- The API owner must explicitly provide/approve a server-to-server API token and confirm that external use is allowed. A browser session token/cookie is not a substitute.
- Roblox client/Bridge connectivity is **not implemented or verified** in this starter. A successful chat response does not prove that a Roblox client is connected.

## Run locally
1. Install Python 3.11 or newer.
2. Open a terminal in this folder.
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv .venv
   ```
4. Activate it:
   - Windows PowerShell: `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `source .venv/bin/activate`
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env` and fill in `ZEIN_API_TOKEN` only after the API owner gives you an approved integration token.
7. Start:
   ```bash
   uvicorn backend.main:app --reload
   ```
8. Open http://127.0.0.1:8000

## GitHub upload
Extract the ZIP first. In your `roblox-pp` GitHub repository, choose **Add file → Upload files**, then drag the extracted project files and folders (not the ZIP itself) into the page. Commit the upload.

## Deploy
This repository includes a basic `render.yaml` for a Render web service. Add `ZEIN_API_TOKEN` as a secret environment variable in Render's dashboard. Do not commit `.env`.

## Known limitations
- The API model name is configurable; the default is `deepseek-v4.1-flash-1017`, based on the request observed during testing.
- Attachments are currently sent as an empty array.
- `targetClientId` is configurable in the UI but requires a valid client ID supplied by the API/Bridge system.
- No claims are made that `/ws/roblox`, `/api/roblox/poll`, or `/api/roblox/result` are supported for third-party use; those routes need confirmation from the API owner.
