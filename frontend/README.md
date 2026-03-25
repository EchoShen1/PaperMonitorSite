# PaperMonitorSite Frontend

React frontend for the paper monitoring and recommendation system.

## Features

✅ **Telegram OAuth Login** - Secure authentication via Telegram
✅ **User Dashboard** - Manage keywords, schedule, and view papers
✅ **Admin Panel** - User management and activity monitoring
✅ **Responsive Design** - Works on desktop and mobile
✅ **Real-time Updates** - Auto-refresh data

## Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Backend

Make sure the backend API is running on `http://localhost:8000`

The frontend is configured to proxy API requests to the backend via Vite.

### 3. Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Build for Production

```bash
npm run build
```

This creates an optimized production build in the `dist/` directory.

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components (future)
│   ├── contexts/
│   │   └── AuthContext.jsx  # Authentication context
│   ├── pages/
│   │   ├── Login.jsx        # Login page
│   │   ├── Dashboard.jsx    # User dashboard
│   │   └── Admin.jsx        # Admin panel
│   ├── services/
│   │   └── api.js           # API client
│   ├── App.jsx              # Main app component
│   ├── App.css              # Global styles
│   └── main.jsx             # Entry point
├── index.html
├── vite.config.js
└── package.json
```

## Pages

### Login Page (`/`)
- Telegram OAuth login
- Test login for development

### Dashboard (`/dashboard`)
- View paper statistics
- Manage keywords (add/delete)
- Configure notification schedule
- Browse recent papers

### Admin Panel (`/admin`)
- View all users
- User management (delete, toggle admin)
- Activity logs
- System statistics

## API Integration

The frontend communicates with the backend API:

- **Auth**: `/api/auth/*`
- **Keywords**: `/api/keywords/*`
- **Papers**: `/api/papers/*`
- **Users**: `/api/users/*`
- **Admin**: `/api/admin/*`

All requests include JWT token in Authorization header.

## Authentication Flow

1. User clicks "Login with Telegram"
2. Telegram OAuth widget authenticates user
3. Backend verifies Telegram data and issues JWT token
4. Frontend stores token in localStorage
5. Token included in all subsequent API requests
6. Auto-logout on token expiration

## Development Notes

### Test Login

For development, a test login button is available on the login page. This bypasses Telegram OAuth and creates a mock user.

**Remove this in production!**

### Telegram Login Widget

To implement real Telegram login:

1. Add Telegram Login Widget script to `index.html`:
```html
<script async src="https://telegram.org/js/telegram-widget.js?22"></script>
```

2. Add widget to Login page:
```jsx
<div id="telegram-login-bot_name" data-onauth="onTelegramAuth(user)" data-request-access="write"></div>
```

3. Configure bot domain with @BotFather

## Styling

The app uses vanilla CSS with a clean, modern design:

- Color scheme: Purple gradient (#667eea, #764ba2)
- Responsive grid layouts
- Card-based UI
- Mobile-friendly

## Future Enhancements

- [ ] Dark mode
- [ ] Paper search and filtering
- [ ] Export papers to PDF
- [ ] Email notifications
- [ ] Multi-language support
- [ ] Paper recommendations with AI
- [ ] Social sharing features

## Troubleshooting

### API Connection Issues

If you see CORS errors:
- Make sure backend is running on port 8000
- Check Vite proxy configuration in `vite.config.js`

### Authentication Issues

If login doesn't work:
- Check backend JWT configuration
- Verify Telegram bot token
- Clear localStorage and try again

### Build Issues

If build fails:
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again
- Check Node.js version (requires 16+)

## License

See main project LICENSE file.
