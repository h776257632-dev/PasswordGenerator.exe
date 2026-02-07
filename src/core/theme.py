"""
主题管理模块
支持亮/暗/系统三种主题模式，持久化用户偏好
遵循 py-gui 技能规范：注册自定义颜色控件，主题切换时手动更新
"""

import json
import os
from enum import Enum
from typing import Callable, List, Tuple, Any


class ThemeMode(Enum):
    """主题模式枚举"""
    LIGHT = "light"
    DARK = "dark"
    SYSTEM = "system"


class ThemeManager:
    """
    主题管理器（单例模式）
    
    功能：
    - 切换亮/暗/系统主题
    - 持久化用户偏好
    - 监听器模式通知 UI 更新
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._current_mode = ThemeMode.DARK
            cls._instance._listeners = []
            cls._instance._load_preference()
        return cls._instance
    
    @property
    def current_mode(self) -> ThemeMode:
        """获取当前主题模式"""
        return self._current_mode
    
    @property
    def is_dark(self) -> bool:
        """判断当前是否为暗色主题"""
        if self._current_mode == ThemeMode.SYSTEM:
            return self._detect_system_theme() == "dark"
        return self._current_mode == ThemeMode.DARK
    
    def set_mode(self, mode: ThemeMode):
        """设置主题模式"""
        self._current_mode = mode
        self._save_preference()
        self._notify_listeners()
    
    def toggle(self):
        """在亮/暗模式间切换"""
        new_mode = ThemeMode.LIGHT if self.is_dark else ThemeMode.DARK
        self.set_mode(new_mode)
    
    def add_listener(self, callback: Callable):
        """添加主题变更监听器"""
        if callback not in self._listeners:
            self._listeners.append(callback)
    
    def remove_listener(self, callback: Callable):
        """移除监听器"""
        if callback in self._listeners:
            self._listeners.remove(callback)
    
    def _notify_listeners(self):
        """通知所有监听器"""
        for listener in self._listeners:
            try:
                listener(self.is_dark)
            except Exception as e:
                print(f"主题监听器错误: {e}")
    
    def _detect_system_theme(self) -> str:
        """检测系统主题"""
        try:
            import darkdetect
            result = darkdetect.theme()
            return result.lower() if result else "dark"
        except ImportError:
            # 回退：Windows 注册表检测
            if os.name == 'nt':
                try:
                    import winreg
                    key = winreg.OpenKey(
                        winreg.HKEY_CURRENT_USER,
                        r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
                    )
                    value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                    winreg.CloseKey(key)
                    return "light" if value else "dark"
                except Exception:
                    pass
            return "dark"
    
    def _get_config_path(self) -> str:
        """获取配置文件路径"""
        if os.name == 'nt':
            base = os.environ.get('APPDATA', os.path.expanduser('~'))
        else:
            base = os.path.expanduser('~/.config')
        
        config_dir = os.path.join(base, 'PasswordGenerator')
        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, 'theme.json')
    
    def _save_preference(self):
        """保存主题偏好"""
        try:
            with open(self._get_config_path(), 'w', encoding='utf-8') as f:
                json.dump({"mode": self._current_mode.value}, f)
        except Exception as e:
            print(f"保存主题偏好失败: {e}")
    
    def _load_preference(self):
        """加载主题偏好"""
        try:
            with open(self._get_config_path(), 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._current_mode = ThemeMode(data.get("mode", "dark"))
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            self._current_mode = ThemeMode.DARK


class Colors:
    """
    语义化颜色系统
    根据主题自动返回对应的颜色调色板
    """
    
    @staticmethod
    def get(is_dark: bool) -> dict:
        """获取当前主题的颜色调色板"""
        if is_dark:
            return {
                # 背景
                "bg_primary": "#0f0f0f",
                "bg_secondary": "#1a1a1a",
                "bg_tertiary": "#2d2d2d",
                "bg_card": "#1e1e1e",
                
                # 文字
                "text_primary": "#ffffff",
                "text_secondary": "#a0a0a0",
                "text_muted": "#6b7280",
                
                # 强调色
                "accent": "#6366f1",
                "accent_hover": "#818cf8",
                "accent_light": "#4f46e5",
                
                # 边框
                "border": "#3d3d3d",
                "border_light": "#2a2a2a",
                
                # 状态色
                "success": "#22c55e",
                "warning": "#f59e0b",
                "error": "#ef4444",
                "info": "#3b82f6",
                
                # 特殊
                "progress_bg": "#2d2d2d",
                "progress_fg": "#6366f1",
            }
        else:
            return {
                # 背景
                "bg_primary": "#f8fafc",
                "bg_secondary": "#ffffff",
                "bg_tertiary": "#f1f5f9",
                "bg_card": "#ffffff",
                
                # 文字
                "text_primary": "#1a1a1a",
                "text_secondary": "#4b5563",
                "text_muted": "#9ca3af",
                
                # 强调色
                "accent": "#4f46e5",
                "accent_hover": "#6366f1",
                "accent_light": "#818cf8",
                
                # 边框
                "border": "#e2e8f0",
                "border_light": "#f1f5f9",
                
                # 状态色
                "success": "#16a34a",
                "warning": "#d97706",
                "error": "#dc2626",
                "info": "#2563eb",
                
                # 特殊
                "progress_bg": "#e2e8f0",
                "progress_fg": "#4f46e5",
            }
    
    @classmethod
    def current(cls) -> dict:
        """获取当前主题的颜色"""
        return cls.get(ThemeManager().is_dark)


class CTkThemeManager:
    """
    CustomTkinter 专用主题管理器
    
    重要：CustomTkinter 的 set_appearance_mode() 会自动更新标准控件的颜色，
    但如果使用了自定义 text_color 参数，则需要手动注册并更新。
    """
    
    def __init__(self, root):
        """
        初始化主题管理器
        
        Args:
            root: CustomTkinter 根窗口
        """
        self.root = root
        self.theme_manager = ThemeManager()
        self.theme_manager.add_listener(self._on_theme_change)
        self._themed_widgets: List[Tuple[Any, str, str]] = []  # (widget, dark_color, light_color)
        self.apply_theme()
    
    def apply_theme(self):
        """应用当前主题"""
        import customtkinter as ctk
        mode = "dark" if self.theme_manager.is_dark else "light"
        ctk.set_appearance_mode(mode)
        self._update_custom_colored_widgets()
    
    def toggle(self):
        """切换主题"""
        self.theme_manager.toggle()
    
    def register_themed_widget(self, widget, dark_text: str = "#ffffff", light_text: str = "#1a1a1a"):
        """
        注册带有自定义颜色的控件，以便主题切换时更新
        
        Args:
            widget: CustomTkinter 控件
            dark_text: 暗色主题下的文本颜色
            light_text: 亮色主题下的文本颜色
        """
        self._themed_widgets.append((widget, dark_text, light_text))
        # 立即应用当前主题颜色
        color = dark_text if self.theme_manager.is_dark else light_text
        try:
            widget.configure(text_color=color)
        except Exception:
            pass
    
    def unregister_themed_widget(self, widget):
        """取消注册控件"""
        self._themed_widgets = [(w, d, l) for w, d, l in self._themed_widgets if w != widget]
    
    def _update_custom_colored_widgets(self):
        """更新所有注册的自定义颜色控件"""
        for widget, dark_text, light_text in self._themed_widgets:
            color = dark_text if self.theme_manager.is_dark else light_text
            try:
                widget.configure(text_color=color)
            except Exception:
                pass  # 某些控件可能不支持 text_color
    
    def _on_theme_change(self, is_dark: bool):
        """主题变更回调"""
        self.apply_theme()
    
    @property
    def is_dark(self) -> bool:
        """当前是否为暗色主题"""
        return self.theme_manager.is_dark
    
    @property
    def colors(self) -> dict:
        """获取当前主题的颜色调色板"""
        return Colors.get(self.is_dark)
