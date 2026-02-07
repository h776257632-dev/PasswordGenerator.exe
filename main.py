"""
密码/字典生成器
基于 CustomTkinter 的专业级密码生成工具

功能特性:
- 支持 %d, %l, %u 等占位符模板语法
- 全组合生成和随机生成模式
- 流式写入，支持大文件
- 实时预览和熵值计算
- 多线程生成，UI 不卡顿
"""

# ============================================================
# CRITICAL: Windows High-DPI Awareness
# MUST be called BEFORE any GUI imports to ensure crisp rendering
# ============================================================
import os
import sys


def enable_high_dpi():
    """Enable crisp rendering on Windows High-DPI displays."""
    if os.name == 'nt':  # Windows only
        try:
            from ctypes import windll
            # SetProcessDpiAwareness(2) = Per-monitor DPI aware (best quality)
            windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                # Fallback for older Windows versions
                windll.user32.SetProcessDPIAware()
            except Exception:
                pass


# Call immediately at startup, BEFORE importing CustomTkinter
enable_high_dpi()
# ============================================================

import traceback

# 添加 src 目录到路径
if getattr(sys, 'frozen', False):
    # 打包后环境
    base_path = os.path.dirname(sys.executable)
else:
    # 开发环境
    base_path = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, base_path)

from src.ui.main_window import MainWindow


def setup_exception_handler():
    """设置全局异常处理"""
    def exception_hook(exc_type, exc_value, exc_tb):
        error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
        print(error_msg, file=sys.stderr)
        
        # 尝试显示错误对话框
        try:
            from tkinter import messagebox
            messagebox.showerror("程序错误", f"发生未处理的异常:\n\n{exc_value}")
        except:
            pass
    
    sys.excepthook = exception_hook


def main():
    """程序入口"""
    setup_exception_handler()
    
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
