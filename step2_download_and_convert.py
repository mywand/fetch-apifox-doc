"""
步骤 2：下载接口详情并转换为 Swagger 格式

功能：
1. 从 URL 列表下载每个接口的详细信息（.md 格式）
2. 解析 OpenAPI 规范
3. 自动补充 api_urls.json 中的 tags
4. 转换为标准的 Swagger/OpenAPI 3.0 格式
5. 显示处理统计信息

前提条件：
    需要先运行 step1_extract_urls.py 提取 URL 列表

使用方法：
    python step2_download_and_convert.py
"""
import sys
import json
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent))

from src import ApifoxFactory, Config


def check_prerequisites(config: Config) -> bool:
    """检查前提条件"""
    urls_file = config.storage.output_dir / config.storage.urls_file
    
    if not urls_file.exists():
        print("❌ 错误: 未找到 URL 列表文件")
        print(f"\n文件路径: {urls_file}")
        print("\n请先运行 step1_extract_urls.py 提取 URL 列表")
        return False
    
    return True


def display_statistics(swagger_doc: dict, config: Config):
    """显示处理统计信息"""
    print("\n" + "=" * 60)
    print("📊 处理统计")
    print("=" * 60)
    
    paths = swagger_doc.get('paths', {})
    total_apis = len(paths)
    
    print(f"\n总接口数: {total_apis}")
    
    # 按 HTTP 方法统计
    method_counter = Counter()
    tags_counter = Counter()
    
    for path, methods in paths.items():
        for method, details in methods.items():
            method_counter[method.upper()] += 1
            tags = details.get('tags', [])
            if tags:
                for tag in tags:
                    tags_counter[tag] += 1
    
    if method_counter:
        print(f"\n按 HTTP 方法统计:")
        for method, count in sorted(method_counter.items(), key=lambda x: -x[1]):
            print(f"  • {method}: {count} 个接口")
    
    if tags_counter:
        print(f"\n按分类统计:")
        for tag, count in sorted(tags_counter.items(), key=lambda x: -x[1]):
            print(f"  • {tag}: {count} 个接口")
    
    # 显示前5个接口
    print(f"\n前 5 个接口:")
    for i, (path, methods) in enumerate(list(paths.items())[:5], 1):
        method = list(methods.keys())[0].upper()
        summary = methods[list(methods.keys())[0]].get('summary', '')
        print(f"  {i}. {method:6} {path}")
        if summary:
            print(f"         {summary}")
    
    if total_apis > 5:
        print(f"  ... 还有 {total_apis - 5} 个接口")
    
    print("\n" + "=" * 60)
    
    # 显示文件信息
    swagger_file = config.storage.output_dir / config.storage.swagger_file
    urls_file = config.storage.output_dir / config.storage.urls_file
    raw_data_dir = config.storage.output_dir / config.storage.raw_data_dir
    
    print("\n📁 输出文件:")
    print(f"  • Swagger 文档: {swagger_file}")
    if swagger_file.exists():
        size_kb = swagger_file.stat().st_size / 1024
        print(f"    大小: {size_kb:.2f} KB")
    
    print(f"  • URL 列表 (已更新 tags): {urls_file}")
    if urls_file.exists():
        size_kb = urls_file.stat().st_size / 1024
        print(f"    大小: {size_kb:.2f} KB")
    
    print(f"  • 原始数据目录: {raw_data_dir}")
    if raw_data_dir.exists():
        md_files = list(raw_data_dir.glob('*.md'))
        print(f"    文件数: {len(md_files)} 个 .md 文件")


def main():
    """主函数"""
    print("=" * 60)
    print("步骤 2：下载接口详情并转换为 Swagger 格式")
    print("=" * 60)
    print()
    
    try:
        # 创建配置
        config = Config()
        
        # 检查前提条件
        if not check_prerequisites(config):
            sys.exit(1)
        
        # 创建编排器
        orchestrator = ApifoxFactory.create_orchestrator(config)
        
        # 执行步骤 2
        print("正在下载接口详情并转换...")
        print("(这可能需要一些时间，请耐心等待)")
        print()
        
        swagger_doc = orchestrator.download_and_convert()
        
        if not swagger_doc:
            print("\n❌ 转换失败")
            print("\n可能的原因:")
            print("  1. 网络连接问题")
            print("  2. API 端点返回错误")
            print("  3. 解析失败")
            print("\n请检查日志文件: data/apifox_scraper.log")
            sys.exit(1)
        
        # 显示统计信息
        display_statistics(swagger_doc, config)
        
        print("\n✅ 转换完成！")
        print("\n下一步:")
        print("  1. 查看 Swagger 文档: data/api_swagger.json")
        print("  2. 导入到 Postman/Apifox 等工具")
        print("  3. 或使用 Swagger UI 查看")
        print()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断程序")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"\n\n❌ 文件未找到: {e}")
        print("\n请确保:")
        print("  1. 已运行 step1_extract_urls.py")
        print("  2. data/api_urls.json 文件存在")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 执行失败: {e}")
        print(f"\n请检查:")
        print(f"  1. 网络连接是否正常")
        print(f"  2. URL 列表是否有效")
        print(f"  3. 日志文件: data/apifox_scraper.log")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
