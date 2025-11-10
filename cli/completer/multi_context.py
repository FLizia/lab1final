"""多上下文补全路由器

根据当前输入上下文智能路由到命令补全或文件补全。
"""
import sys
import time
from typing import List, Tuple, Dict, Any
from .base import ICompleter
from .command_completer import CommandCompleter
from .file_completer import FileCompleter


class MultiContextCompleter(ICompleter):
    def __init__(self, workspace, parser=None):
        self.workspace = workspace
        # command registry can be pulled from parser if provided
        registry = {}
        if parser is not None:
            # parser.command_registry maps command -> handler
            registry = getattr(parser, 'command_registry', {})
        self.cmd_completer = CommandCompleter(registry if registry else {})
        self.file_completer = FileCompleter(workspace)
        self._last_tab_time = 0.0

    def get_completions(self, text: str, cursor_pos: int, context: Dict[str, Any]) -> Tuple[List[str], int]:
        # sanitize
        if '\x00' in text:
            return [], 0

        left = text[:cursor_pos]
        stripped = left.strip()
        # if empty or no space yet -> command completer
        if not stripped or ' ' not in left:
            return self.cmd_completer.get_completions(text, cursor_pos, context)

        # there is a command token
        cmd_token = left.split()[0]
        # safe-lower
        cmd = cmd_token.lower()

        # define which commands need file completion
        file_cmds = {'load', 'save', 'init-buffer', 'close', 'switch', 'log-show', 'log-on', 'log-off'}
        if cmd in file_cmds:
            # delegate to file completer
            return self.file_completer.get_completions(text, cursor_pos, context)

        # default: no completion
        return [], 0

    def rl_completer(self, text: str, state: int):
        # adapter for readline: use text as current token
        completions, replace_start = self.get_completions(text, len(text), {'active_file': getattr(self.workspace, 'active_file', None), 'open_files': list(getattr(self.workspace, 'editors', {}).keys())})
        try:
            # for commands add trailing space
            comp = completions[state]
            if comp and state == 0:
                # if unique we may want to append a space
                return comp + (' ' if comp and not comp.endswith('/') else '')
            return comp
        except IndexError:
            return None
