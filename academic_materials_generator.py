import os
import sys
from pptx import Presentation

# Cấu hình encoding UTF-8 cho console Windows tránh UnicodeEncodeError
if sys.stdout:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Định nghĩa bảng màu thiết kế cao cấp (Slate / Indigo / Emerald)
COLOR_DARK_SLATE = RGBColor(15, 23, 42)     # #0f172a (Nền Slide Tiêu đề)
COLOR_LIGHT_BG = RGBColor(248, 250, 252)    # #f8fafc (Nền Slide Nội dung)
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_INDIGO = RGBColor(79, 70, 229)        # #4f46e5 (Màu chủ đạo chính)
COLOR_EMERALD = RGBColor(16, 185, 129)      # #10b981 (Màu nhấn thành công)
COLOR_TEXT_DARK = RGBColor(30, 41, 59)      # #1e293b (Chữ chính)
COLOR_TEXT_MUTED = RGBColor(100, 116, 139)  # #64748b (Chữ phụ)

def set_slide_background(slide, color):
    """Thiết lập màu nền đơn sắc cho slide."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, title_text):
    """Tạo Header đồng bộ cho các slide nội dung."""
    # Thanh ngang màu Indigo trang trí trên cùng slide
    top_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15)
    )
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = COLOR_INDIGO
    top_bar.line.color.rgb = COLOR_INDIGO

    # Hộp văn bản tiêu đề chương/slide
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = 'Plus Jakarta Sans'
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = COLOR_DARK_SLATE

def create_title_slide(prs):
    """Tạo Slide mở đầu (Slide Tiêu đề thạc sĩ)."""
    slide = prs.slides.add_slide(prs.slide_layouts[6]) # Layout trống hoàn toàn
    set_slide_background(slide, COLOR_DARK_SLATE)

    # Khung tiêu đề lớn ở trung tâm
    title_box = slide.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.333), Inches(3.0))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    # 1. Nhãn Luận văn thạc sĩ
    p_label = tf.paragraphs[0]
    p_label.text = "BÁO CÁO BẢO VỆ LUẬN VĂN THẠC SĨ"
    p_label.font.name = 'Plus Jakarta Sans'
    p_label.font.size = Pt(16)
    p_label.font.bold = True
    p_label.font.color.rgb = COLOR_EMERALD
    p_label.space_after = Pt(14)
    
    # 2. Tiêu đề chính đề tài
    p_title = tf.add_paragraph()
    p_title.text = "HỆ THỐNG HỖ TRỢ GIẢNG DẠY SOẠN BÀI GIẢNG TỰ ĐỘNG\nVÀ PHÂN TÍCH NĂNG LỰC NGƯỜI HỌC TÍCH HỢP AI"
    p_title.font.name = 'Plus Jakarta Sans'
    p_title.font.size = Pt(32)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE
    p_title.space_after = Pt(24)

    # 3. Thông tin học viên và người hướng dẫn
    info_box = slide.shapes.add_textbox(Inches(1.0), Inches(5.0), Inches(11.333), Inches(1.5))
    tf_info = info_box.text_frame
    tf_info.word_wrap = True
    
    p_stu = tf_info.paragraphs[0]
    p_stu.text = "Học viên thực hiện: Nguyễn Huy Hoàng"
    p_stu.font.name = 'Plus Jakarta Sans'
    p_stu.font.size = Pt(14)
    p_stu.font.color.rgb = COLOR_TEXT_MUTED
    p_stu.space_after = Pt(4)
    
    p_adv = tf_info.add_paragraph()
    p_adv.text = "Người hướng dẫn khoa học: PGS. TS. Nguyễn Văn A"
    p_adv.font.name = 'Plus Jakarta Sans'
    p_adv.font.size = Pt(14)
    p_adv.font.color.rgb = COLOR_TEXT_MUTED

def create_problem_slide(prs):
    """Slide 2: Đặt vấn đề và Tính cấp thiết."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, COLOR_LIGHT_BG)
    add_header(slide, "1. Đặt vấn đề & Tính cấp thiết của đề tài")

    # Layout hai cột: Trái (Thực trạng), Phải (Giải pháp đề xuất)
    # Cột trái (Thực trạng khó khăn)
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(5.5), Inches(4.8))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    
    p_l_title = tf_l.paragraphs[0]
    p_l_title.text = "Thách thức trong giảng dạy truyền thống"
    p_l_title.font.size = Pt(18)
    p_l_title.font.bold = True
    p_l_title.font.color.rgb = COLOR_INDIGO
    p_l_title.space_after = Pt(12)

    bullets_l = [
        "Soạn giáo án và slide bài giảng tốn nhiều công sức, trung bình mất 4-6 tiếng cho một chương học mới.",
        "Hình ảnh minh họa slide khó tìm kiếm, không sát nội dung học.",
        "Khó khăn trong thiết kế ngân hàng đề kiểm tra phân hóa rõ rệt các năng lực tư duy của học sinh.",
        "Đánh giá học sinh chủ yếu dựa trên điểm số cuối kỳ, thiếu sự theo dõi lỗ hổng kiến thức chi tiết."
    ]
    for b in bullets_l:
        p = tf_l.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_after = Pt(8)

    # Cột phải (Giải pháp hệ thống AI)
    right_box = slide.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.5), Inches(4.8))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    
    p_r_title = tf_r.paragraphs[0]
    p_r_title.text = "Giải pháp từ Hệ thống đề xuất"
    p_r_title.font.size = Pt(18)
    p_r_title.font.bold = True
    p_r_title.font.color.rgb = COLOR_EMERALD
    p_r_title.space_after = Pt(12)

    bullets_r = [
        "Tự động hóa bóc tách và tạo bài giảng bằng Mô hình ngôn ngữ lớn (Gemini API) chỉ trong vài phút.",
        "Tích hợp tìm kiếm hình ảnh động qua Google Custom Search API phục vụ sinh slide trực quan.",
        "Tạo ngân hàng câu hỏi phân cấp Bloom tự động (Nhận biết và Vận dụng).",
        "Áp dụng học máy phân cụm (K-Means) và truy vết kiến thức để đề xuất lộ trình ôn tập cá nhân hóa."
    ]
    for b in bullets_r:
        p = tf_r.add_paragraph()
        p.text = "✔ " + b
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_after = Pt(8)

