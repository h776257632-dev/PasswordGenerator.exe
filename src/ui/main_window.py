"""
密码生成器主窗口
基于 CustomTkinter 的现代 UI，支持亮/暗主题切换
遵循 py-gui 技能规范：使用 CTkThemeManager 管理主题，注册自定义颜色控件
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

from ..core.charset import CharsetManager
from ..core.generator import PasswordGenerator
from ..core.entropy import EntropyCalculator
from ..core.config import ConfigManager
from ..core.theme import CTkThemeManager, Colors
from ..utils.workers import GeneratorWorker
from ..utils.paths import get_default_export_dir
from .toast import show_toast
from .shortcuts_help import show_shortcuts_help


class MainWindow(ctk.CTk):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化核心组件
        self.config = ConfigManager()
        self.charset_manager = CharsetManager()
        self.generator = PasswordGenerator(self.charset_manager)
        self.entropy_calc = EntropyCalculator()
        self.worker = None
        
        # 初始化主题管理器
        self.theme_mgr = CTkThemeManager(self)
        
        # 窗口设置
        self.title("🔐 密码/字典生成器")
        self.geometry(self.config.get('window_geometry', '950x720'))
        self.minsize(800, 600)
        
        # 设置默认颜色主题
        ctk.set_default_color_theme("blue")
        
        # 构建 UI
        self._setup_ui()
        self._load_config()
        self._update_preview()
        
        # 绑定关闭事件
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # 设置键盘快捷键
        self._setup_shortcuts()
    
    def _setup_shortcuts(self):
        """设置键盘快捷键"""
        # Ctrl+G 开始生成
        self.bind("<Control-g>", lambda e: self._start_generation())
        self.bind("<Control-G>", lambda e: self._start_generation())
        
        # Esc 取消生成
        self.bind("<Escape>", lambda e: self._cancel_generation())
        
        # Ctrl+T 切换主题
        self.bind("<Control-t>", lambda e: self._toggle_theme())
        self.bind("<Control-T>", lambda e: self._toggle_theme())
        
        # Ctrl+Q 退出
        self.bind("<Control-q>", lambda e: self._on_close())
        self.bind("<Control-Q>", lambda e: self._on_close())
        
        # F1 显示快捷键帮助
        self.bind("<F1>", lambda e: self._show_shortcuts_help())
    
    def _show_shortcuts_help(self):
        """显示快捷键帮助对话框"""
        show_shortcuts_help(self)
    
    def _setup_ui(self):
        """构建用户界面"""
        # 配置网格
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0)  # 顶部工具栏
        self.grid_rowconfigure(1, weight=1)  # 主内容区
        self.grid_rowconfigure(2, weight=0)  # 底部
        
        # 顶部工具栏
        self._create_toolbar()
        
        # 左侧面板 - 配置区
        self._create_config_panel()
        
        # 右侧面板 - 预览和导出
        self._create_preview_panel()
        
        # 底部面板 - 进度和操作
        self._create_bottom_panel()
    
    def _create_toolbar(self):
        """创建顶部工具栏"""
        toolbar = ctk.CTkFrame(self, corner_radius=0, height=50)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        toolbar.grid_columnconfigure(0, weight=1)
        
        # 左侧标题
        title_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        title_frame.pack(side="left", padx=16, pady=8)
        
        ctk.CTkLabel(
            title_frame,
            text="🔐 密码/字典生成器",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left")
        
        # 版本号 - 使用自定义颜色，需要注册
        self.version_label = ctk.CTkLabel(
            title_frame,
            text="v1.0",
            font=ctk.CTkFont(size=12)
        )
        self.version_label.pack(side="left", padx=(8, 0))
        # 注册自定义颜色控件（次要文本颜色）
        self.theme_mgr.register_themed_widget(
            self.version_label,
            dark_text="#6b7280",
            light_text="#9ca3af"
        )
        
        # 右侧按钮区
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.pack(side="right", padx=16, pady=8)
        
        # 主题切换按钮 - 使用对比度更高的配色
        # (亮色模式背景, 暗色模式背景) - 亮色模式用深色背景确保可见性
        self.theme_btn = ctk.CTkButton(
            btn_frame,
            text="☀️",  # 初始图标，后续根据主题更新
            width=40,
            height=32,
            corner_radius=8,
            fg_color=("#e2e8f0", "#374151"),  # 亮色模式用浅灰，暗色模式用深灰
            hover_color=("#cbd5e1", "#4b5563"),
            text_color=("#1f2937", "#f9fafb"),  # 确保文字/emoji 可见
            command=self._toggle_theme
        )
        self.theme_btn.pack(side="right")
        
        # 关于按钮
        self.about_btn = ctk.CTkButton(
            btn_frame,
            text="?",  # 使用简单字符，避免 emoji 可见性问题
            width=40,
            height=32,
            corner_radius=8,
            fg_color=("#e2e8f0", "#374151"),
            hover_color=("#cbd5e1", "#4b5563"),
            text_color=("#1f2937", "#f9fafb"),
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self._show_about
        )
        self.about_btn.pack(side="right", padx=(0, 8))
    
    def _toggle_theme(self):
        """切换主题"""
        self.theme_mgr.toggle()
        # 更新按钮图标
        icon = "🌙" if self.theme_mgr.is_dark else "☀️"
        self.theme_btn.configure(text=icon)
    
    def _show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            "密码/字典生成器 v1.0\n\n"
            "功能特性:\n"
            "• 支持 %d, %l, %u 等占位符模板\n"
            "• 全组合生成和随机生成\n"
            "• 流式写入，支持大文件\n"
            "• 实时预览和熵值计算\n"
            "• 亮/暗主题切换\n\n"
            "使用 CustomTkinter 构建"
        )
    
    def _create_config_panel(self):
        """创建配置面板"""
        config_frame = ctk.CTkFrame(self, corner_radius=16)
        config_frame.grid(row=1, column=0, padx=(16, 8), pady=(16, 8), sticky="nsew")
        config_frame.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            config_frame, 
            text="⚙️ 生成配置",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")
        
        # === 模板输入区 ===
        template_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        template_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        template_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            template_frame,
            text="📝 模板 (使用 %d, %l, %u 等占位符)",
            font=ctk.CTkFont(size=14)
        ).grid(row=0, column=0, sticky="w")
        
        self.template_entry = ctk.CTkEntry(
            template_frame,
            placeholder_text="例如: Admin%d%d%d%d",
            font=ctk.CTkFont(size=16, family="Consolas"),
            height=42
        )
        self.template_entry.grid(row=1, column=0, pady=(4, 0), sticky="ew")
        self.template_entry.bind("<KeyRelease>", lambda e: self._update_preview())
        
        # === 占位符说明（可复制） ===
        help_frame = ctk.CTkFrame(config_frame, fg_color=("gray90", "gray17"))
        help_frame.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        help_frame.grid_columnconfigure(0, weight=1)
        
        help_text = (
            "%d=数字  %l=小写  %u=大写  %s=符号\n"
            "%a=小写+数字  %A=大写+数字  %x=hex\n"
            "%?=全部  %%=百分号"
        )
        # 使用 CTkTextbox 使其可复制
        self.help_textbox = ctk.CTkTextbox(
            help_frame,
            font=ctk.CTkFont(size=12, family="Consolas"),
            height=70,
            wrap="none",
            fg_color="transparent",
            activate_scrollbars=False,
        )
        self.help_textbox.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        self.help_textbox.insert("1.0", help_text)
        self.help_textbox.configure(state="disabled")  # 只读但可选择复制
        
        # === 生成模式选择 ===
        mode_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        mode_frame.grid(row=3, column=0, padx=16, pady=8, sticky="ew")
        
        ctk.CTkLabel(
            mode_frame,
            text="🎯 生成模式",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w")
        
        self.mode_var = ctk.StringVar(value="random")
        
        mode_options = ctk.CTkFrame(mode_frame, fg_color="transparent")
        mode_options.pack(fill="x", pady=4)
        
        self.all_radio = ctk.CTkRadioButton(
            mode_options,
            text="全组合 (生成所有可能)",
            variable=self.mode_var,
            value="all",
            command=self._on_mode_change
        )
        self.all_radio.pack(side="left", padx=(0, 16))
        
        self.random_radio = ctk.CTkRadioButton(
            mode_options,
            text="随机生成",
            variable=self.mode_var,
            value="random",
            command=self._on_mode_change
        )
        self.random_radio.pack(side="left")
        
        # === 随机数量 ===
        self.count_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        self.count_frame.grid(row=4, column=0, padx=16, pady=8, sticky="ew")
        
        ctk.CTkLabel(
            self.count_frame,
            text="🔢 生成数量",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w")
        
        self.count_entry = ctk.CTkEntry(
            self.count_frame,
            placeholder_text="1000",
            width=150
        )
        self.count_entry.pack(anchor="w", pady=4)
        self.count_entry.insert(0, "1000")
        self.count_entry.bind("<KeyRelease>", lambda e: self._update_preview())
        
        # === 选项 ===
        options_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        options_frame.grid(row=5, column=0, padx=16, pady=8, sticky="ew")
        
        ctk.CTkLabel(
            options_frame,
            text="🔧 选项",
            font=ctk.CTkFont(size=14)
        ).pack(anchor="w")
        
        self.exclude_confusing_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            options_frame,
            text="排除易混淆字符 (i, l, 1, O, 0)",
            variable=self.exclude_confusing_var,
            command=self._on_exclude_change
        ).pack(anchor="w", pady=4)
    
    def _create_preview_panel(self):
        """创建预览面板"""
        preview_frame = ctk.CTkFrame(self, corner_radius=16)
        preview_frame.grid(row=1, column=1, padx=(8, 16), pady=(16, 8), sticky="nsew")
        preview_frame.grid_columnconfigure(0, weight=1)
        preview_frame.grid_rowconfigure(1, weight=1)
        
        # 标题
        ctk.CTkLabel(
            preview_frame,
            text="👁️ 实时预览",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=16, pady=(16, 8), sticky="w")
        
        # 预览文本框
        self.preview_text = ctk.CTkTextbox(
            preview_frame,
            font=ctk.CTkFont(size=14, family="Consolas"),
            corner_radius=8
        )
        self.preview_text.grid(row=1, column=0, padx=16, pady=8, sticky="nsew")
        
        # === 统计信息 ===
        stats_frame = ctk.CTkFrame(preview_frame, fg_color=("gray90", "gray17"))
        stats_frame.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        stats_frame.grid_columnconfigure((0, 1), weight=1)
        
        # 左列
        left_stats = ctk.CTkFrame(stats_frame, fg_color="transparent")
        left_stats.grid(row=0, column=0, padx=12, pady=8, sticky="w")
        
        self.count_label = ctk.CTkLabel(
            left_stats,
            text="📊 总数量: 0",
            font=ctk.CTkFont(size=13)
        )
        self.count_label.pack(anchor="w")
        
        self.size_label = ctk.CTkLabel(
            left_stats,
            text="💾 文件大小: 0 B",
            font=ctk.CTkFont(size=13)
        )
        self.size_label.pack(anchor="w")
        
        # 右列
        right_stats = ctk.CTkFrame(stats_frame, fg_color="transparent")
        right_stats.grid(row=0, column=1, padx=12, pady=8, sticky="w")
        
        self.entropy_label = ctk.CTkLabel(
            right_stats,
            text="🔐 熵值: 0 bits",
            font=ctk.CTkFont(size=13)
        )
        self.entropy_label.pack(anchor="w")
        
        self.strength_label = ctk.CTkLabel(
            right_stats,
            text="💪 强度: --",
            font=ctk.CTkFont(size=13)
        )
        self.strength_label.pack(anchor="w")
        # 强度标签使用自定义颜色（根据强度动态变化），需要注册
        # 但由于颜色是动态的，我们在 _update_preview 中手动处理
        
        # === 导出设置 ===
        export_frame = ctk.CTkFrame(preview_frame, fg_color="transparent")
        export_frame.grid(row=3, column=0, padx=16, pady=(8, 16), sticky="ew")
        export_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            export_frame,
            text="📁 导出设置",
            font=ctk.CTkFont(size=14)
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        
        self.export_path_entry = ctk.CTkEntry(
            export_frame,
            placeholder_text="选择保存位置...",
            state="readonly"
        )
        self.export_path_entry.grid(row=1, column=0, pady=4, sticky="ew")
        
        ctk.CTkButton(
            export_frame,
            text="📂",
            width=40,
            command=self._browse_export_path
        ).grid(row=1, column=1, padx=(8, 0), pady=4)
    
    def _create_bottom_panel(self):
        """创建底部面板"""
        bottom_frame = ctk.CTkFrame(self, corner_radius=16)
        bottom_frame.grid(row=2, column=0, columnspan=2, padx=16, pady=(8, 16), sticky="ew")
        bottom_frame.grid_columnconfigure(0, weight=1)
        
        # 进度条
        self.progress_bar = ctk.CTkProgressBar(bottom_frame, height=12)
        self.progress_bar.grid(row=0, column=0, columnspan=3, padx=16, pady=(16, 8), sticky="ew")
        self.progress_bar.set(0)
        
        # 状态标签
        self.status_label = ctk.CTkLabel(
            bottom_frame,
            text="✅ 就绪",
            font=ctk.CTkFont(size=13)
        )
        self.status_label.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="w")
        
        # 按钮区
        button_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        button_frame.grid(row=1, column=1, columnspan=2, padx=16, pady=(0, 16), sticky="e")
        
        self.cancel_btn = ctk.CTkButton(
            button_frame,
            text="❌ 取消",
            fg_color="gray40",
            hover_color="gray30",
            width=100,
            command=self._cancel_generation,
            state="disabled"
        )
        self.cancel_btn.pack(side="left", padx=(0, 8))
        
        self.generate_btn = ctk.CTkButton(
            button_frame,
            text="🚀 开始生成",
            fg_color=("#3b8ed0", "#1f6aa5"),
            hover_color=("#36719f", "#144870"),
            width=140,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._start_generation
        )
        self.generate_btn.pack(side="left")
    
    def _load_config(self):
        """加载保存的配置"""
        self.template_entry.delete(0, "end")
        self.template_entry.insert(0, self.config.get('template', '%l%l%l%l%d%d%d%d'))
        
        self.mode_var.set(self.config.get('mode', 'random'))
        
        self.count_entry.delete(0, "end")
        self.count_entry.insert(0, str(self.config.get('random_count', 1000)))
        
        self.exclude_confusing_var.set(self.config.get('exclude_confusing', False))
        
        if self.config.get('last_export_path'):
            self.export_path_entry.configure(state="normal")
            self.export_path_entry.delete(0, "end")
            self.export_path_entry.insert(0, self.config.get('last_export_path'))
            self.export_path_entry.configure(state="readonly")
        
        self._on_mode_change()
        
        # 更新主题按钮图标
        icon = "🌙" if self.theme_mgr.is_dark else "☀️"
        self.theme_btn.configure(text=icon)
    
    def _save_config(self):
        """保存配置"""
        self.config.set('template', self.template_entry.get())
        self.config.set('mode', self.mode_var.get())
        try:
            self.config.set('random_count', int(self.count_entry.get()))
        except ValueError:
            pass
        self.config.set('exclude_confusing', self.exclude_confusing_var.get())
        self.config.set('window_geometry', self.geometry())
        self.config.save()
    
    def _on_mode_change(self):
        """生成模式改变时"""
        if self.mode_var.get() == "random":
            self.count_frame.grid()
        else:
            self.count_frame.grid_remove()
        self._update_preview()
    
    def _on_exclude_change(self):
        """排除选项改变时"""
        self.charset_manager.set_exclude_confusing(self.exclude_confusing_var.get())
        self._update_preview()
    
    def _update_preview(self):
        """更新预览和统计信息"""
        template = self.template_entry.get().strip()
        if not template:
            self.preview_text.delete("1.0", "end")
            self.count_label.configure(text="📊 总数量: 0")
            self.size_label.configure(text="💾 文件大小: 0 B")
            self.entropy_label.configure(text="🔐 熵值: 0 bits")
            self.strength_label.configure(text="💪 强度: --", text_color=("gray10", "gray90"))
            return
        
        # 生成预览
        try:
            samples = self.generator.get_preview(template, 10)
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", "\n".join(samples))
        except Exception as e:
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", f"模板错误: {e}")
            return
        
        # 计算统计
        mode = self.mode_var.get()
        if mode == "all":
            total_count = self.generator.estimate_count(template)
        else:
            try:
                total_count = int(self.count_entry.get())
            except ValueError:
                total_count = 1000
        
        file_size = self.generator.estimate_file_size(template, total_count)
        
        # 计算熵
        parts = self.generator.parse_template(template)
        entropy = self.entropy_calc.calculate_entropy_from_template(parts)
        strength, color = self.entropy_calc.get_strength_level(entropy)
        
        # 更新标签
        self.count_label.configure(
            text=f"📊 总数量: {self.entropy_calc.format_count(total_count)}"
        )
        self.size_label.configure(
            text=f"💾 文件大小: {self.entropy_calc.format_file_size(file_size)}"
        )
        self.entropy_label.configure(text=f"🔐 熵值: {entropy:.1f} bits")
        
        # 强度标签使用动态颜色，需要根据主题调整
        # 由于颜色是语义化的（success/warning/error），保持原色即可
        self.strength_label.configure(text=f"💪 强度: {strength}", text_color=color)
        
        # 大文件警告
        colors = Colors.get(self.theme_mgr.is_dark)
        if total_count > 1_000_000 and mode == "all":
            self.status_label.configure(
                text="⚠️ 警告: 生成数量超过 100 万，可能需要较长时间",
                text_color=colors["warning"]
            )
        else:
            self.status_label.configure(
                text="✅ 就绪",
                text_color=colors["text_primary"]
            )
    
    def _browse_export_path(self):
        """浏览导出路径"""
        default_dir = get_default_export_dir()
        filepath = filedialog.asksaveasfilename(
            initialdir=default_dir,
            defaultextension=".txt",
            filetypes=[
                ("文本文件", "*.txt"),
                ("CSV 文件", "*.csv"),
                ("所有文件", "*.*")
            ],
            title="选择保存位置"
        )
        if filepath:
            self.export_path_entry.configure(state="normal")
            self.export_path_entry.delete(0, "end")
            self.export_path_entry.insert(0, filepath)
            self.export_path_entry.configure(state="readonly")
            self.config.set('last_export_path', filepath)
    
    def _start_generation(self):
        """开始生成"""
        template = self.template_entry.get().strip()
        if not template:
            messagebox.showwarning("提示", "请输入模板")
            return
        
        # 获取导出路径
        export_path = self.export_path_entry.get()
        if not export_path:
            self._browse_export_path()
            export_path = self.export_path_entry.get()
            if not export_path:
                return
        
        mode = self.mode_var.get()
        
        # 全组合模式下检查数量
        if mode == "all":
            total = self.generator.estimate_count(template)
            if total > 10_000_000:
                if not messagebox.askyesno(
                    "警告",
                    f"预计生成 {self.entropy_calc.format_count(total)} 条密码，\n"
                    f"文件大小约 {self.entropy_calc.format_file_size(self.generator.estimate_file_size(template))}。\n\n"
                    "这可能需要很长时间，确定继续？"
                ):
                    return
        
        try:
            count = int(self.count_entry.get())
        except ValueError:
            count = 1000
        
        # 更新 UI 状态
        colors = Colors.get(self.theme_mgr.is_dark)
        self.generate_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.status_label.configure(text="⏳ 正在生成...", text_color=colors["text_primary"])
        
        # 启动后台任务
        self.worker = GeneratorWorker(
            self,
            self.generator.generate_to_file,
            on_progress=self._on_progress,
            on_complete=self._on_complete,
            on_error=self._on_error
        )
        self.worker.start(template, export_path, mode, count)
    
    def _cancel_generation(self):
        """取消生成"""
        if self.worker:
            self.generator.cancel()
            self.worker.cancel()
        self._reset_ui()
        colors = Colors.get(self.theme_mgr.is_dark)
        self.status_label.configure(text="❌ 已取消", text_color=colors["warning"])
    
    def _on_progress(self, current: int, total: int):
        """进度更新回调"""
        progress = current / total if total > 0 else 0
        self.progress_bar.set(progress)
        self.status_label.configure(
            text=f"⏳ 正在生成... {self.entropy_calc.format_count(current)} / {self.entropy_calc.format_count(total)}"
        )
    
    def _on_complete(self, result):
        """完成回调"""
        self._reset_ui()
        self.progress_bar.set(1)
        colors = Colors.get(self.theme_mgr.is_dark)
        self.status_label.configure(
            text=f"✅ 完成! 共生成 {self.entropy_calc.format_count(result)} 条密码",
            text_color=colors["success"]
        )
        
        # 使用 Toast 通知替代 MessageBox
        export_path = self.export_path_entry.get()
        show_toast(self, f"已生成 {result} 条密码", style="success", duration=3000)
        
        # 自动打开文件位置（可选）
        # os.startfile(os.path.dirname(export_path))
    
    def _on_error(self, error_msg: str):
        """错误回调"""
        self._reset_ui()
        colors = Colors.get(self.theme_mgr.is_dark)
        self.status_label.configure(text=f"❌ 错误: {error_msg}", text_color=colors["error"])
        # 使用 Toast 显示错误
        show_toast(self, f"生成失败: {error_msg}", style="error", duration=4000)
    
    def _reset_ui(self):
        """重置 UI 状态"""
        self.generate_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
    
    def _on_close(self):
        """窗口关闭事件"""
        self._save_config()
        self.destroy()
