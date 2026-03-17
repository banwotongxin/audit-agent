"""
赛博小镇 - 主程序
基于大型语言模型的多智能体社会模拟系统
"""

import argparse
import sys
from typing import Optional

from cyber_town.town import create_default_town, Town
from cyber_town.simulation import SimulationEngine, create_simulation


def print_banner():
    """打印欢迎横幅"""
    banner = """
    ╔═════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║           🏙️  赛博小镇 - Cyber Town  🏙️                   ║
    ║                                                           ║
    ║           多智能体社会模拟系统 v1.0                         ║
    ║                                                           ║
    ║           基于 Datawhale Hello-Agents 教程                 ║
    ║                                                           ║
    ╚═════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    """打印菜单"""
    menu = """
    ╔═════════════════════════════════════════════════════════╗
    ║                    主菜单                                  ║
    ╠═════════════════════════════════════════════════════════╣
    ║  1. 快速演示 (5个智能体, 20步)                            ║
    ║  2. 标准模拟 (10个智能体, 50步)                           ║
    ║  3. 大规模模拟 (25个智能体, 100步)                        ║
    ║  4. 交互式模式 (手动控制每一步)                            ║
    ║  5. 自定义模拟 (自定义参数)                                ║
    ║  6. 查看小镇状态                                         ║
    ║  0. 退出                                                ║
    ╚═════════════════════════════════════════════════════════╝
    """
    print(menu)


def run_quick_demo():
    """运行快速演示"""
    print("\n🚀 启动快速演示...")
    print("配置: 5个智能体, 模拟20步\n")

    town = create_default_town("赛博小镇", num_agents=5)
    engine = create_simulation(town, time_step_delay=0.5)

    result = engine.run(steps=20, verbose=True)

    print("\n✅ 演示完成!")
    return result


def run_standard_simulation():
    """运行标准模拟"""
    print("\n🚀 启动标准模拟...")
    print("配置: 10个智能体, 模拟50步\n")

    town = create_default_town("赛博小镇", num_agents=10)
    engine = create_simulation(town, time_step_delay=0.3)

    result = engine.run(steps=50, verbose=True)

    print("\n✅ 标准模拟完成!")
    return result


def run_large_simulation():
    """运行大规模模拟"""
    print("\n🚀 启动大规模模拟...")
    print("配置: 25个智能体, 模拟100步\n")

    town = create_default_town("赛博小镇", num_agents=25)
    engine = create_simulation(town, time_step_delay=0.1)

    result = engine.run(steps=100, verbose=True)

    print("\n✅ 大规模模拟完成!")
    return result


def run_interactive_mode():
    """运行交互式模式"""
    print("\n🎮 进入交互式模式...")
    print("你可以控制每一步的执行\n")

    town = create_default_town("赛博小镇", num_agents=8)
    engine = create_simulation(town, time_step_delay=0)

    try:
        engine.run_interactive(steps=None)
    except KeyboardInterrupt:
        print("\n\n⚠️  模拟被用户中断")

    print("\n✅ 交互式模式结束!")


def run_custom_simulation():
    """运行自定义模拟"""
    print("\n⚙️  自定义模拟设置\n")

    try:
        num_agents = int(input("智能体数量 (1-50) [10]: ") or "10")
        num_agents = min(50, max(1, num_agents))

        steps = int(input("模拟步数 (1-500) [50]: ") or "50")
        steps = min(500, max(1, steps))

        delay = float(input("每步延迟(秒) [0.2]: ") or "0.2")
        delay = min(2.0, max(0, delay))

        verbose = input("显示详细输出? [Y/n]: ").lower() != 'n'

        print(f"\n🚀 启动自定义模拟...")
        print(f"配置: {num_agents}个智能体, 模拟{steps}步, 延迟{delay}秒\n")

        town = create_default_town("赛博小镇", num_agents=num_agents)
        engine = create_simulation(town, time_step_delay=delay)

        result = engine.run(steps=steps, verbose=verbose)

        print("\n✅ 自定义模拟完成!")
        return result

    except ValueError as e:
        print(f"\n❌ 输入错误: {e}")
        return None


def show_town_status(town: Optional[Town] = None):
    """显示小镇状态"""
    if town is None:
        # 创建临时小镇用于显示
        town = create_default_town("赛博小镇", num_agents=5)

    print("\n" + "="*60)
    print(town.get_town_summary())
    print("="*60)

    print("\n居民详细信息:")
    for agent in town.get_all_agents():
        print(f"\n{agent.get_summary()}")

    print("\n环境详情:")
    print(town.environment.get_environment_summary())


def main():
    """主函数"""
    print_banner()

    parser = argparse.ArgumentParser(description='赛博小镇 - 多智能体社会模拟系统')
    parser.add_argument('--mode', type=str, choices=['quick', 'standard', 'large', 'interactive', 'custom', 'status'],
                       help='运行模式')
    parser.add_argument('--agents', type=int, help='智能体数量')
    parser.add_argument('--steps', type=int, help='模拟步数')
    parser.add_argument('--delay', type=float, help='每步延迟(秒)')
    parser.add_argument('--quiet', action='store_true', help='静默模式')

    args = parser.parse_args()

    # 命令行模式
    if args.mode:
        if args.mode == 'quick':
            run_quick_demo()
        elif args.mode == 'standard':
            run_standard_simulation()
        elif args.mode == 'large':
            run_large_simulation()
        elif args.mode == 'interactive':
            run_interactive_mode()
        elif args.mode == 'custom':
            if args.agents and args.steps:
                num_agents = args.agents
                steps = args.steps
                delay = args.delay if args.delay else 0.2

                town = create_default_town("赛博小镇", num_agents=num_agents)
                engine = create_simulation(town, time_step_delay=delay)
                engine.run(steps=steps, verbose=not args.quiet)
            else:
                run_custom_simulation()
        elif args.mode == 'status':
            show_town_status()
        return

    # 交互式菜单模式
    town_instance = None

    while True:
        print_menu()

        try:
            choice = input("\n请选择操作 [0-6]: ").strip()

            if choice == '0':
                print("\n👋 再见!")
                break
            elif choice == '1':
                town_instance = create_default_town("赛博小镇", num_agents=5)
                engine = create_simulation(town_instance, time_step_delay=0.5)
                engine.run(steps=20, verbose=True)
            elif choice == '2':
                town_instance = create_default_town("赛博小镇", num_agents=10)
                engine = create_simulation(town_instance, time_step_delay=0.3)
                engine.run(steps=50, verbose=True)
            elif choice == '3':
                town_instance = create_default_town("赛博小镇", num_agents=25)
                engine = create_simulation(town_instance, time_step_delay=0.1)
                engine.run(steps=100, verbose=True)
            elif choice == '4':
                town_instance = create_default_town("赛博小镇", num_agents=8)
                engine = create_simulation(town_instance, time_step_delay=0)
                engine.run_interactive()
            elif choice == '5':
                run_custom_simulation()
            elif choice == '6':
                show_town_status(town_instance)
            else:
                print("\n❌ 无效的选择,请重新输入")

        except KeyboardInterrupt:
            print("\n\n⚠️  程序被中断")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")


if __name__ == "__main__":
    main()
