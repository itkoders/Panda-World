# 🐼 Panda World

Panda World — Telegram Mini App orqali ishlaydigan 3D interaktiv taklifnoma va virtual muzey platformasi. Interfeys o‘zbek lotin tilida, qishki ko‘k-oq glassmorphism uslubida.

## 3D taklifnoma
- Three.js yordamida yaratilgan 3D marosim zali: pol, ustunlar, bezaklar, gullar va yumshoq yorug‘lik.
- 6 xil 3D panda ko‘rinishi: klassik, qishki (sharf va qalpoq), qirollik (toj va yopinchiq), bayram (konus qalpoq), to‘y (nafис bezak) va sayohatchi (shlyapa va ryukzak).
- Tanlangan panda uslubi taklifnomaga saqlanadi va mehmon havolasida ham aynan shu ko‘rinishda ochiladi.
- Geometriyalardan yig‘ilgan 3D panda: bosh, quloq, ko‘z, tana va oyoq-qo‘llar animatsiyasi.
- Pandaga bosilganda salomlashish animatsiyasi; sensorli ekran bilan sahna ko‘rinishini burish.
- Taklifnoma yaratish: tadbir turi, zal uslubi, sarlavha, ismlar, sana, vaqt va manzil.
- Har bir mehmon uchun alohida tokenli taklif havolasi.
- Mehmon qatnashishini tasdiqlashi, rad etishi yoki javobni keyinga qoldirishi mumkin.
- Tadbir sanasigacha jonli hisoblagich.
- Telefon ekranlariga moslashuvchan ko‘rinish va PWA keshi.

## Virtual muzey
- Muzey yaratish va tavsif kiritish.
- Foto/video eksponatlarni joylash (har biri 10 MB gacha).
- Har bir muzey uchun ommaviy ulashish havolasi.
- Media PostgreSQL bazasida saqlanadi.

## Texnologiyalar
- Frontend: HTML, CSS, JavaScript, Three.js.
- Backend: FastAPI, SQLAlchemy, PostgreSQL.
- Telegram: Telegram WebApp initData imzosini tekshirish.
- Hosting: Render static site + API web service.

## Render manzillari
- Mini App: https://panda-world.onrender.com
- API: https://panda-world-api.onrender.com
- Health: https://panda-world-api.onrender.com/api/health
- API hujjatlari: https://panda-world-api.onrender.com/docs

## Render sozlamalari
API xizmatining Environment bo‘limida maxfiy BOT_TOKEN qiymati va WEBAPP_URL=https://panda-world.onrender.com bo‘lishi kerak. Tokenni GitHub yoki chatga joylamang. Telegram bot API jarayonida polling orqali ishlaydi. Agar bot boshqa serverda ham polling qilayotgan bo‘lsa, Telegram Conflict xatosi chiqishi mumkin — bir token bilan faqat bitta polling jarayoni ishlashi kerak.

DATABASE_URL Render PostgreSQL bilan bog‘lanadi. CORS_ORIGINS qiymati Mini App domeniga mos bo‘lishi kerak.

## Lokal ishga tushirish
Python 3.11+:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload
```

Three.js brauzerda CDN orqali yuklanadi; 3D sahna internet aloqasini talab qiladi.