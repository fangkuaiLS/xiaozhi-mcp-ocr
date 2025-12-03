import io
import sys
import logging
from mcp.server.fastmcp import FastMCP
from utils.ocr.tools import register_ocr

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def register(mcp: FastMCP):
    """集中注册所有OCR相关工具"""
    logger = logging.getLogger('集中注册')
    logger.info("进行OCR工具注册...")
    
    # 注册OCR工具
    register_ocr(mcp)
    
    logger.info("所有OCR工具注册完成")