import os
# Sử dụng thư viện gốc theo yêu cầu
from google import genai
import json

# --- Cấu hình AI ---
api_key = os.getenv("GEMINI_API_KEY")

# Sử dụng genai.Client() theo yêu cầu
client = genai.Client()

import difflib

def is_too_similar(new_text, existing_texts, threshold=0.7):
    """Kiểm tra xem câu hỏi mới có bị trùng lặp/tương đồng cao với các câu hỏi cũ không."""
    if not existing_texts:
        return False
    new_text_clean = new_text.strip().lower()
    for ext in existing_texts:
        ext_clean = ext.strip().lower()
        # Tính tỉ lệ tương đồng dựa trên SequenceMatcher
        ratio = difflib.SequenceMatcher(None, new_text_clean, ext_clean).ratio()
        if ratio > threshold:
            print(f"  -> Trùng lặp/Tương đồng phát hiện ({ratio*100:.1f}%): '{new_text}' vs '{ext}'")
            return True
    return False

def generate_questions_for_chapter(lecture_content, db_path, num_questions=3, api_key=None, existing_texts=None):
    """Tạo câu hỏi dựa trên nội dung bài giảng và trả về list, không lưu."""

    if not lecture_content:
        print("  -> Lỗi: Nội dung bài giảng trống, không thể tạo câu hỏi.")
        return []

    # Khởi tạo client tùy chỉnh nếu có api_key
    active_client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else client

    # Phân bổ cấp độ Bloom (4 mức độ: Nhận biết, Thông hiểu, Vận dụng, Vận dụng cao)
    nb = 0
    th = 0
    vd = 0
    vdc = 0
    
    if num_questions <= 0:
        return []
    elif num_questions == 1:
        nb = 1
    elif num_questions == 2:
        nb = 1
        th = 1
    elif num_questions == 3:
        nb = 1
        th = 1
        vd = 1
    elif num_questions == 4:
        nb = 1
        th = 1
        vd = 1
        vdc = 1
    else:
        # Tỷ lệ chuẩn: Nhận biết (30%), Thông hiểu (30%), Vận dụng (20%), Vận dụng cao (20%)
        nb = int(num_questions * 0.3)
        th = int(num_questions * 0.3)
        vd = int(num_questions * 0.2)
        vdc = num_questions - (nb + th + vd)
        
        # Đảm bảo mỗi loại có ít nhất 1 câu
        if nb == 0: nb = 1
        if th == 0: th = 1
        if vd == 0: vd = 1
        if vdc == 0: vdc = 1
        
        # Điều chỉnh tổng nếu bị lệch do làm tròn
        total_calculated = nb + th + vd + vdc
        diff = total_calculated - num_questions
        if diff > 0:
            nb = max(1, nb - diff)
        elif diff < 0:
            vdc += abs(diff)

    avoid_prompt = ""
    if existing_texts:
        avoid_prompt = "\n**Các câu hỏi ĐÃ CÓ trong hệ thống (TUYỆT ĐỐI KHÔNG ĐƯỢC phép tạo trùng lặp hoặc tương tự các câu hỏi này):**\n"
        for idx, text in enumerate(existing_texts):
            avoid_prompt += f"- {text}\n"

    cleaned_response = "" # Để debug nếu lỗi JSON
    try:
        prompt = f"""
        Bạn là một chuyên gia khảo thí và đo lường giáo dục. Dựa vào nội dung bài giảng sau đây (định dạng Markdown), hãy tạo ra một danh sách gồm đúng {num_questions} câu hỏi trắc nghiệm khách quan.

        **Nội dung bài giảng:**
        ```markdown
        {lecture_content}
        ```
        {avoid_prompt}

        **Yêu cầu sư phạm quan trọng:**
        1.  Tạo đúng {num_questions} câu hỏi. KHÔNG được thừa hoặc thiếu bất kỳ câu hỏi nào.
        2.  Không được tạo các câu hỏi trùng lặp hoặc tương tự nhau, hoặc tương tự với các câu hỏi đã có trong hệ thống nêu trên. Mỗi câu hỏi phải có nội dung và câu chữ hoàn toàn độc lập, duy nhất.
        3.  Phân bổ chính xác các câu hỏi theo 4 cấp độ nhận thức của thang đo Bloom:
            - Chính xác {nb} câu hỏi ở cấp độ "Nhận biết" (kiểm tra khả năng nhớ định nghĩa, sự kiện cốt lõi).
            - Chính xác {th} câu hỏi ở cấp độ "Thông hiểu" (kiểm tra khả năng giải thích, so sánh, phân biệt khái niệm).
            - Chính xác {vd} câu hỏi ở cấp độ "Vận dụng" (đưa ra tình huống giả định đơn giản, kiểm tra khả năng áp dụng lý thuyết để giải quyết).
            - Chính xác {vdc} câu hỏi ở cấp độ "Vận dụng cao" (tình huống phức tạp hơn, yêu cầu phân tích nguyên nhân, đánh giá lỗi sai hoặc tổng hợp đề xuất tối ưu).
        4.  Mỗi câu hỏi phải có 4 lựa chọn (đặt tên là "A", "B", "C", "D") và chỉ một đáp án đúng duy nhất.
        5.  **Chất lượng phương án nhiễu (Distractor Quality):** 3 phương án sai phải được xây dựng dựa trên các hiểu lầm (misconceptions) hoặc lỗi suy luận phổ biến của học viên. Các phương án này phải liên quan trực tiếp và nghe có vẻ rất hợp lý để tránh việc học sinh dễ dàng loại trừ một cách ngô nghê.
        6.  **Giải thích đáp án chi tiết (Detailed Explanation):** Với mỗi câu hỏi, cung cấp một trường "explanation" ghi rõ lý do tại sao phương án đúng là chính xác (dựa vào phần nào của bài giảng) và phân tích ngắn gọn lý do tại sao các phương án khác lại sai.
        7.  Với mỗi câu hỏi, xác định một danh sách (list) các từ khóa chính (keywords) mà câu hỏi đó đang kiểm tra.
        8.  Tất cả các câu hỏi này đều phải có "question_type": "multiple_choice".

        Trả về kết quả dưới dạng một chuỗi JSON hợp lệ, là một danh sách (list) các đối tượng (object) gồm đúng {num_questions} phần tử. Ví dụ cấu trúc trả về:
        ```json
        [
          {{
            "question_text": "Định nghĩa của Trí tuệ Nhân tạo Hẹp (Narrow AI) là gì?",
            "question_type": "multiple_choice",
            "level": "Nhận biết",
            "options": {{
              "A": "AI có khả năng thực hiện mọi nhiệm vụ trí tuệ như con người.",
              "B": "AI được thiết kế để thực hiện một nhiệm vụ cụ thể.",
              "C": "AI có ý thức và tự nhận thức.",
              "D": "AI vượt trội hơn trí tuệ con người."
            }},
            "correct_answer": "B",
            "explanation": "Đáp án B đúng vì Narrow AI (AI hẹp) theo định nghĩa trong bài giảng là hệ thống AI được huấn luyện và chỉ thiết kế cho một nhiệm vụ cụ thể. Các phương án A, C, D mô tả các khái niệm của AI Tổng quát (AGI) hoặc Siêu AI (Super AI), không phải AI hẹp.",
            "tested_keywords": ["Narrow AI", "Trí tuệ Nhân tạo Hẹp", "định nghĩa"]
          }},
          {{
            "question_text": "Ví dụ nào sau đây thể hiện rõ nhất ứng dụng của AI ở cấp độ Vận dụng trong thực tế?",
            "question_type": "multiple_choice",
            "level": "Vận dụng",
            "options": {{
               "A": "Học sinh liệt kê được 3 loại hình AI phổ biến.",
               "B": "Nhà quản trị sử dụng hệ thống gợi ý sản phẩm dựa trên hành vi mua sắm thực tế của khách hàng để tối ưu doanh số.",
               "C": "Học sinh giải thích được sự khác nhau giữa học máy và học sâu.",
               "D": "Chương trình máy tính thực hiện băm mật khẩu người dùng."
            }},
            "correct_answer": "B",
            "explanation": "Đáp án B đúng vì đây là tình huống áp dụng mô hình AI (hệ thống gợi ý) vào thực tiễn kinh doanh để giải quyết bài toán tối ưu doanh số (cấp độ Vận dụng). Phương án A thuộc cấp độ Nhận biết, phương án C thuộc cấp độ Thông hiểu, còn phương án D chỉ là tác vụ lập trình thông thường.",
            "tested_keywords": ["AI Vận dụng", "ứng dụng", "hệ thống gợi ý"]
          }}
        ]
        ```
        """

        # CẬP NHẬT: Gọi API bằng active_client trực tiếp
        response = active_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        # Kiểm tra response và lấy text
        if not response.candidates or not response.candidates[0].content or not response.candidates[0].content.parts:
              print("  -> Lỗi: Phản hồi không hợp lệ hoặc rỗng từ API khi tạo câu hỏi.")
              # In thêm thông tin debug nếu có
              try:
                  print(f"    Safety Ratings: {response.prompt_feedback}")
                  if response.candidates and response.candidates[0].finish_reason != 'STOP':
                       print(f"    Lý do dừng: {response.candidates[0].finish_reason}")
              except Exception:
                  pass
              return []

        # Lấy phần text từ response
        cleaned_response = response.candidates[0].content.parts[0].text.strip()

        # Xử lý nếu AI trả về trong markdown code block
        if cleaned_response.startswith("```json"):
            cleaned_response = cleaned_response[7:]
        if cleaned_response.endswith("```"):
            cleaned_response = cleaned_response[:-3]
        cleaned_response = cleaned_response.strip()

        if not cleaned_response:
            print("  -> Lỗi: Phản hồi từ API không chứa nội dung JSON hợp lệ sau khi làm sạch khi tạo câu hỏi.")
            return []

        # Parse JSON thành list các dict
        questions = json.loads(cleaned_response)

        # --- Validation cơ bản cho từng câu hỏi ---
        validated_questions = []
        if isinstance(questions, list):
            for i, q in enumerate(questions):
                if isinstance(q, dict) and \
                   isinstance(q.get('question_text'), str) and q['question_text'] and \
                   q.get('level') in ['Nhận biết', 'Thông hiểu', 'Vận dụng', 'Vận dụng cao'] and \
                   q.get('question_type') == 'multiple_choice' and \
                   isinstance(q.get('options'), dict) and len(q['options']) == 4 and \
                   q.get('correct_answer') in q['options']:
                    # Đảm bảo tested_keywords là list (nếu không có thì tạo list rỗng)
                    if not isinstance(q.get('tested_keywords'), list):
                        q['tested_keywords'] = []
                    # Đảm bảo explanation là chuỗi
                    if not isinstance(q.get('explanation'), str):
                        q['explanation'] = ""
                    # Đảm bảo không trùng lặp/tương đồng với các câu hỏi sẵn có
                    if is_too_similar(q['question_text'], existing_texts):
                        print(f"  -> Bỏ qua câu hỏi trùng lặp/tương đồng cao: {q['question_text']}")
                        continue
                    validated_questions.append(q)
                else:
                    print(f"  -> Cảnh báo: Câu hỏi {i+1} từ AI không hợp lệ, bị bỏ qua: {q}")
        else:
              print(f"  -> Lỗi: Dữ liệu trả về từ API không phải là một danh sách JSON hợp lệ.")
              return []
        # --- Hết Validation ---


        # KHÔNG LƯU vào CSDL ở đây nữa
        # database_manager.add_questions_bulk(...)

        print(f"  -> Đã tạo thành công {len(validated_questions)} câu hỏi.")
        return validated_questions # Trả về list các dict câu hỏi đã validate

    except Exception as e:
        import traceback
        print(f"  -> Lỗi nghiêm trọng khi tạo câu hỏi: {e}")
        print(traceback.format_exc())
        if isinstance(e, json.JSONDecodeError):
              print(f"    Phản hồi thô từ API (có thể không hợp lệ): {cleaned_response}")
        raise e


