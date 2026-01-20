"""
Markdown 数据获取器 - 使用 .md 端点获取 OpenAPI 规范
"""
import time
import re
from typing import Dict, Any
import requests

from .interfaces import IDataFetcher, ILogger
from .config import RequestConfig


class MarkdownDataFetcher(IDataFetcher):
    """Markdown 数据获取器 - 通过 .md API 获取 OpenAPI 规范"""
    
    def __init__(self, config: RequestConfig, logger: ILogger):
        self.config = config
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/markdown,text/plain,*/*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        })
    
    def fetch_data(self, url: str) -> Dict[str, Any]:
        """
        获取接口数据
        
        Args:
            url: 接口页面 URL (如: https://s.apifox.cn/YOUR-PROJECT-ID/api-123456)
            
        Returns:
            包含 Markdown 内容的字典
        """
        # 构建 .md API URL
        md_url = url + ".md"
        
        for attempt in range(self.config.max_retries):
            try:
                self.logger.debug(f"请求: {md_url} (尝试 {attempt + 1}/{self.config.max_retries})")
                
                response = self.session.get(md_url, timeout=self.config.timeout)
                response.raise_for_status()
                
                # 返回 Markdown 内容
                markdown_content = response.text
                
                # 添加延迟
                if self.config.delay > 0:
                    time.sleep(self.config.delay)
                
                return {'markdown': markdown_content}
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"请求失败 (尝试 {attempt + 1}/{self.config.max_retries}): {e}")
                
                if attempt < self.config.max_retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    self.logger.error(f"请求最终失败: {md_url}")
                    raise
        
        return {}
