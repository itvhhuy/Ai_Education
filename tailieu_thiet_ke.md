# TÀI LIỆU THIẾT KẾ KIẾN TRÚC & CƠ SỞ DỮ LIỆU HỆ THỐNG

Tài liệu này đặc tả chi tiết kiến trúc phần mềm, mô hình dữ liệu và luồng xử lý của **Hệ thống hỗ trợ giảng dạy tích hợp trí tuệ nhân tạo (AI)** phục vụ cho đề tài luận văn thạc sĩ.

---

## 1. Kiến trúc Tổng thể Hệ thống

Hệ thống được thiết kế theo mô hình **Kiến trúc Hướng dịch vụ (Modular Architecture)** kết hợp với mô hình **MVC (Model-View-Controller)** trên nền tảng Flask Web Framework:

```mermaid
graph TD
    User([Giáo viên / Học viên]) <--> WebUI[Giao diện Web - HTML/Tailwind/Chart.js]
    WebUI <--> AppController[Flask App.py - Bộ điều hướng chính]
    
    subgraph CoreModules [Các Module Lõi Xử lý]
        M1[Module 1: Syllabus Parser - python-docx]
        M2[Module 2: Content Generator - python-pptx]
        M3[Module 3: Question Generator - LLM Quiz]
        M4[Module 4: Student Analyzer - KMeans / Pandas]
    end
    
    AppController <--> CoreModules
    CoreModules <--> GeminiAPI[Google Generative AI SDK - Gemini 2.5/2.0]
    CoreModules <--> GoogleSearch[Google Custom Search API - Image Search]
    
    AppController <--> DBManager[database_manager.py]
    DBManager <--> SQLite[(SQLite CSDL - app_database.db)]
```

### Chi tiết các tầng kiến trúc:
1.  **Tầng Giao diện (Presentation Layer):**
    *   Sử dụng HTML5, CSS3 và **Tailwind CSS** làm nền tảng hiển thị.
    *   Tích hợp **Chart.js** để trực quan hóa động các kết quả phân tích số liệu học sinh.
    *   Sử dụng **SortableJS** để thực hiện tương tác kéo thả tái cấu trúc chương học trực quan.
2.  **Tầng Điều khiển (Application & Logic Layer):**
    *   **Flask Web Application** (`app.py`): Điều hướng các request, quản lý session người dùng và phân quyền truy cập.
    *   **Auth Manager** (`auth_manager.py`): Xử lý đăng ký, đăng nhập và mã hóa mật khẩu bằng thuật toán PBKDF2 của thư viện `werkzeug`.
3.  **Tầng Dịch vụ & Xử lý AI (AI & Core Module Layer):**
    *   **Module 1 (Syllabus Parser):** Đọc nội dung đề cương môn học dạng `.docx`, trích xuất các chương mục bằng `python-docx` và chuyển sang mô hình ngôn ngữ lớn (Gemini) để tự động hóa xác định mục tiêu học tập cùng từ khóa then chốt cho từng chương.
    *   **Module 2 (Content Generator):** Tạo slide thuyết trình bài giảng. Kết nối API Gemini để sinh văn bản giảng dạy chi tiết, sử dụng API Google Custom Search để tải hình ảnh minh họa liên quan và xuất thành file PowerPoint `.pptx` hoàn chỉnh nhờ `python-pptx`.
    *   **Module 3 (Question Generator):** Thiết lập sinh ngân hàng câu hỏi đánh giá theo hai cấp độ tư duy: **Nhận biết** và **Vận dụng**. Kiểm soát chặt chẽ khuôn mẫu định dạng JSON trả về từ AI để nạp trực tiếp vào CSDL.
    *   **Module 4 (Student Analyzer):** Thống kê kết quả thi thử của sinh viên. Sử dụng **K-Means Clustering** (thư viện `scikit-learn`) để phân cụm trình độ người học và áp dụng thuật toán **Knowledge Tracing** trên Pandas để phát hiện những mảng từ khóa kiến thức yếu của lớp học.
4.  **Tầng Lưu trữ (Data Layer):**
    *   Sử dụng cơ sở dữ liệu quan hệ **SQLite** để lưu trữ thông tin thực thể hệ thống.

---

## 2. Thiết kế Cơ sở Dữ liệu Chi tiết

Mô hình dữ liệu hệ thống bao gồm 7 bảng quan hệ chính được thiết kế đồng bộ trong file `database_schema.sql`:

```mermaid
erDiagram
    USERS ||--o{ COURSES : "creates"
    COURSES ||--o{ CHAPTERS : "contains"
    CHAPTERS ||--o{ QUESTIONS : "has"
    STUDENTS ||--o{ STUDENT_ANSWERS : "submits"
    QUESTIONS ||--o{ STUDENT_ANSWERS : "referenced_in"
    USERS ||--o{ ACTIVITY_LOGS : "triggers"
    
    USERS {
        int user_id PK
        string username
        string password_hash
        string role
        datetime created_at
    }
    COURSES {
        int course_id PK
        string course_name
        int created_by FK
        datetime created_at
    }
    CHAPTERS {
        int chapter_id PK
        int course_id FK
        int chapter_number
        string title
        text objectives
        text keywords
        text lecture_content
        datetime created_at
    }
    QUESTIONS {
        int question_id PK
        int chapter_id FK
        string question_type
        text question_text
        text options
        string correct_answer
        string level
        datetime created_at
    }
    STUDENTS {
        int student_id PK
        string student_name
        datetime created_at
    }
    STUDENT_ANSWERS {
        int answer_id PK
        int student_id FK
        int question_id FK
        string selected_answer
        int is_correct
        datetime submitted_at
    }
    ACTIVITY_LOGS {
        int log_id PK
        int user_id FK
        string action
        text details
        datetime timestamp
    }
```

