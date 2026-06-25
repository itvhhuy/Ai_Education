import os
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor
from google import genai
import json
import database_manager

# --- Cấu hình AI ---
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client() 

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATH = os.path.join(PROJECT_ROOT, 'data', 'template', 'template.pptx')

# --- Các hàm tạo PowerPoint ---
def add_formatted_text_to_paragraph(paragraph, text, default_font_size=15, default_color=RGBColor(51, 65, 85)):
    """Phân tích các thẻ Markdown đơn giản (***in đậm nghiêng***, **in đậm**, *in nghiêng*) và thêm vào đoạn văn."""
    paragraph.line_spacing = 1.3
    paragraph.space_after = Pt(8)
    
    parts = re.split(r'(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*.*?\*)', text)
    for part in parts:
        if not part: continue
        run = paragraph.add_run()
        run.font.name = 'Times New Roman'
        run.font.size = Pt(default_font_size)
        run.font.color.rgb = default_color
        
        if part.startswith('***') and part.endswith('***'):
            run.text = part[3:-3]
            run.font.bold = True
            run.font.italic = True
        elif part.startswith('**') and part.endswith('**'):
            run.text = part[2:-2]
            run.font.bold = True
        elif part.startswith('*') and part.endswith('*'):
            run.text = part[1:-1]
            run.font.italic = True
        else:
            run.text = part

def set_slide_title(slide, title_text, font_size=24):
    """Đặt tiêu đề cho slide."""
    title_shape = slide.shapes.title
    title_shape.text = title_text
    
    tf = title_shape.text_frame
    tf.word_wrap = True
    for paragraph in tf.paragraphs:
        paragraph.font.name = 'Times New Roman'
        paragraph.font.size = Pt(font_size)
        paragraph.font.bold = True
        paragraph.font.color.rgb = RGBColor(15, 23, 42)
        for run in paragraph.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(font_size)
            run.font.bold = True
            run.font.color.rgb = RGBColor(15, 23, 42)

def add_slide_footer(slide, prs):
    """Thêm footer www.daihoclongan.edu.vn."""
    width = Inches(3.5)
    height = Inches(0.4)
    left = prs.slide_width - width - Inches(0.4)
    top = prs.slide_height - height - Inches(0.08)
    
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = False
    tf.margin_bottom = 0
    tf.margin_top = 0
    tf.margin_left = 0
    tf.margin_right = 0
    
    p = tf.paragraphs[0]
    p.alignment = 2 # Right
    run = p.add_run()
    run.text = "www.daihoclongan.edu.vn"
    run.font.size = Pt(11)
    run.font.name = "Arial"
    run.font.color.rgb = RGBColor(255, 255, 255)
    run.font.underline = True

