import os
import unittest
import sqlite3
import pandas as pd
import json
from unittest.mock import patch, MagicMock

# Import app và các module cần kiểm thử
import app
import database_manager
import auth_manager
from module_4_student_analyzer import analyzer as student_analyzer

TEST_DB_PATH = 'output/test_app_database.db'

class TestDatabaseManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Thiết lập đường dẫn DB kiểm thử
        database_manager.DB_SCHEMA_FILE = 'database_schema.sql'
        
    def setUp(self):
        # Đảm bảo xóa file DB cũ nếu có
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)
        # Khởi tạo CSDL mới
        database_manager.init_database(TEST_DB_PATH)

    def tearDown(self):
        # Dọn dẹp DB kiểm thử
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    def test_user_management(self):
        # 1. Thêm người dùng
        database_manager.add_user("test_user", "hashed_password", "teacher", TEST_DB_PATH)
        
        # 2. Truy vấn người dùng
        user = database_manager.get_user_by_username("test_user", TEST_DB_PATH)
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], "test_user")
        self.assertEqual(user['role'], "teacher")
        
        # 3. Đăng ký trùng lặp
        registered = auth_manager.register_user("test_user", "password123", "teacher", TEST_DB_PATH)
        self.assertFalse(registered, "Không cho phép đăng ký tên người dùng đã tồn tại.")

    def test_course_and_chapters(self):
        # 1. Tạo người dùng và khóa học
        database_manager.add_user("teacher_1", "hash", "teacher", TEST_DB_PATH)
        user = database_manager.get_user_by_username("teacher_1", TEST_DB_PATH)
        
        course_id = database_manager.add_course("Toán học cao cấp", user['user_id'], TEST_DB_PATH)
        self.assertGreater(course_id, 0)
        
        # 2. Thêm chương hàng loạt
        chapters_data = [
            {"number": 1, "title": "Giới hạn và Liên tục"},
            {"number": 2, "title": "Đạo hàm và Vi phân"}
        ]
        chapter_ids = database_manager.add_chapters_bulk(course_id, chapters_data, TEST_DB_PATH)
        self.assertEqual(len(chapter_ids), 2)
        
        # 3. Thêm chương trống
        new_chapter = database_manager.add_single_chapter(course_id, TEST_DB_PATH)
        self.assertEqual(new_chapter['chapter_number'], 3)
        self.assertIn("Chương 3", new_chapter['title'])

        # 4. Truy vấn danh sách chương
        chapters = database_manager.get_chapters_by_course_id(course_id, TEST_DB_PATH)
        self.assertEqual(len(chapters), 3)

        # 5. Xóa chương và kiểm tra tính nhất quán
        database_manager.delete_chapter(chapter_ids[0], TEST_DB_PATH)
        chapters_after = database_manager.get_chapters_by_course_id(course_id, TEST_DB_PATH)
        self.assertEqual(len(chapters_after), 2)

    def test_course_parts(self):
        # 1. Tạo người dùng và khóa học
        database_manager.add_user("teacher_parts", "hash", "teacher", TEST_DB_PATH)
        user = database_manager.get_user_by_username("teacher_parts", TEST_DB_PATH)
        course_id = database_manager.add_course("Tin học", user['user_id'], TEST_DB_PATH)
        
        # 2. Thêm chương có part_name
        chapters_data = [
            {"number": 1, "title": "Word cơ bản", "part_name": "PHẦN I. MICROSOFT WORD"},
            {"number": 2, "title": "Excel cơ bản", "part_name": "PHẦN II. MICROSOFT EXCEL"}
        ]
        chapter_ids = database_manager.add_chapters_bulk(course_id, chapters_data, TEST_DB_PATH)
        
        # 3. Kiểm tra thông tin đã lưu
        chapters = database_manager.get_chapters_by_course_id(course_id, TEST_DB_PATH)
        self.assertEqual(chapters[0]['part_name'], "PHẦN I. MICROSOFT WORD")
        self.assertEqual(chapters[1]['part_name'], "PHẦN II. MICROSOFT EXCEL")
        
        # 4. Thêm chương đơn lẻ và kiểm tra kế thừa part_name
        new_ch = database_manager.add_single_chapter(course_id, TEST_DB_PATH)
        self.assertEqual(new_ch['part_name'], "PHẦN II. MICROSOFT EXCEL")
        
        # 5. Cập nhật cấu trúc
        database_manager.update_chapter_structure(
            new_ch['chapter_id'], 3, "Excel nâng cao", "Mục tiêu", "Từ khóa", "PHẦN II. MICROSOFT EXCEL MỞ RỘNG", "Đề mục 1\nĐề mục 2", TEST_DB_PATH
        )
        updated_ch = database_manager.get_chapter_by_id(new_ch['chapter_id'], TEST_DB_PATH)
        self.assertEqual(updated_ch['part_name'], "PHẦN II. MICROSOFT EXCEL MỞ RỘNG")
        self.assertEqual(updated_ch['subtopics'], "Đề mục 1\nĐề mục 2")

    def test_syllabus_parser_with_parts(self):
        syllabus_text = """
        PHẦN I. HỆ THỐNG MÁY TÍNH
        Chương 1: Giới thiệu chung
        - Lịch sử máy tính
        - Các thế hệ máy tính
        Chương 2: Kiến trúc phần cứng
        - CPU
        - RAM
        PHẦN II: HỆ ĐIỀU HÀNH
        Chương 3. Tổng quan về OS
        - Khái niệm OS
        """
        from module_1_syllabus_parser.parser import parse_syllabus
        extracted = parse_syllabus(syllabus_text)
        
        self.assertEqual(len(extracted), 3)
        self.assertEqual(extracted[0]['title'], "Giới thiệu chung")
        self.assertEqual(extracted[0]['part_name'], "PHẦN I. HỆ THỐNG MÁY TÍNH")
        self.assertEqual(extracted[0]['subtopics'], "- Lịch sử máy tính\n- Các thế hệ máy tính")
        self.assertEqual(extracted[1]['title'], "Kiến trúc phần cứng")
        self.assertEqual(extracted[1]['part_name'], "PHẦN I. HỆ THỐNG MÁY TÍNH")
        self.assertEqual(extracted[1]['subtopics'], "- CPU\n- RAM")
        self.assertEqual(extracted[2]['title'], "Tổng quan về OS")
        self.assertEqual(extracted[2]['part_name'], "PHẦN II. HỆ ĐIỀU HÀNH")
        self.assertEqual(extracted[2]['subtopics'], "- Khái niệm OS")

    def test_delete_course_full(self):
        database_manager.add_user("teacher_del", "hash", "teacher", TEST_DB_PATH)
        user = database_manager.get_user_by_username("teacher_del", TEST_DB_PATH)
        course_id = database_manager.add_course("Course to Delete", user['user_id'], TEST_DB_PATH)
        chapters_data = [
            {"number": 1, "title": "Chương 1"}
        ]
        chapter_ids = database_manager.add_chapters_bulk(course_id, chapters_data, TEST_DB_PATH)
        database_manager.add_new_question(chapter_ids[0], "Câu hỏi 1", "Nhận biết", "", "multiple_choice", {"A": "1", "B": "2"}, "A", "Giải thích", TEST_DB_PATH)
        
        self.assertIsNotNone(database_manager.get_course_by_id(course_id, TEST_DB_PATH))
        self.assertEqual(len(database_manager.get_chapters_by_course_id(course_id, TEST_DB_PATH)), 1)
        self.assertEqual(len(database_manager.get_questions_by_chapter_id(chapter_ids[0], TEST_DB_PATH)), 1)
        
        database_manager.delete_course(course_id, TEST_DB_PATH)
        
        self.assertIsNone(database_manager.get_course_by_id(course_id, TEST_DB_PATH))
        self.assertEqual(len(database_manager.get_chapters_by_course_id(course_id, TEST_DB_PATH)), 0)
        self.assertEqual(len(database_manager.get_questions_by_chapter_id(chapter_ids[0], TEST_DB_PATH)), 0)


