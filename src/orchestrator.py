"""
流程编排器 - 依赖倒置原则(DIP)
依赖抽象接口而不是具体实现
"""
from typing import List, Dict, Any
from pathlib import Path

from .interfaces import (
    IUrlExtractor,
    IDataFetcher,
    IDataParser,
    IDataStorage,
    IDataConverter,
    ILogger
)
from .config import Config


class ApifoxOrchestrator:
    """Apifox 数据抓取编排器"""
    
    def __init__(
        self,
        config: Config,
        url_extractor: IUrlExtractor,
        data_fetcher: IDataFetcher,
        data_parser: IDataParser,
        storage: IDataStorage,
        converter: IDataConverter,
        logger: ILogger
    ):
        """
        初始化编排器
        
        Args:
            config: 配置对象
            url_extractor: URL 提取器
            data_fetcher: 数据获取器
            data_parser: 数据解析器
            storage: 数据存储
            converter: 数据转换器
            logger: 日志记录器
        """
        self.config = config
        self.url_extractor = url_extractor
        self.data_fetcher = data_fetcher
        self.data_parser = data_parser
        self.storage = storage
        self.converter = converter
        self.logger = logger
    
    def extract_urls(self) -> List[Dict[str, str]]:
        """
        步骤 1：提取接口 URL 列表
        
        Returns:
            URL 列表
        """
        self.logger.info("=" * 60)
        self.logger.info("步骤 1：提取接口 URL 列表")
        self.logger.info("=" * 60)
        
        try:
            # 提取 URL
            urls = self.url_extractor.extract_urls(self.config.apifox.project_url)
            
            if not urls:
                self.logger.error("未找到任何接口 URL")
                return []
            
            # 保存 URL 列表
            urls_file = self.config.storage.output_dir / self.config.storage.urls_file
            self.storage.save(urls, urls_file)
            self.logger.info(f"已保存到: {urls_file}")
            
            # 保存文本格式（便于查看）
            txt_file = urls_file.with_suffix('.txt')
            txt_content = self._format_urls_text(urls)
            from .storage import TextStorage
            TextStorage().save(txt_content, txt_file)
            self.logger.info(f"已保存到: {txt_file}")
            
            # 打印前几个
            self.logger.info(f"\n前 5 个接口:")
            for i, url_info in enumerate(urls[:5], 1):
                self.logger.info(f"{i}. [{url_info.get('category', '')}] {url_info['title']}")
                self.logger.info(f"   {url_info['url']}")
            
            if len(urls) > 5:
                self.logger.info(f"\n... 还有 {len(urls) - 5} 个接口")
            
            self.logger.info("=" * 60)
            self.logger.info("步骤 1 完成！")
            self.logger.info("=" * 60)
            
            return urls
            
        except Exception as e:
            self.logger.error(f"提取 URL 失败: {e}", exc_info=True)
            raise
    
    def download_and_convert(self) -> Dict[str, Any]:
        """
        步骤 2：下载接口详情并转换
        
        Returns:
            Swagger 文档字典
        """
        self.logger.info("=" * 60)
        self.logger.info("步骤 2：下载接口详情并转换")
        self.logger.info("=" * 60)
        
        try:
            # 加载 URL 列表
            urls_file = self.config.storage.output_dir / self.config.storage.urls_file
            urls = self.storage.load(urls_file)
            self.logger.info(f"加载了 {len(urls)} 个接口")
            
            # 下载并解析每个接口
            endpoints = []
            raw_data_dir = self.config.storage.output_dir / self.config.storage.raw_data_dir
            
            for i, url_info in enumerate(urls, 1):
                self.logger.info(f"进度: {i}/{len(urls)} - {url_info['title']}")
                
                try:
                    # 获取原始数据（Markdown 格式）
                    raw_data = self.data_fetcher.fetch_data(url_info['url'])
                    
                    # 保存原始数据
                    api_id = url_info['url'].split('/api-')[-1]
                    raw_file = raw_data_dir / f"api-{api_id}.md"
                    # 保存 Markdown 内容为文本文件
                    if 'markdown' in raw_data:
                        with open(raw_file, 'w', encoding='utf-8') as f:
                            f.write(raw_data['markdown'])
                    
                    # 解析数据（Markdown 格式）
                    parsed_data = self.data_parser.parse({
                        'markdown': raw_data.get('markdown', ''),
                        'url_info': url_info
                    })
                    
                    if parsed_data:
                        endpoints.append(parsed_data)
                        # 用解析结果中的 tags 更新 URL 列表
                        if parsed_data.get('tags'):
                            url_info['tags'] = parsed_data.get('tags')
                        self.logger.info(f"  成功: {parsed_data.get('method')} {parsed_data.get('path')}")
                    else:
                        self.logger.warning(f"  解析失败")
                    
                except Exception as e:
                    self.logger.error(f"  处理失败: {e}")
                    continue
            
            if not endpoints:
                self.logger.error("未成功处理任何接口")
                return {}
            
            self.logger.info(f"成功处理 {len(endpoints)} 个接口")
            
            # 保存更新后的 URL 列表（包含从解析结果补充的 tags）
            self.storage.save(urls, urls_file)
            self.logger.info(f"已更新 URL 列表中的 tags: {urls_file}")
            
            # 转换为 Swagger 格式
            swagger_doc = self.converter.convert(endpoints)
            
            # 保存 Swagger 文档
            swagger_file = self.config.storage.output_dir / self.config.storage.swagger_file
            self.storage.save(swagger_doc, swagger_file)
            self.logger.info(f"Swagger 文档已保存: {swagger_file}")
            
            self.logger.info("=" * 60)
            self.logger.info("步骤 2 完成！")
            self.logger.info(f"接口总数: {len(endpoints)}")
            self.logger.info(f"原始数据: {raw_data_dir}")
            self.logger.info(f"Swagger: {swagger_file}")
            self.logger.info("=" * 60)
            
            return swagger_doc
            
        except Exception as e:
            self.logger.error(f"下载和转换失败: {e}", exc_info=True)
            raise
    
    def run_all(self) -> Dict[str, Any]:
        """运行完整流程"""
        self.logger.info("开始完整流程...")
        
        # 步骤 1
        urls = self.extract_urls()
        
        if not urls:
            self.logger.error("未提取到 URL，流程终止")
            return {}
        
        # 步骤 2
        swagger_doc = self.download_and_convert()
        
        self.logger.info("完整流程执行完毕！")
        
        return swagger_doc
    
    def _format_urls_text(self, urls: List[Dict[str, str]]) -> str:
        """格式化 URL 列表为文本"""
        lines = [
            f"总共找到 {len(urls)} 个接口",
            "=" * 80,
            ""
        ]
        
        for i, url_info in enumerate(urls, 1):
            category = url_info.get('category', '')
            title = url_info['title']
            url = url_info['url']
            
            if category:
                lines.append(f"{i}. [{category}] {title}")
            else:
                lines.append(f"{i}. {title}")
            
            lines.append(f"   URL: {url}")
            lines.append("")
        
        return "\n".join(lines)
