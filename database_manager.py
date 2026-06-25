import sqlite3
import pandas as pd
from datetime import datetime
import json
import random # Cần cho mô phỏng

DB_SCHEMA_FILE = 'database_schema.sql'

def get_db_connection(db_path):
    """Tạo kết nối CSDL."""
    conn = sqlite3.connect(db_path, timeout=30.0)
    try:
        # Bật chế độ WAL để cho phép đọc ghi song song, tránh tình trạng bị khóa DB
        conn.execute("PRAGMA journal_mode=WAL;")
    except sqlite3.OperationalError:
        # Nếu DB đang bị khóa tạm thời, bỏ qua và sẽ thử lại ở lần kết nối sau
        pass
    conn.row_factory = sqlite3.Row # Cho phép truy cập cột bằng tên
    return conn

def init_database(db_path):
    """Khởi tạo CSDL từ file schema."""
    conn = get_db_connection(db_path)
    try:
        with open(DB_SCHEMA_FILE, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.commit()
        
        # Di cư (Migration) tự động cho CSDL cũ: thêm cột explanation nếu chưa có
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(Questions)")
        columns = [row[1] for row in cursor.fetchall()]
        if 'explanation' not in columns:
            print("-> Phát hiện CSDL cũ thiếu cột 'explanation'. Tiến hành ALTER TABLE...")
            cursor.execute("ALTER TABLE Questions ADD COLUMN explanation TEXT")
            conn.commit()
            
        # Di cư (Migration) tự động cho CSDL cũ: thêm cột part_name vào bảng Chapters nếu chưa có
        cursor.execute("PRAGMA table_info(Chapters)")
        chapters_columns = [row[1] for row in cursor.fetchall()]
        if 'part_name' not in chapters_columns:
            print("-> Phát hiện CSDL cũ thiếu cột 'part_name' trong bảng Chapters. Tiến hành ALTER TABLE...")
            cursor.execute("ALTER TABLE Chapters ADD COLUMN part_name TEXT")
            conn.commit()
            
        # Di cư (Migration) tự động cho CSDL cũ: thêm cột subtopics vào bảng Chapters nếu chưa có
        if 'subtopics' not in chapters_columns:
            print("-> Phát hiện CSDL cũ thiếu cột 'subtopics' trong bảng Chapters. Tiến hành ALTER TABLE...")
            cursor.execute("ALTER TABLE Chapters ADD COLUMN subtopics TEXT")
            conn.commit()
            
        # Di cư (Migration) tự động cho CHECK constraint cũ của cột level:
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='Questions'")
        sql_row = cursor.fetchone()
        if sql_row and "Thông hiểu" not in sql_row[0]:
            print("-> Phát hiện CSDL cũ có CHECK constraint level giới hạn. Tiến hành nâng cấp bảng Questions...")
            cursor.execute("PRAGMA foreign_keys=OFF;")
            cursor.execute("ALTER TABLE Questions RENAME TO Questions_old;")
            cursor.execute("""
            CREATE TABLE Questions (
                question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                chapter_id INTEGER,
                question_text TEXT NOT NULL,
                question_type TEXT NOT NULL DEFAULT 'multiple_choice' CHECK(question_type IN ('multiple_choice', 'essay')),
                level TEXT NOT NULL CHECK(level IN ('Nhận biết', 'Thông hiểu', 'Vận dụng', 'Vận dụng cao')),
                options TEXT, 
                correct_answer TEXT,
                explanation TEXT,
                tested_keywords TEXT,
                FOREIGN KEY (chapter_id) REFERENCES Chapters(chapter_id)
            );
            """)
            cursor.execute("""
            INSERT INTO Questions (question_id, chapter_id, question_text, question_type, level, options, correct_answer, tested_keywords, explanation)
            SELECT question_id, chapter_id, question_text, question_type, level, options, correct_answer, tested_keywords, explanation
            FROM Questions_old;
            """)
            cursor.execute("DROP TABLE Questions_old;")
            cursor.execute("PRAGMA foreign_keys=ON;")
            conn.commit()
            
    except Exception as e:
        print(f"Lỗi khi khởi tạo CSDL: {e}")
    finally:
        conn.close()

# --- Quản lý Người dùng (Auth) ---
def add_user(username, password_hash, role, db_path):
    conn = get_db_connection(db_path)
    try:
        conn.execute("INSERT INTO Users (username, password_hash, role) VALUES (?, ?, ?)",
                     (username, password_hash, role))
        conn.commit()
    except sqlite3.IntegrityError:
        print(f"Lỗi: Tên người dùng '{username}' đã tồn tại.")
    finally:
        conn.close()

def get_user_by_username(username, db_path):
    conn = get_db_connection(db_path)
    user = conn.execute("SELECT * FROM Users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return user

# --- Quản lý Khóa học & Chương ---
def add_course(course_name, user_id, db_path):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Courses (course_name, created_by_user_id) VALUES (?, ?)",
                   (course_name, user_id))
    course_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return course_id

def add_chapters_bulk(course_id, chapters_data, db_path):
    """Lưu các chương (có thể chưa có mục tiêu/từ khóa)."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    chapter_ids = []
    for chapter in chapters_data:
        cursor.execute("""
            INSERT INTO Chapters (course_id, chapter_number, title, part_name, subtopics, objectives, keywords)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (course_id, 
              chapter.get('number'), 
              chapter.get('title'), 
              chapter.get('part_name', ''),
              chapter.get('subtopics', ''),
              chapter.get('objectives', ''), # Mặc định là chuỗi rỗng
              chapter.get('keywords', ''))) # Mặc định là chuỗi rỗng
        chapter_ids.append(cursor.lastrowid)
    conn.commit()
    conn.close()
    return chapter_ids

