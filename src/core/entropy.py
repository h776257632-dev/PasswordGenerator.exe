"""
密码熵计算模块
计算密码强度和破解时间估算
"""

import math
from typing import Tuple


class EntropyCalculator:
    """密码熵和强度计算器"""
    
    # 破解速度假设（每秒尝试次数）
    CRACK_SPEEDS = {
        'online_throttled': 100,           # 在线限速攻击
        'online_no_throttle': 10_000,      # 在线无限速
        'offline_slow': 10_000_000,        # 离线慢速（bcrypt等）
        'offline_fast': 10_000_000_000,    # 离线快速（MD5等）
    }
    
    @staticmethod
    def calculate_entropy(charset_size: int, length: int) -> float:
        """
        计算密码熵
        
        公式: H = L × log₂(N)
        
        Args:
            charset_size: 字符集大小 N
            length: 密码长度 L
            
        Returns:
            熵值（bits）
        """
        if charset_size <= 0 or length <= 0:
            return 0.0
        return length * math.log2(charset_size)
    
    @staticmethod
    def calculate_entropy_from_template(template_parts: list) -> float:
        """
        从解析后的模板计算熵
        
        Args:
            template_parts: 模板解析结果 [(type, content), ...]
            
        Returns:
            熵值（bits）
        """
        entropy = 0.0
        for part_type, content in template_parts:
            if part_type == 'placeholder':
                entropy += math.log2(len(content))
        return entropy
    
    @staticmethod
    def get_strength_level(entropy: float) -> Tuple[str, str]:
        """
        根据熵值返回强度等级
        
        Args:
            entropy: 熵值
            
        Returns:
            (等级名称, 颜色代码)
        """
        if entropy < 28:
            return ('极弱', '#ff4444')
        elif entropy < 36:
            return ('弱', '#ff8800')
        elif entropy < 60:
            return ('中等', '#ffcc00')
        elif entropy < 80:
            return ('强', '#88cc00')
        else:
            return ('极强', '#00cc44')
    
    @classmethod
    def estimate_crack_time(cls, entropy: float, attack_type: str = 'offline_fast') -> str:
        """
        估算破解时间
        
        Args:
            entropy: 熵值
            attack_type: 攻击类型
            
        Returns:
            人类可读的时间字符串
        """
        speed = cls.CRACK_SPEEDS.get(attack_type, cls.CRACK_SPEEDS['offline_fast'])
        combinations = 2 ** entropy
        seconds = combinations / speed / 2  # 平均情况
        
        return cls._format_time(seconds)
    
    @staticmethod
    def _format_time(seconds: float) -> str:
        """格式化时间为人类可读形式"""
        if seconds < 1:
            return "瞬间"
        elif seconds < 60:
            return f"{seconds:.1f} 秒"
        elif seconds < 3600:
            return f"{seconds / 60:.1f} 分钟"
        elif seconds < 86400:
            return f"{seconds / 3600:.1f} 小时"
        elif seconds < 31536000:
            return f"{seconds / 86400:.1f} 天"
        elif seconds < 31536000 * 100:
            return f"{seconds / 31536000:.1f} 年"
        elif seconds < 31536000 * 1000000:
            return f"{seconds / 31536000 / 1000:.0f} 千年"
        elif seconds < 31536000 * 1e9:
            return f"{seconds / 31536000 / 1e6:.0f} 百万年"
        else:
            return "宇宙年龄+"
    
    @staticmethod
    def format_file_size(bytes_size: int) -> str:
        """格式化文件大小"""
        if bytes_size < 1024:
            return f"{bytes_size} B"
        elif bytes_size < 1024 ** 2:
            return f"{bytes_size / 1024:.1f} KB"
        elif bytes_size < 1024 ** 3:
            return f"{bytes_size / 1024 ** 2:.1f} MB"
        elif bytes_size < 1024 ** 4:
            return f"{bytes_size / 1024 ** 3:.1f} GB"
        else:
            return f"{bytes_size / 1024 ** 4:.1f} TB"
    
    @staticmethod
    def format_count(count: int) -> str:
        """格式化数量显示"""
        if count < 1000:
            return str(count)
        elif count < 1_000_000:
            return f"{count / 1000:.1f}K"
        elif count < 1_000_000_000:
            return f"{count / 1_000_000:.1f}M"
        else:
            return f"{count / 1_000_000_000:.1f}B"
