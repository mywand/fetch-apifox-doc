"""
OpenAPI 解析器 - 解析从 .md 端点获取的 OpenAPI 规范
"""
import re
import yaml
from typing import Dict, Any, List

from .interfaces import IDataParser, ILogger
from .models import ApiEndpoint, ApiParameter


class OpenApiParser(IDataParser):
    """OpenAPI 规范解析器"""
    
    def __init__(self, logger: ILogger):
        self.logger = logger
    
    def parse(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析 Markdown 中的 OpenAPI 规范
        
        Args:
            raw_data: 包含 'markdown' (Markdown内容) 和 'url_info' (URL信息) 的字典
            
        Returns:
            解析后的 ApiEndpoint 字典
        """
        markdown_content = raw_data.get('markdown', '')
        url_info = raw_data.get('url_info', {})
        
        if not markdown_content:
            self.logger.warning("Markdown 内容为空")
            return {}
        
        # 提取 YAML 代码块
        yaml_pattern = r'```yaml\s*\n(.*?)\n```'
        match = re.search(yaml_pattern, markdown_content, re.DOTALL)
        
        if not match:
            self.logger.warning("未找到 YAML 代码块")
            return {}
        
        yaml_content = match.group(1)
        
        # 解析 YAML
        try:
            openapi_spec = yaml.safe_load(yaml_content)
        except yaml.YAMLError as e:
            self.logger.error(f"YAML 解析失败: {e}")
            return {}
        
        if not openapi_spec or 'paths' not in openapi_spec:
            self.logger.warning("OpenAPI 规范解析失败")
            return {}
        
        # 获取第一个路径
        paths = openapi_spec.get('paths', {})
        if not paths:
            self.logger.warning("未找到任何路径")
            return {}
        
        # 获取第一个路径和方法
        path = list(paths.keys())[0]
        path_item = paths[path]
        
        # 获取第一个方法
        methods = ['get', 'post', 'put', 'delete', 'patch', 'head', 'options']
        method = None
        operation = None
        
        for m in methods:
            if m in path_item:
                method = m.upper()
                operation = path_item[m]
                break
        
        if not operation:
            self.logger.warning(f"未找到操作方法: {path}")
            return {}
        
        # 提取信息
        title = operation.get('summary', url_info.get('title', ''))
        tags = operation.get('tags', [])
        tags_str = tags[0] if tags else url_info.get('tags', '')
        
        # 创建 ApiEndpoint
        endpoint = ApiEndpoint(
            title=title,
            url=url_info.get('url', ''),
            tags=tags_str,
            method=method,
            path=path,
            request_example='',
            request_body=self._extract_request_body_example(operation),
            response_example=self._extract_response_example(operation),
            response_description=operation.get('description', '')
        )
        
        # 解析参数
        endpoint.parameters = self._parse_parameters(operation)
        
        self.logger.debug(f"解析成功: {method} {path}")
        
        return endpoint.to_dict()
    
    def _parse_parameters(self, operation: Dict[str, Any]) -> List[ApiParameter]:
        """解析参数"""
        parameters = []
        
        # 解析 query/path/header 参数
        for param in operation.get('parameters', []):
            api_param = ApiParameter(
                name=param.get('name', ''),
                type=self._get_param_type(param),
                required=param.get('required', False),
                description=param.get('description', ''),
                example=self._get_param_example(param)
            )
            parameters.append(api_param)
        
        # 解析 requestBody 参数
        request_body = operation.get('requestBody', {})
        if request_body:
            content = request_body.get('content', {})
            for content_type, media_type in content.items():
                schema = media_type.get('schema', {})
                if schema.get('type') == 'object':
                    properties = schema.get('properties', {})
                    required_fields = schema.get('required', [])
                    
                    for prop_name, prop_schema in properties.items():
                        description_parts = []
                        if 'title' in prop_schema:
                            description_parts.append(prop_schema['title'])
                        if 'description' in prop_schema:
                            description_parts.append(prop_schema['description'])
                        
                        api_param = ApiParameter(
                            name=prop_name,
                            type=prop_schema.get('type', 'string'),
                            required=prop_name in required_fields,
                            description='，'.join(description_parts),
                            example=str(prop_schema.get('example', '')) if 'example' in prop_schema else None
                        )
                        parameters.append(api_param)
        
        return parameters
    
    def _get_param_type(self, param: Dict[str, Any]) -> str:
        """获取参数类型"""
        schema = param.get('schema', {})
        return schema.get('type', 'string')
    
    def _get_param_example(self, param: Dict[str, Any]) -> str:
        """获取参数示例"""
        schema = param.get('schema', {})
        example = schema.get('example')
        return str(example) if example is not None else None
    
    def _extract_request_body_example(self, operation: Dict[str, Any]) -> str:
        """提取请求体示例"""
        request_body = operation.get('requestBody', {})
        if not request_body:
            return ""
        
        content = request_body.get('content', {})
        for content_type, media_type in content.items():
            example = media_type.get('example')
            if example:
                import json
                return json.dumps(example, ensure_ascii=False, indent=2)
        
        return ""
    
    def _extract_response_example(self, operation: Dict[str, Any]) -> str:
        """提取响应示例"""
        responses = operation.get('responses', {})
        
        # 优先获取 200 响应
        for status_code in ['200', '201', '204']:
            if status_code in responses:
                response = responses[status_code]
                content = response.get('content', {})
                
                for content_type, media_type in content.items():
                    example = media_type.get('example')
                    if example:
                        import json
                        return json.dumps(example, ensure_ascii=False, indent=2)
        
        return ""
