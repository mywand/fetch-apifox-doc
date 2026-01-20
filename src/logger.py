"""
日志记录器实现
"""
import logging
import sys
from pathlib import Path
from typing import Optional

from .interfaces import ILogger
from .config import LogConfig


class ConsoleLogger(ILogger):
    """控制台日志记录器"""
    
    def __init__(self, name: str = __name__, config: Optional[LogConfig] = None):
        self.config = config or LogConfig()
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, self.config.level))
        
        # 配置输出编码
        if sys.stdout:
            sys.stdout.reconfigure(encoding='utf-8')
        
        # 控制台处理器
        if not self.logger.handlers:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, self.config.level))
            formatter = logging.Formatter(self.config.format)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
    
    def info(self, message: str) -> None:
        self.logger.info(message)
    
    def error(self, message: str, exc_info: bool = False) -> None:
        self.logger.error(message, exc_info=exc_info)
    
    def warning(self, message: str) -> None:
        self.logger.warning(message)
    
    def debug(self, message: str) -> None:
        self.logger.debug(message)


class FileLogger(ILogger):
    """文件日志记录器"""
    
    def __init__(self, name: str = __name__, config: Optional[LogConfig] = None, output_dir: Path = Path("output")):
        self.config = config or LogConfig()
        self.logger = logging.getLogger(name + "_file")
        self.logger.setLevel(getattr(logging, self.config.level))
        
        # 文件处理器
        if not self.logger.handlers:
            log_file = output_dir / self.config.log_file
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(getattr(logging, self.config.level))
            formatter = logging.Formatter(self.config.format)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str) -> None:
        self.logger.info(message)
    
    def error(self, message: str, exc_info: bool = False) -> None:
        self.logger.error(message, exc_info=exc_info)
    
    def warning(self, message: str) -> None:
        self.logger.warning(message)
    
    def debug(self, message: str) -> None:
        self.logger.debug(message)


class CompositeLogger(ILogger):
    """组合日志记录器 - 同时输出到控制台和文件"""
    
    def __init__(self, loggers: list[ILogger]):
        self.loggers = loggers
    
    def info(self, message: str) -> None:
        for logger in self.loggers:
            logger.info(message)
    
    def error(self, message: str, exc_info: bool = False) -> None:
        for logger in self.loggers:
            logger.error(message, exc_info)
    
    def warning(self, message: str) -> None:
        for logger in self.loggers:
            logger.warning(message)
    
    def debug(self, message: str) -> None:
        for logger in self.loggers:
            logger.debug(message)
