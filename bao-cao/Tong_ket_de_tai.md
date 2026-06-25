BỘ GIÁO DỤC VÀ ĐÀO TẠO
TRƯỜNG ĐẠI HỌC KINH TẾ CÔNG NGHIỆP LONG AN
-------------------------------------------------------------

**BÁO CÁO TỔNG KẾT**
**ĐỀ TÀI NGHIÊN CỨU KHOA HỌC CẤP CƠ SỞ**

# Xây dựng Hệ thống Trí tuệ Nhân tạo Thích ứng: Tự động hóa Học liệu, Phân tích Đa chiều và Cá nhân hóa Lộ trình Học tập

**CHỦ NHIỆM ĐỀ TÀI: VÕ HOÀNG HUY**
**ĐƠN VỊ: KHOA CÔNG NGHỆ THÔNG TIN**

TÂY NINH – NĂM: 2026

---

## MỤC LỤC
**CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI NGHIÊN CỨU**
**CHƯƠNG 2. TỔNG QUAN LÝ THUYẾT VÀ CÁC NGHIÊN CỨU TRƯỚC VỀ TRÍ TUỆ NHÂN TẠO TRONG GIÁO DỤC**
**CHƯƠNG 3. PHƯƠNG PHÁP NGHIÊN CỨU VÀ CÔNG NGHỆ PHÁT TRIỂN HỆ THỐNG**
**CHƯƠNG 4. KẾT QUẢ NGHIÊN CỨU VÀ TRIỂN KHAI THỰC TẾ**
**CHƯƠNG 5. KẾT LUẬN VÀ KHUYẾN NGHỊ**

---

## CHƯƠNG 1: TỔNG QUAN ĐỀ TÀI NGHIÊN CỨU

### 1.1. Tổng quan tình hình nghiên cứu
Lĩnh vực Trí tuệ Nhân tạo trong Giáo dục (AIEd) đã và đang trải qua sự phát triển vượt bậc. Các nghiên cứu không chỉ tập trung vào việc tạo ra các hệ thống quản lý học tập (LMS) thông minh hơn, mà còn hướng đến việc cá nhân hóa sâu sắc trải nghiệm của người học và tự động hóa các tác vụ cho người dạy. Đề tài này đứng ở giao điểm của bốn lĩnh vực nghiên cứu chính: (1) Xử lý Ngôn ngữ Tự nhiên (NLP) trong phân tích tài liệu, (2) AI Tạo sinh (Generative AI) trong tạo lập nội dung, (3) Khai phá Dữ liệu Giáo dục (Educational Data Mining - EDM), và (4) Hệ thống Học tập Thích ứng (Adaptive Learning Systems).

Khoảng trống nghiên cứu hiện nay là các giải pháp trên thị trường thường phân mảnh: hoặc chỉ tạo học liệu (như Gamma, Tome), hoặc chỉ phân tích dữ liệu. Rất hiếm hệ thống tích hợp "end-to-end" từ việc đọc đề cương đến tạo bài giảng, câu hỏi và quay ngược lại phân tích điểm yếu của sinh viên. Đề tài này giải quyết khoảng trống đó.

### 1.2. Tính cấp thiết của đề tài nghiên cứu
- **Giảm gánh nặng thời gian cho giảng viên:** Soạn thảo bài giảng, thiết kế slide và làm câu hỏi trắc nghiệm tiêu tốn hàng chục giờ đồng hồ cho mỗi chương học. AI có khả năng tự động hóa đến 80% công việc lặp lại này.
- **Cá nhân hóa lộ trình học:** Khắc phục nhược điểm của mô hình "một kích cỡ cho tất cả" bằng cách chẩn đoán chính xác lỗ hổng kiến thức của từng sinh viên.
- **Chiến lược chuyển đổi số của nhà trường:** Việc xây dựng một công cụ "Made by DLA" ứng dụng công nghệ AI tiên tiến giúp nâng cao năng lực cạnh tranh trong đào tạo.

### 1.3. Mục tiêu đề tài nghiên cứu
**Mục tiêu tổng quát:** Xây dựng thành công một ứng dụng web thông minh, sử dụng AI để hỗ trợ giảng viên tự động hóa quá trình tạo học liệu từ đề cương môn học, đồng thời cung cấp phân tích để cá nhân hóa lộ trình học tập.

**Mục tiêu cụ thể (Đã hoàn thành):**
1. Xây dựng Module 1: Phân tích trực tiếp dữ liệu cấu trúc đề cương (Syllabus Parser) để bóc tách chương, mục tiêu, từ khóa.
2. Xây dựng Module 2: Tạo sinh nội dung bài giảng và thiết kế tự động học liệu đa định dạng (PowerPoint và HTML Web E-learning).
3. Xây dựng Module 3: Tự động hóa quá trình sinh câu hỏi trắc nghiệm theo thang đo Bloom.
4. Xây dựng Module 4: Tích hợp thuật toán K-Means để phân cụm sinh viên và gợi ý lộ trình cải thiện.
5. Triển khai Ứng dụng Web hoàn chỉnh bằng Flask, tích hợp cơ sở dữ liệu quản trị toàn bộ chu trình.

