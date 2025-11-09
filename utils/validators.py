"""验证器工具模块

职责：
  - 行号和列号的有效性验证
  - 范围检查
"""

from typing import List


def validate_position(lines: List[str], line: int, col: int) -> None:
    """验证行号和列号是否有效
    
    Args:
        lines: 文本行列表
        line: 行号（从1开始）
        col: 列号（从1开始）
        
    Raises:
        ValueError: 行号或列号无效
    """
    # 检查行号
    if line < 1 or line > len(lines):
        raise ValueError("行号或列号越界")
    
    # 检查列号
    if col < 1:
        raise ValueError("行号或列号越界")


def validate_line_range(lines: List[str], start: int, end: int) -> None:
    """验证行号范围是否有效
    
    Args:
        lines: 文本行列表
        start: 起始行号（从1开始）
        end: 结束行号（从1开始）
        
    Raises:
        ValueError: 行号范围无效
    """
    if start < 1 or end > len(lines) or start > end:
        raise ValueError("行号范围无效")


def parse_position(position_str: str) -> tuple:
    """解析位置字符串（格式：line:col）
    
    Args:
        position_str: 位置字符串，如 "1:5"
        
    Returns:
        (line, col) 元组
        
    Raises:
        ValueError: 位置格式无效
    """
    try:
        parts = position_str.split(':')
        if len(parts) != 2:
            raise ValueError("位置格式无效，应为 line:col")
        
        line = int(parts[0])
        col = int(parts[1])
        
        if line < 1 or col < 1:
            raise ValueError("行号和列号必须大于0")
        
        return (line, col)
    except (ValueError, AttributeError) as e:
        raise ValueError(f"位置格式无效: {e}")