def fill_text_to_shape(shape, text_lines):
    """Điền danh sách text vào shape."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, b in enumerate(text_lines):
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        p.level = min(b.get('level', 0), 4)
        p.space_after = Pt(8)
        
        # Phân cấp Font Size và Color
        if p.level == 0:
            size = 24
            color = RGBColor(15, 23, 42) # Dark Slate (Đen nhạt)
        elif p.level == 1:
            size = 20
            color = RGBColor(71, 85, 105) # Slate 105 (Xám đậm)
        else:
            size = 18
            color = RGBColor(100, 116, 139) # Slate 139 (Xám nhạt hơn)
            
        add_formatted_text_to_paragraph(p, b.get('text', ''), default_font_size=size, default_color=color)

def add_text_slide(prs, title_text, text_lines):
    """Sử dụng layout 1 cột, chia thành nhiều slide nếu vượt quá số dòng an toàn."""
    layout_1_col = prs.slide_layouts[1]
    
    max_chars_per_slide = 600
    max_items_per_slide = 6
    
    chunks = []
    current_chunk = []
    current_chars = 0
    
    for line in text_lines:
        line_text = line.get('text', '')
        line_level = line.get('level', 0)
        line_len = len(line_text)
        
        if current_chunk:
            is_parent = (line_level == 0)
            is_full = (current_chars + line_len > max_chars_per_slide) or (len(current_chunk) >= max_items_per_slide)
            
            if is_full:
                if is_parent:
                    chunks.append(current_chunk)
                    current_chunk = []
                    current_chars = 0
                else:
                    last_parent = None
                    for item in reversed(current_chunk):
                        if item.get('level', 0) == 0:
                            last_parent = item.copy()
                            if not last_parent['text'].endswith('(tiếp)'):
                                last_parent['text'] += " (tiếp)"
                            break
                    chunks.append(current_chunk)
                    current_chunk = [last_parent] if last_parent else []
                    current_chars = len(last_parent['text']) if last_parent else 0

        current_chunk.append(line)
        current_chars += line_len
        
    if current_chunk:
        chunks.append(current_chunk)
        
    if not chunks:
        # Slide rỗng
        slide = prs.slides.add_slide(layout_1_col)
        set_slide_title(slide, title_text, font_size=24)
        add_slide_footer(slide, prs)
        return
        
    for idx, chunk in enumerate(chunks):
        slide = prs.slides.add_slide(layout_1_col)
        
        display_title = title_text
        if idx > 0:
            display_title = f"{title_text} (tiếp theo)"
            
        set_slide_title(slide, display_title, font_size=24)
        add_slide_footer(slide, prs)
        fill_text_to_shape(slide.placeholders[1], chunk)

def add_table_slide(prs, title_text, table_data):
    """Tạo slide chứa bảng."""
    slide = prs.slides.add_slide(prs.slide_layouts[1]) # Dùng layout cơ bản để lấy title
    set_slide_title(slide, title_text, font_size=24)
    add_slide_footer(slide, prs)
    
    # Xóa placeholder content mặc định nhưng lấy lại tọa độ an toàn
    left = Inches(1.5) # An toàn mặc định
    width = Inches(11.0)
    try:
        sp = slide.placeholders[1]
        left = sp.left
        width = sp.width
        sp_element = sp._element
        sp_element.getparent().remove(sp_element)
    except: pass
    
    rows = len(table_data)
    cols = len(table_data[0]) if rows > 0 else 0
    if rows == 0 or cols == 0: return

    # Vẽ bảng
    top = Inches(1.8)
    height = Inches(4.5)
    
    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    for row_idx, row_data in enumerate(table_data):
        for col_idx, cell_text in enumerate(row_data):
            if col_idx < cols:
                cell = table.cell(row_idx, col_idx)
                cell.text = cell_text
                # Định dạng font
                for p in cell.text_frame.paragraphs:
                    p.font.name = 'Times New Roman'
                    p.font.size = Pt(13)
                    if row_idx == 0: # Header
                        p.font.bold = True
                        p.font.color.rgb = RGBColor(255, 255, 255)
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = RGBColor(15, 23, 42) # Nền header màu dark slate

def add_split_screen_slide(prs, title_text, text_lines, code_content):
    """Tạo slide 2 cột: text bên trái, code bên phải."""
    layout_2_col = prs.slide_layouts[2] if len(prs.slide_layouts) > 2 else prs.slide_layouts[1]
    slide = prs.slides.add_slide(layout_2_col)
    set_slide_title(slide, title_text, font_size=24)
    add_slide_footer(slide, prs)
    
    has_left_placeholder = False
    has_right_placeholder = False
    try:
        txt_shape = slide.placeholders[1]
        has_left_placeholder = True
        img_shape = slide.placeholders[2]
        has_right_placeholder = True
    except KeyError:
        pass
        
    if has_left_placeholder and has_right_placeholder:
        if text_lines:
            # Điền text vào cột trái
            fill_text_to_shape(txt_shape, text_lines)
        else:
            # Xóa placeholder cột trái nếu không có text
            sp = txt_shape._element
            sp.getparent().remove(sp)
            
        # Điền code vào cột phải
        txBox = slide.shapes.add_textbox(img_shape.left, img_shape.top, img_shape.width, img_shape.height)
        # Xóa placeholder phải mặc định
        sp = img_shape._element
        sp.getparent().remove(sp)
        
        txBox.fill.solid()
        txBox.fill.fore_color.rgb = RGBColor(241, 245, 249) # Màu xám nhạt (slate-100)
        
        tf = txBox.text_frame
        tf.word_wrap = True
        
        for line in code_content.split('\n'):
            p = tf.add_paragraph()
            p.text = line
            p.font.name = 'Consolas' # Font mã nguồn
            p.font.size = Pt(13)
            p.font.color.rgb = RGBColor(15, 23, 42)
    else:
        # Fallback nếu không có layout 2 cột
        if text_lines:
            fill_text_to_shape(txt_shape, text_lines)

def add_mixed_slide(prs, title_text, elements):
    """Tạo slide dựa trên loại elements. Code ở mục nào thì tách ra slide 2 cột riêng với text của mục đó."""
    current_texts = []
    
    for el in elements:
        if el["type"] == "text":
            current_texts.extend(el["content"])
        elif el["type"] == "code":
            # Gặp code -> Chỉ bóc tách Ý chính (Level 0) gần nhất và các ý phụ của nó để làm cột trái
            code_related_texts = []
            if current_texts:
                idx_to_split = len(current_texts) - 1
                while idx_to_split >= 0:
                    code_related_texts.insert(0, current_texts[idx_to_split])
                    if current_texts[idx_to_split].get('level', 0) == 0:
                        break
                    idx_to_split -= 1
                
                # Các ý không liên quan (phía trên) thì xả ra slide 1 cột bình thường
                text_to_draw_1_col = current_texts[:idx_to_split]
                if text_to_draw_1_col:
                    add_text_slide(prs, title_text, text_to_draw_1_col)
                
                current_texts = [] # Đã dùng text này rồi thì reset
                
            # Tạo slide 2 cột với text liền trước nó (phần 6)
            add_split_screen_slide(prs, title_text, code_related_texts, el["content"])
            
        elif el["type"] == "table":
            # Xả text trước bảng ra slide thường
            if current_texts:
                add_text_slide(prs, title_text, current_texts)
                current_texts = []
            add_table_slide(prs, title_text, el["content"])
            
    # Phần text còn lại (không có code đi kèm) vẽ lên slide riêng
    if current_texts:
        add_text_slide(prs, title_text, current_texts)

def summarize_content_for_slides(lecture_content, api_key=None):
    """Sử dụng Gemini để tóm tắt."""
    active_client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else client
    prompt = f"""
    Bạn là một chuyên gia thiết kế bài giảng PowerPoint chuyên nghiệp. 
    Dựa trên nội dung bài giảng chi tiết sau, hãy tóm tắt và cấu trúc lại thành các slide thuyết trình.
    
    **Nội dung bài giảng chi tiết:**
    {lecture_content}
    
    **Yêu cầu:**
    1. Chia cấu trúc thành các slide rõ ràng. Mỗi slide bắt đầu bằng "## [TIÊU ĐỀ SLIDE]" (viết hoa).
    2. Dưới mỗi tiêu đề slide, viết các ý theo cấu trúc phân cấp rõ ràng:
       - Ý chính sử dụng gạch đầu dòng "- ".
       - Ý phụ thụt lề 2 khoảng trắng "  - " (hoặc 4 khoảng trắng "    - " cho ý phụ cấp 2).
    3. NẾU NỘI DUNG CÓ SỰ SO SÁNH HOẶC DANH SÁCH THUỘC TÍNH: Hãy sử dụng Bảng Markdown (Markdown Table).
    4. NẾU NỘI DUNG CÓ MÃ NGUỒN: Hãy bọc trong khối code Markdown (```).
    5. Cố gắng chia nhỏ nội dung, không viết quá 8 gạch đầu dòng dưới 1 tiêu đề.
    """
    try:
        response = active_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        if response.text: return response.text.strip()
    except Exception as e:
        print(f"Lỗi khi gọi AI tóm tắt nội dung slide: {e}")
        raise e
    return lecture_content

def create_presentation_from_data(course_name, chapter_info, content_data, temp_image_dir, mode='condensed', api_key=None):
    """Tạo file PowerPoint từ dữ liệu."""
    if os.path.exists(TEMPLATE_PATH):
        prs = Presentation(TEMPLATE_PATH)
        while len(prs.slides) > 0:
            slide = prs.slides[0]
            rId = prs.slides._sldIdLst[0].rId
            prs.part.drop_rel(rId)
            prs.slides._sldIdLst.remove(prs.slides._sldIdLst[0])
    else:
        prs = Presentation()

    lecture_content = content_data.get('lecture_content')
    if not lecture_content:
        lecture_content = 'Không có nội dung.'
        
    if mode == 'condensed':
        lecture_content = summarize_content_for_slides(lecture_content, api_key=api_key)
        if not lecture_content:
            lecture_content = 'Không có nội dung.'
            
    lines = lecture_content.split('\n')

    # Slide 1: Tiêu đề
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    
    full_chapter_title = ""
    for line in lines:
        match = re.match(r'^#{2,3}\s+(Chương\s+\d+:.*)', line.strip(), re.IGNORECASE)
        if match:
            full_chapter_title = re.sub(r'\*+', '', match.group(1)).strip().upper()
            break
    if not full_chapter_title:
        full_chapter_title = f"CHƯƠNG {chapter_info['chapter_number']}: {chapter_info['title']}".upper()
        
    set_slide_title(slide, full_chapter_title, font_size=32)
    
    outline_headings = []
    for line in lines:
        h_match = re.match(r'^#{2,3}\s+(.*)', line.strip())
        if h_match and "Chương" not in line:
            outline_headings.append(re.sub(r'\*+', '', h_match.group(1)).strip())
            
    subtitle_text = "Nội dung chính:\n" + "\n".join(outline_headings[:4]) if outline_headings else f"{course_name}"
    if len(slide.placeholders) > 1:
        subtitle_shape = slide.placeholders[1]
        subtitle_shape.text = subtitle_text
        tf = subtitle_shape.text_frame
        for paragraph in tf.paragraphs: paragraph.font.size = Pt(14)

    # --- Parser Mới (Hỗ trợ Table & Code) ---
    slides_data = []
    current_slide = None
    
    in_code_block = False
    code_content = []
    
    in_table_block = False
    table_content = []

    for line in lines:
        line_stripped = line.strip()
        
        # New Slide
        heading_match = re.match(r'^#{2,3}\s+(.*)', line_stripped)
        if heading_match and not in_code_block:
            if current_slide:
                if in_table_block: # Đóng table đang mở dang dở
                    current_slide["elements"].append({"type": "table", "content": table_content})
                    in_table_block = False; table_content = []
                slides_data.append(current_slide)
                
            title_text = re.sub(r'\*+', '', heading_match.group(1)).strip().upper()
            if "CHƯƠNG" in title_text or chapter_info['title'].upper() in title_text:
                title_text = f"TỔNG QUAN"
            current_slide = {"title": title_text, "elements": []}
            continue
            
        if not current_slide: continue
        
        # Code block
        if line_stripped.startswith("```"):
            if in_code_block:
                in_code_block = False
                current_slide["elements"].append({"type": "code", "content": "\n".join(code_content)})
                code_content = []
            else:
                in_code_block = True
            continue
            
        if in_code_block:
            code_content.append(line)
            continue
            
        # Table block
        if line_stripped.startswith("|") and line_stripped.endswith("|"):
            in_table_block = True
            if re.match(r'^\|[-\s\|:]+\|$', line_stripped): # Bỏ qua dòng phân cách Markdown |---|---|
                continue
            cells = [cell.strip() for cell in line_stripped.split('|')[1:-1]]
            table_content.append(cells)
            continue
        elif in_table_block:
            in_table_block = False
            current_slide["elements"].append({"type": "table", "content": table_content})
            table_content = []
            
        # Text block
        if not line_stripped: continue
        
        leading_spaces = len(line) - len(line.lstrip(' \t'))
        is_bullet = line_stripped.startswith(('-', '*', '•'))
        
        if is_bullet:
            level = leading_spaces // 2
        else:
            # Fallback cho data cũ không dùng bullet chuẩn:
            # Nếu bắt đầu bằng số như 2.1., 1. -> Level 0
            # Nếu bắt đầu bằng chữ hoa và dấu hai chấm như "Khái niệm:" -> Level 0
            if re.match(r'^(\d+(\.\d+)*\.|[A-ZĐ][^\:]*\:)', line_stripped):
                level = 0
            else:
                level = 1
            
        clean_line = re.sub(r'^[-•*]\s+', '', line_stripped)
        clean_line = re.sub(r'\*+', '', clean_line).strip()
        
        if clean_line:
            # Gom text liên tục vào 1 text element để đếm dòng
            if current_slide["elements"] and current_slide["elements"][-1]["type"] == "text":
                current_slide["elements"][-1]["content"].append({"text": clean_line, "level": level})
            else:
                current_slide["elements"].append({"type": "text", "content": [{"text": clean_line, "level": level}]})

    if current_slide:
        if in_table_block:
            current_slide["elements"].append({"type": "table", "content": table_content})
        slides_data.append(current_slide)

    # --- Render ---
    for slide_item in slides_data:
        add_mixed_slide(prs, slide_item['title'], slide_item['elements'])

    # Video
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    set_slide_title(slide, "GỢI Ý VIDEO THAM KHẢO", font_size=24)
    add_slide_footer(slide, prs)
    tf = slide.placeholders[1].text_frame
    tf.clear()
    video_queries = content_data.get('video_search_queries', [])
    if video_queries:
        for query in video_queries:
            p = tf.add_paragraph()
            p.font.size = Pt(18); p.font.color.rgb = RGBColor(0, 0, 153)
            run = p.add_run(); run.text = f"Tìm kiếm: {query}"
            run.hyperlink.address = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    else:
        slide.placeholders[1].text_frame.text = "Không có gợi ý video."

    return prs

def generate_lecture_content(course_name, chapter_info, chapter_id, db_path, api_key=None):
    """Sử dụng Gemini để tự động tạo nội dung bài giảng chi tiết."""
    active_client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else client
    
    try:
        prompt = f"""
        Bạn là một chuyên gia thiết kế nội dung giáo dục số và giảng viên đại học.
        **Tên môn học:** {course_name}
        **Tên chương:** {chapter_info['title']}
        **Mục tiêu học tập:** {chapter_info['objectives']}
        **Các đề mục:** {chapter_info.get('subtopics') or '(Không có)'}

        **Yêu cầu Markdown:**
        1. Chia thành các phần, bắt đầu bằng "## [TIÊU ĐỀ SLIDE]".
        2. Nếu có kiến thức SO SÁNH, PHÂN LOẠI: Phải vẽ Bảng Markdown (ví dụ: | Cột 1 | Cột 2 |).
        3. Nếu là khóa học lập trình, IT, Toán học có mã lệnh, công thức: Phải bọc trong cặp nháy ngược (```) để tạo khối Code Block.
        4. Còn lại diễn giải lý thuyết chi tiết bằng các gạch đầu dòng phân cấp rõ ràng (Ý chính: `- `, Ý phụ thụt 2 khoảng trắng: `  - `).

        Hãy trả về kết quả dưới dạng một chuỗi JSON hợp lệ với cấu trúc sau:
        {{
          "lecture_content": "## [TIÊU ĐỀ SLIDE 1]\\nNội dung chi tiết...\\n\\n## [TIÊU ĐỀ SLIDE 2]\\n| Đặc điểm | Mô tả |\\n|---|---|\\n| A | B |",
          "video_search_queries": ["Từ khóa tìm video YouTube 1", "Từ khóa tìm video YouTube 2"]
        }}
        """
        response = active_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        if not response.candidates or not response.candidates[0].content or not response.candidates[0].content.parts:
            return None
        cleaned_response = response.candidates[0].content.parts[0].text.strip()
        if cleaned_response.startswith("```json"): cleaned_response = cleaned_response[7:]
        if cleaned_response.endswith("```"): cleaned_response = cleaned_response[:-3]
        
        content_data = json.loads(cleaned_response)
        
        # Cập nhật không có image_suggestion nữa
        database_manager.update_chapter_content(
            chapter_id,
            content_data.get('lecture_content'),
            "", # Trống image suggestion
            json.dumps(content_data.get('video_search_queries')),
            db_path
        )
        return content_data
    except Exception as e:
        print(f"  -> Lỗi: {e}")
        raise e