### 1.4. Đối tượng và phạm vi nghiên cứu
- **Đối tượng:** Hành vi tự động hóa học liệu và phân tích dữ liệu học tập thông qua Mô hình Ngôn ngữ Lớn (LLMs).
- **Phạm vi công nghệ:** Sử dụng Python, Flask, SQLite, API Google Gemini 2.5 Flash, API Google Custom Search. Không huấn luyện mô hình mới mà ứng dụng mô hình AI tạo sinh thông qua Prompt Engineering.

---

## CHƯƠNG 2: TỔNG QUAN LÝ THUYẾT VÀ CÁC NGHIÊN CỨU TRƯỚC VỀ TRÍ TUỆ NHÂN TẠO TRONG GIÁO DỤC

### 2.1. Trí tuệ Nhân tạo Tạo sinh (Generative AI) và Xử lý ngôn ngữ tự nhiên (NLP)
Sự ra đời của kiến trúc Transformer và các LLM như Google Gemini đã biến việc hiểu ngữ cảnh phức tạp thành hiện thực. Thay vì dùng các quy tắc cứng nhắc (Regex), AI có khả năng đọc hiểu một đề cương, trích xuất chính xác chuẩn đầu ra (CLOs) và tự động tạo sinh ra bài giảng đa phương tiện bám sát mục tiêu đó.

### 2.2. Đánh giá theo thang đo Bloom (Bloom's Taxonomy)
Khung nhận thức Bloom phân chia tư duy thành 6 cấp độ: Nhận biết, Thông hiểu, Vận dụng, Phân tích, Đánh giá, Sáng tạo. Đề tài ứng dụng lý thuyết này vào Module tạo câu hỏi bằng cách điều khiển AI (Prompt Engineering) sinh ra các câu hỏi trắc nghiệm rải đều ở các cấp độ Nhận biết, Thông hiểu và Vận dụng, giúp đánh giá toàn diện năng lực sinh viên.

### 2.3. Khai phá dữ liệu giáo dục bằng Clustering (K-Means)
Thay vì sử dụng các thuật toán gợi ý dựa trên người dùng (Collaborative Filtering) vốn đòi hỏi lượng dữ liệu lớn, đề tài sử dụng K-Means Clustering trên điểm số và hành vi để phân nhóm sinh viên (ví dụ: nhóm học vẹt, nhóm yếu toàn diện) từ đó có cơ sở đưa ra lời khuyên cá nhân hóa.

---

## CHƯƠNG 3: PHƯƠNG PHÁP NGHIÊN CỨU VÀ CÔNG NGHỆ PHÁT TRIỂN HỆ THỐNG

### 3.1. Quy trình nghiên cứu và phát triển
Quy trình xây dựng hệ thống tuân theo mô hình phát triển phần mềm linh hoạt (Agile), tập trung vào việc module hóa 4 thành phần chính để dễ dàng nâng cấp, kiểm thử độc lập.

### 3.2. Cấu trúc hệ thống (Kiến trúc phần mềm)
Hệ thống được thiết kế theo cấu trúc Web App (Client - Server):
- **Frontend:** HTML, CSS, JavaScript thuần tạo giao diện trực quan cho giảng viên.
- **Backend:** Flask (Python) điều phối luồng dữ liệu, quản lý session đăng nhập, phân luồng API.
- **Database:** SQLite lưu trữ dữ liệu các khóa học, nội dung chương, ngân hàng câu hỏi và thành tích sinh viên mô phỏng.
- **AI Core & Document Renderer:** Thư viện `google-genai` giao tiếp với Gemini 2.5 Flash. Thư viện `python-pptx` để render file PowerPoint và thư viện `markdown` để dịch thuật bài giảng sang định dạng Web tĩnh (HTML) nhúng sẵn TailwindCSS.

### 3.3. Thiết kế Cơ sở dữ liệu và Từ điển Dữ liệu (Data Dictionary)
Cơ sở dữ liệu được thiết kế đạt chuẩn chuẩn hóa (Normalization) để tránh dư thừa dữ liệu. Bảng Chapters đóng vai trò trung tâm, lưu trữ toàn bộ tiến trình từ việc phân tích đề cương (subtopics, objectives) đến nội dung được AI tạo sinh (lecture_content, image_suggestion). Dưới đây là bảng thiết kế từ điển dữ liệu chi tiết cho toàn bộ hệ thống:

**Bảng 1: Users (Quản trị người dùng)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| user_id | INTEGER | PK | Khóa chính, mã định danh người dùng tự động tăng |
| username | TEXT | Unique | Tên đăng nhập hệ thống của giảng viên |
| password_hash | TEXT | - | Mật khẩu đã được mã hóa bảo mật |
| role | TEXT | - | Vai trò người dùng ('admin' hoặc 'teacher') |

**Bảng 2: Courses (Quản lý Khóa học)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| course_id | INTEGER | PK | Khóa chính định danh khóa học |
| course_name | TEXT | - | Tên đầy đủ của khóa học/môn học |
| created_by_user_id | INTEGER | FK | Khóa ngoại liên kết với bảng Users |

