import sys
import os
from pptx import Presentation
from dotenv import load_dotenv
load_dotenv()

# Add parent directory to path so it can import database_manager
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generator_v5 import create_presentation_from_data

chapter_info = {
    "title": "Nhập môn Lập trình Python",
    "chapter_number": 1
}

content_data = {
    "lecture_content": """
## CÁC KIỂU DỮ LIỆU CƠ BẢN
- Python hỗ trợ nhiều kiểu dữ liệu
- Số nguyên (int)
- Số thực (float)
- Chuỗi ký tự (string)
- Kiểu logic (boolean)

## SO SÁNH PYTHON VÀ C++
| Tiêu chí | Python | C++ |
|---|---|---|
| Kiểu dữ liệu | Động (Dynamic) | Tĩnh (Static) |
| Cú pháp | Ngắn gọn, dễ học | Phức tạp hơn |
| Biên dịch | Thông dịch (Interpreter) | Biên dịch (Compiler) |

## VÍ DỤ MÃ NGUỒN PYTHON
Dưới đây là một ví dụ đơn giản về vòng lặp trong Python:
```python
for i in range(5):
    print(f"Giá trị của i là: {i}")
```
Và đây là cách khai báo hàm:
```python
def hello_world():
    print("Hello World!")
```
    """,
    "video_search_queries": ["Python basic tutorial"]
}

try:
    prs = create_presentation_from_data("Python 101", chapter_info, content_data, "output/temp_images", mode='full')
    print("Test passed. Presentation generated.")
except Exception as e:
    print(f"Test failed: {e}")
    import traceback
    traceback.print_exc()
