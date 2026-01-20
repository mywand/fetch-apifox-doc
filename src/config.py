"""
配置管理 - 单一职责原则(SRP)
"""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ApifoxConfig:
    """Apifox 配置"""
    project_url: str = "https://s.apifox.cn/YOUR-PROJECT-ID/"
    
    
@dataclass
class ChromeDriverConfig:
    """ChromeDriver 配置"""
    local_driver_path: str = "drivers/chromedriver-win32/chromedriver.exe"
    headless: bool = True
    implicit_wait: int = 10
    page_load_timeout: int = 60


@dataclass
class RequestConfig:
    """HTTP 请求配置"""
    timeout: int = 10
    delay: float = 1.0
    max_retries: int = 3
    
    
@dataclass
class StorageConfig:
    """存储配置"""
    output_dir: Path = Path("data")
    urls_file: str = "api_urls.json"
    raw_data_dir: str = "raw_data"
    swagger_file: str = "api_swagger.json"
    
    def __post_init__(self):
        """确保输出目录存在"""
        self.output_dir.mkdir(exist_ok=True)
        (self.output_dir / self.raw_data_dir).mkdir(exist_ok=True)


@dataclass
class LogConfig:
    """日志配置"""
    level: str = "INFO"
    log_file: str = "apifox_scraper.log"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class Config:
    """全局配置"""
    
    def __init__(self):
        self.apifox = ApifoxConfig()
        self.chrome = ChromeDriverConfig()
        self.request = RequestConfig()
        self.storage = StorageConfig()
        self.log = LogConfig()
    
    @classmethod
    def from_dict(cls, config_dict: dict) -> 'Config':
        """从字典创建配置"""
        config = cls()
        
        if 'apifox' in config_dict:
            config.apifox = ApifoxConfig(**config_dict['apifox'])
        if 'chrome' in config_dict:
            config.chrome = ChromeDriverConfig(**config_dict['chrome'])
        if 'request' in config_dict:
            config.request = RequestConfig(**config_dict['request'])
        if 'storage' in config_dict:
            config.storage = StorageConfig(**config_dict['storage'])
        if 'log' in config_dict:
            config.log = LogConfig(**config_dict['log'])
        
        return config
