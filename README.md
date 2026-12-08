# 🐼 Panda World

Panda World — Telegram Bot + Mini App uchun virtual muzey va shaxsiy taklifnomalar platformasi. Interfeys o‘zbek lotin tilida, qishki ko‘k-oq glassmorphism uslubida.

## Ishlayotgan qismlar
- Mobilga mos Mini App interfeysi va 10 ta tayyor dizayn.
- FastAPI backend va PostgreSQL ulanishi (Render Blueprint orqali).
- Taklifnomalarni foydalanuvchi hisobiga bog‘lash.
- Har bir mehmon uchun alohida tokenli taklif havolasi.
- Foto/video fayllarni PostgreSQL ichida saqlash (har biri 10 MB gacha).
- Telegram `/start` komandasi va Mini App tugmasi — bot API xizmatida `BOT_TOKEN` sozlangach ishga tushadi.
- Telegram WebApp `initData` imzosi tekshiriladi; token sozlanmaguncha API taklifnoma amallarini rad etadi.

## Render sozlamalari
`render.yaml` API xizmatini va `panda-world-db` PostgreSQL bazasini bog‘laydi.
- API: https://panda-world-api.onrender.com
- Mini App: https://panda-world.onrender.com
- Health: https://panda-world-api.onrender.com/api/health
- API hujjatlari: https://panda-world-api.onrender.com/docs

Render'da API xizmatining Environment bo‘limiga maxfiy `BOT_TOKEN` qiymatini BotFather'dan olingan token bilan kiriting. Tokenni GitHub yoki chatga joylamang. `WEBAPP_URL` qiymati `https://panda-world.onrender.com` bo‘lishi kerak. Token saqlangach API xizmatini redeploy qiling. Bot polling shu API jarayoni ichida ishlaydi.

## Lokal ishga tushirish
Python 3.11+:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
``

`.env` faylida `DATABASE_URL`, `BOT_TOKEN` va `WEBAPP_URL` ni sozlang. Telegram orqali ishlatishda HTTPS Mini App manzili talab qilinadi.

## Eslatma
Render Free xizmatlari uyqu rejimiga o‘tishi va free PostgreSQL muddati tugashi mumkin. Media fayllar PostgreSQL'da saqlanadi; 1 GB bazaning joyini kuzatib boring. Panda hozircha interfeysdagi emoji-illustratsiya; haqiqiy 3D model va to‘liq muzey muharriri keyingi bosqichda qo‘shiladi.
