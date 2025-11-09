"""目录树生成模块

职责：
  - 生成文件系统目录树的可视化表示
  - 支持递归遍历子目录
"""

import os
from typing import List, Set


def generate_dir_tree(root_path: str, prefix: str = "", 
                      is_last: bool = True,
                      exclude_dirs: Set[str] = None) -> str:
    """生成目录树
    
    Args:
        root_path: 根目录路径
        prefix: 当前行的前缀（用于缩进）
        is_last: 是否是同级的最后一项
        exclude_dirs: 要排除的目录名集合
        
    Returns:
        目录树字符串
    """
    if exclude_dirs is None:
        exclude_dirs = {'.git', '__pycache__', '.vscode', 'node_modules', '.pytest_cache'}
    
    if not os.path.exists(root_path):
        return f"路径不存在: {root_path}"
    
    lines: List[str] = []
    
    # 获取目录名或文件名
    name = os.path.basename(root_path)
    if not name:  # 根目录情况
        name = root_path
    
    # 构建当前项的显示
    connector = "└── " if is_last else "├── "
    if prefix == "":  # 根节点
        lines.append(name)
    else:
        lines.append(f"{prefix}{connector}{name}")
    
    # 如果是目录，递归处理子项
    if os.path.isdir(root_path):
        try:
            items = sorted(os.listdir(root_path))
            # 过滤排除的目录
            items = [item for item in items 
                    if item not in exclude_dirs and not item.startswith('.')]
            
            # 分离目录和文件，目录在前
            dirs = [item for item in items 
                   if os.path.isdir(os.path.join(root_path, item))]
            files = [item for item in items 
                    if os.path.isfile(os.path.join(root_path, item))]
            
            all_items = dirs + files
            
            for i, item in enumerate(all_items):
                item_path = os.path.join(root_path, item)
                is_last_item = (i == len(all_items) - 1)
                
                # 构建新的前缀
                if prefix == "":
                    new_prefix = ""
                else:
                    new_prefix = prefix + ("    " if is_last else "│   ")
                
                # 递归生成子树
                subtree = generate_dir_tree(item_path, new_prefix, 
                                           is_last_item, exclude_dirs)
                lines.append(subtree)
        
        except PermissionError:
            lines.append(f"{prefix}    [权限不足]")
    
    return '\n'.join(lines) if prefix == "" else '\n'.join(lines[1:])


def generate_simple_tree(root_path: str, max_depth: int = 3) -> str:
    """生成简单的目录树（限制深度）
    
    Args:
        root_path: 根目录路径
        max_depth: 最大深度
        
    Returns:
        目录树字符串
    """
    def _generate(path: str, depth: int, prefix: str = "") -> List[str]:
        if depth > max_depth:
            return []
        
        lines = []
        name = os.path.basename(path) or path
        
        if depth == 0:
            lines.append(name)
        
        if os.path.isdir(path):
            try:
                items = sorted(os.listdir(path))
                items = [item for item in items 
                        if not item.startswith('.') and item != '__pycache__']
                
                for i, item in enumerate(items):
                    item_path = os.path.join(path, item)
                    is_last = (i == len(items) - 1)
                    connector = "└── " if is_last else "├── "
                    
                    lines.append(f"{prefix}{connector}{item}")
                    
                    if os.path.isdir(item_path) and depth < max_depth:
                        new_prefix = prefix + ("    " if is_last else "│   ")
                        lines.extend(_generate(item_path, depth + 1, new_prefix))
            except PermissionError:
                pass
        
        return lines
    
    result = _generate(root_path, 0)
    return '\n'.join(result)
