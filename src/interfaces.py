"""
接口定义 - 遵循接口隔离原则(ISP)
定义系统中各个组件的契约
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pathlib import Path


class IUrlExtractor(ABC):
    """URL 提取器接口"""
    
    @abstractmethod
    def extract_urls(self, source_url: str) -> List[Dict[str, str]]:
        """
        提取接口 URL 列表
        
        Args:
            source_url: 源 URL
            
        Returns:
            URL 列表，格式: [{"category": "分类", "title": "标题", "url": "URL"}]
        """
        pass


class IDataFetcher(ABC):
    """数据获取器接口"""
    
    @abstractmethod
    def fetch_data(self, url: str) -> Dict[str, Any]:
        """
        获取接口数据
        
        Args:
            url: 接口 URL
            
        Returns:
            接口数据字典
        """
        pass


class IDataParser(ABC):
    """数据解析器接口"""
    
    @abstractmethod
    def parse(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析原始数据
        
        Args:
            raw_data: 原始数据
            
        Returns:
            解析后的数据
        """
        pass


class IDataStorage(ABC):
    """数据存储接口"""
    
    @abstractmethod
    def save(self, data: Any, filepath: Path) -> None:
        """
        保存数据
        
        Args:
            data: 要保存的数据
            filepath: 文件路径
        """
        pass
    
    @abstractmethod
    def load(self, filepath: Path) -> Any:
        """
        加载数据
        
        Args:
            filepath: 文件路径
            
        Returns:
            加载的数据
        """
        pass


class IDataConverter(ABC):
    """数据转换器接口"""
    
    @abstractmethod
    def convert(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        转换数据格式
        
        Args:
            data: 输入数据
            
        Returns:
            转换后的数据
        """
        pass


class ILogger(ABC):
    """日志记录器接口"""
    
    @abstractmethod
    def info(self, message: str) -> None:
        """记录信息日志"""
        pass
    
    @abstractmethod
    def error(self, message: str, exc_info: bool = False) -> None:
        """记录错误日志"""
        pass
    
    @abstractmethod
    def warning(self, message: str) -> None:
        """记录警告日志"""
        pass
    
    @abstractmethod
    def debug(self, message: str) -> None:
        """记录调试日志"""
        pass
