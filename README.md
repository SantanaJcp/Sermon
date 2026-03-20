# Sermon Archive System

A system that ingests weekly YouTube sermons, generates theme-based summaries via MiniMax, lets a pastor review via web link, and compiles everything into quarterly and annual A4 landscape PDF books with keepsake extras.

## Features

- **YouTube Ingestion** — Polls a church YouTube channel for new uploads, fetches transcripts automatically
- **AI Theme Extraction** — MiniMax API generates theme, 2-paragraph summary, and 2-3 key quotes per sermon
- **Human Review Gate** — Pastor reviews each sermon via web dashboard before compilation
- **Artwork Integration** — Church-provided sermon artwork linked to each sermon record
- **Style Keeper** — Auto-improving cover art prompts using an autoresearch-style feedback loop
- **PDF Compilation** — A4 landscape PDF books (quarterly + annual) assembled with Jinja2 templates
- **Keepsake Extras** — Pastoral letters with family mail merge, bookmarks, manifest generator

## Architecture

```
YouTube Channel → Ingestion Worker → MiniMax Processing → Review Dashboard → PDF Assembly
                                         ↓
                               Style Keeper (auto-improve loop)
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Next.js 14 (App Router, TypeScript) |
| Database | Supabase (Postgres + Storage) |
| AI Processing | MiniMax API (theme extraction) |
| PDF Generation | Playwright (HTML → PDF) |
| Email | Brevo API |
| Workers | Python (Flask dev server) |

## Getting Started

### 1. Install Dependencies

```bash
npm install
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.local.example` to `.env.local` and fill in:

```bash
# Supabase
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
SUPABASE_STORAGE_BUCKET=archive

# MiniMax
MINIMAX_API_KEY=your-minimax-api-key
MINIMAX_API_BASE=https://api.minimax.chat/v1

# YouTube
YOUTUBE_CHANNEL_ID=your-channel-id
YOUTUBE_API_KEY=your-youtube-api-key

# Brevo
BREVO_API_KEY=your-brevo-api-key
PASTOR_EMAIL=pastor@church.com
BREVO_FROM_EMAIL=pastor@church.com
REVIEW_BASE_URL=http://localhost:3000/dashboard/sermons

# App
NEXT_PUBLIC_APP_URL=http://localhost:3000
ALLOWED_ORIGINS=localhost:3000

# Church
CHURCH_NAME=Your Church Name
PASTOR_NAME=Pastor Name
```

### 3. Set Up Database

Run the schema in Supabase SQL editor:

```bash
# Or use Supabase CLI
supabase db push
```

Tables created: `sermons`, `compilations`, `compilation_sermons`, `style_keeper`

### 4. Run Locally

```bash
# Next.js dev server
npm run dev

# Python worker (Flask dev server for compilation)
python workers/pdf_compiler.py --dev
```

## Workflow

### 1. Ingest Sermons

The ingestion worker polls YouTube weekly:

```bash
python -m workers.ingestion
```

Or connect to Vercel Cron for automated polling.

### 2. Pastor Reviews

Open `http://localhost:3000/dashboard` to:
- View all sermons by status (pending, review, approved, compiled)
- Click a sermon to edit theme, summary, quotes, or artwork URL
- Approve, reject, or skip sermons

### 3. Compile Books

1. Go to `/dashboard/compilations`
2. Click "Q1 Quarterly", "Q2 Quarterly", etc. or "Annual"
3. Click "Compile" on a draft compilation
4. The Flask worker generates the PDF and uploads to Supabase Storage

### 4. Style Keeper (Quarterly)

After each quarter, run style evaluation:

```bash
python -m workers.style_evaluation --quarter 1 --year 2026
```

This analyzes the church's artwork and refines the cover art style prompt for next quarter.

### 5. Keepsake Extras (Year-End)

```bash
python -c "
from lib.keepbox import generate_pastoral_letter, generate_keepbox_manifest
import csv

with open('families.csv') as f:
    families = [row['name'] for row in csv.DictReader(f)]

for family in families:
    path = generate_pastoral_letter(family, 2026)
    print(f'Generated: {path}')

manifest = generate_keepbox_manifest(families, 2026, 'Best Sermon Art')
print(manifest)
"
```

Edit `families.csv` with actual family names.

## Project Structure

```
sermon-archive/
├── app/
│   ├── api/
│   │   ├── sermons/           # GET list, GET/PATCH single sermon
│   │   ├── compilations/      # CRUD compilations, trigger compile
│   │   ├── review/[action]/  # approve, reject, skip
│   │   └── workers/compile/   # Flask worker proxy
│   ├── dashboard/
│   │   ├── page.tsx          # Sermon list with status filters
│   │   ├── sermons/[id]/      # Review/edit individual sermon
│   │   └── compilations/      # Create and compile books
│   ├── layout.tsx
│   └── globals.css
├── lib/
│   ├── supabase.ts           # Client-side Supabase
│   ├── server/supabase.ts    # Admin Supabase (server-only)
│   ├── db-schema.sql         # Database schema
│   ├── youtube.py            # YouTube API client
│   ├── minimax.py            # MiniMax theme extraction
│   ├── pdf_generator.py      # Playwright HTML→PDF
│   ├── style_keeper.py       # Auto-improve loop
│   ├── keepbox.py            # Keepsake assembly
│   └── supabase_integration.py
├── workers/
│   ├── ingestion.py          # YouTube → MiniMax pipeline
│   ├── pdf_compiler.py        # Flask dev server (port 5001)
│   ├── style_evaluation.py    # End-of-quarter evaluation
│   └── templates/            # Jinja2 HTML templates
│       ├── quarterly_cover.html
│       ├── annual_cover.html
│       ├── sermon_chapter.html
│       ├── back_matter.html
│       ├── pastoral_letter.html
│       └── bookmark.html
├── types/database.ts         # TypeScript types
├── tests/                    # Unit tests
├── requirements.txt          # Python dependencies
└── families.csv              # Family names for mail merge
```

## API Routes

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sermons` | List sermons (filter by status/year) |
| GET | `/api/sermons/[id]` | Get sermon details |
| PATCH | `/api/sermons/[id]` | Update sermon |
| PATCH | `/api/sermons/[id]/art` | Update artwork URL |
| POST | `/api/review/approve` | Approve sermon |
| POST | `/api/review/reject` | Reject sermon |
| POST | `/api/review/skip` | Skip for now |
| GET | `/api/compilations` | List compilations |
| POST | `/api/compilations` | Create compilation |
| POST | `/api/compilations/[id]/compile` | Trigger PDF assembly |

## Environment Variables

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project URL |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anon key (client-safe) |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key (server-only) |
| `MINIMAX_API_KEY` | MiniMax API key |
| `YOUTUBE_CHANNEL_ID` | YouTube channel ID to poll |
| `YOUTUBE_API_KEY` | YouTube Data API key |
| `BREVO_API_KEY` | Brevo API key for email |
| `PASTOR_EMAIL` | Pastor's email for review notifications |
| `CHURCH_NAME` | Church name for PDF templates |
| `PASTOR_NAME` | Pastor name for pastoral letters |

## Costs

| Service | Monthly Cost |
|---------|-------------|
| YouTube Data API | Free |
| Supabase (free tier) | Free |
| MiniMax API | ~$5-10 |
| Brevo (free tier) | Free |
| Vercel (free tier) | Free |
| **Total** | **~$5-10/mo** |

## License

Private — church use only.
