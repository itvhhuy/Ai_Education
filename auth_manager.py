from werkzeug.security import generate_password_hash, check_password_hash
import database_manager

def register_user(username, password, role, db_path):
    """Đăng ký người dùng mới với mật khẩu được mã hóa."""
    if database_manager.get_user_by_username(username, db_path):
        return False  # Tên đăng nhập đã tồn tại
        
    password_hash = generate_password_hash(password)
    database_manager.add_user(username, password_hash, role, db_path)
    return True

def login_user(username, password, db_path):
    """Xác thực người dùng khi đăng nhập."""
    user_data = database_manager.get_user_by_username(username, db_path)
    
    if user_data and check_password_hash(user_data['password_hash'], password):
        # Trả về dict thông tin người dùng cho session
        return {
            'user_id': user_data['user_id'],
            'username': user_data['username'],
            'role': user_data['role']
        }
    return None

