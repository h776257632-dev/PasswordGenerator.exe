"""
路径管理工具
兼容开发环境和打包后环境
"""

import sys
import os


def get_resource(relative_path: str) -> str:
    """
    获取资源文件的绝对路径
    兼容 PyInstaller 和 Nuitka 打包
    
    Args:
        relative_path: 相对于项目根目录的路径
        
    Returns:
        资源文件的绝对路径
    """
    # Nuitka 和 PyInstaller 的打包目录
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller
        base_path = sys._MEIPASS
    elif '__compiled__' in dir():
        # Nuitka
        base_path = os.path.dirname(sys.executable)
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    return os.path.join(base_path, relative_path)


def get_config_dir() -> str:
    """
    获取配置文件目录
    
    Returns:
        配置目录路径
    """
    if sys.platform == 'win32':
        base = os.environ.get('APPDATA', os.path.expanduser('~'))
    else:
        base = os.path.expanduser('~/.config')
    
    config_dir = os.path.join(base, 'PasswordGenerator')
    os.makedirs(config_dir, exist_ok=True)
    return config_dir


def get_default_export_dir() -> str:
    """
    获取默认导出目录
    
    Returns:
        默认导出目录（桌面或用户目录）
    """
    if sys.platform == 'win32':
        desktop = os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
        if os.path.exists(desktop):
            return desktop
    
    return os.path.expanduser('~')
