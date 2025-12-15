from flask import Flask, render_template, jsonify, request, send_file, send_from_directory, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from flask_wtf.csrf import CSRFProtect
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取前端构建目录的绝对路径
FRONTEND_BUILD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'build'))
print(f"🔍 前端构建目录: {FRONTEND_BUILD_DIR}")
print(f"🔍 index.html存在: {os.path.exists(os.path.join(FRONTEND_BUILD_DIR, 'index.html'))}")

app = Flask(__name__, static_folder=FRONTEND_BUILD_DIR, static_url_path='')

# 配置
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
# 优先使用环境变量 DATABASE_URL；否则默认使用本机已安装的 SQL Server ODBC 驱动
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'mssql+pyodbc://sa:abc123@localhost:1433/document_system?driver=SQL+Server'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 文件上传配置
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'md'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 确保上传目录存在
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 初始化扩展
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
# CORS配置 - 开发环境允许所有来源
CORS(app, 
     origins="*",  # 允许所有来源
     supports_credentials=False,  # 改为False，避免与origins="*"冲突
     allow_headers=['Content-Type', 'Authorization', 'X-User-ID', 'X-Requested-With'],
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
     expose_headers=['Content-Type'])
# csrf = CSRFProtect(app)  # 暂时禁用CSRF保护

# 辅助函数
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def format_file_size(size_bytes):
    """格式化文件大小"""
    if size_bytes == 0:
        return "0B"
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    return f"{size_bytes:.1f}{size_names[i]}"


def format_datetime_iso(value):
    """
    统一处理日期时间字段：
    - 如果是datetime对象，返回isoformat()
    - 如果已经是字符串（数据库里存的是varchar），直接返回
    - 否则安全地转成字符串
    """
    if value is None:
        return None
    # 部分旧数据可能是字符串
    if isinstance(value, str):
        return value
    try:
        return value.isoformat()
    except Exception:
        return str(value)


