"""
多线程工作器
用于后台执行生成任务，避免阻塞 UI
"""

import threading
import queue
from typing import Callable, Any, Optional


class GeneratorWorker:
    """后台生成任务工作器"""
    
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
        self.progress_queue = queue.Queue()
        self._running = False
        self._cancelled = False
        self._thread = None
    
    def start(self, *args, **kwargs):
        """启动后台任务"""
        if self._running:
            return
        
        self._running = True
        self._cancelled = False
        
        self._thread = threading.Thread(
            target=self._run,
            args=args,
            kwargs=kwargs,
            daemon=True
        )
        self._thread.start()
        self._check_queues()
    
    def cancel(self):
        """取消任务"""
        self._cancelled = True
    
    def is_running(self) -> bool:
        """检查任务是否正在运行"""
        return self._running
    
    def _run(self, *args, **kwargs):
        """在后台线程执行任务"""
        try:
            # 注入进度回调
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
        """报告进度到队列"""
        if not self._cancelled:
            self.progress_queue.put((current, total))
    
    def _check_queues(self):
        """检查队列并更新 UI"""
        # 处理进度更新
        try:
            while True:
                current, total = self.progress_queue.get_nowait()
                if self.on_progress:
                    self.on_progress(current, total)
        except queue.Empty:
            pass
        
        # 检查结果
        try:
            status, data = self.result_queue.get_nowait()
            self._running = False
            
            if status == 'success':
                if self.on_complete:
                    self.on_complete(data)
            elif status == 'error':
                if self.on_error:
                    self.on_error(data)
            # cancelled 状态不调用回调
            return
        except queue.Empty:
            pass
        
        # 继续检查
        if self._running:
            self.root.after(50, self._check_queues)
