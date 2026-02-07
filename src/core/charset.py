"""
字符集管理模块
定义所有可用的字符集和占位符映射
"""

class CharsetManager:
    """管理密码生成所需的字符集"""
    
    # 基础字符集
    LOWERCASE = "abcdefghijklmnopqrstuvwxyz"
    UPPERCASE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    DIGITS = "0123456789"
    SPECIAL = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    HEX_LOWER = "0123456789abcdef"
    HEX_UPPER = "0123456789ABCDEF"
    
    # 易混淆字符
    CONFUSING_CHARS = "iIlL1oO0"
    
    # 占位符映射表
    PLACEHOLDERS = {
        '%d': DIGITS,                           # 数字
        '%l': LOWERCASE,                        # 小写字母
        '%u': UPPERCASE,                        # 大写字母
        '%s': SPECIAL,                          # 特殊符号
        '%a': LOWERCASE + DIGITS,               # 小写+数字
        '%A': UPPERCASE + DIGITS,               # 大写+数字
        '%m': LOWERCASE + UPPERCASE,            # 大小写字母
        '%M': LOWERCASE + UPPERCASE + DIGITS,   # 字母+数字
        '%x': HEX_LOWER,                        # 小写hex
        '%X': HEX_UPPER,                        # 大写hex
        '%?': LOWERCASE + UPPERCASE + DIGITS + SPECIAL,  # 全部
        '%%': '%',                              # 字面 %
    }
    
    def __init__(self, exclude_confusing: bool = False):
        """
        初始化字符集管理器
        
        Args:
            exclude_confusing: 是否排除易混淆字符
        """
        self.exclude_confusing = exclude_confusing
        self._build_charsets()
    
    def _build_charsets(self):
        """根据设置构建字符集"""
        self.charsets = {}
        for key, value in self.PLACEHOLDERS.items():
            if self.exclude_confusing and key != '%%':
                # 排除易混淆字符
                filtered = ''.join(c for c in value if c not in self.CONFUSING_CHARS)
                self.charsets[key] = filtered if filtered else value
            else:
                self.charsets[key] = value
    
    def get_charset(self, placeholder: str) -> str:
        """
        获取占位符对应的字符集
        
        Args:
            placeholder: 占位符，如 '%d'
            
        Returns:
            对应的字符集字符串
        """
        return self.charsets.get(placeholder, '')
    
    def set_exclude_confusing(self, exclude: bool):
        """设置是否排除易混淆字符"""
        self.exclude_confusing = exclude
        self._build_charsets()
    
    def get_custom_charset(self, chars: str) -> str:
        """
        创建自定义字符集
        
        Args:
            chars: 用户自定义的字符串
            
        Returns:
            处理后的字符集（去重）
        """
        unique = ''.join(dict.fromkeys(chars))
        if self.exclude_confusing:
            return ''.join(c for c in unique if c not in self.CONFUSING_CHARS)
        return unique
    
    @classmethod
    def get_placeholder_description(cls) -> dict:
        """获取所有占位符的说明"""
        return {
            '%d': ('数字', '0-9'),
            '%l': ('小写字母', 'a-z'),
            '%u': ('大写字母', 'A-Z'),
            '%s': ('特殊符号', '!@#$%^&*...'),
            '%a': ('小写+数字', 'a-z, 0-9'),
            '%A': ('大写+数字', 'A-Z, 0-9'),
            '%m': ('大小写字母', 'a-z, A-Z'),
            '%M': ('字母+数字', 'a-z, A-Z, 0-9'),
            '%x': ('小写HEX', '0-9, a-f'),
            '%X': ('大写HEX', '0-9, A-F'),
            '%?': ('全部字符', '所有可打印字符'),
            '%%': ('百分号', '字面 %'),
        }
