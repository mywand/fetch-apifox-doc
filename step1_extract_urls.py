"""
步骤 1：提取接口 URL 列表

功能：
1. 从 Apifox 在线文档页面提取所有接口 URL
2. 保存为 JSON 和 TXT 两种格式
3. 显示提取统计信息
4. 支持按分类分组显示

使用方法：
    python step1_extract_urls.py
"""
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent))

from src import ApifoxFactory, Config


def display_statistics(urls: list):
    """显示提取统计信息"""
    print("\n" + "=" * 60)
    print("📊 提取统计")
    print("=" * 60)
    
    # 总数
    print(f"\n总接口数: {len(urls)}")
    
    # 按 tags 分组统计
    tags_counter = Counter(url.get('tags', '') for url in urls)
    if tags_counter:
        print(f"\n按分类统计:")
        for tag, count in sorted(tags_counter.items(), key=lambda x: -x[1]):
            tag_display = tag if tag else "(未分类)"
            print(f"  • {tag_display}: {count} 个接口")
    
    # 按 HTTP 方法统计
    method_counter = Counter()
    for url in urls:
        title = url.get('title', '')
        if 'POST' in title:
            method_counter['POST'] += 1
        elif 'GET' in title:
            method_counter['GET'] += 1
        elif 'PUT' in title:
            method_counter['PUT'] += 1
        elif 'DELETE' in title:
            method_counter['DELETE'] += 1
        else:
            method_counter['OTHER'] += 1
    
    if method_counter:
        print(f"\n按 HTTP 方法统计:")
        for method, count in sorted(method_counter.items(), key=lambda x: -x[1]):
            print(f"  • {method}: {count} 个接口")
    
    # 显示前5个接口
    print(f"\n前 5 个接口:")
    for i, url in enumerate(urls[:5], 1):
        tags_display = url.get('tags', '') or "(未分类)"
        title = url.get('title', '')
        print(f"  {i}. [{tags_display}] {title}")
    
    if len(urls) > 5:
        print(f"  ... 还有 {len(urls) - 5} 个接口")
    
    print("\n" + "=" * 60)


def main():
    """主函数"""
    print("=" * 60)
    print("步骤 1：提取接口 URL 列表")
    print("=" * 60)
    print()
    
    try:
        # 创建配置
        config = Config()
        
        # 创建编排器
        orchestrator = ApifoxFactory.create_orchestrator(config)
        
        # 执行步骤 1
        print("正在提取接口 URL...")
        urls = orchestrator.extract_urls()
        
        if not urls:
            print("\n❌ 未提取到任何 URL")
            print("\n可能的原因:")
            print("  1. 网络连接问题")
            print("  2. 页面结构发生变化")
            print("  3. ChromeDriver 版本不匹配")
            print("\n请检查日志文件: data/apifox_scraper.log")
            sys.exit(1)
        
        # 显示统计信息
        display_statistics(urls)
        
        # 显示保存位置
        print("\n✅ 提取完成！")
        print(f"\n保存位置:")
        print(f"  • JSON 格式: {config.storage.output_dir / config.storage.urls_file}")
        print(f"  • TXT 格式:  {config.storage.output_dir / 'api_urls.txt'}")
        print(f"  • 日志文件:  {config.storage.output_dir / 'apifox_scraper.log'}")
        
        print(f"\n下一步:")
        print(f"  运行 step2_download_and_convert.py 下载接口详情并转换为 Swagger 格式")
        print()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断程序")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 执行失败: {e}")
        print(f"\n请检查:")
        print(f"  1. 网络连接是否正常")
        print(f"  2. ChromeDriver 是否正确安装")
        print(f"  3. 日志文件: data/apifox_scraper.log")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
