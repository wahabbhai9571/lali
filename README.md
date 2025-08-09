# Lecture Extractor Telegram Bot

A powerful Telegram bot that extracts lecture titles and links from various file formats (.txt, .sh, .bat) and provides them in a structured format. Based on advanced regex patterns to extract video titles from yt-dlp logs, YouTube links, and PDF documents.

## Features

- **Multi-format Support**: Extracts from .txt, .sh, .bat files
- **Advanced Extraction**: Uses regex patterns to extract from yt-dlp logs, YouTube links, and PDFs
- **Telegram Integration**: Easy-to-use bot interface with inline keyboards
- **Structured Output**: Generates organized .txt files with lecture data
- **Cloud Deployment**: Ready for Heroku/Render/Railway deployment
- **Error Handling**: Robust error handling and validation
- **Statistics**: Provides detailed extraction statistics

## Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/lecture-extractor-bot.git
   cd lecture-extractor-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your Telegram bot token
   ```

4. **Run the bot**
   ```bash
   python bot.py
   ```

### Deployment

#### Heroku Deployment

1. **Create Heroku app**
   ```bash
   heroku create your-bot-name
   ```

2. **Set environment variables**
   ```bash
   heroku config:set TELEGRAM_BOT_TOKEN=your_bot_token
   heroku config:set WEBHOOK_URL=https://your-app-name.herokuapp.com
   ```

3. **Deploy**
   ```bash
   git push heroku main
   ```

#### Render Deployment

1. **Connect your GitHub repository to Render**
2. **Create a new Web Service**
3. **Set environment variables**:
   - `TELEGRAM_BOT_TOKEN`: Your bot token
   - `WEBHOOK_URL`: Your Render service URL
4. **Deploy**

## Usage

### Bot Commands

- `/start` - Welcome message and instructions
- `/help` - Show available commands
- `/extract` - Extract lectures from uploaded file
- `/list` - List extracted lectures
- `/download` - Download extracted data as .txt file

### Supported File Formats

- **.txt files**: Plain text files with lecture data
- **.sh files**: Shell scripts containing lecture information
- **.bat files**: Batch files with lecture data

### File Format Requirements

The bot supports multiple formats:

#### For .txt files:
```
Lecture Title : URL
Another Lecture : URL
```

#### For .sh/.bat files:
The bot extracts from yt-dlp logs, YouTube links, and PDF documents using advanced regex patterns:

- **yt-dlp logs**: `Starting download: "Lecture Title.mp4"`
- **YouTube links**: `https://youtube.com/watch?v=...` or `https://youtu.be/...`
- **PDF links**: `https://example.com/document.pdf`
- **Error logs**: `Video ID not found in URL: https://www.youtube.com/embed/...`

### Examples:

#### .txt file:
```
Lecture 1 - Introduction to Electrical Engineering : https://stream.pwjarvis.app/video1
Lecture 2 - Basic Circuit Analysis : https://youtube.com/watch?v=abc123
```

#### .sh/.bat file:
```bash
yt-dlp "https://stream.pwjarvis.app/video1" -o "Lecture 1 - Introduction.mp4"
yt-dlp "https://youtube.com/watch?v=abc123" -o "Lecture 2 - Basics.mp4"
xdg-open "https://example.com/document.pdf"
```

## Project Structure

```
lecture-extractor-bot/
├── bot.py                 # Main bot file with Telegram integration
├── extractor.py           # Advanced lecture extraction logic
├── utils.py              # Utility functions and file handling
├── test_extractor.py     # Test script for extraction functionality
├── requirements.txt       # Python dependencies
├── Procfile             # Heroku deployment configuration
├── runtime.txt          # Python version specification
├── env.example          # Environment variables template
├── .gitignore           # Git ignore file
├── DEPLOYMENT.md        # Detailed deployment guide
└── README.md           # This file
```

## Environment Variables

- `TELEGRAM_BOT_TOKEN`: Your Telegram bot token from @BotFather
- `WEBHOOK_URL`: Your deployment URL (for webhook mode)
- `PORT`: Port for the web server (default: 5000)

## API Endpoints

- `GET /`: Health check endpoint
- `POST /webhook`: Telegram webhook endpoint

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team

## Changelog

### v1.0.0
- Initial release
- Basic lecture extraction functionality
- Telegram bot integration
- Heroku/Render deployment support 