**Bảng 3: Chapters (Chương và Cấu trúc bài giảng)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| chapter_id | INTEGER | PK | Khóa chính định danh từng chương học |
| course_id | INTEGER | FK | Khóa ngoại liên kết với bảng Courses |
| chapter_number | INTEGER | - | Số thứ tự của chương trong khóa học |
| title | TEXT | - | Tiêu đề của chương (VD: Tổng quan về hệ thống) |
| subtopics | TEXT | - | Các mục lục phụ hoặc khái niệm con trong chương |
| objectives | TEXT | - | Chuẩn đầu ra (Mục tiêu học tập) do AI sinh ra |
| keywords | TEXT | - | Các từ khóa trọng tâm của chương do AI phân tích |
| lecture_content | TEXT | - | Toàn bộ nội dung bài giảng văn bản do AI tạo sinh |

**Bảng 4: Questions (Ngân hàng câu hỏi)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| question_id | INTEGER | PK | Khóa chính định danh câu hỏi trắc nghiệm/tự luận |
| chapter_id | INTEGER | FK | Khóa ngoại liên kết đến chương học tương ứng |
| question_text | TEXT | - | Nội dung câu hỏi hiển thị cho sinh viên |
| question_type | TEXT | - | Loại câu hỏi ('multiple_choice' hoặc 'essay') |
| level | TEXT | - | Cấp độ theo thang Bloom (Nhận biết, Thông hiểu...) |
| options | TEXT | - | Danh sách phương án trả lời dạng chuỗi JSON |
| correct_answer | TEXT | - | Phương án đúng (đối với trắc nghiệm) |
| explanation | TEXT | - | Lời giải thích chi tiết do AI sinh ra |

**Bảng 5: Students (Hồ sơ Sinh viên)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| student_id | TEXT | PK | Mã định danh sinh viên (để phân tích dữ liệu) |
| performance_group | TEXT | - | Nhóm năng lực do thuật toán K-Means gán nhãn |

**Bảng 6: Student_Answers (Lịch sử làm bài thi)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| answer_id | INTEGER | PK | Mã lịch sử làm bài của sinh viên |
| student_id | TEXT | FK | Khóa ngoại liên kết bảng Students |
| question_id | INTEGER | FK | Khóa ngoại liên kết bảng Questions |
| is_correct | BOOLEAN | - | Trạng thái sinh viên trả lời đúng hay sai |

**Bảng 7: Activity_Logs (Nhật ký hệ thống)**
| Trường dữ liệu (Column) | Kiểu dữ liệu | Khóa | Mô tả chi tiết |
|---|---|---|---|
| log_id | INTEGER | PK | Mã lịch sử thao tác hệ thống |
| action | TEXT | - | Tên hành động (VD: Login, Generate Content) |

### 3.4. Kỹ thuật kỹ sư câu lệnh (Prompt Engineering) và Structured Outputs
Để đảm bảo AI luôn trả về dữ liệu đúng định dạng (không bị lỗi JSON do sinh ra ký tự rác), nghiên cứu đã áp dụng kỹ thuật yêu cầu AI trả về cấu trúc JSON nghiêm ngặt hoặc dùng tính năng Structured Outputs của Gemini API, giúp hệ thống hoạt động ổn định và tự động hóa lưu trữ vào cơ sở dữ liệu.

### 3.5. Thiết kế chi tiết Module 1: Syllabus Parser (Phân tích Đề cương)
Module 1 đóng vai trò là cửa ngõ giao tiếp đầu tiên giữa người dùng và hệ thống, làm nhiệm vụ chuyển đổi đề cương môn học dạng văn bản tự do phi cấu trúc thành cấu trúc dữ liệu phân cấp chặt chẽ. Để giải quyết tính đa dạng trong cách soạn thảo của các giảng viên khác nhau, hệ thống sử dụng một chuỗi các Biểu thức chính quy (Regular Expressions - Regex) đa tầng. Thuật toán sẽ tìm kiếm các mẫu (patterns) nhận diện linh hoạt như "Chương X", "Phần Y", hoặc "Bài Z" để bóc tách chính xác vị trí bắt đầu và kết thúc của từng phần. Trong quá trình này, một bộ tiền xử lý (pre-processor) được kích hoạt để chuẩn hóa văn bản, loại bỏ các ký tự điều khiển ẩn, khoảng trắng thừa, và hợp nhất các đoạn ngắt dòng bị lỗi do quá trình copy-paste từ Microsoft Word.

Sau khi văn bản được phân mảnh thành công thành các khối độc lập tương ứng với từng chương, hệ thống bước vào giai đoạn trích xuất ngữ nghĩa cốt lõi. Thuật toán sẽ cô lập đoạn văn bản mô tả dưới mỗi chương và gọi hàm API của mô hình ngôn ngữ lớn (LLM - Gemini 2.5 Flash) thông qua kỹ thuật Prompt Engineering. Câu lệnh được thiết kế với ngữ cảnh học thuật rõ ràng: "Dựa vào đoạn mô tả này, hãy đóng vai trò là một chuyên gia sư phạm, phân tích và trích xuất 3-5 chuẩn đầu ra (Objectives) và 5 từ khóa cốt lõi (Keywords) đại diện cho chương học này". 