def add_single_chapter(course_id, db_path):
    """(MỚI) Thêm MỘT chương trống vào cuối khóa học."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # Tìm số chương lớn nhất hiện tại và tên phần của nó
    cursor.execute("SELECT chapter_number, part_name FROM Chapters WHERE course_id = ? ORDER BY chapter_number DESC LIMIT 1", (course_id,))
    row = cursor.fetchone()
    max_num = row[0] if row else 0
    last_part = row[1] if row else ""
    new_chapter_num = (max_num or 0) + 1
    
    new_title = f"Chương {new_chapter_num} (Mới)"
    
    cursor.execute("""
        INSERT INTO Chapters (course_id, chapter_number, title, part_name, subtopics, objectives, keywords, lecture_content, image_suggestion, video_search_queries)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (course_id, new_chapter_num, new_title, last_part, "", "Chưa có mục tiêu", "Chưa có từ khóa", "", "", "[]"))
    
    new_chapter_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Trả về thông tin đầy đủ để frontend render
    return {
        "chapter_id": new_chapter_id,
        "course_id": course_id,
        "chapter_number": new_chapter_num,
        "title": new_title,
        "part_name": last_part,
        "subtopics": "",
        "objectives": "Chưa có mục tiêu",
        "keywords": "Chưa có từ khóa"
    }

def update_chapter_details(chapter_id, objectives, keywords, db_path):
    """(MỚI) Cập nhật mục tiêu và từ khóa (do AI tạo) cho chương."""
    conn = get_db_connection(db_path)
    conn.execute("""
        UPDATE Chapters
        SET objectives = ?, keywords = ?
        WHERE chapter_id = ?
    """, (objectives, keywords, chapter_id))
    conn.commit()
    conn.close()

def update_chapter_structure(chapter_id, number, title, objectives, keywords, part_name, subtopics, db_path):
    """(MỚI) Cập nhật cấu trúc (số thứ tự, tiêu đề, mục tiêu, từ khóa, tên phần, nội dung chi tiết) của chương."""
    conn = get_db_connection(db_path)
    conn.execute("""
        UPDATE Chapters
        SET chapter_number = ?,
            title = ?,
            objectives = ?,
            keywords = ?,
            part_name = ?,
            subtopics = ?
        WHERE chapter_id = ?
    """, (number, title, objectives, keywords, part_name, subtopics, chapter_id))
    conn.commit()
    conn.close()

def update_chapter_content(chapter_id, content, image_suggestion, video_queries_json, db_path):
    """Cập nhật nội dung (Module 2) cho chương."""
    conn = get_db_connection(db_path)
    conn.execute("""
        UPDATE Chapters
        SET lecture_content = ?, image_suggestion = ?, video_search_queries = ?
        WHERE chapter_id = ?
    """, (content, image_suggestion, video_queries_json, chapter_id))
    conn.commit()
    conn.close()

