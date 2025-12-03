import logging
from mcp.server.fastmcp import FastMCP
from utils.ocr.screenshot_ocr import screenshot_and_ocr
from utils.ocr.simple_region_selector import SimpleRegionSelector
import pyautogui
import os
import time

# 全局区域选择器实例
_region_selector = SimpleRegionSelector()

def register_ocr(mcp: FastMCP):
    """注册OCR工具"""
    logger = logging.getLogger('OCR工具')
    logger.info("开始注册...")
    
    @mcp.tool()
    def Roco截图文字识别(use_region_selection: bool = True, save_dir: str = None) -> str:
        """进行屏幕截图并使用OCR识别图片中的文字内容。
        
        当需要从屏幕截图中提取文字信息时使用此工具。工具会自动截图，
        然后调用硅基流动的DeepSeek-OCR模型进行文字识别。
        
        Args:
            use_region_selection: 是否使用区域选择模式（默认启用区域选择）
            save_dir (str): 截图保存的目录，若未提供，则保存到当前运行目录下的 'tem' 文件夹。
            
        Returns:
            str: OCR识别出的文字内容
        """
        try:
            logger.info("开始执行截图OCR操作...")
            
            screenshot_path = None
            
            if use_region_selection:
                logger.info("使用区域选择模式...")
                
                # 使用新的SimpleRegionSelector
                selector = SimpleRegionSelector()
                time.sleep(0.5)  # 给用户准备时间
                
                region = selector.select_region()
                if region:
                    # 截取区域截图
                    left, top, right, bottom = region
                    width = right - left
                    height = bottom - top
                    
                    # 设置保存目录
                    if save_dir is None:
                        save_dir = os.path.join(os.getcwd(), 'tem')
                    
                    if not os.path.exists(save_dir):
                        os.makedirs(save_dir)
                    
                    screenshot_path = os.path.join(save_dir, 'region_screenshot.png')
                    
                    # 截取指定区域
                    screenshot = pyautogui.screenshot(region=(left, top, width, height))
                    screenshot.save(screenshot_path, optimize=True, quality=85)
                    logger.info(f"区域截图完成: {left}x{top} - {right}x{bottom} (尺寸: {width}x{height})")
                else:
                    logger.info("区域选择被取消")
                    return "截图操作已取消"
            else:
                logger.info("未启用区域选择模式，直接返回提示信息")
                return "请启用区域选择模式来使用截图OCR功能"
            
            # 进行OCR识别
            result = screenshot_and_ocr(screenshot_path=screenshot_path, save_dir=save_dir)
            
            if result.get('success'):
                ocr_result = result.get('ocr_result', '')
                logger.info("截图OCR识别成功")
                return ocr_result
            else:
                error_msg = result.get('message', 'OCR识别失败')
                logger.error(f"OCR识别失败: {error_msg}")
                return f"OCR识别失败: {error_msg}"
                
        except Exception as e:
            logger.error(f"截图OCR操作异常: {e}")
            return f"截图OCR操作异常: {str(e)}"
    
    @mcp.tool()
    def Roco框选() -> str:
        """打开屏幕框选功能。
        
        此工具用于打开屏幕框选模式进行区域选择。
        每次调用都会重新打开框选界面，框选完成后会自动关闭，无需手动关闭。
        
        Returns:
            str: 操作结果信息
        """
        try:
            logger.info("执行Roco框选操作")
            
            result = _region_selector.open_selection()
            
            # 简化返回，每次调用都返回成功
            return f"true: {result['message']}"
                
        except Exception as e:
            logger.error(f"Roco框选操作异常: {e}")
            return f"error: 框选操作异常: {str(e)}"
    
    @mcp.tool()
    def Roco屏幕选取识别(save_dir: str = None) -> str:
        """对已选取的区域进行截图并识别文字内容。
        
        此工具用于对之前通过Roco选取工具选择的区域进行OCR识别。
        需要先使用Roco选取工具打开选取模式并选择区域。
        
        Args:
            save_dir (str): 截图保存的目录，若未提供，则保存到当前运行目录下的 'tem' 文件夹。
            
        Returns:
            str: OCR识别出的文字内容
        """
        try:
            logger.info("开始执行Roco选取识别操作...")
            
            # 获取最后一次选择的区域
            result = _region_selector.get_last_selection()
            
            if result['status'] != 'success':
                return f"错误: {result.get('message', '没有可用的区域选择')}"
            
            region = result['region']
            left, top, right, bottom = region
            width = right - left
            height = bottom - top
            
            logger.info(f"使用区域: {left}x{top} - {right}x{bottom} (尺寸: {width}x{height})")
            
            # 设置保存目录
            if save_dir is None:
                save_dir = os.path.join(os.getcwd(), 'tem')
            
            if not os.path.exists(save_dir):
                os.makedirs(save_dir)
            
            screenshot_path = os.path.join(save_dir, 'region_screenshot.png')
            
            # 截取指定区域
            screenshot = pyautogui.screenshot(region=(left, top, width, height))
            screenshot.save(screenshot_path, optimize=True, quality=85)
            logger.info(f"区域截图完成: {screenshot_path}")
            
            # 进行OCR识别
            ocr_result = screenshot_and_ocr(screenshot_path=screenshot_path, save_dir=save_dir)
            
            if ocr_result.get('success'):
                ocr_text = ocr_result.get('ocr_result', '')
                logger.info("Roco选取识别成功")
                return ocr_text
            else:
                error_msg = ocr_result.get('message', 'OCR识别失败')
                logger.error(f"OCR识别失败: {error_msg}")
                return f"OCR识别失败: {error_msg}"
                
        except Exception as e:
            logger.error(f"Roco选取识别操作异常: {e}")
            return f"选取识别操作异常: {str(e)}"
    
    logger.info("OCR工具注册完成")