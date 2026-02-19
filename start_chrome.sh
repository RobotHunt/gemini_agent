#!/bin/bash
# 一键启动 Chrome 调试模式
# 使用方法: ./start_chrome.sh
# 代理设置: PROXY_SERVER="http://127.0.0.1:7890" ./start_chrome.sh
# 注意: 第一次运行需要手动登录 Gemini，之后会记住登录状态

CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEBUG_PORT=9222
# 使用独立的调试专用目录（Chrome 不允许 CDP 使用默认目录）
# 登录信息会保存在这里，只需登录一次
USER_DATA_DIR="$HOME/.chrome-debug-profile"

echo "⏹  正在关闭所有 Chrome 进程..."
pkill -f "Google Chrome" 2>/dev/null
sleep 2

# 创建调试用数据目录
mkdir -p "$USER_DATA_DIR"

echo "🚀 正在以调试模式启动 Chrome (端口 $DEBUG_PORT)..."

# 如果设置了 PROXY_SERVER 环境变量，则添加代理配置
PROXY_ARGS=""
if [ -n "$PROXY_SERVER" ]; then
    echo "🌐 使用代理: $PROXY_SERVER"
    PROXY_ARGS="--proxy-server=$PROXY_SERVER"
fi

"$CHROME_PATH" \
    --remote-debugging-port=$DEBUG_PORT \
    --user-data-dir="$USER_DATA_DIR" \
    --no-first-run \
    --no-default-browser-check \
    $PROXY_ARGS \
    &>/dev/null &

sleep 4

# 检查是否启动成功
if curl -s "http://localhost:$DEBUG_PORT/json/version" > /dev/null 2>&1; then
    echo "✅ Chrome 调试模式已就绪！端口: $DEBUG_PORT"
    echo ""
    if [ ! -f "$USER_DATA_DIR/.gemini_logged_in" ]; then
        echo "👉 首次使用，请在弹出的 Chrome 中登录 https://gemini.google.com"
        echo "👉 登录完毕后，回到终端运行: python3 local_agent.py"
        echo "   (之后不需要重复登录)"
    else
        echo "👉 Chrome 已就绪，可以运行: python3 local_agent.py"
    fi
else
    echo "❌ Chrome 启动失败，请确保没有其他 Chrome 实例在运行"
    echo "   尝试: killall 'Google Chrome' && ./start_chrome.sh"
    exit 1
fi
