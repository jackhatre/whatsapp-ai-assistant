# مساعد واتساب بالذكاء الاصطناعي 🤖

بوت واتساب بيرد عليك بمساعدة Gemini من جوجل، مبني بالطريقة الرسمية 100%
(WhatsApp Cloud API من ميتا) ومن غير أي فلوس.

## المكونات

| الجزء | الدور | التكلفة |
|------|------|---------|
| WhatsApp Cloud API | استقبال وإرسال الرسايل | مجاني (١٠٠٠ رسالة رد في الشهر) |
| FastAPI (الكود ده) | عقل البوت | مجاني |
| Render | استضافة الكود على الإنترنت | مجاني |
| Google AI Studio (Gemini) | الذكاء الاصطناعي | مجاني |

## الخطوات بالترتيب

### ١. حساب مطوّر ميتا (إنت اللي بتعمله)
1. افتح [developers.facebook.com](https://developers.facebook.com) وسجّل بحساب فيسبوك بتاعك.
2. اعمل App جديد من نوع **Business** وضيف منتج **WhatsApp**.
3. ميتا هتعملك رقم تجريبي مجاني لوحدها، ومن صفحة **API Setup** خد:
   - `PHONE_NUMBER_ID` (معرّف الرقم)
   - التوكن المؤقت `WHATSAPP_TOKEN`
4. من نفس الصفحة ضيف رقمك الشخصي كـ **recipient** (هيوصلك كود على واتساب).

### ٢. مفتاح Gemini (إنت اللي بتعمله)
1. افتح [aistudio.google.com](https://aistudio.google.com) بحساب جوجل بتاعك.
2. دوس **Get API key** وانسخ المفتاح `GEMINI_API_KEY`.

### ٣. التشغيل محلياً (اختياري للتجربة)
```bash
pip install -r requirements.txt
cp .env.example .env   # وحط القيم الحقيقية
uvicorn main:app --reload
```

### ٤. النشر على Render
1. اعمل **New Web Service** واربطه بالريبو ده.
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. حط المتغيرات الأربعة في **Environment Variables**.
5. الرابط هيبقى شكله: `https://whatsapp-ai-assistant.onrender.com`

### ٥. ربط الـ webhook في ميتا
1. في لوحة ميتا: **WhatsApp > Configuration > Webhook**
2. Callback URL: `https://YOUR-APP.onrender.com/webhook`
3. Verify Token: نفس قيمة `VERIFY_TOKEN` اللي إنت اخترعتها
4. **مهم:** فعّل اشتراك حقل `messages` وإلا الرسايل مش هتوصل.

## أسئلة شائعة

**البوت بيرد يوم وبعدين بيموت؟**
التوكن اللي من لوحة API Setup مؤقت (حوالي ٢٤ ساعة). الحل: اعمل
System User من إعدادات Business واطلع منه توكن دائم.

**ميتا رفضت رابط الـ webhook؟**
لازم التطبيق يكون شغال على Render الأول، وقيمة الـ verify token تطابق بالظبط.

**البوت ساكت؟**
اتأكد إنك فعّلت حقل `messages` في اشتراك الـ webhook، وبص على لوج Render.

**مين يقدر يكلّم البوت؟**
الرقم التجريبي بيكلّم حتى ٥ أرقام إنت موافق عليهم بس. عشان تفتحه لأي حد
محتاج رقم حقيقي مش مسجّل على واتساب.

## الملفات

- `main.py` — كل الكود (أقل من ١٠٠ سطر، اقراه كله 👀)
- `requirements.txt` — المكتبات المطلوبة
- `.env.example` — أسماء المتغيرات من غير أسرار حقيقية
