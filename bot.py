#!/usr/bin/env python3
"""
Lecture Extractor Telegram Bot
Extracts lecture titles and links from various file formats
"""

import os
import logging
import tempfile
import re
from typing import List, Tuple, Dict
from datetime import datetime

from flask import Flask, request, jsonify
import requests
import asyncio
import threading
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters
)
from dotenv import load_dotenv

from extractor import LectureExtractor
from utils import setup_logging, validate_file, create_download_file

# Load environment variables
load_dotenv()

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Global variables
extracted_lectures: Dict[int, List[Dict]] = {}
user_sessions: Dict[int, Dict] = {}

# Admin and authorized users
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', 0))  # Your Telegram ID
authorized_users: set = {ADMIN_USER_ID} if ADMIN_USER_ID else set()

class LectureBot:
    def __init__(self):
        self.token = os.getenv('TELEGRAM_BOT_TOKEN')
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables")
        
        self.extractor = LectureExtractor()
        # Avoid creating Updater under Python 3.13 by disabling it in webhook mode
        webhook_url_env = os.getenv('WEBHOOK_URL')
        builder = Application.builder().token(self.token)
        if webhook_url_env:
            builder = builder.updater(None)
        self.application = builder.build()
        self.setup_handlers()
        # Start an asyncio loop in background for processing updates
        self.loop = asyncio.new_event_loop()
        self._loop_thread = threading.Thread(target=self._run_loop, daemon=True)
        self._loop_thread.start()
        # Initialize and start the application inside the loop
        asyncio.run_coroutine_threadsafe(self._start_application(), self.loop)

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    async def _start_application(self):
        await self.application.initialize()
        await self.application.start()
        logger.info("Telegram Application started")

    async def _stop_application(self):
        try:
            await self.application.stop()
            await self.application.shutdown()
        finally:
            self.loop.stop()
    
    def is_authorized(self, user_id: int) -> bool:
        """Check if user is authorized to use the bot"""
        return user_id in authorized_users
    
    def add_authorized_user(self, user_id: int) -> bool:
        """Add a user to authorized users list"""
        if user_id not in authorized_users:
            authorized_users.add(user_id)
            return True
        return False
    
    def remove_authorized_user(self, user_id: int) -> bool:
        """Remove a user from authorized users list"""
        if user_id in authorized_users and user_id != ADMIN_USER_ID:
            authorized_users.remove(user_id)
            return True
        return False
    
    def setup_handlers(self):
        """Setup bot command handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("extract", self.extract_command))
        self.application.add_handler(CommandHandler("list", self.list_command))
        self.application.add_handler(CommandHandler("download", self.download_command))
        self.application.add_handler(CommandHandler("adduser", self.adduser_command))
        self.application.add_handler(CommandHandler("removeuser", self.removeuser_command))
        self.application.add_handler(CommandHandler("listusers", self.listusers_command))
        self.application.add_handler(MessageHandler(filters.Document.ALL, self.handle_document))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
    
    async def check_authorization(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
        """Check if user is authorized and send message if not"""
        user_id = update.effective_user.id
        
        if not self.is_authorized(user_id):
            await update.message.reply_text(
                "❌ You are not authorized to use this bot. Please contact @rickcoder007"
            )
            return False
        return True
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        if not await self.check_authorization(update, context):
            return
            
        user_id = update.effective_user.id
        welcome_message = """
🎓 *Lecture Extractor Bot*

Welcome! I can help you extract lecture titles and links from various file formats.

*Supported Formats:*
• .txt files
• .sh files  
• .bat files

*Available Commands:*
• `/extract` - Extract lectures from uploaded file
• `/list` - Show extracted lectures
• `/download` - Download extracted data
• `/help` - Show this help message

*How to use:*
1. Upload a file containing lecture data
2. Use `/extract` to process the file
3. Use `/list` to view extracted lectures
4. Use `/download` to get the data as a .txt file

*File Format Expected:*
```
Lecture Title : https://stream.pwjarvis.app/...
Another Lecture : https://stream.pwjarvis.app/...
```
        """
        
        keyboard = [
            [InlineKeyboardButton("📁 Upload File", callback_data="upload_file")],
            [InlineKeyboardButton("📋 Show Commands", callback_data="show_commands")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_message,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        if not await self.check_authorization(update, context):
            return
            
        help_text = """
📚 *Lecture Extractor Bot - Help*

*Commands:*
• `/start` - Welcome message
• `/help` - Show this help
• `/extract` - Extract lectures from file
• `/list` - List extracted lectures
• `/download` - Download data as .txt

*Admin Commands:*
• `/adduser <user_id>` - Add user to authorized list
• `/removeuser <user_id>` - Remove user from authorized list
• `/listusers` - List all authorized users

*Supported File Types:*
• .txt - Text files
• .sh - Shell scripts
• .bat - Batch files

*Expected Format:*
```
Lecture Title : URL
Another Lecture : URL
```