def update_chapter_content_only(chapter_id, lecture_content, db_path):
    """(Mới) Chỉ cập nhật nội dung bài giảng (dùng ở trang Edit)."""
    conn = get_db_connection(db_path)
    conn.execute("""
        UPDATE Chapters
        SET lecture_content = ?
        WHERE chapter_id = ?
    """, (lecture_content, chapter_id))
    conn.commit()
    conn.close()

def delete_chapter(chapter_id, db_path):
    """(MỚI) Xóa MỘT chương và tất cả câu hỏi/câu trả lời liên quan."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # 1. Lấy tất cả câu hỏi thuộc chương này
    cursor.execute("SELECT question_id FROM Questions WHERE chapter_id = ?", (chapter_id,))
    question_ids = [row[0] for row in cursor.fetchall()]
    
    if question_ids:
        # 2. Xóa tất cả Student_Answers liên quan đến các câu hỏi đó
        # (Sử dụng placeholder ? cho mỗi ID)
        placeholders = ','.join('?' for _ in question_ids)
        cursor.execute(f"DELETE FROM Student_Answers WHERE question_id IN ({placeholders})", question_ids)
        
        # 3. Xóa tất cả Câu hỏi
        cursor.execute("DELETE FROM Questions WHERE chapter_id = ?", (chapter_id,))
    
    # 4. Xóa Chương
    cursor.execute("DELETE FROM Chapters WHERE chapter_id = ?", (chapter_id,))
    
    conn.commit()
    conn.close()
    print(f"  -> Đã xóa hoàn toàn chương {chapter_id} và {len(question_ids)} câu hỏi liên quan.")

def delete_course(course_id, db_path):
    """Xóa hoàn toàn khóa học và tất cả chương, câu hỏi, câu trả lời liên quan."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # 1. Lấy tất cả chương thuộc khóa học này
    cursor.execute("SELECT chapter_id FROM Chapters WHERE course_id = ?", (course_id,))
    chapter_ids = [row[0] for row in cursor.fetchall()]
    
    for chapter_id in chapter_ids:
        # Lấy câu hỏi của chương
        cursor.execute("SELECT question_id FROM Questions WHERE chapter_id = ?", (chapter_id,))
        question_ids = [row[0] for row in cursor.fetchall()]
        if question_ids:
            placeholders = ','.join('?' for _ in question_ids)
            cursor.execute(f"DELETE FROM Student_Answers WHERE question_id IN ({placeholders})", question_ids)
            cursor.execute("DELETE FROM Questions WHERE chapter_id = ?", (chapter_id,))
        cursor.execute("DELETE FROM Chapters WHERE chapter_id = ?", (chapter_id,))
        
    # 2. Xóa Khóa học
    cursor.execute("DELETE FROM Courses WHERE course_id = ?", (course_id,))
    
    conn.commit()
    conn.close()
    print(f"  -> Đã xóa hoàn toàn khóa học {course_id} cùng các chương và câu hỏi liên quan.")

def get_course_by_id(course_id, db_path):
    conn = get_db_connection(db_path)
    course = conn.execute("SELECT * FROM Courses WHERE course_id = ?", (course_id,)).fetchone()
    conn.close()
    return course # Trả về Row object

def get_chapters_by_course_id(course_id, db_path):
    conn = get_db_connection(db_path)
    chapters = conn.execute("SELECT * FROM Chapters WHERE course_id = ? ORDER BY chapter_number", (course_id,)).fetchall()
    conn.close()
    return [dict(row) for row in chapters] # Chuyển thành list dict

def get_chapter_by_id(chapter_id, db_path):
    conn = get_db_connection(db_path)
    chapter = conn.execute("SELECT * FROM Chapters WHERE chapter_id = ?", (chapter_id,)).fetchone()
    conn.close()
    return chapter # Trả về Row object

