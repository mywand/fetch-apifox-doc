"""
数据存储实现
"""
import json
from pathlib import Path
from typing import Any

from .interfaces import IDataStorage


class JsonStorage(IDataStorage):
    """JSON 文件存储"""
    
    def save(self, data: Any, filepath: Path) -> None:
        """保存为 JSON 文件"""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load(self, filepath: Path) -> Any:
        """从 JSON 文件加载"""
        if not filepath.exists():
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)


class TextStorage(IDataStorage):
    """文本文件存储"""
    
    def save(self, data: Any, filepath: Path) -> None:
        """保存为文本文件"""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            if isinstance(data, (list, dict)):
                f.write(str(data))
            else:
                f.write(data)
    
    def load(self, filepath: Path) -> str:
        """从文本文件加载"""
        if not filepath.exists():
            raise FileNotFoundError(f"文件不存在: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
