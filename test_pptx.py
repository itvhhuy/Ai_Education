import os
import sys
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
from dotenv import load_dotenv
load_dotenv()
from module_2_content_generator.generator import create_presentation_from_data

chapter_info = {
    "title": "Tổng quan",
    "chapter_number": 1
}

content_data = {
    "lecture_content": "## Chương 1: Tổng quan về môn học 23123123\nChào mừng các em đến với môn học **23123123**! Trong chương đầu tiên...\n### 1. Mục đích tổng thể của môn học 23123123\n- Tại sao chúng ta học môn này?\n  - Để ứng dụng AI vào thực tế\n- Sinh viên sẽ đạt được gì?",
    "image_suggestion": "Artificial intelligence in education concept, modern flat illustration, vector",
    "video_search_queries": []
}

success = create_presentation_from_data("AI Giáo Dục", chapter_info, content_data, "output/temp_images")
if success:
    # Tránh in tiếng Việt trực tiếp ra console để không bị lỗi cp1252 trên Windows
    print("Done generating presentation!")
else:
    print("Failed generating presentation!")
