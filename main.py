#!/usr/bin/env python3
"""
小智AI MCP OCR扩展服务
提供截图OCR功能，集成硅基流动DeepSeek-OCR模型
"""

import sys
import json
import logging
from mcp.server.fastmcp import FastMCP
from services.register import register

# 创建MCP服务器实例
mcp = FastMCP("xiaozhi-mcp-ocr")

def main():
    """主函数"""
    try:
        # 注册所有工具
        register(mcp)
        
        # 运行MCP服务器
        mcp.run(transport="stdio")
        
    except Exception as e:
        logging.error(f"MCP服务器运行异常: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()