*Example:*
```
Demo Lecture by Pankaj Singh Sir : https://stream.pwjarvis.app/...
```

For support, contact the development team.
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def adduser_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /adduser command - Admin only"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text("❌ Only admin can use this command.")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Usage: /adduser <telegram_user_id>")
            return
        
        try:
            new_user_id = int(context.args[0])
            if self.add_authorized_user(new_user_id):
                await update.message.reply_text(f"✅ User {new_user_id} has been added to authorized users.")
            else:
                await update.message.reply_text(f"ℹ️ User {new_user_id} is already authorized.")
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID. Please provide a valid numeric user ID.")
    
    async def removeuser_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /removeuser command - Admin only"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text("❌ Only admin can use this command.")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Usage: /removeuser <telegram_user_id>")
            return
        
        try:
            remove_user_id = int(context.args[0])
            if self.remove_authorized_user(remove_user_id):
                await update.message.reply_text(f"✅ User {remove_user_id} has been removed from authorized users.")
            else:
                await update.message.reply_text(f"ℹ️ User {remove_user_id} was not in authorized users or is admin.")
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID. Please provide a valid numeric user ID.")
    
    async def listusers_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /listusers command - Admin only"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text("❌ Only admin can use this command.")
            return
        
        users_list = "\n".join([f"• {uid}" for uid in sorted(authorized_users)])
        await update.message.reply_text(f"📋 *Authorized Users:*\n\n{users_list}", parse_mode='Markdown')
    
    async def extract_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /extract command"""
        if not await self.check_authorization(update, context):
            return
            
        user_id = update.effective_user.id
        
        if user_id not in user_sessions or 'current_file' not in user_sessions[user_id]:
            await update.message.reply_text(
                "❌ No file uploaded. Please upload a file first and then use /extract."
            )
            return
        
        file_path = user_sessions[user_id]['current_file']
        
        try:
            # Extract lectures from the file
            lectures = self.extractor.extract_lectures(file_path)
            
            if not lectures:
                await update.message.reply_text(
                    "❌ No lectures found in the file. Please check the file format."
                )
                return
            
            # Store extracted lectures
            extracted_lectures[user_id] = lectures
            
            # Get detailed statistics
            stats = self.extractor.get_extraction_stats(file_path)
            
            # Create summary
            summary = f"""
✅ *Extraction Complete!*

