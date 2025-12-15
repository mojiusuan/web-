from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({'message': 'Flask API 运行正常！', 'status': 'success'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({
        'success': True,
        'message': '登录成功',
        'user': {
            'id': 1,
            'username': 'admin',
            'email': 'admin@example.com',
            'is_admin': True
        }
    })

if __name__ == '__main__':
    print("正在启动Flask服务器...")
    print("服务器地址: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
