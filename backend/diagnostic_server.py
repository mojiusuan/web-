#!/usr/bin/env python3
"""
简化的诊断服务器
用于测试API连接和数据获取
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app, origins=['http://localhost:3000', 'https://localhost:3000'], supports_credentials=True)

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({
        'message': 'Flask API 运行正常！', 
        'status': 'success',
        'timestamp': '2025-10-05 18:30:00'
    })

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    print("📊 收到仪表盘统计请求")
    return jsonify({
        'success': True,
        'stats': {
            'total_documents': 5,
            'total_folders': 2,
            'total_users': 1,
            'monthly_uploads': 3
        }
    })

@app.route('/api/documents/recent', methods=['GET'])
def get_recent_documents():
    print("📄 收到最近文档请求")
    return jsonify({
        'success': True,
        'documents': [
            {
                'id': 1,
                'name': '测试文档1.txt',
                'size': '1.2KB',
                'uploadTime': '2025-10-05 18:00'
            },
            {
                'id': 2,
                'name': '测试文档2.pdf',
                'size': '2.5KB',
                'uploadTime': '2025-10-05 17:30'
            }
        ]
    })

@app.route('/api/documents', methods=['GET'])
def get_documents():
    print("📋 收到文档列表请求")
    return jsonify({
        'success': True,
        'documents': [
            {
                'id': 1,
                'title': '测试文档1',
                'filename': 'test1.txt',
                'original_filename': '测试文档1.txt',
                'file_size': 1024,
                'file_type': 'txt',
                'created_at': '2025-10-05T18:00:00',
                'updated_at': '2025-10-05T18:00:00',
                'folder_id': None
            },
            {
                'id': 2,
                'title': '测试文档2',
                'filename': 'test2.pdf',
                'original_filename': '测试文档2.pdf',
                'file_size': 2560,
                'file_type': 'pdf',
                'created_at': '2025-10-05T17:30:00',
                'updated_at': '2025-10-05T17:30:00',
                'folder_id': 1
            }
        ]
    })

@app.route('/api/folders', methods=['GET'])
def get_folders():
    print("📁 收到文件夹列表请求")
    return jsonify({
        'success': True,
        'folders': [
            {
                'id': 1,
                'name': '测试文件夹',
                'parent_id': None,
                'created_at': '2025-10-05T16:00:00'
            }
        ]
    })

@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    print("👥 收到用户列表请求")
    return jsonify({
        'success': True,
        'users': [
            {
                'id': 1,
                'username': 'admin',
                'email': 'admin@example.com',
                'is_admin': True,
                'created_at': '2025-10-05T00:00:00',
                'last_login': '2025-10-05T18:00:00'
            }
        ]
    })

@app.route('/api/admin/user-logs', methods=['GET'])
def get_user_logs():
    print("📝 收到操作日志请求")
    return jsonify({
        'success': True,
        'logs': [
            {
                'id': 1,
                'user_id': 1,
                'username': 'admin',
                'action': 'upload',
                'resource_type': 'document',
                'resource_id': 1,
                'details': '上传文件: 测试文档1.txt',
                'ip_address': '127.0.0.1',
                'user_agent': 'Mozilla/5.0',
                'created_at': '2025-10-05T18:00:00'
            }
        ]
    })

if __name__ == '__main__':
    print("🚀 启动诊断服务器...")
    print("🌐 HTTP访问地址: http://localhost:5000")
    print("📝 测试API: http://localhost:5000/api/test")
    print("📊 仪表盘API: http://localhost:5000/api/dashboard/stats")
    print("📄 文档API: http://localhost:5000/api/documents")
    print("📁 文件夹API: http://localhost:5000/api/folders")
    print("👥 用户API: http://localhost:5000/api/admin/users")
    print("📝 日志API: http://localhost:5000/api/admin/user-logs")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
