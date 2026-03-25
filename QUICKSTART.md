# Quick Start Guide

Get PaperMonitorSite up and running in 5 minutes!

## Prerequisites

- Python 3.9+ installed
- Node.js 16+ installed
- Telegram account
- LLM API key (OpenAI, Anthropic, or compatible)

## Step 1: Get Telegram Bot Token

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
5. Send `/setdomain` to BotFather and set your domain (for web login)

## Step 2: Get LLM API Key

Choose one:
- **OpenAI**: https://platform.openai.com/api-keys
- **Anthropic**: https://console.anthropic.com/
- **Other**: Any OpenAI-compatible API

## Step 3: Run Setup Script

```bash
# Clone or navigate to project directory
cd PaperMonitorSite

# Run setup script
./setup.sh

# Or manually:
# 1. Copy .env.example to .env
# 2. Edit .env with your tokens
# 3. cd backend && pip install -r requirements.txt
# 4. python init_db.py
# 5. cd ../frontend && npm install
```

## Step 4: Configure Environment

Edit `.env` file:

```env
# Required
TELEGRAM_BOT_TOKEN=your_bot_token_here
LLM_API_KEY=your_llm_api_key_here

# Optional (defaults provided)
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_ID=gpt-4
JWT_SECRET_KEY=generate_a_random_string_here
SCRAPER_INTERVAL_HOURS=6
```

## Step 5: Initialize Database

```bash
cd backend
python init_db.py
```

This will:
- Create database tables
- Optionally seed test data

## Step 6: Start Backend

```bash
cd backend
python run_bot.py
```

You should see:
```
Starting PaperMonitorSite Bot Service
Database initialized
Scheduler started
Bot is running...
```

## Step 7: Start Frontend (Optional)

Open a new terminal:

```bash
cd frontend
npm run dev
```

Access at: http://localhost:3000

## Step 8: Test Telegram Bot

1. Open Telegram
2. Search for your bot (username you set with BotFather)
3. Send `/start` command
4. Try commands:
   - `/keyword_add machine learning`
   - `/schedule 9:00 5`
   - `/latest`

## Step 9: Access Web Dashboard

1. Go to http://localhost:3000
2. Click "Login with Telegram"
3. Manage keywords and schedule

## Troubleshooting

### Bot not responding
- Check `TELEGRAM_BOT_TOKEN` in `.env`
- Verify bot is running: `python run_bot.py`
- Check logs for errors

### Database errors
- Delete `database/papers.db` and run `python init_db.py` again
- Check file permissions

### Frontend can't connect to API
- Make sure backend is running on port 8000
- Check browser console for errors
- Verify CORS settings

### LLM not working
- Check `LLM_API_KEY` in `.env`
- Verify API credits/quota
- Test with: `python test_llm.py`

## Next Steps

1. **Add Keywords**: Use `/keyword_add` command
2. **Set Schedule**: Use `/schedule 9:00 5` for daily notifications
3. **Browse Papers**: Use `/latest` or check web dashboard
4. **Discuss Papers**: Use `/discuss <paper_id>` to chat with AI
5. **Make Admin**: Run `python manage_db.py` and select option 3

## Useful Commands

```bash
# Backend
cd backend
python run_bot.py          # Start bot + scheduler
python main.py             # Start API only
python init_db.py          # Initialize database
python manage_db.py        # Database management
python test_llm.py         # Test LLM service
python test_scrapers.py    # Test scrapers
python test_workflow.py    # Test complete workflow

# Frontend
cd frontend
npm run dev                # Development server
npm run build              # Production build
npm run preview            # Preview production build
```

## Production Deployment

See main README.md for Docker deployment instructions.

## Getting Help

- Check logs in terminal
- Review error messages
- See documentation in README files
- Check API docs: http://localhost:8000/docs

## Success Checklist

- [ ] Bot responds to `/start` command
- [ ] Can add keywords via `/keyword_add`
- [ ] Can set schedule via `/schedule`
- [ ] Papers appear with `/latest`
- [ ] Web dashboard loads
- [ ] Can login via Telegram
- [ ] Admin panel accessible (if admin)

Congratulations! 🎉 Your PaperMonitorSite is ready!
