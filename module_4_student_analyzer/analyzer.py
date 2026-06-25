import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np
import json

def get_performance_group(acc_rec, acc_app, total_acc):
    """Hàm logic lõi để phân loại sinh viên thành 6 thang đánh giá"""
    has_rec = (acc_rec >= 0)
    has_app = (acc_app >= 0)
    
    # Trường hợp 1: Có đầy đủ cả 2 loại câu hỏi Nhận biết và Vận dụng
    if has_rec and has_app:
        if acc_rec >= 0.85 and acc_app >= 0.85:
            return "Xuất sắc toàn diện"
        elif acc_rec >= 0.7 and acc_app >= 0.7:
            return "Khá giỏi & Vững chắc"
        elif acc_rec >= 0.7 and acc_app < 0.5:
            return "Nắm lý thuyết, yếu thực hành"
        elif acc_rec < 0.5 and acc_app >= 0.7:
            return "Thực hành tốt, hổng lý thuyết"
        elif acc_rec >= 0.5 and acc_app >= 0.5:
            return "Trung bình khá, cần nỗ lực"
        else:
            return "Cần ôn tập toàn diện"
            
    # Trường hợp 2: Đề thi bị khuyết một loại câu hỏi (Chỉ có Nhận biết hoặc chỉ có Vận dụng)
    # Lúc này ta phân loại hoàn toàn dựa trên Tổng điểm (total_acc)
    else:
        if total_acc >= 0.85:
            return "Xuất sắc toàn diện"
        elif total_acc >= 0.7:
            return "Khá giỏi & Vững chắc"
        elif total_acc >= 0.5:
            return "Trung bình khá, cần nỗ lực"
        else:
            return "Cần ôn tập toàn diện"

def interpret_clusters(student_summary_df, scaler, kmeans_model):
    """Tự động diễn giải ý nghĩa của từng cụm dựa trên các giá trị trung tâm."""
    
    cluster_centers = scaler.inverse_transform(kmeans_model.cluster_centers_)
    feature_names = [col for col in student_summary_df.columns if col not in ['student_id', 'cluster']]
    
    if not feature_names: # Xử lý trường hợp không có features
        return {i: f"Nhóm {i+1}" for i in range(len(cluster_centers))}

    cluster_info = pd.DataFrame(cluster_centers, columns=feature_names)
    
    group_map = {}
    for i in range(len(cluster_info)):
        info = cluster_info.loc[i]
        
        # Lấy giá trị an toàn (nếu cột tồn tại)
        acc_app = info.get('accuracy_application', -1)
        acc_rec = info.get('accuracy_recognition', -1)
        total_acc = info.get('accuracy_total', -1)
        
        # Dùng hàm chung
        group_map[i] = get_performance_group(acc_rec, acc_app, total_acc)
            
    return group_map

def knowledge_tracing(student_id, student_df):
    """Truy vết kiến thức của một sinh viên trên từng từ khóa."""
    try:
        # Đảm bảo cột tồn tại trước khi xử lý
        if 'tested_keywords' in student_df.columns:
            # Sửa lỗi: Chuyển đổi an toàn, nếu không phải JSON hợp lệ -> list rỗng
            def safe_json_load(x):
                if isinstance(x, str) and x.startswith('['):
                    try:
                        return json.loads(x)
                    except json.JSONDecodeError:
                        return []
                return []
            
            student_df['tested_keywords'] = student_df['tested_keywords'].apply(safe_json_load)
        else:
             student_df['tested_keywords'] = [[] for _ in range(len(student_df))]
             
    except Exception as e:
        print(f"Lỗi khi xử lý 'tested_keywords' cho SV {student_id}: {e}")
        student_df['tested_keywords'] = [[] for _ in range(len(student_df))]

    # Kiểm tra lại cột tồn tại sau khi xử lý lỗi
    if 'tested_keywords' not in student_df.columns or student_df['tested_keywords'].isnull().all():
         return []

    # "explode" df để mỗi dòng là một từ khóa
    keyword_df = student_df.explode('tested_keywords')
    keyword_df.dropna(subset=['tested_keywords'], inplace=True)
    
    if keyword_df.empty:
        return []
        
    # Tính tỷ lệ đúng cho mỗi từ khóa
    keyword_proficiency = keyword_df.groupby('tested_keywords')['is_correct'].mean()
    
    # Xác định từ khóa yếu (tỷ lệ đúng < 60%)
    weak_keywords = keyword_proficiency[keyword_proficiency < 0.6].index.tolist()
    
    return weak_keywords