📊 *Statistics:*
• Total Lectures: {stats['total_lectures']}
• Total PDF Notes: {stats['pdf_links']}
"""
            
            keyboard = [
                [InlineKeyboardButton("📥 Download Data", callback_data="download_data")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                summary,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
            
        except Exception as e:
            logger.error(f"Error extracting lectures: {e}")
            await update.message.reply_text(
                f"❌ Error extracting lectures: {str(e)}"
            )
    
    async def list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /list command"""
        if not await self.check_authorization(update, context):
            return
            
        user_id = update.effective_user.id
        
        if user_id not in extracted_lectures or not extracted_lectures[user_id]:
            await update.message.reply_text(
                "❌ No lectures extracted yet. Use /extract first."
            )
            return
        
        lectures = extracted_lectures[user_id]
        
        # Create paginated list
        page = context.user_data.get('list_page', 0)
        items_per_page = 10
        total_pages = (len(lectures) + items_per_page - 1) // items_per_page
        
        start_idx = page * items_per_page
        end_idx = start_idx + items_per_page
        page_lectures = lectures[start_idx:end_idx]
        
        list_text = f"📋 *Extracted Lectures* (Page {page + 1}/{total_pages})\n\n"
        
        for i, lecture in enumerate(page_lectures, start_idx + 1):
            title = lecture['title'][:60] + "..." if len(lecture['title']) > 60 else lecture['title']
            list_text += f"{i}. {title}\n"
        
        # Create navigation keyboard
        keyboard = []
        nav_row = []
        
        if page > 0:
            nav_row.append(InlineKeyboardButton("⬅️ Previous", callback_data=f"page_{page-1}"))
        
        if page < total_pages - 1:
            nav_row.append(InlineKeyboardButton("Next ➡️", callback_data=f"page_{page+1}"))
        
        if nav_row:
            keyboard.append(nav_row)
        
        keyboard.append([InlineKeyboardButton("📥 Download All", callback_data="download_data")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            list_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    async def download_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /download command"""
        if not await self.check_authorization(update, context):
            return
            
        user_id = update.effective_user.id
        
        if user_id not in extracted_lectures or not extracted_lectures[user_id]:
            await update.message.reply_text(
                "❌ No lectures extracted yet. Use /extract first."
            )
            return
        
        try:
            # Get original filename from user session
            original_filename = user_sessions.get(user_id, {}).get('original_filename', 'lectures')
            
            # Create base filename from original file (remove extension and add .txt)
            base_name = os.path.splitext(original_filename)[0]
            output_filename = f"{base_name}.txt"
            
            # Get statistics for caption
            file_path = user_sessions[user_id]['current_file']
            stats = self.extractor.get_extraction_stats(file_path)
            
            # Create download file
            file_path = create_download_file(extracted_lectures[user_id])
            
            # Send file
            with open(file_path, 'rb') as f:
                await context.bot.send_document(
                    chat_id=update.effective_chat.id,
                    document=f,
                    filename=output_filename,
                    caption=f"✅ *Extraction Completed!*\n\nExtracted by 🦅Golden Eagle🦅\nContact bot @GoldenEagleContactbot\n\n📊 *Statistics:*\n• Total Lectures: {stats['total_lectures']}\n• Total PDF Notes: {stats['pdf_links']}"
                )
            
            # Clean up temporary file
            os.remove(file_path)
            
        except Exception as e:
            logger.error(f"Error creating download file: {e}")
            await update.message.reply_text(
                f"❌ Error creating download file: {str(e)}"
            )
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle document uploads"""
        if not await self.check_authorization(update, context):
            return
            
        user_id = update.effective_user.id
        document = update.message.document
        
        # Validate file
        if not validate_file(document):
            await update.message.reply_text(
                "❌ Unsupported file format. Please upload a .txt, .sh, or .bat file."
            )
            return
        
        try:
            # Download file
            file = await context.bot.get_file(document.file_id)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(document.file_name)[1]) as tmp_file:
                await file.download_to_drive(tmp_file.name)
                file_path = tmp_file.name
            
            # Store file path and original filename in user session
            if user_id not in user_sessions:
                user_sessions[user_id] = {}
            
            user_sessions[user_id]['current_file'] = file_path
            user_sessions[user_id]['original_filename'] = document.file_name
            
            await update.message.reply_text(
                f"✅ File uploaded successfully!\n\n"
                f"📁 File: {document.file_name}\n"
                f"📏 Size: {document.file_size} bytes\n\n"
                f"Use `/extract` to process this file and extract lectures."
            )
            
        except Exception as e:
            logger.error(f"Error handling document: {e}")
            await update.message.reply_text(
                f"❌ Error processing file: {str(e)}"
            )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        
        # Check authorization for callback queries
        if not self.is_authorized(user_id):
            await query.edit_message_text(
                "❌ You are not authorized to use this bot. Please contact @rickcoder007"
            )
            return
        
        if query.data == "upload_file":
            await query.edit_message_text(
                "📁 Please upload a file (.txt, .sh, or .bat) containing lecture data."
            )
        
        elif query.data == "show_commands":
            await self.help_command(update, context)
        
        elif query.data == "view_lectures":
            await self.list_command(update, context)
        
        elif query.data == "download_data":
            await self.download_command(update, context)
        
        elif query.data.startswith("page_"):
            page = int(query.data.split("_")[1])
            context.user_data['list_page'] = page
            await self.list_command(update, context)
    
    def run(self, webhook_url: str = None):
        """Run the bot"""
        if webhook_url:
            # Webhook mode for production: use Flask as the web server
            try:
                # Set Telegram webhook to the provided URL (root path)
                token = self.application.bot.token
                resp = requests.get(
                    f"https://api.telegram.org/bot{token}/setWebhook",
                    params={"url": webhook_url},
                    timeout=10,
                )
                if resp.status_code != 200 or not resp.json().get("ok", False):
                    logging.warning("Failed to set webhook: %s", resp.text)
                else:
                    logging.info("Webhook set successfully")
            except Exception as e:
                logging.warning("Error setting webhook: %s", e)

            # Start Flask server to receive webhook callbacks
            app.run(host="0.0.0.0", port=int(os.getenv('PORT', 5000)))
        else:
            # Polling mode for development
            self.application.run_polling()

# Initialize bot
bot = LectureBot()

@app.route('/webhook', methods=['POST'])
def webhook():
    """Telegram webhook endpoint"""
    try:
        update = Update.de_json(request.get_json(), bot.application.bot)
        asyncio.run_coroutine_threadsafe(bot.application.process_update(update), bot.loop)
        return jsonify({"status": "ok"})
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/', methods=['POST'])
def root_webhook():
    """Handle webhook requests sent to root path (fallback)"""
    try:
        logger.info("Received webhook request at root path")
        update = Update.de_json(request.get_json(), bot.application.bot)
        asyncio.run_coroutine_threadsafe(bot.application.process_update(update), bot.loop)
        return jsonify({"status": "ok"})
    except Exception as e:
        logger.error(f"Root webhook error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "bot": "running"})

if __name__ == '__main__':
    # Get webhook URL from environment
    webhook_url = os.getenv('WEBHOOK_URL')
    
    if webhook_url:
        # Production mode with webhook
        logger.info(f"Starting bot in webhook mode: {webhook_url}")
        bot.run(webhook_url)
    else:
        # Development mode with polling
        logger.info("Starting bot in polling mode")
        bot.run() 
