import os
import sys
from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect, url_for, session, flash,
    jsonify, send_file, after_this_request
)
from werkzeug.utils import secure_filename
import uuid
import json
from functools import wraps # Cần cho login_required
import markdown

# Thêm đường dẫn gốc của dự án vào sys.path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Thiết lập encoding utf-8 cho console trên Windows
import sys
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

# Tải các biến môi trường và ghi đè nếu có thay đổi trong file .env
load_dotenv(override=True)

# Import các module
import auth_manager
import database_manager
from module_1_syllabus_parser import parser as syllabus_parser
from module_2_content_generator import generator as content_generator
from module_3_question_generator import generator as question_generator
from module_4_student_analyzer import analyzer as student_analyzer

# Cấu hình ứng dụng Flask
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "a_strong_default_secret_key_for_development")
app.config['UPLOAD_FOLDER'] = 'data/uploads'
app.config['DB_PATH'] = 'output/app_database.db'
app.config['TEMP_IMAGE_FOLDER'] = 'output/temp_images'

# --- Khởi tạo ---
def init_app():
    """Hàm khởi tạo các thư mục và CSDL cần thiết."""
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('output/presentations', exist_ok=True)
    os.makedirs(app.config['TEMP_IMAGE_FOLDER'], exist_ok=True)
    os.makedirs('data/template', exist_ok=True)
    database_manager.init_database(app.config['DB_PATH'])