def generate_recommendations(group_name, weak_keywords):
    """Tạo ra các gợi ý ôn tập dựa trên kết quả phân tích."""
    recommendations = []
    
    if group_name == "Xuất sắc toàn diện":
        recommendations.append("Tuyệt vời! Kiến thức của bạn cực kỳ vững chắc ở mọi khía cạnh. Hãy tự tin thử sức với các bài toán nâng cao ngoài chương trình.")
    elif group_name == "Khá giỏi & Vững chắc":
        recommendations.append("Bạn đã nắm vững cả lý thuyết và thực hành. Hãy duy trì phong độ và luyện tập thêm tốc độ giải bài.")
    elif group_name == "Nắm lý thuyết, yếu thực hành":
        recommendations.append("Bạn nhớ lý thuyết rất tốt nhưng chưa quen với việc áp dụng. Hãy tập trung làm thêm nhiều bài tập tình huống thực tế.")
    elif group_name == "Thực hành tốt, hổng lý thuyết":
        recommendations.append("Bạn có khả năng giải bài tập khá nhạy bén nhưng lại hay sai ở các câu hỏi khái niệm. Hãy xem lại thật kỹ tài liệu lý thuyết nền tảng.")
    elif group_name == "Trung bình khá, cần nỗ lực":
        recommendations.append("Học lực của bạn ở mức trung bình khá. Bạn cần cẩn thận hơn, không được chủ quan và phải ôn đều cả lý thuyết lẫn bài tập để bứt phá.")
    elif group_name == "Cần ôn tập toàn diện":
        recommendations.append("Kiến thức của bạn hiện tại còn quá nhiều lỗ hổng cơ bản. Khuyến nghị học lại chương này từ đầu, bắt đầu bằng các khái niệm dễ nhất.")
    
    if weak_keywords:
        keywords_str = ", ".join(weak_keywords)
        recommendations.append(f"Hệ thống nhận thấy bạn hay sai ở các chủ đề sau và cần xem lại ngay: {keywords_str}.")
        
    return recommendations if recommendations else ["Hãy tiếp tục phát huy tinh thần học tập!"]

