# PAPERMONITORSITE PRD FILE

## Overview
A web-based paper monitoring system that tracks papers from various sources (arXiv, Google Scholar, researcher blogs, RSS feeds) and delivers personalized recommendations to users via Telegram bot with LLM-powered discussions.

## Core Features

### 1. Paper Monitoring
- Monitor multiple sources:
  - arXiv (via official API)
  - Google Scholar (web scraping)
  - RSS feeds (researcher blogs, journals)
  - Generic web scraping for researcher blogs and communities
- Collect new papers filtered by user-defined keywords
- Automatic deduplication of papers and keywords

### 2. Telegram Bot Integration
Users interact with the system primarily through Telegram bot "TrenderLinkBot"

**Bot Commands:**
- `/start` - Welcome message and bot introduction
- `/help` - Show all available commands
- `/keyword_add <keyword>` - Add new keyword
- `/keyword_delete <keyword>` - Remove keyword
- `/keyword_list` - Show all user's keywords
- `/schedule <time> [num]` - Set daily notification time and paper limit (e.g., "/schedule 9:00 5", default: 5 papers)
- `/remove_schedule` - Remove schedule
- `/discuss <paper_id>` - Chat with LLM about a specific paper
- `/latest` - Get latest papers immediately

### 3. Scheduled Notifications
- Users can set one daily schedule to receive paper recommendations
- Each user configures notification time and paper limit (e.g., "/schedule 9:00 5")
- Default limit: 5 papers per notification
- Scheduler service runs continuously, checking for due notifications
- Sends curated list of new papers matching user's keywords
- Timezone-aware scheduling

### 4. LLM Integration
- Generic OpenAI-compatible API client
- Configurable: base_url, api_key, model_id (supports any third-party provider)
- Used for paper discussions via Telegram
- Helps users understand and analyze papers

### 5. Web Interface (Optional/Power Users)
- User dashboard to view and manage keywords
- Browse paper history
- Manage notification schedule (view/edit time and paper limit)
- Login via Telegram Login Widget (OAuth) - no password needed

### 6. Admin Panel
- Accessible to users with `is_admin = true` flag
- Admins can access both their own user dashboard AND admin panel
- View user behaviors (from activity_logs):
  - New member registrations
  - Login/logout activity
  - Keyword updates (add/delete)
  - Schedule updates (create/update/remove)
  - Paper discussions with LLM
- User management:
  - Delete users
  - Toggle admin status
- UserId = Telegram chat ID

## Technical Architecture

### Tech Stack
- **Backend**: Python (FastAPI)
- **Frontend**: React
- **Database**: SQLite with SQLAlchemy ORM
- **Telegram**: python-telegram-bot
- **Web Scraping**: BeautifulSoup4, requests/httpx, feedparser
- **Scheduler**: APScheduler
- **LLM**: Generic OpenAI-compatible client
- **Authentication**: Telegram Login Widget, JWT for session management
- **Deployment**: VPS (Docker)

### Project Structure
```
PaperMonitorSite/
├── backend/
│   ├── config/
│   │   ├── settings.py          # Environment variables, API keys
│   │   └── database.py          # SQLAlchemy setup
│   ├── models/
│   │   ├── user.py
│   │   ├── keyword.py
│   │   ├── paper.py
│   │   ├── schedule.py          # Notification schedules
│   │   ├── notification.py      # Notification history
│   │   └── activity_log.py
│   ├── services/
│   │   ├── scrapers/
│   │   │   ├── arxiv_scraper.py
│   │   │   ├── scholar_scraper.py
│   │   │   ├── rss_scraper.py
│   │   │   └── blog_scraper.py
│   │   ├── telegram_bot.py      # Bot commands & handlers
│   │   ├── scheduler_service.py # APScheduler for notifications
│   │   ├── notification_service.py # Prepare & send recommendations
│   │   ├── llm_service.py       # LLM API integration
│   │   └── paper_matcher.py     # Match papers to keywords
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── keywords.py
│   │   │   ├── papers.py
│   │   │   └── admin.py
│   │   └── main.py              # FastAPI app
│   ├── utils/
│   │   └── deduplication.py     # Remove duplicate papers/keywords
│   ├── requirements.txt
│   └── main.py                  # Entry point
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Login.jsx
│   │   │   └── Admin.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   └── App.jsx
│   └── package.json
├── database/
│   └── papers.db                # SQLite database
├── .env.example
└── docker-compose.yml           # For VPS deployment
```

### Database Schema

**users**
- id (primary key)
- telegram_chat_id (unique, used as userId)
- username
- first_name
- last_name
- photo_url (from Telegram profile)
- is_admin
- created_at
- last_login

**keywords**
- id (primary key)
- user_id (foreign key)
- keyword (text)
- created_at

**papers**
- id (primary key)
- title
- url (unique)
- source (arxiv/scholar/rss/blog)
- authors
- abstract
- published_date
- discovered_at

**user_papers** (many-to-many)
- user_id (foreign key)
- paper_id (foreign key)
- matched_keywords (JSON array)
- notified (boolean)
- created_at

**schedules**
- id (primary key)
- user_id (foreign key, unique - one schedule per user)
- time (e.g., "09:00")
- paper_limit (integer, default: 5)
- timezone
- is_active
- created_at
- last_sent_at

**notifications**
- id (primary key)
- user_id (foreign key)
- schedule_id (foreign key, nullable)
- papers_sent (JSON array of paper IDs)
- sent_at

**activity_logs**
- id (primary key)
- user_id (foreign key)
- action (text: 'register', 'login', 'logout', 'keyword_add', 'keyword_delete', 'schedule_update', 'schedule_remove', 'discuss_paper')
- details (JSON)
- timestamp

## Workflow

1. **User Registration**: User starts chat with TrenderLinkBot on Telegram, automatically registered
2. **Keyword Setup**: User adds keywords via `/keyword_add` command
3. **Schedule Setup**: User sets notification schedule via `/schedule <time> [num]` command
4. **Paper Collection**: Background scrapers continuously collect papers from all sources
5. **Matching**: System matches new papers against user keywords
6. **Notification**: Scheduler sends curated recommendations at scheduled times
7. **Discussion**: User can discuss papers with LLM via `/discuss` command
8. **Web Access**: Optional login via Telegram OAuth for dashboard access

## Key Requirements
- Deduplication of papers (by URL) and keywords (case-insensitive)
- Rate limiting for web scrapers to avoid blocking
- Timezone-aware scheduling
- Secure API key storage (environment variables)
- Telegram OAuth integration for web authentication
- Admin audit trail for all user management actions