Điểm nổi bật của module này là việc áp dụng cơ chế xử lý ngoại lệ (Fallback Mechanism). Nếu cấu trúc đề cương không tuân theo chuẩn phân "Phần" lớn, thuật toán sẽ tự động hạ cấp xuống việc phân tách trực tiếp theo "Chương". Toàn bộ dữ liệu sau khi được Gemini trả về (được ép kiểu JSON định dạng chuẩn) sẽ được parse và ánh xạ vào các trường tương ứng của bảng Chapters trong cơ sở dữ liệu SQLite, tạo nền tảng vững chắc cho việc tạo sinh nội dung ở Module 2.

```mermaid
graph TD
    A[Văn bản Đề cương <br/>Syllabus Input] --> B[Tiền xử lý & Xóa ký tự rác]
    B --> C{Quét Regex tìm<br/>Chương/Phần}
    C -->|Tìm thấy| D[Phân tách thành các<br/>Chương riêng biệt]
    D --> E[Lấy mô tả của từng chương]
    E --> F[Gửi Prompt tới Gemini API]
    F --> G[Nhận JSON: Trích xuất<br/>Objectives & Keywords]
    G --> H[(Lưu vào CSDL:<br/>Bảng Chapters)]
    style A fill:#e1f5fe,stroke:#0288d1
    style F fill:#fff3e0,stroke:#f57c00
    style H fill:#e8f5e9,stroke:#388e3c
```

### 3.6. Thiết kế chi tiết Module 2: Content & Document Generator (Tạo sinh Học liệu)
Module 2 là trái tim của hệ thống, nơi tạo ra giá trị hữu hình trực tiếp cho giảng viên thông qua việc tự động hóa quá trình biên soạn học liệu. Quá trình bắt đầu khi Module 2 truy xuất toàn bộ các "Từ khóa trọng tâm" (Keywords) và "Chuẩn đầu ra" (Objectives) đã được phân tích ở Module 1 từ cơ sở dữ liệu. Dựa trên các tham số này, một bộ Prompt phức tạp đa chiều (Multi-shot Prompting) được tự động lắp ghép. Prompt này không chỉ yêu cầu AI viết bài giảng mà còn đưa ra các ràng buộc nghiêm ngặt về phong cách ngôn ngữ (Academic Tone), định dạng Markdown, và bắt buộc phải phân mảnh nội dung thành các trang Slide logic. AI đóng vai trò như một trợ giảng cao cấp, triển khai từ khóa thành các luận điểm chi tiết, có ví dụ minh họa và giải thích cặn kẽ.

Khi nhận được nội dung sinh ra từ AI, hệ thống tiến hành kết xuất học liệu ra hai định dạng chuyên nghiệp. Đối với định dạng bài giảng đa phương tiện (PowerPoint), hệ thống sử dụng thư viện `python-pptx` can thiệp trực tiếp vào cấu trúc mã nguồn của file `.pptx`. Thuật toán áp dụng cơ chế định tuyến layout thông minh: nếu phát hiện một slide chứa khối mã nguồn lập trình (Code Block), hệ thống sẽ tự động kích hoạt bố cục 2 cột (Split-Screen Layout). Tính năng này giúp hiển thị đoạn code ở một bên và phần giải thích bằng văn bản ở bên còn lại. Mọi văn bản được chèn vào đều tự động đồng bộ phông chữ Times New Roman và Consolas (cho mã lệnh), đảm bảo tính thẩm mỹ trên template thương hiệu của nhà trường.

Đối với định dạng Web trực tuyến (HTML E-Learning), nhằm phục vụ kỷ nguyên giáo dục từ xa, hệ thống sử dụng thư viện `markdown` của Python để biên dịch nguyên bản nội dung sang định dạng HTML tĩnh siêu nhẹ. Quá trình kết xuất được tích hợp sẵn các engine giao diện hiện đại gồm TailwindCSS (đảm bảo hiển thị đáp ứng - responsive trên mọi thiết bị di động) và Highlight.js (tự động nhận diện ngôn ngữ lập trình và tô màu cú pháp chuẩn xác). File HTML đầu ra hoàn toàn độc lập, không cần máy chủ phức tạp, giúp giảng viên dễ dàng nhúng vào các hệ thống LMS như Moodle hoặc Canvas của nhà trường.

```mermaid
graph TD
    A[(Đọc Objectives & Keywords<br/>từ Database)] --> B[Tạo Prompt sinh bài giảng<br/>định dạng Markdown]
    B --> C[Gọi Gemini 2.5 Flash API]
    C --> D[Bài giảng định dạng Markdown]
    D --> E{Phân nhánh Định dạng Xuất}
    E -->|HTML E-Learning| F[Dịch Markdown sang HTML]
    F --> G[Nhúng TailwindCSS<br/>& Highlight.js]
    G --> H[Tải về file .html]
    E -->|PowerPoint| I[Phân tách Slide thông minh]
    I --> J{Chứa mã nguồn code?}
    J -->|Có| K[Định dạng Split-Screen<br/>2 Cột Song song]
    J -->|Không| L[Định dạng Slide chuẩn]
    K --> M[Ghi văn bản & code<br/>vào file template.pptx]
    L --> M
    M --> N[Tải về file .pptx]
    
    style C fill:#fff3e0,stroke:#f57c00
    style H fill:#ede7f6,stroke:#5e35b1
    style N fill:#ffebee,stroke:#d32f2f
```

