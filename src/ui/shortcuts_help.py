"""
快捷键帮助对话框
显示所有可用的键盘快捷键
"""

import customtkinter as ctk


class ShortcutsHelpDialog(ctk.CTkToplevel):
    """快捷键帮助对话框"""
    
    def __init__(self, shortcuts: dict, parent=None):
        super().__init__(parent)
        
        self.title("⌨️ 键盘快捷键")
        self.geometry("400x320")
        self.resizable(False, False)
        
        # 居中显示
        self.transient(parent)
        self.grab_set()
        
        self._create_ui(shortcuts)
        
        # ESC 关闭
        self.bind("<Escape>", lambda e: self.destroy())
    
    def _create_ui(self, shortcuts: dict):
        """创建 UI"""
        # 主容器
        main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=16, pady=16)
        
        # 标题
        ctk.CTkLabel(
            main_frame,
            text="⌨️ 键盘快捷键",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(0, 16))
        
        # 快捷键列表容器
        list_frame = ctk.CTkScrollableFrame(
            main_frame,
            corner_radius=8,
            fg_color=("gray95", "gray20")
        )
        list_frame.pack(fill="both", expand=True, pady=(0, 16))
        
        # 添加快捷键项
        for action, key in shortcuts.items():
            row = ctk.CTkFrame(list_frame, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=4)
            
            # 操作名称
            ctk.CTkLabel(
                row,
                text=action,
                font=ctk.CTkFont(size=14),
                anchor="w"
            ).pack(side="left", fill="x", expand=True)
            
            # 快捷键
            key_label = ctk.CTkLabel(
                row,
                text=key,
                font=ctk.CTkFont(size=13, family="Consolas", weight="bold"),
                fg_color=("gray85", "gray30"),
                corner_radius=4,
                padx=8,
                pady=2,
            )
            key_label.pack(side="right")
        
        # 关闭按钮
        ctk.CTkButton(
            main_frame,
            text="关闭",
            width=100,
            command=self.destroy
        ).pack()


# 应用快捷键定义
APP_SHORTCUTS = {
    "开始生成": "Ctrl+G",
    "取消生成": "Esc",
    "切换主题": "Ctrl+T",
    "显示帮助": "F1",
    "退出程序": "Ctrl+Q",
}


def show_shortcuts_help(parent):
    """显示快捷键帮助对话框"""
    dialog = ShortcutsHelpDialog(APP_SHORTCUTS, parent)
    dialog.focus()
