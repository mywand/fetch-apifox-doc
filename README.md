# Apifox 接口文档抓取工具

> 从 Apifox 在线文档自动提取接口信息并转换为标准 Swagger/OpenAPI 3.0 格式

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-3.3-orange.svg)](docs/CHANGELOG.md)

## ✨ 特性

- 🚀 **自动提取** - 自动从 Apifox 在线文档提取所有接口 URL
- 📝 **标准格式** - 转换为标准的 Swagger/OpenAPI 3.0 格式
- 🏷️ **智能分类** - 自动提取并补充接口分类标签
- 📊 **完整信息** - 包含参数说明、请求示例、响应示例
- 🎯 **易于使用** - 简单的两步操作，清晰的输出信息
- 🔧 **高度可配置** - 支持自定义配置和扩展

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置项目

编辑 `src/config.py`，设置你的 Apifox 项目 URL：

```python
@dataclass
class ApifoxConfig:
    project_url: str = "https://s.apifox.cn/YOUR-PROJECT-ID/"  # 替换为你的项目 ID
```

> ⚠️ **重要**: 本项目已进行脱敏处理，使用前请替换为你的真实项目 ID。详见 [隐私与脱敏说明](docs/PRIVACY.md)

### 3. 运行

**方式 1：完整流程（推荐）**

```bash
python main.py
```

**方式 2：分步执行**

```bash
# 步骤 1：提取 URL
python step1_extract_urls.py

# 步骤 2：下载并转换
python step2_download_and_convert.py
```

## 📁 输出文件

运行完成后，会在 `data/` 目录生成以下文件：

```
data/
├── api_urls.json           # 接口 URL 列表（含 tags）
├── api_urls.txt            # 接口 URL 列表（文本格式）
├── api_swagger.json        # Swagger/OpenAPI 3.0 文档
├── raw_data/               # 原始 Markdown 文件
│   └── api-*.md
└── apifox_scraper.log      # 运行日志
```

## 📊 功能展示

### 提取统计
```
总接口数: 21

按分类统计:
  • 分类A: 8 个接口
  • 分类B: 4 个接口
  • 分类C: 3 个接口
  • 分类D: 3 个接口
  • 其他: 3 个接口

按 HTTP 方法统计:
  • POST: 19 个接口
  • GET: 2 个接口
```

### 生成的 Swagger 文档

```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "Apifox API Documentation",
    "version": "1.0.0"
  },
  "paths": {
    "/api/services/app/Service/Method": {
      "post": {
        "summary": "接口名称",
        "tags": ["分类"],
        "parameters": [...],
        "responses": {...}
      }
    }
  }
}
```

## 🏗️ 项目结构

```
downloadApifoxDoc/
├── src/                    # 源代码
│   ├── interfaces.py      # 接口定义
│   ├── config.py          # 配置管理
│   ├── models.py          # 数据模型
│   ├── url_extractor.py   # URL 提取
│   ├── markdown_fetcher.py # Markdown 获取
│   ├── openapi_parser.py  # OpenAPI 解析
│   ├── converter.py       # Swagger 转换
│   └── ...
├── docs/                   # 文档
├── data/                   # 输出目录
├── main.py                 # 主程序
├── step1_extract_urls.py   # 步骤 1
├── step2_download_and_convert.py # 步骤 2
└── requirements.txt        # 依赖列表
```

## 🔧 依赖

- `requests` - HTTP 请求
- `selenium` - 浏览器自动化
- `webdriver-manager` - ChromeDriver 管理
- `pyyaml` - YAML 解析

## 📚 文档

- [快速开始](docs/QUICKSTART.md) - 详细的使用指南
- [架构设计](docs/ARCHITECTURE.md) - 技术架构说明
- [隐私与脱敏](docs/PRIVACY.md) - 数据安全说明 ⭐
- [更新日志](docs/CHANGELOG.md) - 版本更新记录
- [ChromeDriver 配置](docs/ChromeDriver配置指南.md) - 驱动配置说明

## 🎯 使用场景

- ✅ API 文档迁移 - 从 Apifox 迁移到其他平台
- ✅ 文档备份 - 定期备份 API 文档
- ✅ 自动化测试 - 生成测试用例
- ✅ 文档分析 - 分析 API 设计
- ✅ 团队协作 - 共享标准化文档

## ⚙️ 技术架构

### 工作流程

```
URL 提取 (Selenium) → .md API → OpenAPI 解析 (YAML) → Swagger 转换
```

### 核心特性

- **SOLID 原则** - 遵循单一职责、开闭原则等
- **接口驱动** - 组件可替换、易于扩展
- **依赖注入** - 松耦合设计
- **完整日志** - 便于调试和追踪

## 🔍 常见问题

### ChromeDriver 错误

如果遇到 ChromeDriver 相关错误：

1. 手动下载对应版本的 ChromeDriver
2. 放置到 `drivers/` 目录
3. 配置 `src/config.py` 中的路径

详见：[ChromeDriver 配置指南](docs/ChromeDriver配置指南.md)

### 提取不到接口

1. 检查网络连接
2. 确认项目 URL 正确
3. 查看日志文件 `data/apifox_scraper.log`

### Tags 为空

运行 `step2_download_and_convert.py` 会自动从解析结果中补充 tags。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

感谢 Apifox 提供的优秀 API 文档工具。

---

**版本**: 3.3.2  
**最后更新**: 2026-01-20  
**维护者**: AI Assistant