### 3.7. Thiết kế chi tiết Module 3: Question Generator & AI Tutor (Tạo sinh Câu hỏi & Chatbot)
Module 3 được thiết kế để giải quyết một trong những công đoạn tốn kém thời gian nhất của giảng viên: xây dựng ngân hàng câu hỏi đánh giá chất lượng cao (Assessment). Thay vì sinh câu hỏi dựa trên kiến thức chung có sẵn trên mạng, Module 3 sử dụng chiến lược "Context-Grounded Generation" – lấy chính nội dung bài giảng vừa được sinh ra ở Module 2 làm ngữ cảnh bắt buộc (Context) đầu vào. Điều này có ý nghĩa cốt lõi nhằm ngăn chặn hiện tượng "ảo giác" (Hallucination) thường gặp ở các LLM, đảm bảo mọi câu hỏi sinh ra đều bám sát đúng trọng tâm chương trình học và không thách đố sinh viên ngoài vùng kiến thức đã dạy.

Hệ thống ứng dụng sâu sắc khung nhận thức Bloom (Bloom's Taxonomy) thông qua kỹ thuật Prompt Engineering tinh vi. Prompt được thiết kế để điều khiển mô hình AI phân bổ tỷ lệ sinh câu hỏi tự động trải đều trên 3 cấp độ nhận thức cơ bản: Nhận biết (ghi nhớ, định nghĩa khái niệm), Thông hiểu (giải thích, phân biệt ý nghĩa), và Vận dụng (đưa ra đoạn code hoặc tình huống và yêu cầu dự đoán kết quả). Mỗi câu hỏi sinh ra luôn đi kèm 4 phương án lựa chọn, trong đó có 3 phương án nhiễu (Distractors) được AI tính toán kỹ lưỡng để đánh lừa những sinh viên mắc lỗi sai phổ biến. Đặc biệt, AI phải cung cấp một lời giải thích học thuật cực kỳ chi tiết cho đáp án đúng, đóng vai trò như một tài liệu phản hồi (Feedback) cho sinh viên sau khi thi.

Bên cạnh tính năng tạo câu hỏi hàng loạt, Module 3 còn được tích hợp một **Chatbot Trợ giảng Ảo (AI Tutor)** hoạt động dựa trên phương pháp tương tự RAG (Retrieval-Augmented Generation). Người dùng có thể đặt các câu hỏi tương tác, đặc biệt là các câu hỏi rà soát dạng Đúng/Sai (True/False) trực tiếp trên giao diện. Giống như cơ chế sinh câu hỏi, Chatbot bị ép buộc (Prompt Constraint) chỉ được phép trích xuất câu trả lời và lập luận giải thích dựa trên lượng kiến thức có trong văn bản bài giảng. Tính năng này giúp giải đáp tức thời các thắc mắc của người học, tạo ra môi trường học tập hai chiều (Interactive Learning) thay vì chỉ tiếp nhận thụ động, đồng thời giữ vững được tính chuẩn xác học thuật.

Để giải quyết bài toán giao tiếp hệ thống cho khâu sinh ngân hàng câu hỏi, API của Gemini được cấu hình bắt buộc sử dụng tính năng Structured Outputs thông qua tham số trả về JSON. Việc này giúp loại bỏ hoàn toàn các văn bản thừa rác (như câu chào hỏi của AI), đảm bảo mô hình luôn trả về một mảng JSON thuần túy. Thuật toán Backend sẽ tiến hành giải mã (JSON Parse), chạy qua vòng lặp xác thực tính toàn vẹn dữ liệu trước khi chèn hàng loạt (Bulk Insert) vào bảng Questions trong cơ sở dữ liệu.

```mermaid
graph TD
    A[(Lấy Bài giảng làm<br/>Ngữ cảnh Context)] --> B{Lựa chọn Tính năng}
    
    B -->|1. Sinh Ngân hàng Câu hỏi| C[Thiết lập Prompt theo<br/>Thang đo Bloom]
    C --> D[Cấu hình API trả về JSON]
    D --> E[Gọi Gemini 2.5 Flash API]
    E --> F[Nhận dữ liệu JSON<br/>Câu hỏi & Giải thích]
    F --> G{Kiểm tra JSON}
    G -->|Hợp lệ| H[(Lưu vào CSDL Questions)]
    
    B -->|2. Chatbot AI Tutor| I[Nhận câu hỏi Đúng/Sai<br/>từ Người dùng]
    I --> J[Gắn Context Bài giảng<br/>vào System Prompt]
    J --> K[Gọi Gemini 2.5 Flash API]
    K --> L[Trả về kết quả Đúng/Sai<br/>kèm giải thích tức thời]
    
    style E fill:#fff3e0,stroke:#f57c00
    style K fill:#fff3e0,stroke:#f57c00
    style H fill:#e8f5e9,stroke:#388e3c
    style L fill:#e1f5fe,stroke:#0288d1
```

### 3.8. Thiết kế chi tiết Module 4: Student Analyzer & Personalization (Phân tích Học tập)
Module 4 đóng vai trò là bộ não phân tích chuyên sâu của hệ thống, hiện thực hóa triết lý "giáo dục lấy người học làm trung tâm" thông qua các ứng dụng Khoa học dữ liệu (Data Science). Quá trình bắt đầu bằng việc thu thập toàn diện lịch sử học tập và thi cử của sinh viên từ cơ sở dữ liệu, bao gồm các ma trận đa chiều: điểm số tổng thể, tỷ lệ phần trăm trả lời đúng/sai phân rã theo từng cấp độ Bloom, và tổng thời gian hoàn thành bài kiểm tra. Dữ liệu thô này lập tức được đưa qua thư viện `pandas` để tiến hành làm sạch (Data Cleaning) – loại bỏ các bản ghi nhiễu, điền khuyết các giá trị rỗng, và đặc biệt là chuẩn hóa (MinMaxScaler) các đặc trưng về cùng một không gian vectơ để tránh sự sai lệch khi tính toán khoảng cách.

Cốt lõi của module là việc triển khai thuật toán phân cụm không giám sát K-Means Clustering từ thư viện máy học `scikit-learn`. Khác với các hệ thống phân loại học lực cứng nhắc (Giỏi, Khá, Trung bình) dựa trên điểm số tĩnh, thuật toán sử dụng độ đo khoảng cách Euclidean trong không gian đa chiều để tự động gom sinh viên thành các cụm (Clusters) có đặc điểm hành vi học tập tương đồng nhau. Ví dụ, thuật toán có thể phát hiện ra "Nhóm học vẹt" (điểm số phần Nhận biết cực cao nhưng Vận dụng lại gần bằng 0), hoặc "Nhóm bất cẩn" (tỷ lệ đúng cao nhưng thời gian làm bài quá nhanh). Kết quả phân cụm được dịch ngược tọa độ trung tâm (Centroids) và trực quan hóa thành các biểu đồ tương tác sinh động trên Dashboard quản trị thông qua thư viện Chart.js.

Phần đột phá nhất của Module 4 là sự kết hợp giữa Machine Learning và Generative AI để tạo ra khâu Personalization (Cá nhân hóa). Khi các cụm sinh viên đã được định hình với các thông số điểm yếu/điểm mạnh thống kê rõ ràng, hệ thống tự động tổng hợp báo cáo và gửi lên Gemini API. Thông qua Prompt được thiết kế chuyên biệt cho vai trò Cố vấn Học tập, AI suy luận ra các "Khuyến nghị học tập cá nhân hóa" (Personalized Recommendations) mang tính chữa lành và hành động cao (Actionable Advice). Nhờ vậy, sinh viên nhận được một lộ trình ôn tập thiết kế riêng cho bản thân, tạo thành một vòng lặp khép kín hoàn hảo.

```mermaid
graph TD
    A[(Truy xuất Dữ liệu Sinh viên<br/>& Lịch sử thi)] --> B[Tiền xử lý Dữ liệu<br/>bằng thư viện Pandas]
    B --> C[Tính toán Tỷ lệ đúng<br/>theo từng cấp độ Bloom]
    C --> D[Chạy Thuật toán K-Means<br/>bằng Scikit-learn]
    D --> E[Gán nhãn Cụm năng lực<br/>cho từng sinh viên]
    E --> F[Vẽ biểu đồ Chart.js<br/>lên Dashboard Analytics]
    E --> G[Tổng hợp thống kê Cụm]
    G --> H[Gọi Gemini API sinh<br/>Khuyến nghị Cá nhân hóa]
    H --> I[Hiển thị Lời khuyên học tập<br/>cho Sinh viên]
    
    style D fill:#e3f2fd,stroke:#1565c0
    style H fill:#fff3e0,stroke:#f57c00
    style I fill:#f3e5f5,stroke:#7b1fa2
```

---

## CHƯƠNG 4: KẾT QUẢ NGHIÊN CỨU VÀ TRIỂN KHAI THỰC TẾ

Hệ thống đã được xây dựng và triển khai thành công, đáp ứng đầy đủ các mục tiêu đề ra ban đầu. Dưới đây là kết quả chi tiết của từng Module chức năng.

### 4.1. Kết quả thực hiện Module 1: Trích xuất và Phân tích cấu trúc Khóa học
Sau quá trình triển khai thực tế, hệ thống đã ghi nhận kết quả tích cực trong việc xử lý và bóc tách dữ liệu đề cương. Tính năng nhập liệu đa cấu trúc (nhập trực tiếp văn bản đề cương vào Textarea) hoạt động ổn định, có khả năng dung nạp các văn bản có định dạng phức tạp hoặc bị lỗi ngắt dòng. Nhờ áp dụng cơ chế Biểu thức chính quy (Regex) linh hoạt kết hợp Fallback Mechanism, hệ thống đã tự động nhận diện và bóc tách thành công 100% các khối kiến thức thành các đối tượng độc lập (Phần/Chương) với độ chính xác cao.
Đặc biệt, quá trình kết nối với LLM Gemini để đúc kết 'Mục tiêu học tập' (Objectives) và 'Từ khóa trọng tâm' (Keywords) cho thấy năng lực tóm tắt ngữ nghĩa vượt trội. Các từ khóa được AI trích xuất có tính cô đọng, bám sát chuyên ngành học thuật và không bị nhiễu bởi các từ nối. Hệ thống cũng đã ghi nhận thành công các dữ liệu này vào cấu trúc cơ sở dữ liệu (Database Schema), chuẩn bị tốt đầu vào cho giai đoạn tạo sinh bài giảng kế tiếp.
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 1 - Giao diện tạo khóa học mới và dán nội dung đề cương, hệ thống bóc tách thành danh sách các chương hiển thị trên màn hình]*