def analyze_and_recommend(student_performance_df):
    """Phân tích, truy vết kiến thức và tạo gợi ý (Dành cho Lớp học/Toàn khóa)."""
    
    features_list = []
    for student_id, group in student_performance_df.groupby('student_id'):
        features = {"student_id": student_id}
        
        # Gộp Nhận biết và Thông hiểu thành nhóm Lý thuyết
        recognition_df = group[group['level'].isin(['Nhận biết', 'Thông hiểu'])]
        # Gộp Vận dụng và Vận dụng cao thành nhóm Thực hành
        application_df = group[group['level'].isin(['Vận dụng', 'Vận dụng cao'])]
        
        # Nếu thiếu dữ liệu, để -1 thay vì fillna 0.5 để thuật toán có thể phân loại đúng
        features['accuracy_recognition'] = recognition_df['is_correct'].mean() if not recognition_df.empty else -1
        features['accuracy_application'] = application_df['is_correct'].mean() if not application_df.empty else -1
        features['accuracy_total'] = group['is_correct'].mean()
        
        features_list.append(features)
        
    student_summary = pd.DataFrame(features_list)
    
    # Đối với K-Means, các giá trị -1 sẽ làm nhiễu khoảng cách. 
    # Tuy nhiên, ta vẫn dùng fillna bằng giá trị trung bình để gom cụm, 
    # Nhưng khi interpret_clusters, ta sẽ gọi lại logic lõi để đánh giá.
    # Để an toàn cho K-Means:
    features_for_clustering = student_summary.drop(['student_id'], axis=1)
    
    # Fill -1 bằng mean của cột đó để Gom cụm chính xác hơn
    for col in ['accuracy_recognition', 'accuracy_application']:
        valid_mean = features_for_clustering[features_for_clustering[col] >= 0][col].mean()
        if pd.isna(valid_mean): valid_mean = 0.5
        features_for_clustering.loc[features_for_clustering[col] == -1, col] = valid_mean
        
    if features_for_clustering.empty:
        return []
        
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features_for_clustering)
    
    # Đảm bảo n_clusters hợp lệ
    n_clusters = min(6, len(student_summary)) # Tăng số cluster lên tối đa 6
    if n_clusters < 1: return [] 
    
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
    student_summary['cluster'] = kmeans.fit_predict(scaled_features)
    
    # Diễn giải các cụm (Chú ý: truyền DataFrame gốc có chứa giá trị -1 để diễn giải chính xác)
    group_map = interpret_clusters(student_summary, scaler, kmeans)
    student_summary['performance_group'] = student_summary['cluster'].map(group_map)
    
    final_results = []
    # Lặp qua từng sinh viên đã được phân nhóm
    for index, row in student_summary.iterrows():
        student_id = row['student_id']
        
        # Sửa lại: Dùng trực tiếp hàm đánh giá cho từng sinh viên thay vì lấy nhãn của Cụm
        # Bởi vì 1 Cụm K-Means có thể gom các học viên gần giống nhau, nhưng label cứng có thể ko đúng 100% cho từng người
        acc_rec = row['accuracy_recognition']
        acc_app = row['accuracy_application']
        acc_total = row['accuracy_total']
        group_name = get_performance_group(acc_rec, acc_app, acc_total)
        
        # Lấy dữ liệu chi tiết của SV đó
        student_specific_df = student_performance_df[student_performance_df['student_id'] == student_id]
        
        # Thực hiện Truy vết Kiến thức (Knowledge Tracing)
        weak_keywords = knowledge_tracing(student_id, student_specific_df.copy())
        
        # Tạo gợi ý
        recommendations = generate_recommendations(group_name, weak_keywords)
        
        final_results.append({
            "student_id": student_id,
            "performance_group": group_name,
            "recommendations": recommendations
        })
        
    return final_results


def analyze_single_student(results_list):
    """Phân tích đánh giá năng lực cho MỘT sinh viên dựa trên bài thi vừa làm."""
    if not results_list:
        return {
            "performance_group": "Chưa có dữ liệu",
            "recommendations": ["Vui lòng hoàn thành bài thi để xem đánh giá."]
        }
        
    df = pd.DataFrame(results_list)
    
    # Đảm bảo có cột level
    if 'level' not in df.columns:
        return {
            "performance_group": "Không xác định",
            "recommendations": ["Dữ liệu câu hỏi thiếu thông tin mức độ."]
        }
        
    # Gộp Nhận biết và Thông hiểu thành nhóm Lý thuyết
    recognition_df = df[df['level'].isin(['Nhận biết', 'Thông hiểu'])]
    # Gộp Vận dụng và Vận dụng cao thành nhóm Thực hành
    application_df = df[df['level'].isin(['Vận dụng', 'Vận dụng cao'])]
    
    # Nếu không có câu hỏi loại đó, gán -1 để trigger nhánh Else của logic
    acc_rec = recognition_df['is_correct'].mean() if not recognition_df.empty else -1
    acc_app = application_df['is_correct'].mean() if not application_df.empty else -1
    total_acc = df['is_correct'].mean()
    
    # Phân nhóm bằng hàm chung
    group_name = get_performance_group(acc_rec, acc_app, total_acc)
        
    # Truy vết kiến thức (Knowledge Tracing)
    weak_keywords = knowledge_tracing('single', df)
    
    # Tạo gợi ý
    recommendations = generate_recommendations(group_name, weak_keywords)
    
    # Format lại để tránh hiển thị -1 trên giao diện
    display_rec = acc_rec if acc_rec >= 0 else 0
    display_app = acc_app if acc_app >= 0 else 0
    
    return {
        "performance_group": group_name,
        "recommendations": recommendations,
        "accuracy_recognition": round(display_rec * 100, 1),
        "accuracy_application": round(display_app * 100, 1)
    }
