"""
多线程工作器
用于后台执行生成任务，避免阻塞 UI
使用时间节流确保 UI 流畅 (60FPS)
"""

import threading
import queue
import time
from typing import Callable, Any


class GeneratorWorker:
    """后台生成任务工作器"""
    
    # 进度更新间隔（毫秒），确保 UI 流畅
    PROGRESS_UPDATE_INTERVAL_MS = 100  # 每 100ms 最多更新一次
    
    def __init__(
        self,
        root,
        task_func: Callable,
        on_progress: Callable[[int, int], None] = None,
        on_complete: Callable[[Any], None] = None,
        on_error: Callable[[str], None] = None
    ):
        """
        初始化工作器
        
        Args:
            root: Tkinter 根窗口，用于 after() 调度
            task_func: 要执行的任务函数
            on_progress: 进度回调 (current, total)
            on_complete: 完成回调 (result)
            on_error: 错误回调 (error_message)
        """
        self.root = root
        self.task_func = task_func
        self.on_progress = on_progress
        self.on_complete = on_complete
        self.on_error = on_error
        
        self.result_queue = queue.Queue()
        self._running = False
        self._cancelled = False
        self._thread = None
        
        # 进度状态（用于时间节流）
        self._last_progress_update = 0
        self._latest_progress = (0, 0)
    
    def start(self, *args, **kwargs):
        """启动后台任务"""
        if self._running:
            return
        
        self._running = True
        self._cancelled = False
        self._last_progress_update = 0
        
        self._thread = threading.Thread(
            target=self._run,
            args=args,
            kwargs=kwargs,
            daemon=True
        )
        self._thread.start()
        self._check_result()
    
    def cancel(self):
        """取消任务"""
        self._cancelled = True
    
    def is_running(self) -> bool:
        """检查任务是否正在运行"""
        return self._running
    
    def _run(self, *args, **kwargs):
        """在后台线程执行任务"""
        try:
            # 注入进度回调（带时间节流）
            if 'progress_callback' not in kwargs:
                kwargs['progress_callback'] = self._report_progress
            
            result = self.task_func(*args, **kwargs)
            
            if not self._cancelled:
                self.result_queue.put(('success', result))
            else:
                self.result_queue.put(('cancelled', None))
        except Exception as e:
            self.result_queue.put(('error', str(e)))
    
    def _report_progress(self, current: int, total: int):
        """
        报告进度（带时间节流）
        避免过于频繁更新导致 UI 卡顿
        """
        if self._cancelled:
            return
        
        now = time.time() * 1000  # 毫秒
        self._latest_progress = (current, total)
        
        # 时间节流：距离上次更新超过间隔才实际更新 UI
        if now - self._last_progress_update >= self.PROGRESS_UPDATE_INTERVAL_MS:
            self._last_progress_update = now
            # 使用 after_idle 确保在主线程空闲时更新
            try:
                self.root.after_idle(self._update_progress_ui)
            except:
                pass
    
    def _update_progress_ui(self):
        """在主线程更新进度 UI"""
        if self.on_progress and self._running:
            current, total = self._latest_progress
            self.on_progress(current, total)
    
    def _check_result(self):
        """检查结果队列"""
        try:
            status, data = self.result_queue.get_nowait()
            self._running = False
            
            # 最后一次进度更新
            if self.on_progress:
                current, total = self._latest_progress
                if current > 0:
                    self.on_progress(total, total)
            
            if status == 'success':
                if self.on_complete:
                    self.on_complete(data)
            elif status == 'error':
                if self.on_error:
                    self.on_error(data)
            return
        except queue.Empty:
            pass
        
        # 继续检查
        if self._running:
            self.root.after(50, self._check_result)