def create_architecture_slide(prs):
    """Slide 3: Kiến trúc hệ thống."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, COLOR_LIGHT_BG)
    add_header(slide, "2. Kiến trúc và Mô hình Hoạt động")

    # Vẽ sơ đồ khối đại diện kiến trúc dạng chữ nhật
    box_w = Inches(2.6)
    box_h = Inches(3.2)
    start_y = Inches(2.2)
    gap = Inches(0.4)

    modules_info = [
        {"num": "M1", "name": "Syllabus Parser", "desc": "Bóc tách đề cương .docx\nAI sinh mục tiêu chuẩn\nTìm từ khóa trọng tâm", "color": COLOR_INDIGO},
        {"num": "M2", "name": "Content & Slides", "desc": "AI sinh nội dung chương\nTự động gợi ý tìm ảnh\nXuất slide PPTX", "color": COLOR_INDIGO},
        {"num": "M3", "name": "Quiz Generator", "desc": "AI sinh trắc nghiệm\nPhân hóa Nhận biết/\nVận dụng cao\nChuẩn cấu trúc JSON", "color": COLOR_INDIGO},
        {"num": "M4", "name": "Student Analyzer", "desc": "Phân cụm KMeans\nTruy vết kiến thức yếu\nGợi ý lộ trình ôn tập", "color": COLOR_EMERALD}
    ]

    for i, mod in enumerate(modules_info):
        left_x = Inches(0.8) + i * (box_w + gap)
        
        # Vẽ thẻ shape đại diện module
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, start_y, box_w, box_h)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_WHITE
        card.line.color.rgb = mod["color"]
        card.line.width = Pt(2)

        # Hộp chữ bên trong shape
        txt_box = slide.shapes.add_textbox(left_x, start_y, box_w, box_h)
        tf = txt_box.text_frame
        tf.word_wrap = True
        
        p_num = tf.paragraphs[0]
        p_num.text = mod["num"]
        p_num.alignment = PP_ALIGN.CENTER
        p_num.font.size = Pt(22)
        p_num.font.bold = True
        p_num.font.color.rgb = mod["color"]
        p_num.space_after = Pt(6)
        
        p_name = tf.add_paragraph()
        p_name.text = mod["name"]
        p_name.alignment = PP_ALIGN.CENTER
        p_name.font.size = Pt(14)
        p_name.font.bold = True
        p_name.font.color.rgb = COLOR_DARK_SLATE
        p_name.space_after = Pt(12)

        p_desc = tf.add_paragraph()
        p_desc.text = mod["desc"]
        p_desc.alignment = PP_ALIGN.CENTER
        p_desc.font.size = Pt(11)
        p_desc.font.color.rgb = COLOR_TEXT_MUTED
        p_desc.space_after = Pt(4)

    # Nhãn cơ sở dữ liệu chung bên dưới
    db_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.8), Inches(11.7), Inches(0.6))
    db_bar.fill.solid()
    db_bar.fill.fore_color.rgb = COLOR_DARK_SLATE
    db_bar.line.fill.background()
    
    tf_db = db_bar.text_frame
    p_db = tf_db.paragraphs[0]
    p_db.text = "CƠ SỞ DỮ LIỆU ĐỒNG BỘ: SQLite (Users, Courses, Chapters, Questions, Students, Student_Answers)"
    p_db.alignment = PP_ALIGN.CENTER
    p_db.font.size = Pt(12)
    p_db.font.bold = True
    p_db.font.color.rgb = COLOR_WHITE

def create_implementation_slide(prs):
    """Slide 4: Chi tiết cài đặt Module AI & Phân tích."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, COLOR_LIGHT_BG)
    add_header(slide, "3. Chi tiết Cài đặt Kỹ thuật chính")

    # 1. Module 2 & 3 AI
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(5.5), Inches(4.8))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    
    p_l_title = tf_l.paragraphs[0]
    p_l_title.text = "Sinh bài học & Đề thi bằng LLMs"
    p_l_title.font.size = Pt(18)
    p_l_title.font.bold = True
    p_l_title.font.color.rgb = COLOR_INDIGO
    p_l_title.space_after = Pt(12)

    bullets_l = [
        "Sử dụng bộ công cụ phát triển google.genai, cấu hình cơ chế dự phòng luân phiên (Fallback Models) tăng tính sẵn sàng.",
        "Thiết lập Structured Output JSON Schema giúp kết quả trả về từ Gemini khớp 100% với cấu trúc CSDL lưu trữ câu hỏi.",
        "Tích hợp luồng bóc tách docx, kéo thả SortableJS trực quan hóa quy trình xác nhận đề cương môn học."
    ]
    for b in bullets_l:
        p = tf_l.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_after = Pt(8)

    # 2. Module 4 Phân tích
    right_box = slide.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.5), Inches(4.8))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    
    p_r_title = tf_r.paragraphs[0]
    p_r_title.text = "Phân tích học máy K-Means & KT"
    p_r_title.font.size = Pt(18)
    p_r_title.font.bold = True
    p_r_title.font.color.rgb = COLOR_EMERALD
    p_r_title.space_after = Pt(12)

    bullets_r = [
        "Sử dụng scikit-learn để chuẩn hóa dữ liệu học lực sinh viên, gom thành 4 nhóm trình độ rõ nét qua K-Means.",
        "Xây dựng giải thuật Knowledge Tracing đánh giá độ hiểu sâu của từng sinh viên dựa trên tần suất làm đúng của từ khóa.",
        "Hệ thống sinh lộ trình học tập cá nhân hóa tự động dựa trên phân nhóm học sinh (ví dụ: tập trung ôn nhận biết hay vận dụng)."
    ]
    for b in bullets_r:
        p = tf_r.add_paragraph()
        p.text = "• " + b
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_after = Pt(8)

