# 🐼 Panda World

Panda World — Telegram Mini App uchun virtual muzey va shaxsiy taklifnomalar platformasi. Interfeys o'zbek lotin tilida, qishki ko'k-oq glassmorphism uslubida.

## Hozirgi holat
- Mobilga mos Mini App interfeysi.
- 10 ta to'y dizayni.
- Taklifnoma ma'lumotlarini tahrirlash va brauzerda saqlash.
- Sana bo'yicha jonli ortga hisoblagich.
- Mehmon ismi bilan shaxsiy havola prototipi.
- FastAPI backend: taklifnomalar, mehmon tokenlari va media yuklash endpointlari.
- Telegram bot uchun /start va Mini App tugmasi.

> Eslatma: frontend hozircha taklifnomalarni qurilmaning localStorage xotirasida saqlaydi. Backend alohida ishga tushadi; keyingi bosqichda frontend API bilan bog'lanadi. Serverdagi shaxsiy mehmon havolalari va media yuklash hosting sozlangach to'liq ulanadi.

## Frontend
index.html faylini statik hostingga joylang. Telegram Mini App uchun HTTPS manzil kerak.

## Backendni ishga tushirish
Python 3.11+ tavsiya etiladi.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
```

API hujjatlari: http://localhost:8000/docs

## Telegram bot
1. BotFather orqali bot yarating.
2. .env ichida BOT_TOKEN va WEBAPP_URL ni belgilang.
3. python bot.py buyrug'ini ishga tushiring.

## Muhit o'zgaruvchilari
.env.example faylini ko'ring. Haqiqiy token va parollarni GitHub'ga joylamang.

## Keyingi bosqichlar
- Telegram WebApp initData imzosini backendda tekshirish.
- Frontendni API bilan bog'lash.
- Foto/video galereyani muzey xonalariga joylash.
- Har bir mehmon uchun serverda yaratiladigan maxsus URL.
- Panda 3D modeli, kiyimlari va harakat animatsiyalari.
- PostgreSQL va media storage hosting sozlamalari.
