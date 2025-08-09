# Deployment Guide

This guide will help you deploy the Lecture Extractor Telegram Bot to various platforms.

## Prerequisites

1. **Telegram Bot Token**: Get a bot token from [@BotFather](https://t.me/BotFather)
2. **Git Account**: For version control
3. **Platform Account**: Heroku, Render, or Railway account

## Local Development Setup

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd lecture-extractor-bot
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Environment Variables
```bash
# Copy the example environment file
cp env.example .env

# Edit .env with your bot token
# Replace 'your_bot_token_here' with your actual bot token
```

### 4. Run the Bot
```bash
python bot.py
```

The bot will start in polling mode for development.

## Deployment Options

### Option 1: Heroku Deployment

#### Step 1: Install Heroku CLI
```bash
# Download and install from https://devcenter.heroku.com/articles/heroku-cli
```

#### Step 2: Login to Heroku
```bash
heroku login
```

#### Step 3: Create Heroku App
```bash
heroku create your-bot-name
```

#### Step 4: Set Environment Variables
```bash
heroku config:set TELEGRAM_BOT_TOKEN=your_actual_bot_token
heroku config:set WEBHOOK_URL=https://your-app-name.herokuapp.com
```

#### Step 5: Deploy
```bash
git add .
git commit -m "Initial deployment"
git push heroku main
```

#### Step 6: Set Webhook
```bash
# The bot will automatically set the webhook when deployed
# You can verify by checking the logs:
heroku logs --tail
```

### Option 2: Render Deployment

#### Step 1: Connect GitHub Repository
1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" and select "Web Service"
3. Connect your GitHub repository

#### Step 2: Configure the Service
- **Name**: `lecture-extractor-bot`
- **Environment**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python bot.py`

#### Step 3: Set Environment Variables
In the Render dashboard, add these environment variables:
- `TELEGRAM_BOT_TOKEN`: Your bot token
- `WEBHOOK_URL`: Your Render service URL (e.g., `https://your-app.onrender.com`)

#### Step 4: Deploy
Click "Create Web Service" and wait for deployment to complete.

### Option 3: Railway Deployment

#### Step 1: Connect Repository
1. Go to [Railway Dashboard](https://railway.app)
2. Click "New Project" and select "Deploy from GitHub repo"

#### Step 2: Configure Environment Variables
Add these variables in Railway dashboard:
- `TELEGRAM_BOT_TOKEN`: Your bot token
- `WEBHOOK_URL`: Your Railway service URL

#### Step 3: Deploy
Railway will automatically deploy your application.

## Testing the Deployment

### 1. Test Bot Commands
Send these commands to your bot:
- `/start` - Welcome message
- `/help` - Show help
- Upload a `.txt`, `.sh`, or `.bat` file
- `/extract` - Extract lectures
- `/list` - List extracted lectures
- `/download` - Download results

### 2. Test File Processing
Create a test file with this content:
```
Lecture 1 - Introduction : https://stream.pwjarvis.app/video1
Lecture 2 - Basics : https://youtube.com/watch?v=abc123
```

Upload it to the bot and test the extraction.

## Troubleshooting

### Common Issues

#### 1. Bot Not Responding
- Check if the bot token is correct
- Verify webhook URL is accessible
- Check deployment logs for errors

#### 2. File Upload Issues
- Ensure file size is under 10MB
- Check file format (.txt, .sh, .bat only)
- Verify file encoding (UTF-8)

#### 3. Extraction Errors
- Check file content format
- Verify regex patterns in extractor.py
- Review bot logs for specific errors

### Debug Commands

#### Heroku
```bash
heroku logs --tail
heroku config:get TELEGRAM_BOT_TOKEN
```

#### Render
- Check logs in the Render dashboard
- Verify environment variables

#### Railway
- Check logs in Railway dashboard
- Verify environment variables

## Monitoring

### Health Check
Your bot includes a health check endpoint:
- `GET /` - Returns bot status

### Logs
- Local: Check `bot.log` file
- Heroku: `heroku logs --tail`
- Render: Dashboard logs
- Railway: Dashboard logs

## Security Considerations

1. **Bot Token**: Never commit your bot token to version control
2. **Environment Variables**: Use platform-specific environment variable management
3. **File Validation**: The bot validates file types and sizes
4. **Error Handling**: Sensitive information is not exposed in error messages

## Scaling

### For High Traffic
1. **Database**: Consider adding a database for persistent storage
2. **Caching**: Implement Redis for caching
3. **Load Balancing**: Use multiple bot instances
4. **Monitoring**: Add application monitoring (e.g., Sentry)

## Support

For issues and questions:
1. Check the logs for error messages
2. Review the troubleshooting section
3. Create an issue on GitHub
4. Contact the development team

## Updates

To update your deployed bot:
1. Make changes to your code
2. Commit and push to your repository
3. Redeploy (automatic with most platforms)
4. Test the updated functionality 