class TestStudentAnalyzer(unittest.TestCase):
    def test_interpret_clusters(self):
        # Tạo dữ liệu giả lập cho tâm cụm K-Means
        student_summary_df = pd.DataFrame(columns=['student_id', 'accuracy_recognition', 'accuracy_application'])
        
        scaler = MagicMock()
        # Mock phương thức nghịch đảo của Standard Scaler trả về các giá trị đại diện cho các nhóm
        scaler.inverse_transform.return_value = [
            [0.85, 0.80], # Nhóm 0: Điểm cao -> Hiểu sâu & Vững chắc
            [0.75, 0.40], # Nhóm 1: Lý thuyết ổn, thực hành yếu -> Nắm lý thuyết, yếu thực hành
            [0.30, 0.25], # Nhóm 2: Yếu cả hai -> Cần ôn tập toàn diện
            [0.60, 0.55]  # Nhóm 3: Khá -> Học khá, cần cải thiện
        ]
        
        kmeans = MagicMock()
        kmeans.cluster_centers_ = [[0, 0], [0, 0], [0, 0], [0, 0]]
        
        group_map = student_analyzer.interpret_clusters(student_summary_df, scaler, kmeans)
        
        self.assertEqual(group_map[0], "Hiểu sâu & Vững chắc")
        self.assertEqual(group_map[1], "Nắm lý thuyết, yếu thực hành")
        self.assertEqual(group_map[2], "Cần ôn tập toàn diện")
        self.assertEqual(group_map[3], "Học khá, cần cải thiện")

    def test_knowledge_tracing_and_recommendations(self):
        # Tạo DataFrame chứa câu trả lời của 1 SV cụ thể
        student_df = pd.DataFrame([
            {"tested_keywords": '["API", "Flask"]', "is_correct": 1},
            {"tested_keywords": '["API", "Database"]', "is_correct": 0},
            {"tested_keywords": '["Database"]', "is_correct": 0}
        ])
        
        # Chạy truy vết kiến thức
        weak_kws = student_analyzer.knowledge_tracing("SV_001", student_df)
        
        # API đúng 1/2 (50% < 60%) -> yếu
        # Database đúng 0/2 (0% < 60%) -> yếu
        # Flask đúng 1/1 (100% >= 60%) -> vững
        self.assertIn("API", weak_kws)
        self.assertIn("Database", weak_kws)
        self.assertNotIn("Flask", weak_kws)
        
        # Test sinh gợi ý
        recs = student_analyzer.generate_recommendations("Cần ôn tập toàn diện", weak_kws)
        self.assertTrue(any("Database" in r for r in recs))
        self.assertTrue(any("lỗ hổng" in r or "nhận biết" in r for r in recs))


