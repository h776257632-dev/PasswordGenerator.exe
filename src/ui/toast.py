"""
Toast 通知组件
CustomTkinter 版本的非模态 Toast 通知
"""

import customtkinter as ctk
from typing import Literal


class Toast(ctk.CTkFrame):
    """非模态 Toast 通知，自动消失"""
    
    # 样式预设
    STYLES = {
        "success": {"bg": "#22c55e", "icon": "✓"},
        "error":   {"bg": "#ef4444", "icon": "✕"},
        "warning": {"bg": "#f59e0b", "icon": "⚠"},
        "info":    {"bg": "#3b82f6", "icon": "ℹ"},
    }
    
    def __init__(
        self,
        master,
        message: str,
        style: Literal["success", "error", "warning", "info"] = "success",
        duration: int = 2500,
    ):
        preset = self.STYLES.get(style, self.STYLES["info"])
        
        super().__init__(
            master,
            fg_color=preset["bg"],
            corner_radius=8,
        )
        
        # 内容标签
        self.label = ctk.CTkLabel(
            self,
            text=f" {preset['icon']}  {message} ",
            text_color="#ffffff",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.label.pack(padx=16, pady=10)
        
        # 定位到父窗口底部中央
        self._position_toast()
        
        # 定时消失
        self.after(duration, self._fade_out)
    
    def _position_toast(self):
        """定位到窗口底部中央"""
        self.update_idletasks()
        
        parent = self.master
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        toast_width = self.winfo_reqwidth()
        toast_height = self.winfo_reqheight()
        
        x = (parent_width - toast_width) // 2
        y = parent_height - toast_height - 80
        
        self.place(x=x, y=y)
        self.lift()  # 确保在最上层
    
    def _fade_out(self):
        """淡出并销毁"""
        self.destroy()


def show_toast(
    master,
    message: str,
    style: Literal["success", "error", "warning", "info"] = "success",
    duration: int = 2500,
):
    """
    显示 Toast 通知的便捷函数
    
    Args:
        master: 父窗口
        message: 消息内容
        style: 样式类型 (success/error/warning/info)
        duration: 显示时长 (毫秒)
    """
    Toast(master, message, style, duration)