def create_results_slide(prs):
    """Slide 5: Kết quả thực nghiệm."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, COLOR_LIGHT_BG)
    add_header(slide, "4. Kết quả thực nghiệm và Thảo luận")

    # Thống kê kết quả
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(4.8))
    tf = content_box.text_frame
    tf.word_wrap = True

    p_title = tf.paragraphs[0]
    p_title.text = "Thống kê hiệu quả hoạt động hệ thống:"
    p_title.font.size = Pt(18)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_DARK_SLATE
    p_title.space_after = Pt(12)

    bullets = [
        "Tốc độ bóc tách đề cương và sinh bài giảng đạt trung bình 45 giây/chương học, tiết kiệm ~90% thời gian soạn giáo án.",
        "Quy trình sinh câu hỏi trắc nghiệm ổn định, không phát sinh lỗi phân tích cú pháp nhờ áp dụng Schema JSON chuẩn hóa.",
        "Trang trực quan phân cụm học sinh tích hợp Chart.js giúp giáo viên nắm bắt ngay lập tức phân bố học lực của cả lớp và phát hiện khái niệm yếu phổ biến.",
        "Đã xây dựng bộ kiểm thử tích hợp tự động (7/7 ca kiểm thử thành công, bao gồm CSDL, phân cụm KMeans và tích hợp các route Flask)."
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "✔ " + b
        p.font.size = Pt(15)
        p.font.color.rgb = COLOR_TEXT_DARK
        p.space_after = Pt(10)

def create_conclusion_slide(prs):
    """Slide 6: Kết luận & Hướng phát triển."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, COLOR_DARK_SLATE)

    # Tiêu đề kết luận lớn
    title_box = slide.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.333), Inches(4.5))
    tf = title_box.text_frame
    tf.word_wrap = True

    p_c_label = tf.paragraphs[0]
    p_c_label.text = "KẾT LUẬN & HƯỚNG PHÁT TRIỂN"
    p_c_label.font.name = 'Plus Jakarta Sans'
    p_c_label.font.size = Pt(18)
    p_c_label.font.bold = True
    p_c_label.font.color.rgb = COLOR_EMERALD
    p_c_label.space_after = Pt(14)

    p_main = tf.add_paragraph()
    p_main.text = "Đề tài đã hoàn thành xuất sắc mục tiêu đề ra, xây dựng thành công một hệ thống hỗ trợ giảng dạy thông minh khép kín tích hợp trí tuệ nhân tạo tạo sinh hiệu quả."
    p_main.font.name = 'Plus Jakarta Sans'
    p_main.font.size = Pt(20)
    p_main.font.bold = True
    p_main.font.color.rgb = COLOR_WHITE
    p_main.space_after = Pt(20)

    bullets = [
        "Hướng phát triển 1: Hỗ trợ tạo slide bài giảng đa mẫu thiết kế phức tạp (custom templates/layouts).",
        "Hướng phát triển 2: Nghiên cứu áp dụng mô hình ngôn ngữ lớn để tự động chấm bài thi tự luận ngắn của học sinh.",
        "Hướng phát triển 3: Tích hợp với các hệ thống quản lý học tập lớn (LMS) như Moodle hay Canvas."
    ]
    for b in bullets:
        p = tf.add_paragraph()
        p.text = "• " + b
        p.font.name = 'Plus Jakarta Sans'
        p.font.size = Pt(14)
        p.font.color.rgb = COLOR_TEXT_MUTED
        p.space_after = Pt(8)

def main():
    prs = Presentation()
    # Cấu hình slide dạng màn hình rộng 16:9 chuẩn
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    print("Bắt đầu khởi tạo các slide thuyết trình bảo vệ luận văn...")
    
    # Tạo các slide theo thứ tự logic khoa học
    create_title_slide(prs)
    create_problem_slide(prs)
    create_architecture_slide(prs)
    create_implementation_slide(prs)
    create_results_slide(prs)
    create_conclusion_slide(prs)

    # Đảm bảo thư mục output tồn tại
    os.makedirs("output", exist_ok=True)
    save_path = "output/slide_bao_ve.pptx"
    prs.save(save_path)
    print(f"Khởi tạo thành công! Slide bảo vệ luận văn đã được lưu tại: {save_path}")

if __name__ == "__main__":
    main()