class TestFlaskIntegration(unittest.TestCase):
    def setUp(self):
        # Cấu hình app sang chế độ kiểm thử
        app.app.config['TESTING'] = True
        app.app.config['DB_PATH'] = TEST_DB_PATH
        app.app.config['WTF_CSRF_ENABLED'] = False
        
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)
        database_manager.init_database(TEST_DB_PATH)
        
        self.client = app.app.test_client()
        
        # Đăng ký sẵn tài khoản giáo viên cho các kiểm thử yêu cầu đăng nhập
        auth_manager.register_user("gv_test", "123456", "teacher", TEST_DB_PATH)

    def tearDown(self):
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)

    def test_login_logout_flow(self):
        # 1. Đăng nhập với mật khẩu sai
        response = self.client.post('/', data=dict(
            username="gv_test",
            password="wrongpassword"
        ), follow_redirects=True)
        self.assertIn("Tên đăng nhập hoặc mật khẩu không chính xác.", response.data.decode('utf-8'))

        # 2. Đăng nhập đúng mật khẩu
        response = self.client.post('/', data=dict(
            username="gv_test",
            password="123456"
        ), follow_redirects=True)
        self.assertIn("gv_test", response.data.decode('utf-8'))
        
        # 3. Đăng xuất
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn("Đăng nhập", response.data.decode('utf-8'))

    def test_auth_route_guards(self):
        # Kiểm tra xem các route yêu cầu đăng nhập có tự động chuyển hướng về trang chủ không
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers['Location'].endswith('/'))

    @patch('app.syllabus_parser.parse_syllabus')
    @patch('app.syllabus_parser.generate_objectives_and_keywords')
    def test_create_course_mocked(self, mock_gen_obj, mock_parse_syll):
        # 1. Mock dữ liệu trả về từ parser.py để không phụ thuộc vào file docx thực tế và API Gemini
        mock_parse_syll.return_value = [
            {"number": 1, "title": "Giới thiệu Hệ thống"},
            {"number": 2, "title": "Phân tích Thiết kế"}
        ]
        mock_gen_obj.return_value = {
            "objectives": "Sinh viên có thể hiểu định nghĩa.\nSinh viên biết cách phân tích.",
            "keywords": "Định nghĩa, Phân tích, Hệ thống"
        }

        # 2. Thực hiện đăng nhập để lưu session
        with self.client as c:
            c.post('/', data=dict(username="gv_test", password="123456"))
            
            # 3. Gửi yêu cầu tạo khóa học giả lập truyền văn bản
            response = c.post('/create_course', data=dict(
                course_name="Công nghệ Phần mềm",
                syllabus_text="PHẦN I\nChương 1: Giới thiệu Hệ thống\nChương 2: Phân tích Thiết kế"
            ), follow_redirects=True)
            
            # Đảm bảo chuyển hướng tới trang Soát xét cấu trúc thành công
            self.assertIn("Soát xét Cấu trúc", response.data.decode('utf-8'))

    def test_delete_course_route(self):
        with self.client as c:
            c.post('/', data=dict(username="gv_test", password="123456"))
            user = database_manager.get_user_by_username("gv_test", TEST_DB_PATH)
            course_id = database_manager.add_course("Course to Delete Route", user['user_id'], TEST_DB_PATH)
            response = c.post(f'/delete_course/{course_id}', follow_redirects=True)
            self.assertIn("Đã xóa hoàn toàn khóa học", response.data.decode('utf-8'))
            self.assertIsNone(database_manager.get_course_by_id(course_id, TEST_DB_PATH))

