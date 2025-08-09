# Implementation Summary

This repository contains a complete Telegram bot implementation that processes `.bat` and `.sh` files to extract video titles and links, based on your original extraction code.

## Core Components

### 1. `extractor.py` - The Heart of the System
This module implements the exact extraction logic from your original code:

```python
# 🎥 Extract video titles from yt-dlp logs
raw_titles = re.findall(r'Starting download: "(.*?)"', content)
clean_titles = [re.sub(r'\.(mp4|m3u8|pdf|mpd)$', '', t.strip(), flags=re.IGNORECASE) for t in raw_titles]

# Extract all stream/pwjarvis/youtube links
stream_links = re.findall(r'"(https?://(?:stream\.pwjarvis\.app|(?:www\.)?youtube\.com|youtu\.be)[^"]+)"', content)

# Add YouTube error links
error_links = re.findall(r'Video ID not found in URL: (https?://(?:www\.)?youtube\.com/embed/[^\s"]+)', content)

# 📄 Extract hidden PDF links
pdf_links = re.findall(r"(https?://[^\s\"']+\.pdf)", content)
```

**Key Features:**
- Extracts from yt-dlp download logs
- Handles YouTube links (including error cases)
- Processes PDF links with filename extraction
- Supports multiple file formats (.txt, .sh, .bat)
- Provides detailed statistics

### 2. `bot.py` - Telegram Integration
A complete Telegram bot with:

**Commands:**
- `/start` - Welcome message with instructions
- `/help` - Detailed help information
- `/extract` - Process uploaded files
- `/list` - Show extracted lectures with pagination
- `/download` - Download results as .txt file

**Features:**
- File upload handling (max 10MB)
- Inline keyboards for better UX
- Error handling and validation
- Webhook and polling modes
- Health check endpoints

### 3. `utils.py` - Supporting Functions
Utility functions for:
- File validation and sanitization
- Temporary file management
- Logging setup
- Error reporting
- File size formatting

## How It Works

### 1. File Upload Process
1. User uploads a `.bat` or `.sh` file to the bot
2. Bot validates file type and size
3. File is stored temporarily for processing

### 2. Extraction Process
1. Bot reads the file content
2. Applies regex patterns to extract:
   - Video titles from yt-dlp logs
   - YouTube and stream links
   - PDF links with filename extraction
   - Error links from logs
3. Creates structured lecture objects

### 3. Output Generation
1. Bot creates a formatted .txt file
2. Includes header with timestamp and statistics
3. Lists all extracted lectures as "Title : Link"
4. Sends file back to user

## Supported File Formats

### .txt Files
```
Lecture Title : https://stream.pwjarvis.app/...
Another Lecture : https://youtube.com/watch?v=...
```

### .sh/.bat Files
```bash
yt-dlp "https://stream.pwjarvis.app/video1" -o "Lecture 1.mp4"
yt-dlp "https://youtube.com/watch?v=abc123" -o "Lecture 2.mp4"
xdg-open "https://example.com/document.pdf"
```

## Deployment Options

### 1. Local Development
```bash
pip install -r requirements.txt
cp env.example .env
# Edit .env with your bot token
python bot.py
```

### 2. Cloud Deployment
- **Heroku**: Use Procfile and runtime.txt
- **Render**: Web service with environment variables
- **Railway**: Direct GitHub integration

## Testing

Run the test script to verify functionality:
```bash
python test_extractor.py
```

This will test both .txt and .sh file extraction with sample data.

## Key Improvements Over Original Code

1. **Telegram Integration**: Complete bot interface
2. **Error Handling**: Robust error handling and validation
3. **File Management**: Temporary file handling and cleanup
4. **User Experience**: Inline keyboards and pagination
5. **Deployment Ready**: Cloud deployment configuration
6. **Documentation**: Comprehensive guides and examples

## Usage Example

1. **Start the bot**: `/start`
2. **Upload file**: Send a .bat or .sh file
3. **Extract**: Use `/extract` command
4. **View results**: Use `/list` to see extracted lectures
5. **Download**: Use `/download` to get .txt file

## Statistics Provided

The bot provides detailed statistics:
- Total lectures extracted
- YouTube links count
- Stream links count
- PDF links count
- Other links count

## Security Features

- File size limits (10MB max)
- File type validation
- Sanitized filenames
- Temporary file cleanup
- Error message sanitization

This implementation provides a complete, production-ready solution that maintains the core extraction logic from your original code while adding a user-friendly Telegram interface and robust deployment capabilities. 