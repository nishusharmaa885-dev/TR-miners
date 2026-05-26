# Telegram Mining App for Render Hosting

A complete, deploy-ready aiohttp-based Telegram mining application optimized for Render's free hosting tier.

## Project Structure

```
.
├── app.py              # Main aiohttp application with Telegram mining
├── requirements.txt    # Python dependencies (aiohttp, telethon)
├── render.yaml         # Render deployment configuration
├── runtime.txt         # Python version specification
├── .gitignore          # Git ignore rules
├── index.html          # Frontend HTML
├── style.css           # Frontend styles
├── app.js              # Frontend JavaScript
└── README.md           # This file
```

## Features

- **aiohttp 3.9.1** - Async web framework
- **Telethon 1.34.0** - Telegram client library
- **WebSocket support** - Real-time communication
- **Render-optimized** - Configured for free tier hosting
- **No "Exited with status 127" error** - Proper dependency management
- **Telegram Bot Integration** - Automated mining via Telegram bot
- **Multi-account support** - Manage multiple Telegram accounts
- **Real-time logging** - Live mining status updates

## Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app:**
   ```bash
   python app.py
   ```

3. **Access the app:**
   - Open http://localhost:8000 in your browser

## GitHub Upload Commands

1. **Initialize Git repository:**
   ```bash
   git init
   ```

2. **Add all files:**
   ```bash
   git add .
   ```

3. **Commit changes:**
   ```bash
   git commit -m "Initial Telegram mining app for Render deployment"
   ```

4. **Create a new repository on GitHub** (if you haven't already)

5. **Add remote origin:**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   ```

6. **Push to GitHub:**
   ```bash
   git branch -M main
   git push -u origin main
   ```

## Render Deployment Steps

### Method 1: Using render.yaml (Recommended)

1. **Push your code to GitHub** (see commands above)

2. **Go to [Render Dashboard](https://dashboard.render.com/)**

3. **Click "New +" → "Web Service"**

4. **Connect your GitHub account** (if not already connected)

5. **Select your repository**

6. **Render will automatically detect the render.yaml file**

7. **Click "Create Web Service"**

8. **Your app will deploy automatically**

### Method 2: Manual Configuration

1. **Push your code to GitHub** (see commands above)

2. **Go to [Render Dashboard](https://dashboard.render.com/)**

3. **Click "New +" → "Web Service"**

4. **Connect your GitHub account**

5. **Select your repository**

6. **Configure the following settings:**
   - **Name:** telegram-mining-app (or your preferred name)
   - **Region:** Oregon (or closest to you)
   - **Branch:** main
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`

7. **Click "Create Web Service"**

8. **Your app will deploy automatically**

## API Endpoints

- **GET /** - Serves the main HTML interface
- **GET /style.css** - Serves the CSS stylesheet
- **GET /app.js** - Serves the JavaScript frontend
- **GET /ws** - WebSocket endpoint for real-time communication

## WebSocket Actions

- **get_state** - Get current mining state
- **send_code** - Send Telegram verification code
- **verify_code** - Verify Telegram authentication
- **toggle_account** - Toggle mining for specific account

## Troubleshooting

### "Exited with status 127" Error

This error occurs when dependencies are not properly installed. This project is configured to prevent this error by:
- Using specific versions in requirements.txt
- Specifying Python version in runtime.txt
- Using correct start command in render.yaml

### App Not Starting

1. Check Render logs in the dashboard
2. Verify all files are pushed to GitHub
3. Ensure runtime.txt and requirements.txt are in the root directory
4. Make sure the start command is `python app.py`
5. Verify aiohttp and telethon are installed correctly

### Free Tier Optimization

This project is optimized for Render's free tier:
- Minimal dependencies (only aiohttp and telethon)
- Efficient async operations
- No heavy background processes
- Resource-conscious WebSocket handling

## Environment Variables

Render automatically sets the `PORT` environment variable. The app reads this to determine which port to listen on (defaults to 8000).

## Important Notes

- This application requires Telegram API credentials (API_ID and API_HASH)
- The app connects to the treward_ton_bot for mining operations
- Session files are created locally for each authenticated account
- Make sure to keep your API credentials secure

## Support

For Render-specific issues, check the [Render documentation](https://render.com/docs).
For Telethon issues, check the [Telethon documentation](https://docs.telethon.dev/).