class TestPowerPointGenerator(unittest.TestCase):
    def test_split_slide_data_if_needed(self):
        from module_2_content_generator.generator import split_slide_data_if_needed
        
        # Test Case 1: Các dòng ngắn gọn vừa vặn slide (không phân tách)
        slide1 = {
            "title": "TIÊU ĐỀ 1",
            "bullets": [
                {"text": "Dòng 1", "level": 0},
                {"text": "Dòng 2", "level": 0},
                {"text": "Dòng 3", "level": 1}
            ]
        }
        res1 = split_slide_data_if_needed([slide1], max_bullets_per_slide=6)
        self.assertEqual(len(res1), 1)
        self.assertEqual(res1[0]['title'], "TIÊU ĐỀ 1")
        self.assertEqual(len(res1[0]['bullets']), 3)

        # Test Case 2: Phân tách đúng ranh giới block dòng cha-con
        slide2 = {
            "title": "TIÊU ĐỀ 2",
            "bullets": [
                {"text": "Cha 1", "level": 0},
                {"text": "Con 1.1", "level": 1},
                {"text": "Con 1.2", "level": 1},
                {"text": "Cha 2", "level": 0},
                {"text": "Con 2.1", "level": 1},
                {"text": "Con 2.2", "level": 1}
            ]
        }
        res2 = split_slide_data_if_needed([slide2], max_bullets_per_slide=4)
        self.assertEqual(len(res2), 2)
        self.assertEqual(res2[0]['title'], "TIÊU ĐỀ 2 (PHẦN 1)")
        self.assertEqual(res2[0]['bullets'][0]['text'], "Cha 1")
        self.assertEqual(res2[0]['bullets'][-1]['text'], "Con 1.2")
        self.assertEqual(res2[1]['title'], "TIÊU ĐỀ 2 (PHẦN 2)")
        self.assertEqual(res2[1]['bullets'][0]['text'], "Cha 2")
        self.assertEqual(res2[1]['bullets'][-1]['text'], "Con 2.2")

        # Test Case 3: Một block quá lớn so với giới hạn (nhân bản dòng cha với hậu tố tiếp)
        slide3 = {
            "title": "TIÊU ĐỀ 3",
            "bullets": [
                {"text": "Cha lớn", "level": 0},
                {"text": "Con 1", "level": 1},
                {"text": "Con 2", "level": 1},
                {"text": "Con 3", "level": 1},
                {"text": "Con 4", "level": 1}
            ]
        }
        res3 = split_slide_data_if_needed([slide3], max_bullets_per_slide=3)
        self.assertEqual(len(res3), 2)
        self.assertEqual(res3[0]['bullets'][0]['text'], "Cha lớn")
        self.assertEqual(res3[1]['bullets'][0]['text'], "Cha lớn (tiếp)")
        self.assertEqual(res3[1]['bullets'][1]['text'], "Con 3")

if __name__ == '__main__':
    unittest.main()
