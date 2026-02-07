"""
配置管理模块
保存和加载用户配置
"""

import json
import os
from typing import Any, Dict, Optional
from ..utils.paths import get_config_dir


class ConfigManager:
    """用户配置管理器"""
    
    DEFAULT_CONFIG = {
        'template': '%l%l%l%l%d%d%d%d',
        'mode': 'random',  # 'all' or 'random'
        'random_count': 1000,
        'exclude_confusing': False,
        'export_format': 'txt',  # 'txt' or 'csv'
        'last_export_path': '',
        'theme': 'dark',
        'window_geometry': '900x700',
    }
    
    def __init__(self, config_file: str = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径，None 则使用默认位置
        """
        if config_file is None:
            config_dir = get_config_dir()
            os.makedirs(config_dir, exist_ok=True)
            self.config_file = os.path.join(config_dir, 'config.json')
        else:
            self.config_file = config_file
        
        self.config = self.DEFAULT_CONFIG.copy()
        self.load()
    
    def load(self) -> bool:
        """
        加载配置文件
        
        Returns:
            是否成功加载
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.config.update(loaded)
                return True
        except Exception as e:
            print(f"加载配置失败: {e}")
        return False
    
    def save(self) -> bool:
        """
        保存配置文件
        
        Returns:
            是否成功保存
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """设置配置项"""
        self.config[key] = value
    
    def update(self, data: Dict[str, Any]):
        """批量更新配置"""
        self.config.update(data)
    
    def reset(self):
        """重置为默认配置"""
        self.config = self.DEFAULT_CONFIG.copy()
        self.save()
