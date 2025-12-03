import os
import base64
import logging
import requests
import pyautogui
from handle.loader import load_config

logger = logging.getLogger('截图OCR')
config = load_config()

def take_screenshot(save_dir: str = None) -> str:
    """进行屏幕截图并返回图片文件路径"""
    try:
        logger.info("开始进行屏幕截图...")
        if save_dir is None:
            # 获取当前运行目录
            current_dir = os.getcwd()
            save_dir = os.path.join(current_dir, 'tem')
        # 检查目录是否存在，不存在则创建
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        file_path = os.path.join(save_dir, 'screenshot.png')
        # 确保路径使用反斜杠
        file_path = os.path.normpath(file_path)
        # 执行截图
        screenshot = pyautogui.screenshot()
        # 保存截图（使用压缩优化）
        screenshot.save(file_path, optimize=True, quality=85)
        logger.info(f"屏幕截图已保存到 {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"屏幕截图失败: {e}")
        raise

def compress_image(image_path: str, max_width: int = 1920, max_height: int = 1080, quality: int = 75) -> str:
    """压缩图片并返回压缩后的文件路径"""
    try:
        from PIL import Image
        
        # 打开原始图片
        with Image.open(image_path) as img:
            # 获取原始尺寸
            width, height = img.size
            
            # 计算缩放比例
            if width > max_width or height > max_height:
                ratio = min(max_width / width, max_height / height)
                new_width = int(width * ratio)
                new_height = int(height * ratio)
                
                # 调整图片尺寸
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                logger.info(f"图片尺寸从 {width}x{height} 压缩到 {new_width}x{new_height}")
            
            # 生成压缩后的文件路径
            compressed_path = image_path.replace('.png', '_compressed.jpg')
            
            # 保存为JPEG格式（更小的文件大小）
            if img.mode in ('RGBA', 'LA'):
                # 如果图片有透明通道，转换为RGB
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1])
                img = background
            
            # 保存压缩后的图片
            img.save(compressed_path, 'JPEG', optimize=True, quality=quality)
            
            # 计算压缩率
            original_size = os.path.getsize(image_path)
            compressed_size = os.path.getsize(compressed_path)
            compression_ratio = (1 - compressed_size / original_size) * 100
            
            logger.info(f"图片压缩完成: {original_size/1024:.1f}KB -> {compressed_size/1024:.1f}KB (压缩率: {compression_ratio:.1f}%)")
            
            return compressed_path
            
    except Exception as e:
        logger.error(f"图片压缩失败: {e}")
        # 压缩失败时返回原图路径
        return image_path

def image_to_base64(image_path: str) -> str:
    """将图片转换为base64编码"""
    try:
        # 先压缩图片
        compressed_path = compress_image(image_path)
        
        with open(compressed_path, "rb") as image_file:
            base64_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        # 清理临时压缩文件（如果不是原图）
        if compressed_path != image_path and os.path.exists(compressed_path):
            os.remove(compressed_path)
            
        return base64_data
    except Exception as e:
        logger.error(f"图片转base64失败: {e}")
        raise

def call_siliconflow_ocr(image_base64: str) -> str:
    """调用硅基流动OCR API进行文字识别"""
    try:
        api_key = config['ocr']['api_key']
        api_url = config['ocr']['api_url']
        model = config['ocr']['model']
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        },
                        {
                            "type": "text",
                            "text": "请识别这张图片中的所有文字内容，包括中文、英文、数字和符号。请准确提取所有可见的文字信息。"
                        }
                    ]
                }
            ],
            "max_tokens": 4000,
            "temperature": 0.1
        }
        
        logger.info("正在调用硅基流动OCR API...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                ocr_text = result['choices'][0]['message']['content']
                logger.info("OCR识别成功")
                return ocr_text
            else:
                raise Exception("API响应格式异常")
        else:
            error_msg = f"OCR API调用失败，状态码: {response.status_code}, 响应: {response.text}"
            logger.error(error_msg)
            raise Exception(error_msg)
            
    except requests.exceptions.Timeout:
        error_msg = "OCR API调用超时"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        logger.error(f"OCR API调用异常: {e}")
        raise

def screenshot_and_ocr(screenshot_path: str = None, save_dir: str = None) -> dict:
    """截图并调用OCR API识别文字
    
    Args:
        screenshot_path: 已有的截图路径，如果提供则直接使用，否则进行截图
        save_dir: 截图保存目录（仅在需要截图时使用）
    """
    try:
        # 1. 截图或使用已有截图
        if screenshot_path is None:
            screenshot_path = take_screenshot(save_dir)
        else:
            logger.info(f"使用已有截图: {screenshot_path}")
        
        # 2. 转换为base64
        base64_image = image_to_base64(screenshot_path)
        
        # 3. 调用OCR API
        ocr_result = call_siliconflow_ocr(base64_image)
        
        return {
            'success': True,
            'screenshot_path': screenshot_path,
            'ocr_result': ocr_result,
            'message': 'OCR识别成功'
        }
        
    except Exception as e:
        logger.error(f"截图OCR流程失败: {e}")
        return {
            'success': False,
            'screenshot_path': None,
            'ocr_result': '',
            'message': f'OCR识别失败: {str(e)}'
        }