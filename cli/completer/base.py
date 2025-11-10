"""补全器基类和接口

定义 ICompleter 抽象接口，作为所有补全器的基类。
"""
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any


class ICompleter(ABC):
    """补全器抽象接口（扩展点）"""

    priority: int = 0  # 预留优先级属性

    @abstractmethod
    def get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        """返回补全候选与替换起始位置

        Args:
            text: 当前整行输入
            cursor_pos: 光标在 text 中的索引
            context: 运行时上下文（例如 workspace 状态）

        Returns:
            (completions, replace_start)
        """
        raise NotImplementedError()
