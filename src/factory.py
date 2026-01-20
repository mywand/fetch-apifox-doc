"""
工厂类 - 依赖注入
"""
from .config import Config
from .logger import ConsoleLogger, FileLogger, CompositeLogger
from .storage import JsonStorage
from .url_extractor import SeleniumUrlExtractor
from .markdown_fetcher import MarkdownDataFetcher
from .openapi_parser import OpenApiParser
from .converter import SwaggerConverter
from .orchestrator import ApifoxOrchestrator


class ApifoxFactory:
    """Apifox 组件工厂"""
    
    @staticmethod
    def create_orchestrator(config: Config = None) -> ApifoxOrchestrator:
        """
        创建编排器及其所有依赖
        
        Args:
            config: 配置对象，如果为 None 则使用默认配置
            
        Returns:
            配置好的编排器实例
        """
        if config is None:
            config = Config()
        
        # 创建日志记录器
        console_logger = ConsoleLogger("apifox", config.log)
        file_logger = FileLogger("apifox", config.log, config.storage.output_dir)
        logger = CompositeLogger([console_logger, file_logger])
        
        # 创建各个组件（使用 .md 端点）
        url_extractor = SeleniumUrlExtractor(config.chrome, logger)
        data_fetcher = MarkdownDataFetcher(config.request, logger)
        data_parser = OpenApiParser(logger)
        storage = JsonStorage()
        converter = SwaggerConverter(logger)
        
        # 创建编排器
        orchestrator = ApifoxOrchestrator(
            config=config,
            url_extractor=url_extractor,
            data_fetcher=data_fetcher,
            data_parser=data_parser,
            storage=storage,
            converter=converter,
            logger=logger
        )
        
        return orchestrator