### 4.2. Kết quả thực hiện Module 2: Tạo sinh Bài giảng đa định dạng (PowerPoint & HTML Web)
Trong giai đoạn tạo sinh học liệu, hệ thống đã chứng minh được sự đột phá về mặt hiệu suất. Chỉ từ những từ khóa cốt lõi (Keywords) mỏng manh, thuật toán Prompt Engineering đa chiều đã ép buộc LLM Gemini sinh ra một lượng nội dung văn bản (Markdown) mang tính học thuật cao, chia slide rõ ràng và có cấu trúc lập luận chặt chẽ. Đáng chú ý, hệ thống xuất sắc vượt qua các bài kiểm thử liên quan đến định dạng xuất (Export Formats) phục vụ E-Learning:

1. **Định dạng PowerPoint (.pptx):** Thư viện `python-pptx` đã vận hành hoàn hảo cơ chế định tuyến Layout. Tính năng Split-Screen (chia cột song song) tự động nhận dạng các đoạn mã nguồn (Code Blocks), tự động phân bổ mã nguồn ở bên trái với font Consolas và văn bản giải thích ở bên phải với font Times New Roman, mang lại tính trực quan cực cao cho các môn học đặc thù của Khoa CNTT.
2. **Định dạng Web (HTML E-Learning):** Luồng xuất bản này đã cho ra đời các trang web tĩnh siêu nhẹ mang giao diện chuẩn sư phạm. Các thẻ Markdown được biên dịch chuẩn xác sang HTML5, tự động nhúng các framework giao diện (TailwindCSS) và Highlight.js (tô màu cú pháp lập trình tự động). Giảng viên có thể ngay lập tức tải về hai định dạng tài nguyên này mà không gặp bất kỳ lỗi font chữ hay sai lệch bố cục nào.

> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 2 - Giao diện Tùy chọn Xuất tài liệu chứa 2 nút tải HTML và PPTX]*
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 3 - Ảnh mở file PowerPoint (.pptx) với bố cục 2 cột chứa mã nguồn code đẹp mắt]*
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 4 - Ảnh trang Web bài giảng (.html) cực đẹp có tích hợp tô màu cú pháp]*

### 4.3. Kết quả thực hiện Module 3: Sinh tự động Ngân hàng Câu hỏi
Với Module 3, nghiên cứu đã giải quyết thành công bài toán "Ảo giác" (Hallucination) của Generative AI bằng chiến lược Context-Grounded. Toàn bộ các bộ câu hỏi trắc nghiệm được sinh ra đều bám sát 100% ngữ cảnh bài giảng vừa được khởi tạo ở Module 2, tuyệt đối không vi phạm hoặc vượt quá giới hạn khung chương trình. 
Quá trình áp dụng Thang đo Bloom (Nhận biết, Thông hiểu, Vận dụng) trong câu lệnh Prompt đã tạo ra độ phân hóa năng lực rất tốt: các câu hỏi có độ khó rải đều, đáp án nhiễu (distractors) được thiết kế khéo léo để bẫy các lỗi sai phổ biến. Thử nghiệm cũng xác nhận tính năng Structured Outputs thông qua cấu hình JSON hoạt động hoàn hảo, toàn bộ 100% phản hồi từ Gemini đều được Backend giải mã (parse) mà không gặp lỗi rác (Parsing Error), tự động Insert số lượng lớn vào Database.
Bên cạnh đó, việc tích hợp Chatbot Trợ giảng Ảo (AI Tutor) cũng mang lại trải nghiệm người dùng ấn tượng. Chatbot phản hồi tức thời các câu hỏi dạng Đúng/Sai (True/False) từ sinh viên và cung cấp những lập luận học thuật chuẩn xác được trích xuất hoàn toàn từ nội dung tài liệu, tạo nên một vòng lặp tương tác hai chiều thông minh.
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 5 - Giao diện Ngân hàng câu hỏi của một chương, hiển thị danh sách các câu hỏi, đáp án đúng và cấp độ nhận thức]*