### Đặc tả Chi tiết các Bảng

#### Bảng 1: USERS (Quản lý Tài khoản Giáo viên/Admin)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `user_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính tự tăng |
| `username` | TEXT | UNIQUE, NOT NULL | Tên tài khoản đăng nhập |
| `password_hash` | TEXT | NOT NULL | Mật khẩu băm bảo mật |
| `role` | TEXT | NOT NULL (teacher/admin) | Vai trò của tài khoản |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Thời gian khởi tạo tài khoản |

#### Bảng 2: COURSES (Thông tin môn học/khóa học)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `course_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính tự tăng |
| `course_name` | TEXT | NOT NULL | Tên khóa học (Ví dụ: Toán Cao Cấp) |
| `created_by` | INTEGER | FOREIGN KEY -> USERS(user_id) | ID giáo viên sở hữu |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Thời điểm tạo khóa học |

#### Bảng 3: CHAPTERS (Các chương học của đề cương)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `chapter_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính |
| `course_id` | INTEGER | FOREIGN KEY -> COURSES(course_id) ON DELETE CASCADE | Môn học chứa chương này |
| `chapter_number` | INTEGER | NOT NULL | Số thứ tự chương |
| `title` | TEXT | NOT NULL | Tên tiêu đề chương học |
| `objectives` | TEXT | | Mục tiêu học tập (AI gợi ý) |
| `keywords` | TEXT | | Danh sách từ khóa (AI gợi ý, ngăn bằng dấu phẩy) |
| `lecture_content` | TEXT | | Nội dung văn bản chi tiết bài giảng |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Ngày khởi tạo |

#### Bảng 4: QUESTIONS (Ngân hàng câu hỏi đánh giá)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `question_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính |
| `chapter_id` | INTEGER | FOREIGN KEY -> CHAPTERS(chapter_id) ON DELETE CASCADE | Chương học tương ứng |
| `question_type` | TEXT | NOT NULL (multiple_choice/essay) | Loại câu hỏi |
| `question_text` | TEXT | NOT NULL | Nội dung câu hỏi |
| `options` | TEXT | (Định dạng JSON) | 4 phương án lựa chọn A, B, C, D |
| `correct_answer` | TEXT | | Đáp án chính xác (A/B/C/D) |
| `level` | TEXT | NOT NULL (Nhận biết/Vận dụng) | Cấp độ tư duy |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Ngày tạo câu hỏi |

#### Bảng 5: STUDENTS (Thông tin học viên tham gia thi thử)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `student_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính |
| `student_name` | TEXT | NOT NULL | Tên hoặc mã học sinh |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Thời gian bắt đầu làm đề |

#### Bảng 6: STUDENT_ANSWERS (Kết quả lựa chọn bài làm của học sinh)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `answer_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính |
| `student_id` | INTEGER | FOREIGN KEY -> STUDENTS(student_id) | Học sinh thực hiện trả lời |
| `question_id` | INTEGER | FOREIGN KEY -> QUESTIONS(question_id) | Câu hỏi tương ứng |
| `selected_answer` | TEXT | NOT NULL | Phương án sinh viên đã chọn (A/B/C/D) |
| `is_correct` | INTEGER | NOT NULL (0 hoặc 1) | Điểm số (0 = Sai, 1 = Đúng) |
| `submitted_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Thời gian nộp bài làm |

#### Bảng 7: ACTIVITY_LOGS (Nhật ký thao tác hệ thống)
| Tên Trường | Kiểu Dữ Liệu | Ràng buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `log_id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Khóa chính tự tăng |
| `user_id` | INTEGER | FOREIGN KEY -> USERS(user_id) | ID tài khoản thực hiện |
| `action` | TEXT | NOT NULL | Thao tác (Ví dụ: "Tạo PowerPoint", "Thêm câu hỏi") |
| `details` | TEXT | | Chi tiết thao tác |
| `timestamp` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Thời điểm ghi nhận log |

---

## 3. Luồng Xử lý và Handoff Dữ liệu

### Luồng Tự động hóa Soạn bài giảng & Thiết kế Slide
1.  Người dùng tải lên file đề cương (.docx).
2.  `module_1` phân tích cấu trúc, gửi từng chương sang Gemini API kèm prompt quy chuẩn để trích xuất mục tiêu giảng dạy (`objectives`) và các từ khóa (`keywords`). Lưu thông tin vào bảng `CHAPTERS`.
3.  Giáo viên soát xét lại các chương học tại giao diện kéo thả trực quan (sắp xếp lại thứ tự chương học, xóa hoặc chỉnh sửa thông tin chương học).
4.  Khi bấm "Tạo Nội dung (M2)", hệ thống kích hoạt `module_2` sử dụng AI để tạo văn bản giảng dạy chi tiết dựa trên mục tiêu & từ khóa, lưu trữ vào cột `lecture_content` của bảng `CHAPTERS`.
5.  Khi chọn "Tạo PowerPoint", hệ thống phân tích nội dung giảng dạy để đề xuất tiêu đề các slide, tạo các truy vấn tìm kiếm ảnh tự động, lấy ảnh qua Custom Search API và dùng `python-pptx` để chèn tiêu đề, nội dung, hình ảnh vào file `.pptx` theo mẫu quy định.
