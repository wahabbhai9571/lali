#!/usr/bin/env python3
"""
Lecture Extractor Module
Extracts lecture titles and links from various file formats
"""

import re
import os
import logging
from typing import List, Dict
from urllib.parse import unquote

logger = logging.getLogger(__name__)

class LectureExtractor:
    """Extracts lecture titles and links from various file formats"""
    
    def __init__(self):
        self.supported_extensions = ['.txt', '.sh', '.bat']
    
    def extract_lectures(self, file_path: str) -> List[Dict[str, str]]:
        """
        Extract lecture titles and links from a file
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            List of dictionaries with 'title' and 'link' keys
        """
        try:
            # Determine file type and extract accordingly
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == '.txt':
                return self._extract_from_txt(file_path)
            elif file_ext in ['.sh', '.bat']:
                return self._extract_from_script(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
                
        except Exception as e:
            logger.error(f"Error extracting lectures from {file_path}: {e}")
            raise
    
    def _extract_from_txt(self, file_path: str) -> List[Dict[str, str]]:
        """Extract lectures from .txt files"""
        lectures = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract title : link pairs
            pattern = r'^(.+?)\s*:\s*(https?://[^\s]+)$'
            matches = re.findall(pattern, content, re.MULTILINE)
            
            for title, link in matches:
                clean_title = title.strip()
                clean_link = link.strip()
                if clean_title and clean_link:
                    lectures.append({
                        'title': clean_title,
                        'link': clean_link
                    })
            
            return lectures
            
        except Exception as e:
            logger.error(f"Error extracting from txt file: {e}")
            raise
    
    def _extract_from_script(self, file_path: str) -> List[Dict[str, str]]:
        """
        Extract lectures from .sh or .bat files
        Based on the original extraction logic provided
        """
        lectures = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            titles = []
            links = []
            
            # 🎥 Extract video titles from yt-dlp logs
            raw_titles = re.findall(r'Starting download: "(.*?)"', content)
            clean_titles = [re.sub(r'\.(mp4|m3u8|pdf|mpd)$', '', t.strip(), flags=re.IGNORECASE) for t in raw_titles]
            titles.extend(clean_titles)
            
            # Extract all stream/pwjarvis/youtube links
            stream_links = re.findall(r'"(https?://(?:stream\.pwjarvis\.app|(?:www\.)?youtube\.com|youtu\.be)[^"]+)"', content)
            links.extend(stream_links)
            
            # Add YouTube error links
            error_links = re.findall(r'Video ID not found in URL: (https?://(?:www\.)?youtube\.com/embed/[^\s"]+)', content)
            for link in error_links:
                titles.append("YouTube Video")
                links.append(link)
            
            # 📄 Extract hidden PDF links (e.g., in xdg-open)
            pdf_links = re.findall(r"(https?://[^\s\"']+\.pdf)", content)
            for pdf in pdf_links:
                filename = unquote(pdf.split('/')[-1])
                clean_title = re.sub(r'\.pdf$', '', filename, flags=re.IGNORECASE)
                clean_title = clean_title.replace('_', ' ').replace('-', ' ').strip()
                titles.append(clean_title)
                links.append(pdf)
            
            # Create lecture objects
            for title, link in zip(titles, links):
                if title and link:
                    lectures.append({
                        'title': title,
                        'link': link
                    })
            
            return lectures
            
        except Exception as e:
            logger.error(f"Error extracting from script file: {e}")
            raise
    
    def validate_file(self, file_path: str) -> bool:
        """
        Validate if file can be processed
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file is valid, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                return False
            
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext not in self.supported_extensions:
                return False
            
            # Check if file is readable
            with open(file_path, 'r', encoding='utf-8') as f:
                f.read(1024)  # Read first 1KB to check if file is readable
            
            return True
            
        except Exception:
            return False
    
    def get_extraction_stats(self, file_path: str) -> Dict[str, int]:
        """
        Get statistics about the extraction
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary with statistics
        """
        try:
            lectures = self.extract_lectures(file_path)
            
            # Count different types of links
            youtube_links = sum(1 for l in lectures if 'youtube.com' in l['link'] or 'youtu.be' in l['link'])
            stream_links = sum(1 for l in lectures if 'stream.pwjarvis.app' in l['link'])
            pdf_links = sum(1 for l in lectures if l['link'].endswith('.pdf'))
            other_links = len(lectures) - youtube_links - stream_links - pdf_links
            
            return {
                'total_lectures': len(lectures),
                'youtube_links': youtube_links,
                'stream_links': stream_links,
                'pdf_links': pdf_links,
                'other_links': other_links
            }
            
        except Exception as e:
            logger.error(f"Error getting extraction stats: {e}")
            return {
                'total_lectures': 0,
                'youtube_links': 0,
                'stream_links': 0,
                'pdf_links': 0,
                'other_links': 0
            } 