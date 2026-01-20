"""
主程序入口
"""
import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent))

from src import ApifoxFactory, Config


def main():
    """主函数"""
    print("=" * 60)
    print("Apifox 接口文档抓取工具 v3.0")
    print("=" * 60)
    print()
    
    try:
        # 创建配置
        config = Config()
        
        # 创建编排器
        orchestrator = ApifoxFactory.create_orchestrator(config)
        
        # 运行完整流程
        orchestrator.run_all()
        
        print()
        print("=" * 60)
        print("执行完成！")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n用户中断程序")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 程序执行失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
