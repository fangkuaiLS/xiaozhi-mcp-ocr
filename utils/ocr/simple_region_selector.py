"""
简单的区域选择器，避免Tkinter线程问题
支持打开/关闭框选模式
"""
import tkinter as tk
from tkinter import ttk
import time
import os
import tempfile
import json
import sys
import threading

class SimpleRegionSelector:
    def __init__(self):
        self.root = None
        self.canvas = None
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.selected_region = None
        self.is_running = False
        self.selection_thread = None
        self.last_selected_region = None
        
    def select_region(self):
        """选择屏幕区域"""
        try:
            # 创建全屏透明窗口
            self.root = tk.Tk()
            self.root.attributes('-fullscreen', True)
            self.root.attributes('-alpha', 0.1)  # 更透明的背景，提高可见性
            self.root.configure(bg='black')
            
            # 禁用窗口动画和装饰，提高响应速度
            self.root.overrideredirect(True)
            
            # 设置窗口为顶层窗口，确保显示在最前面
            self.root.attributes('-topmost', True)
            
            # 创建画布 - 使用白色背景提高对比度
            self.canvas = tk.Canvas(self.root, cursor='cross', highlightthickness=0, bg='black')
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # 绑定事件
            self.canvas.bind('<ButtonPress-1>', self.on_button_press)
            self.canvas.bind('<B1-Motion>', self.on_mouse_drag)
            self.canvas.bind('<ButtonRelease-1>', self.on_button_release)
            self.root.bind('<Escape>', self.on_escape)
            
            # 显示提示
            self.show_instructions()
            
            # 强制更新窗口，确保显示完整
            self.root.update_idletasks()
            self.root.update()
            
            # 启动主循环
            self.root.mainloop()
            
            return self.selected_region
            
        except Exception as e:
            print(f"区域选择失败: {e}")
            return None
        finally:
            if self.root:
                self.root.destroy()
    
    def show_instructions(self):
        """显示操作提示"""
        if self.canvas:
            self.canvas.create_text(
                self.root.winfo_screenwidth() // 2,
                50,
                text="拖动鼠标选择区域，松开鼠标立即截图，按Esc取消",
                fill='white',
                font=('Arial', 16, 'bold'),
                anchor=tk.CENTER
            )
    
    def on_button_press(self, event):
        """鼠标按下事件"""
        self.start_x = event.x
        self.start_y = event.y
        
        # 确保坐标在画布范围内
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width > 0 and canvas_height > 0:
            self.start_x = max(0, min(self.start_x, canvas_width - 1))
            self.start_y = max(0, min(self.start_y, canvas_height - 1))
        
        # 创建矩形
        if self.rect:
            self.canvas.delete(self.rect)
        
        # 使用更粗的红色边框，提高可见性
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='#FF0000', width=4, dash=(5, 2),  # 红色，4像素宽，虚线效果
            fill='#FF0000',  # 添加填充色，提高可见性
            stipple='gray50'  # 半透明填充
        )
    
    def on_mouse_drag(self, event):
        """鼠标拖动事件"""
        if self.rect and self.start_x is not None and self.start_y is not None:
            # 获取当前鼠标位置
            current_x = event.x
            current_y = event.y
            
            # 确保坐标在画布范围内
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 0 and canvas_height > 0:
                current_x = max(0, min(current_x, canvas_width - 1))
                current_y = max(0, min(current_y, canvas_height - 1))
            
            # 更新矩形坐标
            self.canvas.coords(
                self.rect, self.start_x, self.start_y, current_x, current_y
            )
            
            # 强制立即重绘画布，确保矩形显示完整
            self.canvas.update_idletasks()
            self.canvas.update()
    
    def on_button_release(self, event):
        """鼠标释放事件 - 松开鼠标立即确认截图"""
        if self.rect:
            coords = self.canvas.coords(self.rect)
            if len(coords) == 4:
                x1, y1, x2, y2 = coords
                # 确保坐标正确（从左到右，从上到下）
                x1, x2 = min(x1, x2), max(x1, x2)
                y1, y2 = min(y1, y2), max(y1, y2)
                
                # 检查区域大小（最小10x10像素）
                if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
                    self.selected_region = (int(x1), int(y1), int(x2), int(y2))
                    self.root.quit()
    
    def update_instructions(self):
        """更新操作提示（兼容性方法）"""
        # 这个方法是为了兼容旧代码，实际上不需要做任何操作
        pass
    
    def on_escape(self, event):
        """Esc键取消"""
        self.selected_region = None
        self.root.quit()
    
    def open_selection(self):
        """打开框选模式"""
        if self.is_running:
            return {"status": "already_open", "message": "框选模式已开启"}
        
        self.is_running = True
        self.selected_region = None
        
        def selection_thread():
            try:
                # 创建新的Tkinter实例，避免线程冲突
                selector = SimpleRegionSelector()
                region = selector.select_region()
                if region:
                    self.last_selected_region = region
                    # 保存区域到临时文件
                    temp_file = os.path.join(tempfile.gettempdir(), 'xiaozhi_region_selection.json')
                    data = {'region': region, 'timestamp': time.time()}
                    with open(temp_file, 'w', encoding='utf-8') as f:
                        json.dump(data, f)
                    print(f"区域选择完成: {region}")
                else:
                    print("区域选择已取消")
            except Exception as e:
                print(f"框选失败: {e}")
            finally:
                self.is_running = False
        
        self.selection_thread = threading.Thread(target=selection_thread)
        self.selection_thread.daemon = True
        self.selection_thread.start()
        
        return {"status": "opened", "message": "框选模式已开启，请拖动鼠标选择区域"}
    
    # 删除关闭框选功能，框选工具会自动关闭
    
    def get_last_selection(self):
        """获取最后一次选择的区域"""
        if self.last_selected_region:
            return {"status": "success", "region": self.last_selected_region}
        else:
            # 尝试从临时文件读取
            temp_file = os.path.join(tempfile.gettempdir(), 'xiaozhi_region_selection.json')
            if os.path.exists(temp_file):
                try:
                    with open(temp_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self.last_selected_region = tuple(data['region'])
                        return {"status": "success", "region": self.last_selected_region}
                except Exception as e:
                    print(f"读取区域文件失败: {e}")
            
            return {"status": "no_selection", "message": "没有可用的区域选择"}
    



def main():
    """主函数"""
    try:
        selector = SimpleRegionSelector()
        time.sleep(0.5)  # 给用户准备时间
        
        region = selector.select_region()
        if region:
            # 保存区域到临时文件
            temp_file = os.path.join(tempfile.gettempdir(), 'xiaozhi_region_selection.json')
            data = {'region': region, 'timestamp': time.time()}
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            print(f"区域已选择: {region}")
        else:
            print("框选已取消")
    except Exception as e:
        print(f"框选失败: {e}")


if __name__ == "__main__":
    main()