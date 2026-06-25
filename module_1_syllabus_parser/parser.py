import re
from docx import Document
import os
from google import genai # Sử dụng thư viện gốc theo yêu cầu
import json

# --- Cấu hình AI (Giống Module 3) ---
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client()

def parse_syllabus(syllabus_text):
    """(Cải tiến) Phân tích trực tiếp từ chuỗi văn bản người dùng nhập vào để tìm tên phần và tên chương cùng nội dung giảng dạy chi tiết."""
    try:
        if not syllabus_text:
            return []
            
        lines = syllabus_text.split('\n')
        
        extracted_data = []
        current_part = ""
        current_chapter = None
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
                
            # Kiểm tra xem dòng này có phải là PHẦN không (ví dụ: PHẦN I. MICROSOFT WORD)
            part_match = re.match(r'^(Phần|PHẦN)\s+([IVXLCDM\d\s\.\,\-\:]+)\s*$', line_stripped, re.IGNORECASE)
            if not part_match:
                part_match = re.match(r'^(Phần|PHẦN)\s+([IVXLCDM\d]+)\s*[:.-]?\s*(.*)', line_stripped, re.IGNORECASE)
                
            if part_match:
                p_num = part_match.group(2).strip()
                p_title = part_match.group(3).strip() if len(part_match.groups()) > 2 else ""
                if p_title:
                    current_part = f"PHẦN {p_num}. {p_title}".upper()
                else:
                    current_part = f"PHẦN {p_num}".upper()
                current_chapter = None
                continue
                
            # Kiểm tra xem có phải là CHƯƠNG không
            chapter_match = re.match(r'^(Chương|CHƯƠNG)\s+(\d+)\s*[:.-]?\s*(.*)', line_stripped, re.IGNORECASE)
            if chapter_match:
                chapter_number = int(chapter_match.group(2))
                chapter_title = chapter_match.group(3).strip()
                
                # Bỏ qua các mục trùng lặp
                if chapter_title and chapter_title not in [d['title'] for d in extracted_data]:
                    current_chapter = {
                        "number": chapter_number,
                        "title": chapter_title,
                        "part_name": current_part,
                        "subtopics": "",
                        "objectives": "",
                        "keywords": ""
                    }
                    extracted_data.append(current_chapter)
                continue
            
            # Nếu dòng không phải Phần/Chương, và đã có chương hiện tại, xem dòng này là nội dung giảng dạy chi tiết của chương đó
            if current_chapter is not None:
                if current_chapter["subtopics"]:
                    current_chapter["subtopics"] += "\n" + line_stripped
                else:
                    current_chapter["subtopics"] = line_stripped
        
        print(f"  -> Module 1: Đã bóc tách được {len(extracted_data)} chương thuộc {len(set(d['part_name'] for d in extracted_data if d['part_name']))} phần.")
        return extracted_data
        
    except Exception as e:
        print(f"Lỗi khi phân tích chuỗi đề cương: {e}")
        return []

def generate_objectives_and_keywords(chapter_title, subtopics="", api_key=None):
    """(Mới) Sử dụng AI để tạo Mục tiêu và Từ khóa dựa trên Tên chương và Đề mục chi tiết."""
    
    active_client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else client
    cleaned_response = ""
    try:
        from google import genai
        from google.genai import types
        
        prompt = f"""
        Bạn là một chuyên gia thiết kế giáo trình. 
        Dựa vào Tên chương: "{chapter_title}"
        Và Nội dung giảng dạy chi tiết (nếu có):
        "{subtopics}"

        Hãy tạo ra 2 mục:
        1.  "objectives": (Liệt kê 2-3 mục tiêu học tập chính, bắt đầu bằng "Sinh viên có thể...")
        2.  "keywords": (Liệt kê 4-5 từ khóa quan trọng nhất, cách nhau bằng dấu phẩy)
        """

        # Cấu hình trả về chuẩn JSON Schema để tránh lỗi parse text
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema={
                "type": "OBJECT",
                "properties": {
                    "objectives": {"type": "STRING"},
                    "keywords": {"type": "STRING"}
                },
                "required": ["objectives", "keywords"]
            }
        )

        response = active_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=config
        )

        if not response.text:
            print("  -> Lỗi (M1-AI): Phản hồi rỗng từ API.")
            return None

        cleaned_response = response.text.strip()
        ai_data = json.loads(cleaned_response)
        
        if isinstance(ai_data.get('objectives'), str) and isinstance(ai_data.get('keywords'), str):
             print(f"  -> Module 1 (AI): Đã tạo xong mục tiêu/từ khóa cho '{chapter_title}'.")
             return ai_data
        else:
             print("  -> Lỗi (M1-AI): Cấu trúc JSON trả về không đúng.")
             return None

    except Exception as e:
        import traceback
        print(f"  -> Lỗi nghiêm trọng khi (M1-AI) tạo mục tiêu/từ khóa: {e}")
        print(traceback.format_exc())
        if isinstance(e, json.JSONDecodeError):
              print(f"    Phản hồi thô (M1-AI): {cleaned_response}")
        return None

