# PaperMonitorSite

A comprehensive paper monitoring system that tracks papers from various sources (arXiv, Google Scholar, researcher blogs, RSS feeds) and delivers personalized recommendations via Telegram bot with AI-powered discussions.

## Features

### 🤖 Telegram Bot
- Full command interface for keyword management
- Scheduled daily notifications
- AI-powered paper discussions
- Manual paper requests anytime

### 🔍 Multi-Source Scraping
- arXiv (official API)
- Google Scholar (web scraping)
- RSS feeds (journals, blogs)
- Researcher blogs and websites

### 🎯 Smart Matching
- Automatic paper-to-keyword matching
- Deduplication across sources
- Relevance tracking

### 📅 Scheduled Notifications
- Daily paper recommendations
- Configurable time and paper limit
- Timezone-aware scheduling

### 🌐 Web Dashboard
- User dashboard for keyword management
- Browse paper history
- Configure notification schedule
- Admin panel for user management

### 🤖 LLM Integration
- AI-powered paper discussions
- Paper summarization
- Concept explanations
- Keyword suggestions

## Project Structure

```
PaperMonitorSite/
├── backend/          # Python FastAPI backend
│   ├── config/       # Configuration
│   ├── models/       # Database models
│   ├── services/     # Business logic
│   │   ├── scrapers/ # Paper scrapers
│   │   ├── telegram_bot.py
│   │   ├── llm_service.py
│   │   ├── paper_matcher.py
│   │   ├── notification_service.py
│   │   └── scheduler_service.py
│   └── api/          # REST API routes
├── frontend/         # React frontend
│   └── src/
│       ├── pages/    # Login, Dashboard, Admin
│       ├── contexts/ # Auth context
│       └── services/ # API client
├── database/         # SQLite database
└── PRDFile.md       # Product Requirements Document
```

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- ngrok (with authtoken configured)
- Telegram Bot Token (from @BotFather)
- LLM API Key (OpenAI, Anthropic, or compatible)

### Setup

```bash
# Install dependencies and initialize
bash setup.sh

# Configure environment
cp .env.example .env
# Edit .env with your tokens and keys

# Configure ngrok authtoken
ngrok config add-authtoken YOUR_NGROK_TOKEN
```

### Start Development

```bash
# Start backend + frontend + ngrok tunnel in one command
./start-dev.sh
```

### Run Telegram Bot (separately)

```bash
source .venv/bin/activate
cd backend
python run_bot.py
```

### Access

- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ngrok dashboard**: http://localhost:4040

## Telegram Bot Commands

- `/start` - Welcome message
- `/help` - Show all commands
- `/keyword_add <keyword>` - Add keyword
- `/keyword_delete <keyword>` - Remove keyword
- `/keyword_list` - Show keywords
- `/schedule <time> [num]` - Set notification (e.g., `/schedule 9:00 5`)
- `/remove_schedule` - Remove schedule
- `/latest` - Get latest papers now
- `/discuss <paper_id>` - Discuss paper with AI

## Configuration

Edit `.env` file:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_BOT_USERNAME=TrenderLinkBot

# LLM API
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_api_key
LLM_MODEL_ID=gpt-4

# Database
DATABASE_URL=sqlite:///./database/papers.db

# JWT Secret
JWT_SECRET_KEY=your_secret_key

# Scheduler
SCRAPER_INTERVAL_HOURS=6
```

## How It Works

1. **User Registration**: User starts chat with bot on Telegram
2. **Keyword Setup**: User adds keywords via bot commands
3. **Schedule Setup**: User sets notification time and paper limit
4. **Paper Collection**: Background scheduler fetches papers every N hours
5. **Matching**: System matches papers to user keywords
6. **Notifications**: Scheduler sends papers at scheduled times
7. **Discussion**: Users can discuss papers with AI
8. **Web Access**: Optional web dashboard for advanced management

## Architecture

### Backend (Python/FastAPI)
- **FastAPI**: REST API server
- **SQLAlchemy**: ORM for SQLite
- **python-telegram-bot**: Telegram integration
- **APScheduler**: Background task scheduling
- **OpenAI SDK**: LLM integration
- **BeautifulSoup4**: Web scraping

### Frontend (React)
- **React 18**: UI framework
- **React Router**: Navigation
- **Axios**: HTTP client
- **Vite**: Build tool

### Database (SQLite)
- Users, Keywords, Papers
- Schedules, Notifications
- Activity Logs

## Deployment

### Docker Compose

```bash
docker-compose up -d
```

### Manual Deployment

1. Set up Python environment
2. Configure environment variables
3. Run backend services
4. Build and serve frontend
5. Set up reverse proxy (nginx)

See `docker-compose.yml` for reference.

## Testing

```bash
cd backend

# Test LLM service
python test_llm.py

# Test scrapers
python test_scrapers.py

# Test complete workflow
python test_workflow.py
```

## Documentation

- [Backend README](./backend/README.md) - Detailed backend documentation
- [Frontend README](./frontend/README.md) - Frontend setup and development
- [PRD File](./PRDFile.md) - Complete product requirements

## API Documentation

Interactive API documentation available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/yourusername/PaperMonitorSite/issues)
- Documentation: See README files in backend/ and frontend/

## Roadmap

- [ ] Email notifications
- [ ] Paper export (PDF, BibTeX)
- [ ] Advanced search and filtering
- [ ] Paper recommendations with ML
- [ ] Multi-language support
- [ ] Mobile app
- [ ] Integration with reference managers

## Acknowledgments

- arXiv for their excellent API
- Telegram for bot platform
- OpenAI/Anthropic for LLM APIs
- All open-source libraries used in this project
