#!/bin/bash

echo "启动在线文档管理系统..."
echo

echo "正在启动后端服务..."
cd backend
gnome-terminal -- bash -c "source venv/bin/activate && python app.py; exec bash" &

echo "等待后端服务启动..."
sleep 3

echo "正在启动前端服务..."
cd ../frontend
gnome-terminal -- bash -c "npm start; exec bash" &

echo
echo "系统启动完成！"
echo "前端地址: http://localhost:3000"
echo "后端API: http://localhost:5000"
echo
echo "默认管理员账号:"
echo "用户名: admin"
echo "密码: admin123"
echo
