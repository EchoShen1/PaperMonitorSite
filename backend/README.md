# PaperMonitorSite Backend

Complete backend implementation for the paper monitoring and recommendation system.

## Features

✅ **Telegram Bot** - Full command interface for users
✅ **Multi-Source Scrapers** - arXiv, RSS feeds, Google Scholar, blogs
✅ **Paper Matching** - Automatic matching of papers to user keywords
✅ **Scheduled Notifications** - Daily paper recommendations
✅ **LLM Integration** - AI-powered paper discussions
✅ **Database** - SQLite with SQLAlchemy ORM

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp ../.env.example ../.env
```

Edit `.env` and add your credentials:

```env
# Telegram Bot (get from @BotFather)
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_BOT_USERNAME=TrenderLinkBot

# LLM API (OpenAI, Anthropic, or compatible)
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_api_key_here
LLM_MODEL_ID=gpt-4

# Database
DATABASE_URL=sqlite:///./database/papers.db

# JWT Secret (generate a random string)
JWT_SECRET_KEY=your_secret_key_here

# Scheduler
SCRAPER_INTERVAL_HOURS=6
```

### 3. Initialize Database

```bash
python main.py
```

This will create the database and tables.

## Running the System

### Option 1: Run Bot + Scheduler (Recommended)

This runs both the Telegram bot and the background scheduler:

```bash
python run_bot.py
```

The scheduler will:
- Fetch and match papers every 6 hours (configurable)
- Check for scheduled notifications every minute
- Send notifications to users at their configured times

### Option 2: Run Components Separately

**Telegram Bot Only:**
```bash
python services/telegram_bot.py
```

**API Server Only:**
```bash
python main.py
```

## Testing

### Test Individual Components

**Test LLM Service:**
```bash
python test_llm.py
```

**Test Scrapers:**
```bash
python test_scrapers.py
```

**Test Complete Workflow:**
```bash
python test_workflow.py
```

This will:
1. Create a test user with keywords
2. Fetch and match papers
3. Optionally send a test notification

## Telegram Bot Commands

### User Commands
- `/start` - Welcome message and introduction
- `/help` - Show all commands
- `/keyword_add <keyword>` - Add a keyword
- `/keyword_delete <keyword>` - Remove a keyword
- `/keyword_list` - Show all your keywords
- `/schedule <time> [num]` - Set notification schedule (e.g., `/schedule 9:00 5`)
- `/remove_schedule` - Remove notification schedule
- `/latest` - Get latest papers immediately
- `/discuss <paper_id>` - Discuss a paper with AI

## Architecture

```
backend/
├── config/
│   ├── settings.py          # Configuration management
│   └── database.py          # Database setup
├── models/                  # SQLAlchemy models
│   ├── user.py
│   ├── keyword.py
│   ├── paper.py
│   ├── schedule.py
│   ├── notification.py
│   └── activity_log.py
├── services/
│   ├── scrapers/           # Paper scrapers
│   │   ├── arxiv_scraper.py
│   │   ├── rss_scraper.py
│   │   ├── scholar_scraper.py
│   │   └── blog_scraper.py
│   ├── telegram_bot.py     # Telegram bot
│   ├── llm_service.py      # LLM integration
│   ├── paper_matcher.py    # Paper matching logic
│   ├── notification_service.py  # Notification sender
│   └── scheduler_service.py     # Background scheduler
├── api/                    # FastAPI routes (TODO)
└── main.py                 # API server entry point
```

## How It Works

### 1. User Registration
- User starts chat with bot on Telegram
- Automatically registered in database
- Can add keywords and set schedule

### 2. Paper Collection (Background)
- Scheduler runs every N hours
- Fetches papers from all sources (arXiv, RSS, blogs)
- Matches papers to user keywords
- Stores in database

### 3. Notifications
- Scheduler checks every minute for due notifications
- Sends papers to users at their scheduled time
- Users can also request papers anytime with `/latest`

### 4. Paper Discussion
- Users can discuss any paper with AI using `/discuss <paper_id>`
- LLM provides summaries, explanations, and answers questions

## Troubleshooting

### Bot not responding
- Check `TELEGRAM_BOT_TOKEN` in `.env`
- Verify bot is running: `python run_bot.py`
- Check logs for errors

### No papers found
- Verify keywords are added: `/keyword_list`
- Check if scrapers are working: `python test_scrapers.py`
- Run manual matching: `python test_workflow.py`

### LLM not working
- Check `LLM_BASE_URL` and `LLM_API_KEY` in `.env`
- Test LLM: `python test_llm.py`
- Verify API credits/quota

### Notifications not sending
- Check scheduler is running (should see logs every minute)
- Verify schedule is set: check database or use web interface
- Check Telegram bot permissions

## Development

### Adding New Scrapers

1. Create new scraper in `services/scrapers/`
2. Implement `search_papers()` method
3. Return list of paper dictionaries
4. Add to `paper_matcher.py`

### Adding New Bot Commands

1. Add handler function in `telegram_bot.py`
2. Register with `application.add_handler()`
3. Update help text

## Production Deployment

See main `README.md` and `docker-compose.yml` for deployment instructions.

## License

See main project LICENSE file.
