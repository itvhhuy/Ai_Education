-- database_schema.sql
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'teacher')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT NOT NULL,
    created_by_user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES Users(user_id)
);

CREATE TABLE IF NOT EXISTS Chapters (
    chapter_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER,
    chapter_number INTEGER,
    title TEXT NOT NULL,
    part_name TEXT,
    subtopics TEXT,
    objectives TEXT,
    keywords TEXT,
    lecture_content TEXT,
    image_suggestion TEXT,
    video_search_queries TEXT,
    FOREIGN KEY (course_id) REFERENCES Courses(course_id)
);

CREATE TABLE IF NOT EXISTS Questions (
    question_id INTEGER PRIMARY KEY AUTOINCREMENT,
    chapter_id INTEGER,
    question_text TEXT NOT NULL,
    
    -- CẢI TIẾN: Thêm loại câu hỏi
    question_type TEXT NOT NULL DEFAULT 'multiple_choice' CHECK(question_type IN ('multiple_choice', 'essay')),
    
    level TEXT NOT NULL CHECK(level IN ('Nhận biết', 'Thông hiểu', 'Vận dụng', 'Vận dụng cao')),
    
    -- CẢI TIẾN: Cho phép NULL cho câu hỏi tự luận
    options TEXT, 
    correct_answer TEXT,
    explanation TEXT,
    
    tested_keywords TEXT,
    FOREIGN KEY (chapter_id) REFERENCES Chapters(chapter_id)
);

CREATE TABLE IF NOT EXISTS Students (
    student_id TEXT PRIMARY KEY,
    performance_group TEXT
);

CREATE TABLE IF NOT EXISTS Student_Answers (
    answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    question_id INTEGER,
    is_correct BOOLEAN,
    time_taken_seconds INTEGER,
    answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES Students(student_id),
    FOREIGN KEY (question_id) REFERENCES Questions(question_id)
);

CREATE TABLE IF NOT EXISTS Activity_Logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);