def get_all_courses(db_path):
    conn = get_db_connection(db_path)
    courses = conn.execute("SELECT course_id, course_name, created_at FROM Courses ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in courses]

# --- Quản lý Câu hỏi ---
def add_questions_bulk(chapter_id, questions_data, db_path):
    """Lưu các câu hỏi (do AI tạo)."""
    conn = get_db_connection(db_path)
    
    questions_to_insert = []
    for q in questions_data:
        # Cải tiến: Đảm bảo lưu options và keywords dưới dạng JSON chuẩn
        options_json = json.dumps(q.get('options', {}), ensure_ascii=False)
        keywords_json = json.dumps(q.get('tested_keywords', []), ensure_ascii=False)
        
        questions_to_insert.append((
            chapter_id,
            q.get('question_text'),
            q.get('level'),
            q.get('question_type', 'multiple_choice'), # Thêm loại câu hỏi
            options_json,
            q.get('correct_answer'),
            q.get('explanation', ''), # Thêm cột giải thích
            keywords_json
        ))
        
    conn.executemany("""
        INSERT INTO Questions (chapter_id, question_text, level, question_type, options, correct_answer, explanation, tested_keywords)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, questions_to_insert)
    conn.commit()
    conn.close()

def update_question(question_id, text, level, keywords_str, q_type, options_dict, correct_answer, explanation, db_path):
    """(Mới) Cập nhật MỘT câu hỏi (dùng ở trang Edit)."""
    conn = get_db_connection(db_path)
    
    # Chuyển đổi dữ liệu
    options_json = json.dumps(options_dict, ensure_ascii=False) if options_dict is not None else None
    keywords_list = [k.strip() for k in keywords_str.split(',') if k.strip()]
    keywords_json = json.dumps(keywords_list, ensure_ascii=False)

    conn.execute("""
        UPDATE Questions
        SET question_text = ?, 
            level = ?, 
            tested_keywords = ?, 
            question_type = ?, 
            options = ?, 
            correct_answer = ?,
            explanation = ?
        WHERE question_id = ?
    """, (text, level, keywords_json, q_type, options_json, correct_answer, explanation, question_id))
    
    conn.commit()
    conn.close()

def add_new_question(chapter_id, text, level, keywords_str, q_type, options_dict, correct_answer, explanation, db_path):
    """(Mới) Thêm MỘT câu hỏi thủ công (dùng ở trang Edit)."""
    conn = get_db_connection(db_path)
    
    # Chuyển đổi dữ liệu
    options_json = json.dumps(options_dict, ensure_ascii=False) if options_dict is not None else None
    keywords_list = [k.strip() for k in keywords_str.split(',') if k.strip()]
    keywords_json = json.dumps(keywords_list, ensure_ascii=False)
    
    conn.execute("""
        INSERT INTO Questions (chapter_id, question_text, level, question_type, options, correct_answer, explanation, tested_keywords)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (chapter_id, text, level, q_type, options_json, correct_answer, explanation, keywords_json))
    
    conn.commit()
    conn.close()

def delete_question(question_id, db_path):
    """(Mới) Xóa MỘT câu hỏi."""
    conn = get_db_connection(db_path)
    # Cần xóa ở Student_Answers trước để tránh lỗi khóa ngoại
    conn.execute("DELETE FROM Student_Answers WHERE question_id = ?", (question_id,))
    # Xóa câu hỏi
    conn.execute("DELETE FROM Questions WHERE question_id = ?", (question_id,))
    conn.commit()
    conn.close()

def get_questions_by_chapter_id(chapter_id, db_path):
    """Lấy TẤT CẢ câu hỏi của MỘT chương."""
    conn = get_db_connection(db_path)
    questions = conn.execute("SELECT * FROM Questions WHERE chapter_id = ?", (chapter_id,)).fetchall()
    conn.close()
    return [dict(row) for row in questions]

def get_all_questions_for_course(course_id, db_path):
    """Lấy TẤT CẢ câu hỏi của MỘT khóa học."""
    conn = get_db_connection(db_path)
    questions = conn.execute("""
        SELECT q.* FROM Questions q
        JOIN Chapters ch ON q.chapter_id = ch.chapter_id
        WHERE ch.course_id = ?
    """, (course_id,)).fetchall()
    conn.close()
    return [dict(row) for row in questions]

def get_question_by_id(question_id, db_path):
    """Lấy thông tin chi tiết của MỘT câu hỏi bằng ID."""
    conn = get_db_connection(db_path)
    question = conn.execute("SELECT * FROM Questions WHERE question_id = ?", (question_id,)).fetchone()
    conn.close()
    return question # Trả về Row object (hoặc None)

# --- Quản lý Sinh viên & Phân tích (Module 4) ---

def has_student_data(course_id, db_path):
    """Kiểm tra xem khóa học đã có dữ liệu SV làm bài chưa."""
    conn = get_db_connection(db_path)
    result = conn.execute("""
        SELECT 1
        FROM Student_Answers sa
        JOIN Questions q ON sa.question_id = q.question_id
        JOIN Chapters ch ON q.chapter_id = ch.chapter_id
        WHERE ch.course_id = ?
        LIMIT 1
    """, (course_id,)).fetchone()
    conn.close()
    return result is not None

def get_student_performance_df(course_id, db_path):
    """Lấy dữ liệu làm bài của SV để đưa vào DataFrame."""
    conn = get_db_connection(db_path)
    query = """
        SELECT
            sa.student_id,
            q.question_id,
            q.level,
            q.tested_keywords,
            sa.is_correct,
            sa.time_taken_seconds
        FROM Student_Answers sa
        JOIN Questions q ON sa.question_id = q.question_id
        JOIN Chapters ch ON q.chapter_id = ch.chapter_id
        WHERE ch.course_id = ?
    """
    df = pd.read_sql_query(query, conn, params=(course_id,))
    conn.close()
    return df

def add_student(student_id, db_path):
    """(Mô phỏng) Thêm SV."""
    conn = get_db_connection(db_path)
    conn.execute("INSERT OR IGNORE INTO Students (student_id) VALUES (?)", (student_id,))
    conn.commit()
    conn.close()

def add_student_answers_bulk(answers_data, db_path):
    """(Mô phỏng) Thêm dữ liệu làm bài."""
    conn = get_db_connection(db_path)
    conn.executemany("""
        INSERT INTO Student_Answers (student_id, question_id, is_correct, time_taken_seconds)
        VALUES (?, ?, ?, ?)
    """, answers_data)
    conn.commit()
    conn.close()

def get_questions_for_simulation(course_id, db_path):
    """(Mô phỏng) Lấy các câu hỏi để mô phỏng."""
    conn = get_db_connection(db_path)
    questions = conn.execute("""
        SELECT q.question_id, q.level
        FROM Questions q
        JOIN Chapters ch ON q.chapter_id = ch.chapter_id
        WHERE ch.course_id = ? AND q.question_type = 'multiple_choice'
    """, (course_id,)).fetchall()
    conn.close()
    return questions

def simulate_student_data(course_id, db_path, num_students=50):
    """(Tối ưu) Tự động tạo dữ liệu SV nếu chưa có."""
    
    questions = get_questions_for_simulation(course_id, db_path)
    if not questions:
        print("-> Mô phỏng thất bại: Không có câu hỏi trắc nghiệm nào trong khóa học.")
        return

    student_ids = [f"SV_{str(i).zfill(3)}" for i in range(1, num_students + 1)]
    answers_data = []

    for s_id in student_ids:
        add_student(s_id, db_path)
        
        # Mô phỏng năng lực (0.3=yếu, 0.8=giỏi)
        student_ability = random.uniform(0.3, 0.8) 
        
        for q in questions:
            q_id = q['question_id']
            q_level = q['level']
            
            # Phân bố xác suất làm đúng theo 4 mức độ nhận thức của Bloom
            if q_level == 'Nhận biết':
                prob_correct = student_ability + 0.25
            elif q_level == 'Thông hiểu':
                prob_correct = student_ability + 0.05
            elif q_level == 'Vận dụng':
                prob_correct = student_ability - 0.1
            else: # Vận dụng cao
                prob_correct = student_ability - 0.25
            
            # Giới hạn xác suất trong [0.1, 0.95]
            prob_correct = max(0.1, min(0.95, prob_correct))
            
            is_correct = random.random() < prob_correct
            time_taken = random.randint(15, 120)
            
            answers_data.append((s_id, q_id, is_correct, time_taken))

    add_student_answers_bulk(answers_data, db_path)
    print(f"-> Đã mô phỏng xong dữ liệu cho {num_students} SV.")


