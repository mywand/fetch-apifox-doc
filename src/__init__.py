"""
Apifox 文档抓取工具
遵循 SOLID 原则的模块化设计
"""
__version__ = "3.0.0"

from .config import Config
from .factory import ApifoxFactory
from .orchestrator import ApifoxOrchestrator

__all__ = [
    'Config',
    'ApifoxFactory',
    'ApifoxOrchestrator',
]
