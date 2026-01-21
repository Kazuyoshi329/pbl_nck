#!/bin/bash

# 定义颜色输出，让日志更清晰
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== 启动回收系统服务 ===${NC}"

# 1. 启动 API 服务器 (后台运行)
echo "正在启动 API Server (api.py)..."
python api.py &
API_PID=$! # 获取上一个后台进程的 ID

# 等待 2 秒，确保 API 端口已经准备好（可选）
sleep 2

# 2. 启动 Streamlit 前端 (后台运行)
echo "正在启动 Streamlit Frontend (app.py)..."
streamlit run ui.py &
STREAMLIT_PID=$! # 获取上一个后台进程的 ID

echo -e "${GREEN}=== 服务已全部启动 ===${NC}"
echo "API PID: $API_PID"
echo "Streamlit PID: $STREAMLIT_PID"
echo "按 Ctrl+C 停止所有服务..."

# 3. 定义清理函数：当脚本接收到关闭信号时执行
cleanup() {
    echo ""
    echo -e "${GREEN}正在停止服务...${NC}"

    # 杀死 API 进程
    if ps -p $API_PID > /dev/null; then
        echo "Stopping API Server (PID: $API_PID)..."
        kill $API_PID
    fi

    # 杀死 Streamlit 进程
    if ps -p $STREAMLIT_PID > /dev/null; then
        echo "Stopping Streamlit (PID: $STREAMLIT_PID)..."
        kill $STREAMLIT_PID
    fi

    echo "已退出。"
    exit
}

# 捕获 SIGINT 信号 (即 Ctrl+C)
trap cleanup SIGINT

# 挂起脚本，等待子进程结束
wait