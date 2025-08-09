#!/usr/bin/env python3
"""
Test script for the Lecture Extractor
Demonstrates the extraction functionality with sample data
"""

import os
import tempfile
from extractor import LectureExtractor

def create_sample_sh_file():
    """Create a sample .sh file for testing"""
    sample_content = '''
#!/bin/bash

# Sample yt-dlp download script
yt-dlp "https://stream.pwjarvis.app/video1" -o "Lecture 1 - Introduction.mp4"
yt-dlp "https://youtube.com/watch?v=abc123" -o "Lecture 2 - Basics.mp4"
yt-dlp "https://youtu.be/xyz789" -o "Lecture 3 - Advanced.mp4"

# Some error logs
echo "Video ID not found in URL: https://www.youtube.com/embed/error123"

# PDF links
xdg-open "https://example.com/document.pdf"
xdg-open "https://example.com/lecture_notes.pdf"

# More downloads
yt-dlp "https://stream.pwjarvis.app/video2" -o "Lecture 4 - Practice.mp4"
'''
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False, encoding='utf-8') as f:
        f.write(sample_content)
        return f.name

def create_sample_txt_file():
    """Create a sample .txt file for testing"""
    sample_content = '''
Lecture 1 - Introduction to Electrical Engineering : https://stream.pwjarvis.app/video1
Lecture 2 - Basic Circuit Analysis : https://youtube.com/watch?v=abc123
Lecture 3 - Advanced Topics : https://youtu.be/xyz789
Lecture 4 - Practice Problems : https://stream.pwjarvis.app/video2
'''
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
        f.write(sample_content)
        return f.name

def test_extractor():
    """Test the lecture extractor with sample files"""
    extractor = LectureExtractor()
    
    print("🧪 Testing Lecture Extractor")
    print("=" * 50)
    
    # Test with .sh file
    print("\n📁 Testing .sh file extraction:")
    sh_file = create_sample_sh_file()
    try:
        lectures = extractor.extract_lectures(sh_file)
        print(f"✅ Extracted {len(lectures)} lectures from .sh file")
        
        for i, lecture in enumerate(lectures, 1):
            print(f"  {i}. {lecture['title']} : {lecture['link']}")
            
        # Get statistics
        stats = extractor.get_extraction_stats(sh_file)
        print(f"\n📊 Statistics:")
        print(f"  Total Lectures: {stats['total_lectures']}")
        print(f"  YouTube Links: {stats['youtube_links']}")
        print(f"  Stream Links: {stats['stream_links']}")
        print(f"  PDF Links: {stats['pdf_links']}")
        
    except Exception as e:
        print(f"❌ Error processing .sh file: {e}")
    finally:
        os.unlink(sh_file)
    
    # Test with .txt file
    print("\n📁 Testing .txt file extraction:")
    txt_file = create_sample_txt_file()
    try:
        lectures = extractor.extract_lectures(txt_file)
        print(f"✅ Extracted {len(lectures)} lectures from .txt file")
        
        for i, lecture in enumerate(lectures, 1):
            print(f"  {i}. {lecture['title']} : {lecture['link']}")
            
    except Exception as e:
        print(f"❌ Error processing .txt file: {e}")
    finally:
        os.unlink(txt_file)
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    test_extractor() 