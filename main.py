# -*- coding: utf-8 -*-
"""
مساعد واتساب بالذكاء الاصطناعي
==============================
فكرة التطبيق في 3 خطوات:
1. ميتا (Meta) بتبعت أي رسالة جديدة على الرقم لعنوان الـ webhook عندنا.
2. إحنا نبعت نص الرسالة لموديل Gemini من جوجل.
3. نرجّع رد الموديل للمستخدم عن طريق WhatsApp Cloud API.

كل الأسرار (المفاتيح والتوكنات) بتتقرأ من متغيرات البيئة (environment variables)
ومش مكتوبة في الكود أبداً.
"""

import os

import httpx
from fastapi import BackgroundTasks, FastAPI, Request
from fastapi.responses import PlainTextResponse
from google import genai

# ---------- الإعدادات (بتتقرأ من البيئة، مش من الكود) ----------
VERIFY_TOKEN = os.environ["VERIFY_TOKEN"]          # كلمة سر إنت بتختارها بنفسك للتحقق من الـ webhook
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]      # توكن الوصول من لوحة ميتا
PHONE_NUMBER_ID = os.environ["PHONE_NUMBER_ID"]    # معرّف رقم الهاتف من لوحة ميتا (مش رقم التليفون نفسه)
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]      # مفتاح Gemini من Google AI Studio

# نسخة Graph API الحالية (ديسمبر 2026): v26.0
GRAPH_API_URL = f"https://graph.facebook.com/v26.0/{PHONE_NUMBER_ID}/messages"

# شخصية المساعد: عدّل الجملة دي زي ما تحب
SYSTEM_PROMPT = (
    "You are Jack's personal assistant on WhatsApp. "
    "Reply in Egyptian Arabic unless the user writes in English. "
    "Keep replies short and helpful."
)

app = FastAPI()
ai_client = genai.Client(api_key=GEMINI_API_KEY)


# ---------- الخطوة 1: ميتا بتتأكد إن العنوان ده بتاعنا ----------
# لما تحط رابط الـ webhook في لوحة ميتا، ميتا بتعمل طلب GET
# ولازم نرجّع نفس الـ challenge لو الـ verify token صح.
@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    if (
        params.get("hub.mode") == "subscribe"
        and params.get("hub.verify_token") == VERIFY_TOKEN
    ):
        return PlainTextResponse(params.get("hub.challenge", ""))
    return PlainTextResponse("Forbidden", status_code=403)


# ---------- الخطوة 2: استقبال الرسايل ----------
# لازم نرد على ميتا بـ 200 بسرعة جداً، عشان كده بنشتغل في الخلفية
# (BackgroundTasks) ونرد فوراً.
@app.post("/webhook")
async def receive_message(request: Request, background: BackgroundTasks):
    data = await request.json()
    background.add_task(handle_message, data)
    return {"status": "ok"}


async def handle_message(data: dict):
    """بيقرأ الرسالة، يسأل Gemini، ويبعت الرد."""
    try:
        # شكل البيانات من ميتا: entry -> changes -> value -> messages
        value = data["entry"][0]["changes"][0]["value"]
        messages = value.get("messages")
        if not messages:
            return  # ممكن تكون حالة "تم القراءة" مش رسالة، بنتجاهلها

        message = messages[0]
        sender = message["from"]  # رقم المستخدم اللي بعت

        if message.get("type") != "text":
            await send_whatsapp(sender, "أقدر أفهم رسايل نصية بس في الوقت الحالي 🙂")
            return

        user_text = message["text"]["body"]
        print(f"رسالة من {sender}: {user_text}")

        # ---------- الخطوة 3: نسأل Gemini ----------
        response = ai_client.models.generate_content(
            model="gemini-3.8-flash",
            contents=user_text,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            ),
        )
        reply = response.text

        await send_whatsapp(sender, reply)
    except Exception as error:
        # مهم نشوف الغلط في اللوج بدل ما البوت يموت بصمت
        print("handle_message error:", error)


async def send_whatsapp(to: str, text: str):
    """إرسال رسالة نصية عن طريق WhatsApp Cloud API."""
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text[:4000]},  # واتساب ليه حد أقصى لطول الرسالة
    }
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    async with httpx.AsyncClient(timeout=30) as client:
        result = await client.post(GRAPH_API_URL, headers=headers, json=payload)
        print("إرسال:", result.status_code, result.text[:200])
