# find-recipe

Assignment 3 — FastAPI + Celery: Long Process Task

**Use case:** `find-recipe` — mencari resep masakan lengkap dari internet menggunakan Apify scraper, lalu disintesis menjadi laporan resep oleh OpenAI.

## Stack
- **FastAPI** — REST API
- **Celery** — background task queue
- **Redis** — message broker
- **Apify** — web scraping (Google Search + Website Content Crawler)
- **OpenAI** — query generation & recipe synthesis
- **SQLModel + Alembic** — ORM & migrations
- **uv** — package manager

## How It Works

1. User POST ke `/recipe/` dengan `food_name`
2. FastAPI langsung return `202 Accepted` — job masuk ke Celery queue
3. Worker Celery:
   - Generate 5 search queries via OpenAI
   - Untuk setiap query: scrape Google Search → crawl top URLs via Apify
   - Summarize tiap hasil scraping
   - Synthesize semua hasil menjadi resep lengkap via OpenAI
4. Output disimpan sebagai `recipe_<food_name>.md`

## Setup

### 1. Copy environment file
```bash
cp .env.example .env
```

Isi `.env`:
```
OPENAI_API_KEY=sk-...
APIFY_API_KEY=apify_api_...
```

> Dapatkan Apify API key di: https://console.apify.com/settings/integrations

### 2. Install dependencies
```bash
uv sync
```

### 3. Jalankan migration
```bash
uv run alembic upgrade head
```

### 4. Jalankan Redis (pakai Docker)
```bash
docker run -d -p 6379:6379 redis
```

### 5. Jalankan Celery worker
```bash
uv run celery -A app.worker worker --loglevel=info --pool=solo
```

### 6. Jalankan FastAPI server
```bash
uv run uvicorn app.main:app --reload
```

## API

### POST `/recipe/`
Submit job untuk mencari resep.

**Request Body:**
```json
{
  "food_name": "rendang"
}
```

**Response (202):**
```json
{
  "message": "Recipe search job started for 'rendang'!",
  "note": "The report will be saved as recipe_rendang.md when done."
}
```

### GET `/scalar`
Buka Scalar API docs di browser.

## Output
Setelah job selesai, file `recipe_<food_name>.md` akan muncul di root project berisi:
- Overview & asal-usul makanan
- Daftar bahan lengkap + takaran
- Langkah-langkah memasak
- Tips & variasi
- Info nutrisi (estimasi)
- Sumber referensi
