#!/usr/bin/env python3
"""
Utility functions for the Lecture Extractor Bot
"""

import os
import logging
import tempfile
from typing import List, Dict
from datetime import datetime

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('bot.log')
        ]
    )

def validate_file(document) -> bool:
    """
    Validate uploaded document
    
    Args:
        document: Telegram document object
        
    Returns:
        True if file is valid, False otherwise
    """
    if not document:
        return False
    
    # Check file size (max 10MB)
    if document.file_size > 10 * 1024 * 1024:
        return False
    
    # Check file extension
    file_name = document.file_name.lower()
    supported_extensions = ['.txt', '.sh', '.bat']
    
    return any(file_name.endswith(ext) for ext in supported_extensions)

def create_download_file(lectures: List[Dict[str, str]]) -> str:
    """
    Create a temporary file with extracted lectures
    
    Args:
        lectures: List of lecture dictionaries with 'title' and 'link' keys
        
    Returns:
        Path to the temporary file
    """
    # Create temporary file
    temp_file = tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.txt',
        delete=False,
        encoding='utf-8'
    )
    
    try:
        # Write header
        temp_file.write("# Extracted Lectures\n")
        temp_file.write(f"# Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        temp_file.write(f"# Total Lectures: {len(lectures)}\n")
        temp_file.write("#" + "="*50 + "\n\n")
        
        # Write lectures
        for i, lecture in enumerate(lectures, 1):
            title = lecture.get('title', 'Unknown Title')
            link = lecture.get('link', 'No Link')
            temp_file.write(f"{title} : {link}\n")
        
        temp_file.close()
        return temp_file.name
        
    except Exception as e:
        # Clean up on error
        temp_file.close()
        os.unlink(temp_file.name)
        raise e

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file operations
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 100:
        name, ext = os.path.splitext(filename)
        filename = name[:100-len(ext)] + ext
    
    return filename

def get_file_info(file_path: str) -> Dict[str, str]:
    """
    Get information about a file
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    try:
        stat = os.stat(file_path)
        return {
            'size': format_file_size(stat.st_size),
            'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception:
        return {
            'size': 'Unknown',
            'modified': 'Unknown',
            'created': 'Unknown'
        }

def cleanup_temp_files(file_paths: List[str]):
    """
    Clean up temporary files
    
    Args:
        file_paths: List of file paths to delete
    """
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
        except Exception as e:
            logging.warning(f"Failed to delete temporary file {file_path}: {e}")

def create_error_report(error: Exception, context: str = "") -> str:
    """
    Create a formatted error report
    
    Args:
        error: The exception that occurred
        context: Additional context about the error
        
    Returns:
        Formatted error report
    """
    report = f"Error Report\n"
    report += f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    report += f"Context: {context}\n"
    report += f"Error Type: {type(error).__name__}\n"
    report += f"Error Message: {str(error)}\n"
    
    return report 