def format_datetime_display(value, fmt='%Y-%m-%d %H:%M'):
    """
    用于前端展示的时间格式：
    - datetime -> 按指定格式格式化
    - 字符串 -> 原样返回
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return value.strftime(fmt)
    except Exception:
        return str(value)

def get_current_user():
    """获取当前用户"""
    # 从请求头中获取用户信息
    user_id = request.headers.get('X-User-ID')
    if user_id:
        try:
            user = User.query.get(int(user_id))
            if user:
                return user
        except:
            pass
    
    # 如果没有用户ID，返回默认管理员用户（用于测试）
    admin_user = User.query.filter_by(username='admin').first()
    if admin_user:
        return admin_user
    
    # 如果连admin用户都没有，创建一个
    admin_user = User(
        username='admin',
        email='admin@example.com',
        password_hash='admin123',  # 实际应用中应该加密
        is_admin=True
    )
    db.session.add(admin_user)
    db.session.commit()
    return admin_user

# 用户模型
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    last_login = db.Column(db.DateTime, nullable=True)
    
    def is_authenticated(self):
        return True
    
    def is_active(self):
        return True
    
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)

# 用户操作日志模型
class UserLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50), nullable=False)  # 'document', 'folder', 'user'
    resource_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.String(500), nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 关系
    user = db.relationship('User', backref='logs')

# 文档模型
class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    original_filename = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    file_type = db.Column(db.String(50), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    folder_id = db.Column(db.Integer, db.ForeignKey('folder.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    user = db.relationship('User', backref=db.backref('documents', lazy=True))
    folder = db.relationship('Folder', backref=db.backref('documents', lazy=True))

# 文件夹模型
class Folder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('folder.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    user = db.relationship('User', backref=db.backref('folders', lazy=True))
    parent = db.relationship('Folder', remote_side=[id], backref=db.backref('subfolders', lazy=True))

# 用户加载器
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# API路由
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = User.query.filter_by(username=username).first()
    
    if user and user.password_hash == password:  # 简化处理，实际应该使用密码哈希
        # 更新最后登录时间
        user.last_login = datetime.now()
        db.session.commit()
        
        login_user(user)
        return jsonify({
            'success': True,
            'message': '登录成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_admin': user.is_admin
            }
        })
    else:
        return jsonify({
            'success': False,
            'message': '用户名或密码错误'
        }), 401

@app.route('/api/auth/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({
        'success': True,
        'message': '登出成功'
    })

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # 检查用户是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({
            'success': False,
            'message': '用户名已存在'
        }), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({
            'success': False,
            'message': '邮箱已存在'
        }), 400
    
    # 创建新用户
    user = User(
        username=username,
        email=email,
        password_hash=password  # 简化处理，实际应该使用密码哈希
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '注册成功'
    })

@app.route('/api/user/profile', methods=['GET'])
@login_required
def get_profile():
    return jsonify({
        'success': True,
        'user': {
            'id': current_user.id,
            'username': current_user.username,
            'email': current_user.email,
            'is_admin': current_user.is_admin,
            'created_at': current_user.created_at.isoformat()
        }
    })

@app.route('/api/documents', methods=['GET'])
def get_documents():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    documents = Document.query.filter_by(user_id=user.id).all()
    return jsonify({
        'success': True,
        'documents': [{
            'id': doc.id,
            'title': doc.title,
            'filename': doc.filename,
            'original_filename': doc.original_filename,
            'file_size': doc.file_size,
            'file_type': doc.file_type,
            'created_at': format_datetime_iso(doc.created_at),
            'updated_at': format_datetime_iso(doc.updated_at),
            'folder_id': doc.folder_id
        } for doc in documents]
    })

@app.route('/api/folders', methods=['GET'])
def get_folders():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    folders = Folder.query.filter_by(user_id=user.id).all()
    return jsonify({
        'success': True,
        'folders': [{
            'id': folder.id,
            'name': folder.name,
            'parent_id': folder.parent_id,
            'created_at': format_datetime_iso(folder.created_at)
        } for folder in folders]
    })

# 文档上传API
@app.route('/api/documents/upload', methods=['POST'])
def upload_document():
    print(f"收到上传请求: {request.method}")
    print(f"请求头: {dict(request.headers)}")
    print(f"表单数据: {dict(request.form)}")
    print(f"文件: {request.files}")
    
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            # 获取当前用户
            user = get_current_user()
            if not user:
                return jsonify({'success': False, 'message': '用户未找到'}), 401
            
            # 生成唯一文件名
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # 保存文件
            file.save(file_path)
            
            # 获取文件信息
            file_size = os.path.getsize(file_path)
            file_type = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
            
            # 获取文件夹ID
            folder_id = request.form.get('folder_id', None)
            if folder_id and folder_id != 'null' and folder_id != '':
                try:
                    folder_id = int(folder_id)
                except ValueError:
                    folder_id = None
            else:
                folder_id = None
            
            # 保存到数据库
            document = Document(
                title=filename.rsplit('.', 1)[0],  # 去掉扩展名作为标题
                filename=unique_filename,
                original_filename=filename,
                file_path=file_path,
                file_size=file_size,
                file_type=file_type,
                user_id=user.id,
                folder_id=folder_id
            )
            
            db.session.add(document)
            db.session.commit()
            
            # 记录操作日志
            log = UserLog(
                user_id=user.id,
                action='upload',
                resource_type='document',
                resource_id=document.id,
                details=f'上传文件: {document.original_filename}',
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent')
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': '文件上传成功',
                'document': {
                    'id': document.id,
                    'title': document.title,
                    'filename': document.original_filename,
                    'size': format_file_size(document.file_size),
                    'type': document.file_type.upper(),
                    'uploadTime': document.created_at.strftime('%Y-%m-%d %H:%M'),
                    'folder': '根目录' if not folder_id else '文件夹'
                }
            })
        
        return jsonify({'success': False, 'message': '不支持的文件类型'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': f'文件上传失败: {str(e)}'}), 500

# 文档下载API
@app.route('/api/documents/<int:document_id>/download', methods=['GET'])
def download_document(document_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    # 先查找文档是否存在（不限制用户）
    document = Document.query.filter_by(id=document_id).first()
    if not document:
        return jsonify({'success': False, 'message': '文档不存在'}), 404
    
    # 检查用户权限
    if document.user_id != user.id:
        # 如果是管理员，允许下载
        if user.is_admin:
            pass  # 管理员可以下载所有文档
        else:
            return jsonify({'success': False, 'message': '权限不足'}), 403
    
    if not os.path.exists(document.file_path):
        return jsonify({'success': False, 'message': '文件不存在'}), 404
    
    # 记录操作日志
    log = UserLog(
        user_id=user.id,
        action='download',
        resource_type='document',
        resource_id=document.id,
        details=f'下载文件: {document.original_filename}',
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(log)
    db.session.commit()
    
    return send_file(
        document.file_path,
        as_attachment=True,
        download_name=document.original_filename,
        mimetype='application/octet-stream'
    )

# 文档删除API
@app.route('/api/documents/<int:document_id>', methods=['DELETE'])
def delete_document(document_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    document = Document.query.filter_by(id=document_id, user_id=user.id).first()
    if not document:
        return jsonify({'success': False, 'message': '文档不存在'}), 404
    
    try:
        # 删除本地文件
        file_deleted = False
        if os.path.exists(document.file_path):
            try:
                os.remove(document.file_path)
                file_deleted = True
                print(f"✅ 本地文件删除成功: {document.file_path}")
            except OSError as e:
                print(f"⚠️ 本地文件删除失败: {document.file_path}, 错误: {str(e)}")
                # 即使文件删除失败，也继续删除数据库记录
        
        # 记录操作日志
        log = UserLog(
            user_id=user.id,
            action='delete',
            resource_type='document',
            resource_id=document.id,
            details=f'删除文件: {document.original_filename}',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(log)
        
        # 删除数据库记录
        db.session.delete(document)
        db.session.commit()
        
        message = '文档删除成功'
        if not file_deleted:
            message += '（数据库记录已删除，但本地文件可能仍存在）'
        
        return jsonify({'success': True, 'message': message})
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ 删除文档失败: {str(e)}")
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

# 批量删除文档API
@app.route('/api/documents/batch-delete', methods=['POST'])
def batch_delete_documents():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    try:
        data = request.get_json()
        document_ids = data.get('document_ids', [])
        
        if not document_ids:
            return jsonify({'success': False, 'message': '请选择要删除的文档'}), 400
        
        deleted_count = 0
        failed_files = []
        
        for doc_id in document_ids:
            document = Document.query.filter_by(id=doc_id, user_id=user.id).first()
            if document:
                # 删除本地文件
                if os.path.exists(document.file_path):
                    try:
                        os.remove(document.file_path)
                        print(f"✅ 批量删除文件成功: {document.file_path}")
                    except OSError as e:
                        print(f"⚠️ 批量删除文件失败: {document.file_path}, 错误: {str(e)}")
                        failed_files.append(document.original_filename)
                
                # 删除数据库记录
                db.session.delete(document)
                deleted_count += 1
        
        db.session.commit()
        
        message = f'成功删除 {deleted_count} 个文档'
        if failed_files:
            message += f'，但 {len(failed_files)} 个文件的本地文件删除失败'
        
        return jsonify({'success': True, 'message': message, 'deleted_count': deleted_count})
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ 批量删除失败: {str(e)}")
        return jsonify({'success': False, 'message': f'批量删除失败: {str(e)}'}), 500

# 清理孤立文件API（删除数据库中不存在但文件系统中存在的文件）
@app.route('/api/system/cleanup-orphaned-files', methods=['POST'])
def cleanup_orphaned_files():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    try:
        if not os.path.exists(UPLOAD_FOLDER):
            return jsonify({'success': True, 'message': '上传文件夹不存在', 'cleaned_count': 0})
        
        # 获取数据库中所有文件的路径
        documents = Document.query.filter_by(user_id=user.id).all()
        valid_file_paths = {doc.file_path for doc in documents}
        
        # 扫描上传文件夹中的所有文件
        orphaned_files = []
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(file_path) and file_path not in valid_file_paths:
                orphaned_files.append(file_path)
        
        # 删除孤立文件
        cleaned_count = 0
        for file_path in orphaned_files:
            try:
                os.remove(file_path)
                cleaned_count += 1
                print(f"✅ 清理孤立文件: {file_path}")
            except OSError as e:
                print(f"⚠️ 清理文件失败: {file_path}, 错误: {str(e)}")
        
        message = f'清理完成，删除了 {cleaned_count} 个孤立文件'
        return jsonify({'success': True, 'message': message, 'cleaned_count': cleaned_count})
        
    except Exception as e:
        print(f"❌ 清理孤立文件失败: {str(e)}")
        return jsonify({'success': False, 'message': f'清理失败: {str(e)}'}), 500

# 用户管理API（仅管理员）
@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    users = User.query.all()
    return jsonify({
        'success': True,
        'users': [{
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'is_admin': u.is_admin,
            'created_at': format_datetime_iso(u.created_at),
            'last_login': format_datetime_iso(u.last_login)
        } for u in users]
    })

@app.route('/api/admin/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    target_user = User.query.get(user_id)
    if not target_user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    try:
        data = request.get_json()
        
        # 更新用户信息
        if 'username' in data:
            target_user.username = data['username']
        if 'email' in data:
            target_user.email = data['email']
        if 'is_admin' in data:
            target_user.is_admin = data['is_admin']
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': '用户信息更新成功'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500

@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    if user_id == user.id:
        return jsonify({'success': False, 'message': '不能删除自己'}), 400
    
    target_user = User.query.get(user_id)
    if not target_user:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    try:
        # 删除用户的所有文档
        user_documents = Document.query.filter_by(user_id=user_id).all()
        for doc in user_documents:
            if os.path.exists(doc.file_path):
                try:
                    os.remove(doc.file_path)
                except OSError:
                    pass  # 忽略文件删除错误
            db.session.delete(doc)
        
        # 删除用户的所有文件夹
        user_folders = Folder.query.filter_by(user_id=user_id).all()
        for folder in user_folders:
            db.session.delete(folder)
        
        # 删除用户的操作记录
        user_logs = UserLog.query.filter_by(user_id=user_id).all()
        for log in user_logs:
            db.session.delete(log)
        
        # 删除用户
        db.session.delete(target_user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '用户删除成功'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@app.route('/api/admin/users/batch-delete', methods=['POST'])
def batch_delete_users():
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return jsonify({'success': False, 'message': '请选择要删除的用户'}), 400
        
        if user.id in user_ids:
            return jsonify({'success': False, 'message': '不能删除自己'}), 400
        
        deleted_count = 0
        for user_id in user_ids:
            target_user = User.query.get(user_id)
            if target_user:
                # 删除用户的所有文档
                user_documents = Document.query.filter_by(user_id=user_id).all()
                for doc in user_documents:
                    if os.path.exists(doc.file_path):
                        try:
                            os.remove(doc.file_path)
                        except OSError:
                            pass
                    db.session.delete(doc)
                
                # 删除用户的所有文件夹
                user_folders = Folder.query.filter_by(user_id=user_id).all()
                for folder in user_folders:
                    db.session.delete(folder)
                
                # 删除用户的操作记录
                user_logs = UserLog.query.filter_by(user_id=user_id).all()
                for log in user_logs:
                    db.session.delete(log)
                
                # 删除用户
                db.session.delete(target_user)
                deleted_count += 1
        
        db.session.commit()
        return jsonify({'success': True, 'message': f'成功删除 {deleted_count} 个用户'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'批量删除失败: {str(e)}'}), 500

# 操作记录API（仅管理员）
@app.route('/api/admin/user-logs', methods=['GET'])
def get_user_logs():
    user = get_current_user()
    if not user or not user.is_admin:
        return jsonify({'success': False, 'message': '权限不足'}), 403
    
    try:
        # 获取查询参数
        limit = request.args.get('limit', 50, type=int)
        action_type = request.args.get('action_type', '')
        search_text = request.args.get('search', '')
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        
        # 构建查询
        query = UserLog.query
        
        # 按操作类型筛选
        if action_type:
            query = query.filter(UserLog.action == action_type)
        
        # 按时间范围筛选
        if start_date:
            query = query.filter(UserLog.created_at >= start_date)
        if end_date:
            query = query.filter(UserLog.created_at <= end_date)
        
        # 按搜索文本筛选（用户名或操作内容）
        if search_text:
            query = query.join(User).filter(
                db.or_(
                    User.username.contains(search_text),
                    UserLog.details.contains(search_text)
                )
            )
        
        # 排序和限制
        logs = query.order_by(UserLog.created_at.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'logs': [{
                'id': log.id,
                'user_id': log.user_id,
                'username': log.user.username if log.user else '未知用户',
                'action': log.action,
                'resource_type': log.resource_type,
                'resource_id': log.resource_id,
                'details': log.details,
                'ip_address': log.ip_address,
                'user_agent': log.user_agent,
                'created_at': format_datetime_iso(log.created_at)
            } for log in logs]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取操作记录失败: {str(e)}'}), 500

# 文档编辑API
@app.route('/api/documents/<int:document_id>', methods=['PUT'])
def update_document(document_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    document = Document.query.filter_by(id=document_id, user_id=user.id).first()
    if not document:
        return jsonify({'success': False, 'message': '文档不存在'}), 404
    
    data = request.get_json()
    if 'title' in data:
        document.title = data['title']
    if 'folder_id' in data:
        document.folder_id = data['folder_id'] if data['folder_id'] else None
    
    document.updated_at = datetime.utcnow()
    
    # 记录操作日志
    log = UserLog(
        user_id=user.id,
        action='edit',
        resource_type='document',
        resource_id=document.id,
        details=f'编辑文档: {document.original_filename}',
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(log)
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': '文档更新成功'})

# 文件夹创建API
@app.route('/api/folders', methods=['POST'])
def create_folder():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    try:
        data = request.get_json()
        print(f"收到文件夹创建请求: {data}")  # 调试日志
        
        if not data:
            return jsonify({'success': False, 'message': '请求数据为空'}), 400
            
        name = data.get('name', '').strip()
        parent_id = data.get('parent_id')
        
        print(f"解析后的数据 - name: {name}, parent_id: {parent_id}")  # 调试日志
        
        if not name:
            return jsonify({'success': False, 'message': '文件夹名称不能为空'}), 400
        
        # 检查是否已存在同名文件夹
        existing_folder = Folder.query.filter_by(name=name, user_id=user.id, parent_id=data.get('parent_id')).first()
        if existing_folder:
            return jsonify({'success': False, 'message': '文件夹名称已存在'}), 400
        
        folder = Folder(
            name=name,
            user_id=user.id,
            parent_id=data.get('parent_id') if data.get('parent_id') else None
        )
        
        db.session.add(folder)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '文件夹创建成功',
            'folder': {
                'id': folder.id,
                'name': folder.name,
                'parent_id': folder.parent_id,
                'created_at': folder.created_at.isoformat()
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'创建文件夹失败: {str(e)}'}), 500

# 文件夹删除API
@app.route('/api/folders/<int:folder_id>', methods=['PUT'])
def update_folder(folder_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    
    folder = Folder.query.filter_by(id=folder_id, user_id=user.id).first()
    if not folder:
        return jsonify({'success': False, 'message': '文件夹不存在'}), 404
    
    try:
        data = request.get_json()
        
        # 更新文件夹名称
        if 'name' in data:
            folder.name = data['name']
        
        # 更新父文件夹
        if 'parent_id' in data:
            new_parent_id = data['parent_id']
            if new_parent_id:
                # 检查父文件夹是否存在且属于当前用户
                parent_folder = Folder.query.filter_by(id=new_parent_id, user_id=user.id).first()
                if not parent_folder:
                    return jsonify({'success': False, 'message': '父文件夹不存在'}), 400
                # 检查是否会造成循环引用
                if new_parent_id == folder_id:
                    return jsonify({'success': False, 'message': '不能将自己设为父文件夹'}), 400
                folder.parent_id = new_parent_id
            else:
                folder.parent_id = None
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '文件夹更新成功',
            'folder': {
                'id': folder.id,
                'name': folder.name,
                'parent_id': folder.parent_id,
                'created_at': folder.created_at.isoformat()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500

@app.route('/api/folders/<int:folder_id>', methods=['DELETE'])
def delete_folder(folder_id):
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    folder = Folder.query.filter_by(id=folder_id, user_id=user.id).first()
    if not folder:
        return jsonify({'success': False, 'message': '文件夹不存在'}), 404
    
    # 检查是否有子文件夹或文档
    sub_folders = Folder.query.filter_by(parent_id=folder_id, user_id=user.id).count()
    documents = Document.query.filter_by(folder_id=folder_id, user_id=user.id).count()
    
    if sub_folders > 0 or documents > 0:
        return jsonify({'success': False, 'message': '文件夹不为空，无法删除'}), 400
    
    db.session.delete(folder)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '文件夹删除成功'})

# 获取仪表盘统计数据API
@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    # 统计文档数量
    total_documents = Document.query.filter_by(user_id=user.id).count()
    
    # 统计文件夹数量
    total_folders = Folder.query.filter_by(user_id=user.id).count()
    
    # 统计用户数量（如果是管理员）
    total_users = User.query.count() if user.is_admin else 1
    
    # 统计本月上传的文档数量
    from datetime import datetime, date
    current_month = date.today().replace(day=1)
    monthly_uploads = Document.query.filter(
        Document.user_id == user.id,
        Document.created_at >= current_month
    ).count()
    
    print(f"仪表盘统计数据 - 用户ID: {user.id}, 文档数: {total_documents}, 文件夹数: {total_folders}, 用户数: {total_users}, 本月上传: {monthly_uploads}")  # 调试日志
    
    return jsonify({
        'success': True,
        'stats': {
            'total_documents': total_documents,
            'total_folders': total_folders,
            'total_users': total_users,
            'monthly_uploads': monthly_uploads
        }
    })

# 获取最近上传的文档API
@app.route('/api/documents/recent', methods=['GET'])
def get_recent_documents():
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': '用户未找到'}), 401
    limit = request.args.get('limit', 5, type=int)
    documents = Document.query.filter_by(user_id=user.id)\
        .order_by(Document.created_at.desc())\
        .limit(limit).all()
    
    return jsonify({
        'success': True,
        'documents': [{
            'id': doc.id,
            'name': doc.original_filename,
            'size': format_file_size(doc.file_size),
            'uploadTime': format_datetime_display(doc.created_at, '%Y-%m-%d %H:%M')
        } for doc in documents]
    })

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({'message': 'Flask API 运行正常！', 'status': 'success'})

# 前端路由处理 - 捕获所有非API路由，返回前端页面
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    print(f"🔍 前端路由请求: path='{path}'")
    
    # 如果是API路由，返回404（让Flask处理）
    if path.startswith('api/'):
        print(f"🔍 API路由请求，返回404")
        return jsonify({'error': 'API endpoint not found'}), 404
    
    # 检查文件是否存在
    if path and os.path.exists(os.path.join(FRONTEND_BUILD_DIR, path)):
        print(f"🔍 返回静态文件: {path}")
        return send_from_directory(FRONTEND_BUILD_DIR, path)
    
    # 其他情况返回前端首页（让React Router处理路由）
    print(f"🔍 返回前端首页: index.html")
    return send_from_directory(FRONTEND_BUILD_DIR, 'index.html')

if __name__ == '__main__':
    # 默认认为数据库结构已经在 SQL Server 中建立，不再每次启动都执行 db.create_all()
    # 如需在新环境初始化数据库结构，可设置环境变量 INIT_DB=1 再启动
    init_db = os.environ.get('INIT_DB', '0')
    if init_db == '1':
        with app.app_context():
            try:
                # 创建所有表
                db.create_all()
                print("✅ 数据库表创建完成")
                
                # 创建测试数据
                admin_user = User.query.filter_by(username='admin').first()
                if not admin_user:
                    admin_user = User(
                        username='admin',
                        email='admin@example.com',
                        password_hash='admin123',
                        is_admin=True
                    )
                    db.session.add(admin_user)
                    db.session.commit()
                    print("✅ 创建管理员用户: admin")
                else:
                    print(f"✅ 管理员用户已存在: {admin_user.username}")
                
                # 创建测试文件夹
                test_folder = Folder.query.filter_by(name='测试文件夹', user_id=admin_user.id).first()
                if not test_folder:
                    test_folder = Folder(
                        name='测试文件夹',
                        user_id=admin_user.id,
                        parent_id=None
                    )
                    db.session.add(test_folder)
                    db.session.commit()
                    print("✅ 创建测试文件夹")
                else:
                    print(f"✅ 测试文件夹已存在: {test_folder.name}")
                
                # 创建测试文档
                test_doc = Document.query.filter_by(title='测试文档', user_id=admin_user.id).first()
                if not test_doc:
                    test_doc = Document(
                        title='测试文档',
                        filename='test_doc.txt',
                        original_filename='测试文档.txt',
                        file_path='backend/uploads/test_doc.txt',
                        file_size=1024,
                        file_type='txt',
                        user_id=admin_user.id,
                        folder_id=test_folder.id
                    )
                    db.session.add(test_doc)
                    db.session.commit()
                    print("✅ 创建测试文档")
                else:
                    print(f"✅ 测试文档已存在: {test_doc.title}")
                    
            except Exception as e:
                print(f"❌ 数据库初始化失败: {str(e)}")
    else:
        print("ℹ️ 检测到 SQL Server 中已存在表结构，跳过 db.create_all()，直接使用现有数据。")
    
    # 获取本机IP地址
    import socket
    def get_local_ip():
        try:
            # 连接到一个外部地址来获取本机IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    local_ip = get_local_ip()
    
    # 检查SSL证书文件是否存在
    cert_file = 'cert.pem'
    key_file = 'key.pem'
    
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print("🔒 SSL证书已准备就绪")
        print("🌐 访问地址:")
        print(f"   - HTTP:  http://localhost:5000")
        print(f"   - HTTP:  http://{local_ip}:5000 (局域网)")
        print(f"   - HTTPS: https://localhost:8443")
        print(f"   - HTTPS: https://{local_ip}:8443 (局域网)")
        print("⚠️  浏览器可能显示证书不受信任警告，请点击'高级'->'继续访问'")
        print("🔄 同时启动HTTP和HTTPS服务...")
        
        # 启动HTTP和HTTPS服务器
        import threading
        import time
        
        def start_https_server():
            print("🔒 启动HTTPS服务器...")
            try:
                app.run(debug=False, host='0.0.0.0', port=8443, ssl_context=(cert_file, key_file))
            except Exception as e:
                print(f"❌ HTTPS服务启动失败: {e}")
        
        def start_http_server():
            time.sleep(2)  # 等待HTTPS服务启动
            print("🌐 启动HTTP服务器...")
            try:
                app.run(debug=False, host='0.0.0.0', port=5000)
            except Exception as e:
                print(f"❌ HTTP服务启动失败: {e}")
        
        # 启动HTTPS服务线程
        https_thread = threading.Thread(target=start_https_server, daemon=True)
        https_thread.start()
        
        # 启动HTTP服务线程
        http_thread = threading.Thread(target=start_http_server, daemon=True)
        http_thread.start()
        
        # 保持主线程运行
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 服务已停止")
    else:
        print("⚠️  SSL证书文件不存在，启动HTTP服务器...")
        print("🌐 HTTP访问地址:")
        print(f"   - http://localhost:5000")
        print(f"   - http://{local_ip}:5000 (局域网)")
        
        # 启动HTTP服务器
        app.run(debug=True, host='0.0.0.0', port=5000)
