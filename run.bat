@echo off
chcp 65001 >nul
echo 启动小智AI MCP OCR扩展服务...

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

REM 安装依赖
pip install -r requirements.txt

REM 启动MCP管道服务
python mcp_pipe.py main.py

pause