# --- Decorator (Hàm kiểm tra Đăng nhập) ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Vui lòng đăng nhập để sử dụng chức năng này.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Các Route Xác thực ---
@app.route('/', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user_data = auth_manager.login_user(username, password, app.config['DB_PATH'])
        
        if user_data:
            session['user'] = user_data
            flash('Đăng nhập thành công!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không chính xác.', 'error')
            # SỬA LỖI QUAN TRỌNG: Phải return render_template ở đây khi login fail
            return render_template('login.html') 
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        if auth_manager.register_user(username, password, role, app.config['DB_PATH']):
            flash('Đăng ký thành công. Vui lòng đăng nhập.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Tên đăng nhập đã tồn tại.', 'error')
            
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('user', None)
    flash('Bạn đã đăng xuất.', 'info')
    return redirect(url_for('login'))

# --- Các Route Chức năng ---
@app.route('/dashboard')
@login_required
def dashboard():
    courses = database_manager.get_all_courses(app.config['DB_PATH'])
    return render_template('dashboard.html', user=session['user'], courses=courses)

@app.route('/delete_course/<int:course_id>', methods=['GET', 'POST'])
@login_required
def delete_course(course_id):
    db_path = app.config['DB_PATH']
    course = database_manager.get_course_by_id(course_id, db_path)
    if not course:
        flash('Không tìm thấy khóa học.', 'error')
        return redirect(url_for('dashboard'))
        
    database_manager.delete_course(course_id, db_path)
    flash(f"Đã xóa hoàn toàn khóa học '{course['course_name']}'.", 'success')
    return redirect(url_for('dashboard'))

@app.route('/create_course', methods=['GET', 'POST'])
@login_required
def create_course():
    if request.method == 'POST':
        course_name = request.form['course_name']
        syllabus_text = request.form.get('syllabus_text', '').strip()
        
        user_id = session['user']['user_id']
        db_path = app.config['DB_PATH']
        
        course_id = database_manager.add_course(course_name, user_id, db_path)
        
        # --- CẢI TIẾN: Luồng xử lý không bắt buộc nhận diện phức tạp ---
        print("Bắt đầu chạy Module 1 (Parser)...")
        chapters_data_minimal = []
        if syllabus_text:
            chapters_data_minimal = syllabus_parser.parse_syllabus(syllabus_text)
            
        if not chapters_data_minimal:
            # Nếu không có hoặc không nhận dạng được chương nào, tự động khởi tạo 1 chương mặc định
            chapters_data_minimal = [{
                "number": 1,
                "title": "Chương 1: [Nhập tên chương học]",
                "part_name": "",
                "subtopics": syllabus_text if syllabus_text else "", # dán toàn bộ vào subtopics nếu có
                "objectives": "",
                "keywords": ""
            }]
            
        # Thêm các chương vào CSDL (không gọi AI để tự tạo mục tiêu/từ khóa lúc khởi tạo để tránh chậm và quá tải)
        chapter_ids = database_manager.add_chapters_bulk(course_id, chapters_data_minimal, db_path)
        
        print("Đã lưu cấu trúc chương học!")
        flash(f"Đã tạo cấu trúc khóa học '{course_name}'. Vui lòng soát xét và chỉnh sửa chi tiết các chương bên dưới.", 'success')
        return redirect(url_for('review_structure', course_id=course_id))

    return render_template('create_course.html', user=session['user'])

@app.route('/course/<int:course_id>')
@login_required
def course_details(course_id):
    db_path = app.config['DB_PATH']
    course = database_manager.get_course_by_id(course_id, db_path)
    
    # Lấy thông tin chương và câu hỏi
    chapters_raw = database_manager.get_chapters_by_course_id(course_id, db_path)
    questions_raw = database_manager.get_all_questions_for_course(course_id, db_path)
    
    # Nhóm câu hỏi theo chapter_id
    questions_by_chapter = {}
    for q in questions_raw:
        chap_id = q['chapter_id']
        if chap_id not in questions_by_chapter:
            questions_by_chapter[chap_id] = []
        
        # Parse JSON options
        try:
            q_dict = dict(q)
            # Sửa lỗi: Đảm bảo options là JSON
            if q_dict['options'] and isinstance(q_dict['options'], str) and q_dict['options'].startswith('{'):
                 q_dict['options'] = json.loads(q_dict['options'])
            elif not isinstance(q_dict['options'], dict):
                 q_dict['options'] = {}
        except json.JSONDecodeError:
            q_dict['options'] = {}
            
        questions_by_chapter[chap_id].append(q_dict)

    # Gắn câu hỏi vào chương
    chapters = []
    for chap in chapters_raw:
        chap_dict = dict(chap)
        chap_dict['questions'] = questions_by_chapter.get(chap_dict['chapter_id'], [])
        chapters.append(chap_dict)

    # Nhóm các chương theo part_name (gom tuyệt đối các chương cùng phần lại với nhau)
    part_order = []
    part_map = {}
    for chap in chapters:
        part = chap.get('part_name') or ""
        if part not in part_map:
            part_order.append(part)
            part_map[part] = []
        part_map[part].append(chap)
        
    grouped_chapters = [(part, part_map[part]) for part in part_order]

    if not course:
        flash('Không tìm thấy khóa học.', 'error')
        return redirect(url_for('dashboard'))
        
    return render_template('course_details.html', user=session['user'], course=course, chapters=chapters, grouped_chapters=grouped_chapters)

# --- (MỚI) Route Soát xét Cấu trúc ---
@app.route('/review_structure/<int:course_id>', methods=['GET', 'POST'])
@login_required
def review_structure(course_id):
    db_path = app.config['DB_PATH']
    
    if request.method == 'POST':
        try:
            # Lấy danh sách ID chương theo ĐÚNG THỨ TỰ
            chapter_id_list = request.form.getlist('chapter_id')
            
            for index, chapter_id_str in enumerate(chapter_id_list):
                chapter_number = index + 1
                chapter_id = int(chapter_id_str)
                
                # Lấy dữ liệu từ form
                title = request.form.get(f'title_{chapter_id}')
                objectives = request.form.get(f'objectives_{chapter_id}')
                keywords = request.form.get(f'keywords_{chapter_id}')
                part_name = request.form.get(f'part_name_{chapter_id}', '').strip()
                subtopics = request.form.get(f'subtopics_{chapter_id}', '').strip()
                
                # Cập nhật CSDL
                database_manager.update_chapter_structure(
                    chapter_id, chapter_number, title, objectives, keywords, part_name, subtopics, db_path
                )
            
            flash('Đã cập nhật cấu trúc khóa học thành công!', 'success')
            return redirect(url_for('course_details', course_id=course_id))
            
        except Exception as e:
            flash(f'Lỗi khi lưu cấu trúc: {e}', 'error')
            return redirect(request.url)

    # (GET)
    course = database_manager.get_course_by_id(course_id, db_path)
    if not course:
        flash('Không tìm thấy khóa học.', 'error')
        return redirect(url_for('dashboard'))
        
    chapters = database_manager.get_chapters_by_course_id(course_id, db_path)
    existing_parts = sorted(list(set(chap['part_name'] for chap in chapters if chap['part_name'])))
    
    # Nhóm các chương theo phần để render dạng phân cấp (gom tuyệt đối các chương cùng phần)
    part_order = []
    part_map = {}
    for chap in chapters:
        part_name = chap['part_name'] or ""
        if part_name not in part_map:
            part_order.append(part_name)
            part_map[part_name] = []
        part_map[part_name].append(chap)
        
    parts_grouped = [{"name": part, "chapters": part_map[part]} for part in part_order]
        
    return render_template('review_structure.html', user=session['user'], course=course, chapters=chapters, existing_parts=existing_parts, parts_grouped=parts_grouped)

@app.route('/add_chapter_api/<int:course_id>', methods=['POST'])
@login_required
def add_chapter_api(course_id):
    """(MỚI) API để thêm một chương mới."""
    db_path = app.config['DB_PATH']
    try:
        new_chapter_data = database_manager.add_single_chapter(course_id, db_path)
        return jsonify({"success": True, "chapter": new_chapter_data})
    except Exception as e:
        print(f"Lỗi API add_chapter: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/delete_chapter_api/<int:chapter_id>', methods=['POST'])
@login_required
def delete_chapter_api(chapter_id):
    """(MỚI) API để xóa một chương (và mọi thứ liên quan)."""
    db_path = app.config['DB_PATH']
    try:
        # Kiểm tra xem có đúng là chủ khóa học không (bỏ qua, đơn giản hóa)
        database_manager.delete_chapter(chapter_id, db_path)
        return jsonify({"success": True})
    except Exception as e:
        print(f"Lỗi API delete_chapter: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# --- Các Route API (Chạy Module 2 & 3) ---

@app.route('/api/save_api_key', methods=['POST'])
@login_required
def api_save_api_key():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Dữ liệu không hợp lệ."}), 400
    
    api_key = data.get('api_key', '').strip()
    session['custom_gemini_api_key'] = api_key
    return jsonify({"success": True})

@app.route('/generate_content/<int:chapter_id>', methods=['POST'])
@login_required
def generate_content_api(chapter_id):
    """(API) Chạy Module 2: Tạo nội dung bài giảng."""
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        return jsonify({"success": False, "error": "Không tìm thấy chương."}), 404
        
    course = database_manager.get_course_by_id(chapter['course_id'], db_path)
    if not course:
        return jsonify({"success": False, "error": "Không tìm thấy khóa học."}), 404
        
    print(f"Bắt đầu chạy Module 2 cho chương: {chapter['title']}...")
    try:
        content_data = content_generator.generate_lecture_content(
            course['course_name'], 
            dict(chapter), # Truyền thông tin chương (đã có mục tiêu/từ khóa)
            chapter_id, 
            db_path,
            api_key=session.get('custom_gemini_api_key')
        )
        if content_data:
            print("-> Module 2 hoàn tất.")
            flash(f"Đã tạo nội dung bài giảng cho chương '{chapter['title']}'.", 'success')
            return jsonify({"success": True})
        else:
            print("-> Lỗi Module 2 (không có dữ liệu trả về).")
            flash(f"Lỗi khi tạo nội dung cho chương '{chapter['title']}'. Phản hồi từ AI rỗng.", 'error')
            return jsonify({"success": False, "error": "Phản hồi từ AI rỗng."})
    except Exception as e:
        print(f"-> Lỗi Module 2: {e}")
        # Lấy thông điệp lỗi trực quan
        err_msg = str(e)
        if "Quota exceeded" in err_msg or "429" in err_msg:
            err_display = "Tài khoản của bạn đã hết hạn mức sử dụng (Quota Exceeded) hoặc bị giới hạn số yêu cầu trên phút (Rate Limit). Vui lòng thử lại sau hoặc cấu hình Gemini API Key khác."
        elif "API key not valid" in err_msg or "API_KEY_INVALID" in err_msg:
            err_display = "API Key của bạn không hợp lệ hoặc đã hết hạn. Vui lòng kiểm tra lại cấu hình Gemini API Key của bạn."
        else:
            err_display = f"Chi tiết lỗi từ Gemini API: {err_msg}"
            
        flash(f"Lỗi khi tạo nội dung cho chương '{chapter['title']}': {err_display}", 'error')
        return jsonify({"success": False, "error": err_display})

@app.route('/generate_questions/<int:chapter_id>', methods=['POST'])
@login_required
def generate_questions_api(chapter_id):
    """(API) Chạy Module 3: Tạo câu hỏi."""
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter or not chapter['lecture_content']:
        return jsonify({"success": False, "error": "Không tìm thấy chương hoặc chương chưa có nội dung bài giảng."}), 404
        
    num_questions = request.args.get('num_questions', default=3, type=int)
    print(f"Bắt đầu chạy Module 3 cho chương: {chapter['title']} (số lượng: {num_questions})...")
    # Lấy các câu hỏi đã có để tránh sinh trùng lặp
    existing_questions = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
    existing_texts = [q['question_text'] for q in existing_questions]

    try:
        questions_list = question_generator.generate_questions_for_chapter(
            chapter['lecture_content'], 
            db_path,
            num_questions=num_questions,
            api_key=session.get('custom_gemini_api_key'),
            existing_texts=existing_texts
        )
        if questions_list:
            # Lưu câu hỏi vào CSDL
            database_manager.add_questions_bulk(chapter_id, questions_list, db_path)
            print(f"-> Module 3 hoàn tất, đã lưu {len(questions_list)} câu hỏi.")
            flash(f"Đã tạo {len(questions_list)} câu hỏi cho chương '{chapter['title']}'.", 'success')
            return jsonify({"success": True})
        else:
            print("-> Lỗi Module 3 (không có câu hỏi trả về).")
            flash(f"Lỗi khi tạo câu hỏi cho chương '{chapter['title']}'. Phản hồi từ AI rỗng.", 'error')
            return jsonify({"success": False, "error": "Phản hồi từ AI rỗng."})
    except Exception as e:
        print(f"-> Lỗi Module 3: {e}")
        err_msg = str(e)
        if "Quota exceeded" in err_msg or "429" in err_msg:
            err_display = "Tài khoản của bạn đã hết hạn mức sử dụng (Quota Exceeded) hoặc bị giới hạn số yêu cầu trên phút (Rate Limit). Vui lòng thử lại sau hoặc cấu hình Gemini API Key khác."
        elif "API key not valid" in err_msg or "API_KEY_INVALID" in err_msg:
            err_display = "API Key của bạn không hợp lệ hoặc đã hết hạn. Vui lòng kiểm tra lại cấu hình Gemini API Key của bạn."
        else:
            err_display = f"Chi tiết lỗi từ Gemini API: {err_msg}"
            
        flash(f"Lỗi khi tạo câu hỏi cho chương '{chapter['title']}': {err_display}", 'error')
        return jsonify({"success": False, "error": err_display})

# --- Route tạo HTML (E-Learning) ---
@app.route('/generate_html/<int:chapter_id>')
@login_required
def generate_html(chapter_id):
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương học.', 'error')
        return redirect(url_for('dashboard'))
        
    course = database_manager.get_course_by_id(chapter['course_id'], db_path)
    if not course:
        return redirect(url_for('dashboard'))

    lecture_content = chapter['lecture_content'] or ""
    
    # Chuyển đổi markdown sang HTML
    html_content = markdown.markdown(
        lecture_content, 
        extensions=['extra', 'codehilite', 'tables', 'nl2br']
    )
    
    template = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{chapter['title']}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
    <script>hljs.highlightAll();</script>
    <style>
        .prose pre {{ padding: 0; border-radius: 0.5rem; overflow: hidden; margin-top: 1rem; margin-bottom: 1rem; }}
        .prose code {{ font-family: Consolas, Monaco, 'Andale Mono', 'Ubuntu Mono', monospace; }}
        .prose h1, .prose h2, .prose h3, .prose h4 {{ color: #1e3a8a; margin-top: 2rem; margin-bottom: 1rem; font-weight: bold; }}
        .prose h1 {{ font-size: 2.25rem; }}
        .prose h2 {{ font-size: 1.875rem; border-bottom: 2px solid #e5e7eb; padding-bottom: 0.5rem; }}
        .prose h3 {{ font-size: 1.5rem; }}
        .prose table {{ width: 100%; border-collapse: collapse; margin-top: 1.5rem; margin-bottom: 1.5rem; box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1); }}
        .prose th, .prose td {{ border: 1px solid #e5e7eb; padding: 0.75rem 1rem; text-align: left; }}
        .prose th {{ background-color: #f3f4f6; font-weight: 600; color: #1f2937; }}
        .prose p {{ margin-bottom: 1rem; line-height: 1.75; }}
        .prose ul {{ list-style-type: disc; padding-left: 1.5rem; margin-bottom: 1rem; }}
        .prose ol {{ list-style-type: decimal; padding-left: 1.5rem; margin-bottom: 1rem; }}
        .prose li {{ margin-bottom: 0.5rem; }}
        .prose strong {{ font-weight: 600; color: #111827; }}
        .prose blockquote {{ border-left: 4px solid #3b82f6; padding-left: 1rem; font-style: italic; color: #4b5563; background-color: #eff6ff; padding: 1rem; rounded: 0.5rem; }}
    </style>
</head>
<body class="bg-slate-100 min-h-screen font-sans antialiased text-gray-800">
    <div class="max-w-4xl mx-auto py-12 px-4 sm:px-6 lg:px-8">
        <div class="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
            <div class="bg-gradient-to-r from-blue-900 to-indigo-800 px-10 py-8 text-white relative overflow-hidden">
                <div class="absolute top-0 right-0 opacity-10">
                    <svg width="200" height="200" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
                </div>
                <div class="relative z-10">
                    <p class="text-blue-200 text-sm font-semibold tracking-wider uppercase mb-2 flex items-center gap-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"></path></svg>
                        {course['course_name']}
                    </p>
                    <h1 class="text-3xl sm:text-4xl font-bold text-white leading-tight">{chapter['title']}</h1>
                </div>
            </div>
            
            <div class="px-10 py-8 prose prose-blue max-w-none prose-lg">
                {html_content}
            </div>
            
            <div class="bg-slate-50 px-10 py-6 border-t border-gray-100 flex items-center justify-between text-sm text-slate-500">
                <div class="flex items-center gap-2">
                    <svg class="w-5 h-5 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path></svg>
                    Tài liệu được tạo tự động bởi AI Education
                </div>
                <div>Định dạng E-Learning</div>
            </div>
        </div>
    </div>
</body>
</html>
"""
    
    import unicodedata
    ascii_title = chapter['title'].replace('đ', 'd').replace('Đ', 'D')
    ascii_title = unicodedata.normalize('NFKD', ascii_title).encode('ascii', 'ignore').decode('utf-8')
    ascii_title = "".join(c for c in ascii_title if c.isalnum() or c in " _-").strip()
    ascii_title = ascii_title.replace(" ", "_")
    
    download_filename = f"Chuong_{chapter['chapter_number']}_{ascii_title}_Elearning.html"
    
    import tempfile
    import os
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, download_filename)
    
    with open(temp_path, 'w', encoding='utf-8') as f:
        f.write(template)
        
    @after_this_request
    def remove_file(response):
        try:
            os.remove(temp_path)
        except Exception:
            pass
        return response
    
    return send_file(temp_path, as_attachment=True)

# --- Route tạo PPT (Chạy Module 2 - phần PPT) ---
@app.route('/generate_ppt/<int:chapter_id>')
@login_required
def generate_ppt(chapter_id):
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương học.', 'error')
        return redirect(url_for('dashboard'))
        
    course = database_manager.get_course_by_id(chapter['course_id'], db_path)
    if not course:
        return redirect(url_for('dashboard'))

    # Chuẩn bị dữ liệu cho Module 2 (Phần PPT)
    # Cần parse lại video_search_queries từ JSON string
    try:
        video_queries = json.loads(chapter['video_search_queries'] or '[]')
    except json.JSONDecodeError:
        video_queries = []
        
    content_data = {
        "lecture_content": chapter['lecture_content'],
        "image_suggestion": chapter['image_suggestion'],
        "video_search_queries": video_queries 
    }
    mode = request.args.get('mode', 'condensed')
    api_key = session.get('custom_gemini_api_key')
    
    print(f"Bắt đầu chạy Module 2 (Tạo PPT - Chế độ: {mode}) cho chương: {chapter['title']}...")
    prs_object = content_generator.create_presentation_from_data(
        course['course_name'], 
        dict(chapter), 
        content_data,
        app.config['TEMP_IMAGE_FOLDER'],
        mode=mode,
        api_key=api_key
    )
    
    if prs_object:
        print("-> Tạo PPT hoàn tất.")
        
        import unicodedata
        ascii_title = chapter['title'].replace('đ', 'd').replace('Đ', 'D')
        ascii_title = unicodedata.normalize('NFKD', ascii_title).encode('ascii', 'ignore').decode('utf-8')
        ascii_title = "".join(c for c in ascii_title if c.isalnum() or c in " _-").strip()
        ascii_title = ascii_title.replace(" ", "_")
        
        mode_suffix = "_rut_gon" if mode == 'condensed' else "_day_du"
        download_filename = f"Chuong_{chapter['chapter_number']}_{ascii_title}{mode_suffix}.pptx"
        
        try:
            import tempfile
            import os
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, download_filename)
            prs_object.save(temp_path)
            
            @after_this_request
            def remove_file(response):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
                return response
            
            return send_file(temp_path, as_attachment=True)
        except Exception as e:
            print(f"Lỗi khi gửi file tải về từ bộ nhớ (BytesIO): {e}")
            flash(f"Không thể tải xuống file PowerPoint cho chương: {chapter['title']}", 'error')
    else:
        print("-> Lỗi tạo PPT.")
        flash(f"Không thể tạo file PowerPoint cho chương: {chapter['title']}. Vui lòng kiểm tra log.", 'error')
        
    return redirect(url_for('course_details', course_id=course['course_id']))

# --- Route Chỉnh sửa ---
@app.route('/edit_chapter/<int:chapter_id>', methods=['GET', 'POST'])
@login_required
def edit_chapter(chapter_id):
    db_path = app.config['DB_PATH']
    
    if request.method == 'POST':
        # (MỚI) Lấy hành động (save hoặc regenerate)
        action = request.form.get('action', 'save')
        
        try:
            # 1. (MỚI) Lưu Mục tiêu và Từ khóa
            objectives = request.form['objectives']
            keywords = request.form['keywords']
            database_manager.update_chapter_details(chapter_id, objectives, keywords, db_path)

            # 2. Lưu nội dung chính
            lecture_content = request.form['lecture_content']
            database_manager.update_chapter_content_only(chapter_id, lecture_content, db_path)
            
            # 3. Lặp qua và lưu từng câu hỏi
            question_ids = request.form.getlist('question_id')
            for q_id in question_ids:
                question_type = request.form.get(f'q_type_{q_id}')
                question_text = request.form.get(f'q_text_{q_id}')
                level = request.form.get(f'q_level_{q_id}')
                keywords = request.form.get(f'q_keywords_{q_id}')
                explanation = request.form.get(f'q_explanation_{q_id}', '')
                
                if question_type == 'multiple_choice':
                    options = {
                        "A": request.form.get(f'q_optA_{q_id}'),
                        "B": request.form.get(f'q_optB_{q_id}'),
                        "C": request.form.get(f'q_optC_{q_id}'),
                        "D": request.form.get(f'q_optD_{q_id}'),
                    }
                    correct_answer = request.form.get(f'q_correct_{q_id}')
                    database_manager.update_question(q_id, question_text, level, keywords, question_type, options, correct_answer, explanation, db_path)
                
                elif question_type == 'essay':
                    database_manager.update_question(q_id, question_text, level, keywords, question_type, None, None, explanation, db_path)

            flash('Đã lưu thay đổi thành công!', 'success')
            
            # 4. (MỚI) Xử lý nếu người dùng nhấn "Lưu & Tạo lại"
            if action == 'regenerate':
                print(f"Bắt đầu chạy lại Module 2 cho chương: {chapter_id}...")
                chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
                course = database_manager.get_course_by_id(chapter['course_id'], db_path)
                
                content_data = content_generator.generate_lecture_content(
                    course['course_name'], 
                    dict(chapter), # Truyền thông tin chương (đã có mục tiêu/từ khóa MỚI)
                    chapter_id, 
                    db_path,
                    api_key=session.get('custom_gemini_api_key')
                )
                
                if content_data:
                    print("-> Module 2 (Tạo lại) hoàn tất.")
                    flash(f"Đã tạo lại nội dung bài giảng cho chương '{chapter['title']}'.", 'success')
                else:
                    print("-> Lỗi Module 2 (Tạo lại).")
                    flash(f"Lỗi khi tạo lại nội dung cho chương '{chapter['title']}'.", 'error')

        except Exception as e:
            flash(f'Lỗi khi lưu thay đổi: {e}', 'error')
            
        return redirect(url_for('edit_chapter', chapter_id=chapter_id))

    # Xử lý (GET)
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương.', 'error')
        return redirect(url_for('dashboard'))
        
    # Tính số thứ tự cục bộ (local_chapter_number) của chương trong phần
    all_chapters = database_manager.get_chapters_by_course_id(chapter['course_id'], db_path)
    part_chaps = [c for c in all_chapters if (dict(c).get('part_name') or "") == (dict(chapter).get('part_name') or "")]
    local_chapter_number = 1
    for idx, c in enumerate(part_chaps):
        if c['chapter_id'] == chapter_id:
            local_chapter_number = idx + 1
            break
        
    # Lấy câu hỏi và parse JSON
    questions_raw = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
    questions_processed = []
    for q in questions_raw:
        q_dict = dict(q)
        try:
            # Sửa lỗi: Đảm bảo options là JSON
            if q_dict['options'] and isinstance(q_dict['options'], str) and q_dict['options'].startswith('{'):
                q_dict['options'] = json.loads(q_dict['options'])
            elif not isinstance(q_dict['options'], dict):
                 q_dict['options'] = {}
            
            # Sửa lỗi: Đảm bảo keywords là JSON
            if q_dict['tested_keywords'] and isinstance(q_dict['tested_keywords'], str) and q_dict['tested_keywords'].startswith('['):
                q_dict['tested_keywords'] = json.loads(q_dict['tested_keywords'])
            elif not isinstance(q_dict['tested_keywords'], list):
                q_dict['tested_keywords'] = []
                
        except json.JSONDecodeError:
            q_dict['options'] = {}
            q_dict['tested_keywords'] = []
            
        # Chuyển list keywords thành chuỗi để dễ edit
        q_dict['keywords_str'] = ", ".join(q_dict['tested_keywords'])
        questions_processed.append(q_dict)
        
    stats = {
        "total": len(questions_processed),
        "nhan_biet": sum(1 for q in questions_processed if q['level'] == 'Nhận biết'),
        "thong_hieu": sum(1 for q in questions_processed if q['level'] == 'Thông hiểu'),
        "van_dung": sum(1 for q in questions_processed if q['level'] == 'Vận dụng'),
        "van_dung_cao": sum(1 for q in questions_processed if q['level'] == 'Vận dụng cao')
    }
        
    return render_template('edit_chapter.html', user=session['user'], chapter=chapter, questions=questions_processed, stats=stats, local_chapter_number=local_chapter_number)


# --- Các Route Thêm/Xóa Câu hỏi ---

@app.route('/add_question/<int:chapter_id>', methods=['POST'])
@login_required
def add_question(chapter_id):
    db_path = app.config['DB_PATH']
    # Kiểm tra xem chương có tồn tại không
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương.', 'error')
        return redirect(url_for('dashboard'))
        
    try:
        question_type = request.form['question_type']
        question_text = request.form['question_text']
        level = request.form['level']
        keywords = request.form.get('keywords', '')
        explanation = request.form.get('explanation', '')
        
        if question_type == 'multiple_choice':
            options = {
                "A": request.form['option_A'],
                "B": request.form['option_B'],
                "C": request.form['option_C'],
                "D": request.form['option_D'],
            }
            correct_answer = request.form['correct_answer']
            
            if not correct_answer in options:
                flash('Đáp án đúng (A, B, C, D) không khớp với các lựa chọn.', 'error')
                return redirect(url_for('edit_chapter', chapter_id=chapter_id))
                
            database_manager.add_new_question(chapter_id, question_text, level, keywords, question_type, options, correct_answer, explanation, db_path)

        elif question_type == 'essay':
            database_manager.add_new_question(chapter_id, question_text, level, keywords, question_type, None, None, explanation, db_path)
            
        flash(f'Đã thêm câu hỏi {question_type} thành công.', 'success')
        
    except Exception as e:
        flash(f'Lỗi khi thêm câu hỏi: {e}', 'error')
        
    return redirect(url_for('edit_chapter', chapter_id=chapter_id))


@app.route('/api/generate_single_question/<int:chapter_id>', methods=['POST'])
@login_required
def generate_single_question_api(chapter_id):
    """(API) Tự động sinh 1 câu hỏi theo cấp độ và loại chỉ định."""
    try:
        db_path = app.config['DB_PATH']
        chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
        if not chapter or not chapter['lecture_content']:
            return jsonify({"success": False, "error": "Chương không có nội dung bài giảng để sinh câu hỏi."}), 400
            
        data = request.json or {}
        question_type = data.get('question_type', 'multiple_choice')
        level = data.get('level', 'Nhận biết')
        save_to_db = data.get('save_to_db', False)
        
        api_key = session.get('custom_gemini_api_key')
        
        # Lấy danh sách câu hỏi đã có để tránh sinh trùng
        existing_questions = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
        existing_texts = [q['question_text'] for q in existing_questions]
        
        question_data = question_generator.generate_single_question(
            chapter['lecture_content'],
            question_type,
            level,
            api_key=api_key,
            existing_texts=existing_texts
        )
        
        if not question_data:
            return jsonify({"success": False, "error": "AI không thể sinh câu hỏi độc nhất. Vui lòng kiểm tra lại API Key hoặc nội dung bài giảng."}), 500
            
        if save_to_db:
            options = question_data.get('options') if question_type == 'multiple_choice' else None
            correct_answer = question_data.get('correct_answer') if question_type == 'multiple_choice' else None
            explanation = question_data.get('explanation')
            keywords = ", ".join(question_data.get('tested_keywords', []))
            
            database_manager.add_new_question(
                chapter_id,
                question_data['question_text'],
                level,
                keywords,
                question_type,
                options,
                correct_answer,
                explanation,
                db_path
            )
            
        return jsonify({"success": True, "question": question_data})
        
    except Exception as e:
        import traceback
        print(f"Lỗi API sinh câu hỏi: {e}")
        print(traceback.format_exc())
        err_msg = str(e)
        if "Quota exceeded" in err_msg or "429" in err_msg:
            err_display = "Tài khoản của bạn đã hết hạn mức sử dụng (Quota Exceeded) hoặc bị giới hạn số yêu cầu trên phút (Rate Limit). Vui lòng thử lại sau hoặc cấu hình Gemini API Key khác."
        elif "API key not valid" in err_msg or "API_KEY_INVALID" in err_msg:
            err_display = "API Key của bạn không hợp lệ hoặc đã hết hạn. Vui lòng kiểm tra lại cấu hình Gemini API Key của bạn."
        else:
            err_display = f"Chi tiết lỗi từ Gemini API: {err_msg}"
        return jsonify({"success": False, "error": err_display}), 500
@app.route('/delete_question/<int:question_id>', methods=['POST'])
@login_required
def delete_question(question_id):
    db_path = app.config['DB_PATH']
    # Lấy thông tin câu hỏi để biết chapter_id
    question = database_manager.get_question_by_id(question_id, db_path)
    if not question:
        flash('Không tìm thấy câu hỏi.', 'error')
        return redirect(url_for('dashboard'))
        
    chapter_id = question['chapter_id']
    
    try:
        database_manager.delete_question(question_id, db_path)
        flash('Đã xóa câu hỏi thành công.', 'success')
    except Exception as e:
        flash(f'Lỗi khi xóa câu hỏi: {e}', 'error')
        
    return redirect(url_for('edit_chapter', chapter_id=chapter_id))

# --- Route Phân tích (Module 4) ---
@app.route('/analyze/<int:course_id>')
@login_required
def analyze_course(course_id):
    db_path = app.config['DB_PATH']
    course = database_manager.get_course_by_id(course_id, db_path)
    
    student_data_df = database_manager.get_student_performance_df(course_id, db_path)
    
    analysis_results = []
    if not student_data_df.empty:
        print("Bắt đầu chạy Module 4 (Phân tích)...")
        analysis_results = student_analyzer.analyze_and_recommend(student_data_df)
        print("-> Module 4 hoàn tất.")
    else:
        print("-> Lỗi Module 4: Không có dữ liệu SV.")
        flash('Chưa có dữ liệu sinh viên. Vui lòng đợi học viên làm bài thi để có dữ liệu phân tích.', 'info')

    course = database_manager.get_course_by_id(course_id, db_path)
    
    return render_template('analysis_results.html', user=session['user'], results=analysis_results, course=course)

# --- Các Route Thi Thử & Chatbot Giải Thích (Mới) ---

@app.route('/practice/start/<int:chapter_id>', methods=['POST'])
def practice_start(chapter_id):
    student_name = request.form.get('student_name', '').strip()
    if student_name:
        session['guest_student_name'] = student_name
    return redirect(url_for('practice_test', chapter_id=chapter_id))


@app.route('/practice/chapter/<int:chapter_id>')
def practice_test(chapter_id):
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương học.', 'error')
        return redirect(url_for('dashboard'))
        
    # Tính số thứ tự cục bộ (local_chapter_number) của chương trong phần
    all_chapters = database_manager.get_chapters_by_course_id(chapter['course_id'], db_path)
    part_chaps = [c for c in all_chapters if (dict(c).get('part_name') or "") == (dict(chapter).get('part_name') or "")]
    local_chapter_number = 1
    for idx, c in enumerate(part_chaps):
        if c['chapter_id'] == chapter_id:
            local_chapter_number = idx + 1
            break
            
    course = database_manager.get_course_by_id(chapter['course_id'], db_path)
    
    # Lấy câu hỏi trắc nghiệm của chương
    questions_raw = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
    questions = []
    for q in questions_raw:
        if q['question_type'] == 'multiple_choice':
            q_dict = dict(q)
            try:
                if q_dict['options'] and isinstance(q_dict['options'], str) and q_dict['options'].startswith('{'):
                    q_dict['options'] = json.loads(q_dict['options'])
                elif not isinstance(q_dict['options'], dict):
                    q_dict['options'] = {}
            except Exception:
                q_dict['options'] = {}
            questions.append(q_dict)
            
    if not questions:
        flash('Chương học này chưa có câu hỏi trắc nghiệm để thi thử.', 'info')
        return redirect(url_for('course_details', course_id=chapter['course_id']))
        
    return render_template('practice_test.html', user=session.get('user'), course=course, chapter=chapter, questions=questions, local_chapter_number=local_chapter_number)


@app.route('/practice/submit/<int:chapter_id>', methods=['POST'])
def practice_submit(chapter_id):
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương học.', 'error')
        return redirect(url_for('dashboard'))
        
    questions_raw = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
    
    score = 0
    total = 0
    student_answers = {}
    
    # Tạo ID sinh viên ngẫu nhiên hoặc lấy từ tên, và lưu vào session để track qua các chương
    guest_name = session.get('guest_student_name', 'AnDanh')
    if 'guest_student_id' not in session:
        session['guest_student_id'] = str(uuid.uuid4())[:8] + "_" + guest_name
    student_id = session['guest_student_id']
    
    answers_data_for_db = []
    
    for q in questions_raw:
        if q['question_type'] == 'multiple_choice':
            total += 1
            q_id = q['question_id']
            student_ans = request.form.get(f'question_{q_id}')
            correct_ans = q['correct_answer']
            is_correct = (student_ans == correct_ans)
            if is_correct:
                score += 1
            student_answers[str(q_id)] = student_ans
            
            # Mô phỏng thời gian làm bài (giây)
            import random
            time_taken = random.randint(10, 60)
            answers_data_for_db.append((student_id, q_id, is_correct, time_taken))
            
    # Lưu vào database để phục vụ phân tích toàn khóa
    if answers_data_for_db:
        database_manager.add_student(student_id, db_path)
        database_manager.add_student_answers_bulk(answers_data_for_db, db_path)
            
    # Lưu kết quả thi vào session để hiển thị ở trang kết quả (chỉ lưu các ID đáp án để tránh tràn cookie)
    session['last_test_result'] = {
        "chapter_id": chapter_id,
        "score": score,
        "total": total,
        "percentage": round((score / total) * 100, 1) if total > 0 else 0,
        "student_answers": student_answers
    }
    
    return redirect(url_for('practice_results', chapter_id=chapter_id))


@app.route('/practice/results/<int:chapter_id>')
def practice_results(chapter_id):
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        flash('Không tìm thấy chương học.', 'error')
        return redirect(url_for('dashboard'))
        
    # Tính số thứ tự cục bộ (local_chapter_number) của chương trong phần
    all_chapters = database_manager.get_chapters_by_course_id(chapter['course_id'], db_path)
    part_chaps = [c for c in all_chapters if (dict(c).get('part_name') or "") == (dict(chapter).get('part_name') or "")]
    local_chapter_number = 1
    for idx, c in enumerate(part_chaps):
        if c['chapter_id'] == chapter_id:
            local_chapter_number = idx + 1
            break
            
    course = database_manager.get_course_by_id(chapter['course_id'], db_path)
    
    test_result_session = session.get('last_test_result')
    if not test_result_session or test_result_session.get('chapter_id') != chapter_id:
        flash('Không tìm thấy dữ liệu bài thi vừa làm.', 'error')
        return redirect(url_for('course_details', course_id=chapter['course_id']))
        
    # Tái tạo lại dữ liệu full từ database + đáp án sinh viên (để tránh giới hạn dung lượng cookie của Flask session)
    questions_raw = database_manager.get_questions_by_chapter_id(chapter_id, db_path)
    student_answers = test_result_session.get('student_answers', {})
    
    results_list = []
    for q in questions_raw:
        if q['question_type'] == 'multiple_choice':
            q_id = str(q['question_id'])
            student_ans = student_answers.get(q_id)
            correct_ans = q['correct_answer']
            is_correct = (student_ans == correct_ans)
            
            q_dict = dict(q)
            try:
                if q_dict['options'] and isinstance(q_dict['options'], str) and q_dict['options'].startswith('{'):
                    q_dict['options'] = json.loads(q_dict['options'])
                elif not isinstance(q_dict['options'], dict):
                    q_dict['options'] = {}
            except Exception:
                q_dict['options'] = {}
                
            results_list.append({
                "question_id": q['question_id'],
                "question_text": q_dict['question_text'],
                "options": q_dict['options'],
                "correct_answer": correct_ans,
                "student_answer": student_ans,
                "is_correct": is_correct,
                "explanation": q_dict.get('explanation'),
                "level": q_dict.get('level'),
                "tested_keywords": q_dict.get('tested_keywords')
            })
            
    # Phân tích cá nhân M4 dựa trên kết quả bài thi vừa làm
    m4_analysis = student_analyzer.analyze_single_student(results_list)
            
    test_result = {
        "chapter_id": chapter_id,
        "score": test_result_session.get('score', 0),
        "total": test_result_session.get('total', 0),
        "percentage": test_result_session.get('percentage', 0),
        "results": results_list,
        "m4_analysis": m4_analysis
    }
        
    return render_template('test_results.html', user=session.get('user'), course=course, chapter=chapter, result=test_result, local_chapter_number=local_chapter_number)


def generate_with_fallback(client, prompt, model="gemini-2.5-flash"):
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
        )
        return response
    except Exception as e:
        err_msg = str(e)
        if "503" in err_msg or "UNAVAILABLE" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
            print(f"Model {model} is experiencing high demand (503). Trying fallback model gemini-2.0-flash...")
            try:
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt,
                )
                return response
            except Exception as e2:
                print(f"Fallback model gemini-2.0-flash failed: {e2}. Trying gemini-1.5-flash...")
                try:
                    response = client.models.generate_content(
                        model="gemini-1.5-flash",
                        contents=prompt,
                    )
                    return response
                except Exception as e3:
                    print(f"All fallback models failed: {e3}")
                    raise e
        else:
            raise e


@app.route('/api/explain_question', methods=['POST'])
def api_explain_question():
    if not session.get('user') and not session.get('guest_student_name'):
        return jsonify({"success": False, "error": "Chưa xác thực thông tin học viên."}), 401

    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Dữ liệu không hợp lệ."}), 400
        
    question_id = data.get('question_id')
    student_answer = data.get('student_answer')
    
    db_path = app.config['DB_PATH']
    question = database_manager.get_question_by_id(question_id, db_path)
    if not question:
        return jsonify({"success": False, "error": "Không tìm thấy câu hỏi."}), 404
        
    # Nếu đã có giải thích trong database, trả về ngay để tránh gọi API dư thừa
    if question.get('explanation') and question['explanation'].strip():
        return jsonify({"success": True, "explanation": question['explanation'].strip()})
        
    chapter = database_manager.get_chapter_by_id(question['chapter_id'], db_path)
    if not chapter:
        return jsonify({"success": False, "error": "Không tìm thấy chương học."}), 404
        
    question_text = question['question_text']
    options_dict = {}
    try:
        if question['options'] and isinstance(question['options'], str) and question['options'].startswith('{'):
            options_dict = json.loads(question['options'])
        elif isinstance(question['options'], dict):
            options_dict = question['options']
    except Exception:
        pass
        
    correct_answer = question['correct_answer']
    lecture_content = chapter['lecture_content'] or "Không có nội dung bài giảng."
    
    options_str = "\n".join([f"{k}: {v}" for k, v in options_dict.items()])
    
    prompt = f"""
    Bạn là một trợ lý giáo dục AI chuyên nghiệp và thân thiện. Hãy giải thích câu hỏi trắc nghiệm sau đây dựa trên nội dung bài giảng được cung cấp.

    **Nội dung bài giảng:**
    ```markdown
    {lecture_content}
    ```

    **Câu hỏi:** {question_text}
    **Các phương án lựa chọn:**
    {options_str}

    **Kết quả của học viên:**
    - Đáp án học viên chọn: {student_answer or "Không trả lời"}
    - Đáp án đúng: {correct_answer}

    **Yêu cầu:**
    1. Chỉ ra tại sao đáp án đúng ({correct_answer}) lại chính xác dựa trên bài học.
    2. Nếu học viên chọn sai, hãy giải thích nhẹ nhàng tại sao phương án học viên chọn ({student_answer}) chưa chính xác hoặc chưa tối ưu.
    3. Trình bày ngắn gọn, súc tích (khoảng 3-4 câu chính), định dạng rõ ràng, ngôn ngữ dễ hiểu đối với học viên.
    """
    
    try:
        from google import genai
        api_key = session.get('custom_gemini_api_key')
        client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else genai.Client()
        response = generate_with_fallback(client, prompt)
        explanation = response.candidates[0].content.parts[0].text.strip()
        return jsonify({"success": True, "explanation": explanation})
    except Exception as e:
        print(f"Lỗi AI giải thích: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/chat_with_ai', methods=['POST'])
def api_chat_with_ai():
    if not session.get('user') and not session.get('guest_student_name'):
        return jsonify({"success": False, "error": "Chưa xác thực thông tin học viên."}), 401

    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Dữ liệu không hợp lệ."}), 400
        
    chapter_id = data.get('chapter_id')
    user_message = data.get('message')
    history = data.get('history', [])
    
    db_path = app.config['DB_PATH']
    chapter = database_manager.get_chapter_by_id(chapter_id, db_path)
    if not chapter:
        return jsonify({"success": False, "error": "Không tìm thấy chương học."}), 404
        
    lecture_content = chapter['lecture_content'] or "Không có nội dung bài giảng."
    
    prompt = f"""
    Bạn là một trợ lý giảng dạy AI thông minh của Hệ thống AI Giáo dục.
    Dưới đây là nội dung bài giảng của chương học hiện tại để bạn tham khảo làm ngữ cảnh giải đáp:
    ```markdown
    {lecture_content}
    ```
    Hãy hỗ trợ học viên giải đáp các thắc mắc của họ về nội dung bài học hoặc các câu hỏi ôn tập. Trả lời bằng tiếng Việt, ngắn gọn, sư phạm và dễ hiểu.

    Lịch sử hội thoại:
    """
    for msg in history:
        role_label = "Học viên" if msg['role'] == 'user' else "Trợ lý AI"
        prompt += f"\n- {role_label}: {msg['text']}"
        
    prompt += f"\n- Học viên: {user_message}\n- Trợ lý AI:"
    
    try:
        from google import genai
        api_key = session.get('custom_gemini_api_key')
        client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else genai.Client()
        response = generate_with_fallback(client, prompt)
        reply = response.candidates[0].content.parts[0].text.strip()
        return jsonify({"success": True, "reply": reply})
    except Exception as e:
        print(f"Lỗi chat AI: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/generate_chapter_metadata', methods=['POST'])
@login_required
def api_generate_chapter_metadata():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Dữ liệu không hợp lệ."}), 400
        
    chapter_title = data.get('title', '')
    subtopics = data.get('subtopics', '')
    
    if not chapter_title.strip():
        return jsonify({"success": False, "error": "Tiêu đề chương không được để trống."}), 400

    api_key = session.get('custom_gemini_api_key')
    
    try:
        # Gọi hàm parser để sinh metadata
        result = syllabus_parser.generate_objectives_and_keywords(
            chapter_title=chapter_title, 
            subtopics=subtopics, 
            api_key=api_key
        )
        
        if result and "objectives" in result and "keywords" in result:
            return jsonify({
                "success": True, 
                "objectives": result["objectives"],
                "keywords": result["keywords"]
            })
        else:
            return jsonify({"success": False, "error": "AI trả về dữ liệu không đúng định dạng. Vui lòng thử lại."}), 500
            
    except Exception as e:
        print(f"Lỗi api_generate_chapter_metadata: {e}")
        return jsonify({"success": False, "error": f"Lỗi hệ thống: {str(e)}"}), 500


# --- Chạy ứng dụng ---
if __name__ == '__main__':
    init_app()
    app.run(debug=True)