def generate_single_question(lecture_content, question_type, level, api_key=None, existing_texts=None):
    """Tạo duy nhất MỘT câu hỏi thuộc cấp độ và loại chỉ định, đảm bảo không trùng câu hỏi cũ."""
    if not lecture_content:
        return None
        
    active_client = genai.Client(api_key=api_key) if (api_key and api_key.strip()) else client
    
    avoid_prompt = ""
    if existing_texts:
        avoid_prompt = "\n**Các câu hỏi ĐÃ CÓ trong hệ thống (TUYỆT ĐỐI KHÔNG ĐƯỢC phép tạo trùng hoặc tương tự các câu hỏi này):**\n"
        for text in existing_texts:
            avoid_prompt += f"- {text}\n"
            
    retry_instruction = ""

    for attempt in range(3):
        if attempt > 0:
            retry_instruction = f"\n*LƯU Ý: Lần thử trước đã sinh ra câu hỏi trùng lặp hoặc quá tương đồng. Vui lòng tạo câu hỏi khác hoàn toàn và tập trung khai thác khía cạnh hoặc kiến thức khác.*"

        if question_type == 'multiple_choice':
            prompt = f"""
            Bạn là một chuyên gia khảo thí giáo dục. Dựa vào nội dung bài giảng sau đây (định dạng Markdown), hãy tạo ra duy nhất 1 câu hỏi trắc nghiệm khách quan thuộc cấp độ nhận thức "{level}" của thang đo Bloom.
            
            **Nội dung bài giảng:**
            ```markdown
            {lecture_content}
            ```
            {avoid_prompt}
            {retry_instruction}
            
            **Yêu cầu:**
            1. Tạo đúng 1 câu hỏi trắc nghiệm ở cấp độ "{level}".
            2. Câu hỏi phải có 4 lựa chọn (đặt tên là "A", "B", "C", "D") và chỉ một đáp án đúng duy nhất.
            3. Cung cấp giải thích chi tiết ("explanation") vì sao phương án đó đúng và các phương án khác sai.
            4. Cung cấp danh sách từ khóa chính ("tested_keywords").
            5. Tuyệt đối không trùng lặp hoặc tương tự với danh sách các câu hỏi đã có ở trên.
            
            Trả về kết quả dưới dạng JSON hợp lệ duy nhất có cấu trúc:
            {{
              "question_text": "...",
              "options": {{
                "A": "...",
                "B": "...",
                "C": "...",
                "D": "..."
              }},
              "correct_answer": "A",
              "explanation": "...",
              "tested_keywords": ["...", "..."]
            }}
            """
        else: # essay
            prompt = f"""
            Bạn là một chuyên gia khảo thí giáo dục. Dựa vào nội dung bài giảng sau đây (định dạng Markdown), hãy tạo ra duy nhất 1 câu hỏi tự luận thuộc cấp độ nhận thức "{level}" của thang đo Bloom.
            
            **Nội dung bài giảng:**
            ```markdown
            {lecture_content}
            ```
            {avoid_prompt}
            {retry_instruction}
            
            **Yêu cầu:**
            1. Tạo đúng 1 câu hỏi tự luận ở cấp độ "{level}".
            2. Cung cấp hướng dẫn chấm bài hoặc đáp án mẫu chi tiết trong phần "explanation".
            3. Cung cấp danh sách từ khóa chính ("tested_keywords").
            4. Tuyệt đối không trùng lặp hoặc tương tự với danh sách các câu hỏi đã có ở trên.
            
            Trả về kết quả dưới dạng JSON hợp lệ duy nhất có cấu trúc:
            {{
              "question_text": "...",
              "explanation": "...",
              "tested_keywords": ["...", "..."]
            }}
            """

        try:
            # Gọi API với cơ chế fallback model
            response = active_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )

            if not response.candidates or not response.candidates[0].content or not response.candidates[0].content.parts:
                continue

            cleaned_response = response.candidates[0].content.parts[0].text.strip()
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith("```"):
                cleaned_response = cleaned_response[:-3]
            cleaned_response = cleaned_response.strip()

            data = json.loads(cleaned_response)
            
            # Đảm bảo các trường đầy đủ
            if 'question_text' not in data:
                continue
            if question_type == 'multiple_choice':
                if 'options' not in data or len(data['options']) != 4 or 'correct_answer' not in data:
                    continue
            
            # Kiểm tra độ tương đồng
            if is_too_similar(data['question_text'], existing_texts):
                print(f"  -> Lần thử {attempt+1}: Câu hỏi bị trùng lặp hoặc quá tương đồng. Đang thử lại...")
                continue
                
            return data
        except Exception as e:
            print(f"Lỗi khi AI tạo câu hỏi đơn lẻ ở lần thử {attempt+1}: {e}")
            raise e

