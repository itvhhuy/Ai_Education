from pptx import Presentation
import os
import sys
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

TEMPLATE_PATH = os.path.join('data', 'template', 'template.pptx')

try:
    prs = Presentation(TEMPLATE_PATH)
    print(f"Tổng số Layouts: {len(prs.slide_layouts)}")
    for i, layout in enumerate(prs.slide_layouts):
        print(f"\n--- Layout {i} ---")
        print(f"Tên: {layout.name}")
        for shape in layout.placeholders:
            print(f"  Placeholder ID: {shape.placeholder_format.idx}, Loại: {shape.placeholder_format.type}")
except Exception as e:
    print(f"Lỗi: {e}")
