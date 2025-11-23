"""补全器单元测试

覆盖：命令补全与文件补全的基本行为与安全限制。
"""
import os
import sys
import tempfile
from cli.completer.command_completer import CommandCompleter
from cli.completer.file_completer import FileCompleter


def test_command_completion_basic():
    registry = {'load': None, 'log-on': None, 'log-off': None, 'log-show': None, 'save': None}
    c = CommandCompleter(registry)
    comps, start = c.get_completions('lo', 2, {})
    assert sorted(comps) == ['load', 'log-off', 'log-show', 'log-on'] or sorted(comps) == ['load', 'log-on', 'log-off', 'log-show']
    assert start == 0


def test_command_completion_unique():
    registry = {'save': None, 'save-all': None}
    c = CommandCompleter(registry)
    comps, start = c.get_completions('sav', 3, {})
    # both start with sav so not unique, but ensure candidates returned
    assert 'save' in comps


def test_file_completion_in_load():
    class DummyWorkspace:
        def __init__(self, current_dir):
            self.current_dir = current_dir
            self.editors = {}

    tmp = tempfile.mkdtemp()
    # create files
    open(os.path.join(tmp, 'test.txt'), 'w').close()
    open(os.path.join(tmp, 'data.csv'), 'w').close()
    ws = DummyWorkspace(tmp)
    fcomp = FileCompleter(ws)
    # simulate typing 'load te' cursor at end
    comps, start = fcomp.get_completions('load te', 7, {'command': 'load'})
    assert 'test.txt' in comps
    assert start == 5


def test_file_completion_no_parent_traversal():
    class DummyWorkspace:
        def __init__(self, current_dir):
            self.current_dir = current_dir
            self.editors = {}

    tmp = tempfile.mkdtemp()
    ws = DummyWorkspace(tmp)
    fcomp = FileCompleter(ws)
    comps, start = fcomp.get_completions('load ../', 8, {'command': 'load'})
    # traversal should be blocked
    assert comps == []
