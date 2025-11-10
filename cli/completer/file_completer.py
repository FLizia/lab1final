"""文件名补全实现

仅在命令需要文件路径参数时启用。遵守安全限制：禁止遍历父目录，隐藏文件默认不显示。
"""
import os
import time
from typing import List, Tuple, Dict, Any
from .base import ICompleter


class FileCompleter(ICompleter):
    """文件补全器

    workspace: 需要提供 workspace 对象（或至少 current_dir, open_files）
    """

    def __init__(self, workspace):
        self.workspace = workspace
        self._cache = None
        self._cache_ts = 0.0
        self._cache_ttl = 10.0  # 10秒缓存

    def _list_dir(self, path: str) -> List[str]:
        # 安全：限制在 workspace.current_dir 或其子目录内
        base = os.path.abspath(getattr(self.workspace, 'current_dir', os.getcwd()))
        target = os.path.abspath(os.path.join(base, path)) if path else base

        # 防止上级目录访问
        if not target.startswith(base):
            return []

        try:
            items = sorted(os.listdir(target))
        except Exception:
            return []

        results = []
        for it in items:
            # 隐藏文件默认不显示
            if it.startswith('.') and not path.startswith('.'):
                continue
            full = os.path.join(target, it)
            display = it + ('/' if os.path.isdir(full) else '')
            results.append(display)
        return results

    def _get_candidates(self, fragment: str) -> List[str]:
        # fragment 相对于当前目录或带路径
        # 如果 fragment 包含路径分隔符，则分解路径
        if fragment == '':
            prefix_dir = ''
            prefix = ''
        else:
            # 支持 ./ and subdirs
            if '/' in fragment or '\\' in fragment:
                # normalize to os.sep
                frag = fragment.replace('\\', '/')
                dirpart, _, tail = frag.rpartition('/')
                prefix_dir = dirpart
                prefix = tail
            else:
                prefix_dir = ''
                prefix = fragment

        items = self._list_dir(prefix_dir)
        matches = [it for it in items if it.startswith(prefix)]
        return matches

    def get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        # Expect context contains 'command' indicating which command triggered
        # The fragment to complete is the token after the command
        left = text[:cursor_pos]
        parts = left.rsplit(' ', 1)
        if len(parts) == 1:
            fragment = parts[0]
            replace_start = 0
        else:
            fragment = parts[1]
            replace_start = len(parts[0]) + 1

        # sanitize input
        if '\x00' in fragment:
            return [], replace_start

        candidates = self._get_candidates(fragment)
        # limit suggestions
        return candidates[:20], replace_start

    def rl_completer(self, text: str, state: int):
        completions, replace_start = self.get_completions(text, len(text), {})
        try:
            return completions[state]
        except IndexError:
            return None
