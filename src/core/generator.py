"""
密码生成引擎
支持占位符模板语法的全组合和随机生成
"""

import re
import secrets
from itertools import product
from typing import Generator, List, Tuple, Callable, Optional

from .charset import CharsetManager


class PasswordGenerator:
    """密码/字典生成器核心引擎"""
    
    def __init__(self, charset_manager: CharsetManager = None):
        """
        初始化生成器
        
        Args:
            charset_manager: 字符集管理器实例
        """
        self.charset = charset_manager or CharsetManager()
        self._cancelled = False
    
    def parse_template(self, template: str) -> List[Tuple[str, str]]:
        """
        解析模板字符串，识别占位符和固定文本
        
        Args:
            template: 模板字符串，如 "Admin%d%d%d%d"
            
        Returns:
            解析结果列表，每项为 (类型, 内容)
            类型: 'placeholder' 或 'literal'
        """
        parts = []
        i = 0
        while i < len(template):
            if template[i] == '%' and i + 1 < len(template):
                placeholder = template[i:i+2]
                charset = self.charset.get_charset(placeholder)
                if charset:
                    if placeholder == '%%':
                        parts.append(('literal', '%'))
                    else:
                        parts.append(('placeholder', charset))
                    i += 2
                    continue
            # 普通字符
            parts.append(('literal', template[i]))
            i += 1
        return parts
    
    def estimate_count(self, template: str) -> int:
        """
        预估生成数量
        
        Args:
            template: 模板字符串
            
        Returns:
            预估的密码条数
        """
        parts = self.parse_template(template)
        count = 1
        for part_type, content in parts:
            if part_type == 'placeholder':
                count *= len(content)
        return count
    
    def estimate_file_size(self, template: str, count: int = None) -> int:
        """
        预估文件大小（字节）
        
        Args:
            template: 模板字符串
            count: 生成数量（None 则使用全组合数量）
            
        Returns:
            预估文件大小（字节）
        """
        if count is None:
            count = self.estimate_count(template)
        
        # 计算单条密码长度
        parts = self.parse_template(template)
        password_len = sum(1 for _ in parts)  # 每个占位符生成1个字符
        
        # 每条密码 + 换行符
        line_size = password_len + 1  # \n
        return count * line_size
    
    def generate_all(
        self, 
        template: str,
        progress_callback: Callable[[int, int], None] = None
    ) -> Generator[str, None, None]:
        """
        全组合生成器（流式输出）
        
        Args:
            template: 模板字符串
            progress_callback: 进度回调函数 (current, total)
            
        Yields:
            生成的密码字符串
        """
        self._cancelled = False
        parts = self.parse_template(template)
        
        # 分离固定文本和占位符
        charsets = []
        structure = []  # (index_in_charsets 或 -1, char_if_literal)
        
        for part_type, content in parts:
            if part_type == 'placeholder':
                structure.append((len(charsets), None))
                charsets.append(content)
            else:
                structure.append((-1, content))
        
        if not charsets:
            # 没有占位符，直接返回模板
            yield ''.join(c for _, c in structure if c)
            return
        
        total = self.estimate_count(template)
        current = 0
        
        # 使用 itertools.product 生成全组合
        for combo in product(*charsets):
            if self._cancelled:
                return
            
            # 组装密码
            password = []
            combo_idx = 0
            for idx, lit in structure:
                if idx >= 0:
                    password.append(combo[idx])
                else:
                    password.append(lit)
            
            current += 1
            if progress_callback and current % 10000 == 0:
                progress_callback(current, total)
            
            yield ''.join(password)
        
        if progress_callback:
            progress_callback(total, total)
    
    def generate_random(
        self,
        template: str,
        count: int,
        progress_callback: Callable[[int, int], None] = None
    ) -> Generator[str, None, None]:
        """
        随机生成器
        
        Args:
            template: 模板字符串
            count: 生成数量
            progress_callback: 进度回调函数
            
        Yields:
            生成的密码字符串
        """
        self._cancelled = False
        parts = self.parse_template(template)
        
        for i in range(count):
            if self._cancelled:
                return
            
            password = []
            for part_type, content in parts:
                if part_type == 'placeholder':
                    password.append(secrets.choice(content))
                else:
                    password.append(content)
            
            if progress_callback and (i + 1) % 10000 == 0:
                progress_callback(i + 1, count)
            
            yield ''.join(password)
        
        if progress_callback:
            progress_callback(count, count)
    
    def generate_to_file(
        self,
        template: str,
        filepath: str,
        mode: str = 'all',
        count: int = 1000,
        progress_callback: Callable[[int, int], None] = None
    ) -> int:
        """
        生成密码并写入文件
        
        Args:
            template: 模板字符串
            filepath: 输出文件路径
            mode: 'all' 全组合 或 'random' 随机
            count: 随机模式下的生成数量
            progress_callback: 进度回调
            
        Returns:
            实际生成的密码数量
        """
        self._cancelled = False
        generated = 0
        
        if mode == 'all':
            generator = self.generate_all(template, progress_callback)
        else:
            generator = self.generate_random(template, count, progress_callback)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for password in generator:
                if self._cancelled:
                    break
                f.write(password + '\n')
                generated += 1
        
        return generated
    
    def cancel(self):
        """取消当前生成任务"""
        self._cancelled = True
    
    def get_preview(self, template: str, count: int = 10) -> List[str]:
        """
        获取预览样本
        
        Args:
            template: 模板字符串
            count: 预览数量
            
        Returns:
            预览密码列表
        """
        samples = []
        for i, pwd in enumerate(self.generate_all(template)):
            if i >= count:
                break
            samples.append(pwd)
        return samples
