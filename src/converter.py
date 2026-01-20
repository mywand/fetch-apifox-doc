"""
数据转换器实现 - 转换为 Swagger 格式
"""
from typing import List, Dict, Any

from .interfaces import IDataConverter, ILogger
from .models import SwaggerDocument, SwaggerInfo, SwaggerPath


class SwaggerConverter(IDataConverter):
    """Swagger 格式转换器"""
    
    def __init__(self, logger: ILogger):
        self.logger = logger
    
    def convert(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        转换为 Swagger/OpenAPI 3.0 格式
        
        Args:
            data: ApiEndpoint 字典列表
            
        Returns:
            Swagger 文档字典
        """
        self.logger.info(f"开始转换 {len(data)} 个接口为 Swagger 格式...")
        
        swagger_doc = SwaggerDocument()
        
        for endpoint in data:
            try:
                self._add_endpoint(swagger_doc, endpoint)
            except Exception as e:
                self.logger.warning(f"转换接口失败 {endpoint.get('title', 'Unknown')}: {e}")
        
        self.logger.info("转换完成")
        
        return swagger_doc.to_dict()
    
    def _add_endpoint(self, swagger_doc: SwaggerDocument, endpoint: Dict[str, Any]) -> None:
        """添加端点到 Swagger 文档"""
        path = endpoint.get('path', '')
        method = endpoint.get('method', 'GET').lower()
        
        if not path:
            self.logger.debug(f"跳过无路径的接口: {endpoint.get('title')}")
            return
        
        # 创建路径定义
        swagger_path = SwaggerPath(
            summary=endpoint.get('title', ''),
            tags=[endpoint.get('tags', '')] if endpoint.get('tags') else [],
            parameters=self._convert_parameters(endpoint.get('parameters', [])),
            responses=self._create_responses(endpoint)
        )
        
        # 添加请求体
        if endpoint.get('request_body'):
            swagger_path.request_body = self._create_request_body(endpoint)
        
        # 添加到文档
        if path not in swagger_doc.paths:
            swagger_doc.paths[path] = {}
        
        swagger_doc.paths[path][method] = swagger_path.to_dict()
    
    def _convert_parameters(self, parameters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """转换参数格式"""
        swagger_params = []
        
        for param in parameters:
            swagger_param = {
                "name": param.get('name', ''),
                "in": "query",  # 默认为 query 参数
                "required": param.get('required', False),
                "schema": {
                    "type": param.get('type', 'string')
                }
            }
            
            if param.get('description'):
                swagger_param['description'] = param['description']
            
            if param.get('example'):
                swagger_param['example'] = param['example']
            
            swagger_params.append(swagger_param)
        
        return swagger_params
    
    def _create_request_body(self, endpoint: Dict[str, Any]) -> Dict[str, Any]:
        """创建请求体定义"""
        return {
            "content": {
                "application/json": {
                    "example": endpoint.get('request_body', '')
                }
            }
        }
    
    def _create_responses(self, endpoint: Dict[str, Any]) -> Dict[str, Any]:
        """创建响应定义"""
        responses = {
            "200": {
                "description": endpoint.get('response_description', '成功响应'),
                "content": {
                    "application/json": {
                        "example": endpoint.get('response_example', '')
                    }
                }
            }
        }
        
        return responses