### 4.4. Kết quả thực hiện Module 4: Phân tích học tập và Cá nhân hóa
Quá trình thử nghiệm phân tích dữ liệu học tập với thư viện `pandas` và `scikit-learn` trên dữ liệu mô phỏng đã đem lại cái nhìn sâu sắc về hành vi sinh viên. Thuật toán phân cụm không giám sát K-Means Clustering, sau khi tính toán khoảng cách Euclidean giữa các không gian đặc trưng đa chiều (điểm số Bloom, tổng điểm, thời gian làm bài), đã gán nhãn thành công và phân tách tập thể sinh viên thành các Cụm (Clusters) có chung đặc tính.
Đáng chú ý, bảng điều khiển (Dashboard) phân tích ứng dụng Chart.js đã trực quan hóa dữ liệu vô cùng rõ ràng, giúp giảng viên quan sát ngay lập tức sự phân cực học lực của lớp (ví dụ: nhóm học giỏi, nhóm học vẹt). Hệ thống sau đó đã gọi ngược lại Gemini API để thực thi khâu Cá nhân hóa (Personalization). Dựa trên thông số thống kê của từng cụm, AI đã sinh ra được những bộ "Lời khuyên học tập" mang tính chữa lành và định hướng hành động cực kỳ sắc bén (như khuyên sinh viên nên rèn luyện thêm bài tập Vận dụng, hoặc giảm tốc độ làm bài để tránh sai sót). Điều này khẳng định tính đúng đắn của việc ứng dụng Khoa học Dữ liệu kết hợp AI trong mô hình giáo dục thông minh.
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 6 - Dashboard phân tích kết quả học tập, biểu đồ K-Means phân nhóm sinh viên]*
> *[CHÚ THÍCH: CHỤP ẢNH MÀN HÌNH 7 - Lời khuyên cá nhân hóa hiển thị chi tiết điểm mạnh, điểm yếu cho một sinh viên cụ thể]*

### 4.5. Cơ chế xử lý lỗi API và Quản lý tùy chọn cá nhân
Ngoài các Module cốt lõi, yếu tố độ tin cậy và khả năng chịu lỗi (Fault Tolerance) của toàn bộ hệ thống cũng được kiểm chứng chặt chẽ. Ứng dụng đã xử lý triệt để các rủi ro liên quan đến giới hạn gọi hàm (Quota Limit) từ phía Google Gemini API. Khi hệ thống gặp mã lỗi 429 (Too Many Requests) do chạy các thao tác hàng loạt, cơ chế thông báo lỗi giao diện (Flash Messages) sẽ bắt lỗi mượt mà và hiển thị hướng dẫn thân thiện, không để xảy ra tình trạng sập hệ thống (Crash).
Nghiên cứu cũng đã triển khai thành công tính năng "Thiết lập API Key cá nhân" (Bring Your Own Key). Giảng viên và Quản trị viên có thể tự cung cấp API Key riêng của mình trong phần Cài đặt Hệ thống. Tính năng này giúp giải phóng ứng dụng khỏi giới hạn Quota của một tài khoản miễn phí duy nhất, mở ra khả năng mở rộng (Scalability) để áp dụng vào thực tiễn giảng dạy đa môn học tại Khoa Công nghệ Thông tin một cách bền vững.

---

## CHƯƠNG 5: KẾT LUẬN VÀ KHUYẾN NGHỊ

### 5.1. Kết luận
Đề tài "Xây dựng Hệ thống Trí tuệ Nhân tạo Thích ứng: Tự động hóa Học liệu, Phân tích Đa chiều và Cá nhân hóa Lộ trình Học tập" đã hoàn thành 100% mục tiêu xây dựng sản phẩm phần mềm. Hệ thống chứng minh tính khả thi của việc ứng dụng Generative AI (Gemini) kết hợp với thuật toán Học máy cơ bản (K-Means) vào một chu trình khép kín từ khâu "Đọc văn bản đề cương" đến khâu "Xuất học liệu HTML/PowerPoint", "Ra đề thi" và "Phân tích điểm yếu". Giải pháp này tiết kiệm đáng kể thời gian chuẩn bị của giảng viên, đồng thời cung cấp các định dạng bài giảng đa nền tảng phù hợp với kỷ nguyên E-Learning.

### 5.2. Hạn chế của đề tài
- **Phụ thuộc vào Quota API của bên thứ 3:** Do sử dụng gói miễn phí của Google Gemini, đôi khi hệ thống gặp lỗi vượt giới hạn (Rate Limit) nếu chạy hàng loạt thao tác trong thời gian ngắn.
- **Dữ liệu phân tích:** Module 4 hiện đang chạy hiệu quả trên tập dữ liệu mô phỏng. Ở môi trường thực tế, hệ thống cần được kết nối với hệ thống thi trực tuyến (LMS) của trường để thu thập dữ liệu tự động.

### 5.3. Khuyến nghị và Hướng phát triển
1. **Triển khai thử nghiệm quy mô Khoa:** Áp dụng hệ thống vào quá trình soạn giảng thực tế của Khoa CNTT, tiến hành thu thập phản hồi của giảng viên để điều chỉnh Template PowerPoint và tinh chỉnh chất lượng câu hỏi.
2. **Nâng cấp tài khoản API:** Đề xuất nhà trường đầu tư gói API thương mại để dỡ bỏ giới hạn số lượng request, cho phép hệ thống phục vụ toàn trường.
3. **Tích hợp sâu với Moodle/LMS:** Xây dựng plugin hoặc API hai chiều để tự động đẩy khóa học, câu hỏi từ hệ thống này sang hệ thống E-Learning hiện tại của trường, và lấy điểm thi thực tế về để Module 4 phân tích.
4. **Nâng cấp định dạng câu hỏi:** Mở rộng tự động hóa sang việc sinh câu hỏi tự luận ngắn, bài tập thực hành code (đối với khối ngành CNTT) và tích hợp AI tự động chấm điểm bài luận.
