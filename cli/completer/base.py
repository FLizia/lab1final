"""补全器基类和接口

定义 ICompleter 抽象接口，作为所有补全器的基类。

版本 v1.1: 增加异常安全包装器
"""
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any
import sys


class ICompleter(ABC):
    """
    补全器抽象接口（扩展点）
    
    关键安全要求：
    - get_completions() 内部异常不得传播到调用者
    - 任何错误情况返回空列表
    - 禁止执行阻塞 I/O 操作（防止卡顿）
    """

    priority: int = 0  # 预留优先级属性

    @abstractmethod
    def get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        """
        返回补全候选与替换起始位置（核心接口）

        Args:
            text: 当前整行输入
            cursor_pos: 光标在 text 中的索引
            context: 运行时上下文（例如 workspace 状态）

        Returns:
            (completions, replace_start)
            - completions: 补全候选列表（不超过20项推荐）
            - replace_start: 替换起始位置（相对于text）
            
        异常处理：
            子类实现应捕获所有异常，失败时返回 ([], cursor_pos)
        """
        raise NotImplementedError()
    
    def safe_get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        """
        安全包装器：捕获所有异常（防止补全错误中断主循环）
        
        推荐：终端处理器调用此方法而非直接调用 get_completions
        
        :return: 补全结果，或出错时返回 ([], cursor_pos)
        """
        try:
            return self.get_completions(text, cursor_pos, context)
        except Exception as e:
            # 补全失败不中断主流程
            print(f"\n[WARN] Completion error: {e}", file=sys.stderr)
            return ([], cursor_pos)
