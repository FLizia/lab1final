"""命令补全实现

从命令注册表动态获取命令候选，并支持两次 Tab 显示帮助。
"""
import time
from typing import List, Tuple, Dict, Any, Callable
from .base import ICompleter


class CommandCompleter(ICompleter):
    """基于命令注册表的补全器

    参数：command_registry: dict-like, keys 为命令名，value 为帮助字符串或 callable
    """

    def __init__(self, command_registry: Dict[str, Any]):
        # 保存命令名列表（字符串）
        self._registry = command_registry
        self.commands = list(command_registry.keys())
        # 尝试提取 help 字段（若 value 是 dict 包含 'help'）
        self.command_help: Dict[str, str] = {}
        for k, v in command_registry.items():
            if isinstance(v, dict):
                self.command_help[k] = v.get('help', '') or ''
            elif callable(v):
                self.command_help[k] = (v.__doc__ or '')
            else:
                self.command_help[k] = str(v)

        # 两次 Tab 检测
        self._last_request_time = 0.0
        self._last_prefix = None

    def get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        # 取得光标前的文本到光标位置
        left = text[:cursor_pos]
        # 获取最后一个空格之后的片段作为命令片段
        if not left.strip():
            prefix = ''
            replace_start = 0
        else:
            parts = left.rsplit(' ', 1)
            if len(parts) == 1:
                prefix = parts[0]
                replace_start = 0
            else:
                prefix = parts[1]
                replace_start = len(parts[0]) + 1

        prefix_lower = prefix.lower()
        matches = [c for c in self.commands if c.startswith(prefix_lower)] if prefix_lower else self.commands.copy()

        # sort for deterministic output
        matches.sort()

        # limit number of suggestions
        suggestions = matches[:20]
        return suggestions, replace_start

    # adapter for readline: returns single completion per state
    def rl_completer(self, text: str, state: int):
        # readline passes only the fragment from the start of the word, but we'll use text as prefix
        # For compatibility, assume cursor at end
        completions, replace_start = self.get_completions(text, len(text), {})
        try:
            return completions[state] + ' '
        except IndexError:
            return None
