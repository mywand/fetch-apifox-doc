"""
数据模型 - 单一职责原则(SRP)
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
from enum import Enum


class HttpMethod(Enum):
    """HTTP 方法枚举"""
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"


@dataclass
class ApiUrl:
    """API URL 信息"""
    tags: str
    title: str
    url: str
    
    def to_dict(self) -> Dict[str, str]:
        """转换为字典"""
        return asdict(self)


@dataclass
class ApiParameter:
    """API 参数"""
    name: str
    type: str
    required: bool = False
    description: str = ""
    example: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {k: v for k, v in asdict(self).items() if v is not None}


@dataclass
class ApiEndpoint:
    """API 端点信息"""
    title: str
    url: str
    tags: str = ""
    method: str = "GET"
    path: str = ""
    parameters: List[ApiParameter] = field(default_factory=list)
    request_example: str = ""
    request_body: str = ""
    response_example: str = ""
    response_description: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['parameters'] = [p.to_dict() for p in self.parameters]
        return data
    
    @property
    def api_id(self) -> str:
        """从 URL 提取 API ID"""
        if '/api-' in self.url:
            return self.url.split('/api-')[-1]
        return ""


@dataclass
class SwaggerInfo:
    """Swagger 信息"""
    title: str = "Apifox API Documentation"
    version: str = "1.0.0"
    description: str = "从 Apifox 在线文档抓取的 API 文档"
    
    def to_dict(self) -> Dict[str, str]:
        """转换为字典"""
        return asdict(self)


@dataclass
class SwaggerPath:
    """Swagger 路径定义"""
    summary: str
    tags: List[str] = field(default_factory=list)
    parameters: List[Dict[str, Any]] = field(default_factory=list)
    responses: Dict[str, Any] = field(default_factory=dict)
    request_body: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            "summary": self.summary,
            "tags": self.tags,
            "parameters": self.parameters,
            "responses": self.responses
        }
        if self.request_body:
            result["requestBody"] = self.request_body
        return result


@dataclass
class SwaggerDocument:
    """Swagger 文档"""
    openapi: str = "3.0.0"
    info: SwaggerInfo = field(default_factory=SwaggerInfo)
    servers: List[Dict[str, str]] = field(default_factory=list)
    paths: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "openapi": self.openapi,
            "info": self.info.to_dict(),
            "servers": self.servers,
            "paths": self.paths
        }
