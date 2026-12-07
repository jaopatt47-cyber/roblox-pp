import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="ROBLOX PP API", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    chatId: str | None = None
    messages: list[ChatMessage] = Field(default_factory=list)
    attachments: list[Any] = Field(default_factory=list)
    model: str | None = None
    targetClientId: str = ""


@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "service": "ROBLOX PP",
        "api_token_configured": bool(os.getenv("ZEIN_API_TOKEN")),
    }


@app.post("/api/chat")
async def chat(body: ChatRequest):
    token = os.getenv("ZEIN_API_TOKEN", "").strip()
    if not token:
        raise HTTPException(
            status_code=503,
            detail="ยังไม่ได้ตั้งค่า API token กรุณาให้เจ้าของ API ออก token สำหรับการเชื่อมต่อจากเซิร์ฟเวอร์ก่อน",
        )

    api_url = os.getenv("ZEIN_API_URL", "https://ai.zeinstore.xyz/api/chat")
    default_model = os.getenv("ZEIN_MODEL", "deepseek-v4.1-flash-1017")
    payload = body.model_dump()
    payload["model"] = body.model or default_model

    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            response = await client.post(
                api_url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
            )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="API ปลายทางใช้เวลาตอบกลับนานเกินไป")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="ไม่สามารถเชื่อมต่อ API ปลายทางได้")

    if response.status_code in (401, 403):
        raise HTTPException(status_code=502, detail="API ปฏิเสธการยืนยันตัวตน กรุณาตรวจ token กับเจ้าของ API")
    if response.status_code == 429:
        raise HTTPException(status_code=429, detail="API จำกัดจำนวนคำขอ กรุณารอสักครู่แล้วลองใหม่")
    if response.status_code >= 500:
        raise HTTPException(status_code=502, detail="API ปลายทางขัดข้องชั่วคราว")

    try:
        data = response.json()
    except ValueError:
        raise HTTPException(status_code=502, detail="API ปลายทางส่งข้อมูลที่ไม่ใช่ JSON")

    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail={"upstream_status": response.status_code, "response": data})

    return data
