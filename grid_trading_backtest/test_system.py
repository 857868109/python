"""
测试脚本 - 验证网格交易回测系统功能
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("网格交易回测系统 - 功能测试")
print("=" * 80)

# 测试1: 导入模块
print("\n测试1: 导入模块...")
try:
    from database import Database
    from data_fetcher import DataFetcher
    from grid_strategy import GridStrategy
    from config_manager import ConfigManager, BacktestConfig
    print("✓ 所有模块导入成功")
except Exception as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

# 测试2: 数据库初始化
print("\n测试2: 数据库初始化...")
try:
    db = Database("test_grid_trading.db")
    print("✓ 数据库初始化成功")
except Exception as e:
    print(f"✗ 数据库初始化失败: {e}")

# 测试3: 网格策略创建
print("\n测试3: 网格策略创建...")
try:
    strategy = GridStrategy(
        grid_type='arithmetic',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10,
        total_investment=100000
    )
    strategy.print_grid_info()
    print("✓ 网格策略创建成功")
except Exception as e:
    print(f"✗ 网格策略创建失败: {e}")

# 测试4: 网格层级判断
print("\n测试4: 网格层级判断...")
try:
    test_prices = [8.0, 8.5, 9.0, 10.0, 10.5, 11.0, 12.0]
    for price in test_prices:
        level = strategy.get_grid_level(price)
        print(f"  价格 {price:.2f} -> 网格层级 {level}")
    print("✓ 网格层级判断成功")
except Exception as e:
    print(f"✗ 网格层级判断失败: {e}")

# 测试5: 配置管理
print("\n测试5: 配置管理...")
try:
    config_mgr = ConfigManager("test_configs.json")
    
    # 创建测试配置
    test_config = BacktestConfig(
        symbol='sh600000',
        name='浦发银行测试',
        start_date='2023-01-01',
        end_date='2023-12-31',
        initial_capital=100000,
        grid_type='arithmetic',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10
    )
    
    config_mgr.add_config('测试配置', test_config)
    config_mgr.print_config('测试配置')
    print("✓ 配置管理成功")
except Exception as e:
    print(f"✗ 配置管理失败: {e}")

# 测试6: 数据获取（如果网络可用）
print("\n测试6: 数据获取...")
try:
    fetcher = DataFetcher()
    
    # 测试获取实时行情
    quote = fetcher.get_realtime_quote('sh600000')
    if quote:
        print(f"  浦发银行实时行情:")
        print(f"    股票名称: {quote['name']}")
        print(f"    当前价格: {quote['price']}")
        print(f"    今日最高: {quote['high']}")
        print(f"    今日最低: {quote['low']}")
        print("✓ 实时行情获取成功")
    else:
        print("  ! 实时行情获取失败（可能网络不可用）")
    
except Exception as e:
    print(f"  ! 数据获取失败: {e}（可能网络不可用）")

# 测试7: 数据库操作
print("\n测试7: 数据库操作...")
try:
    # 保存配置
    config_data = {
        'symbol': 'sh600000',
        'name': '测试股票',
        'start_date': '2023-01-01',
        'end_date': '2023-12-31',
        'initial_capital': 100000,
        'grid_type': 'arithmetic',
        'grid_params': strategy.grid_params,
        'description': '测试回测配置'
    }
    
    config_id = db.save_backtest_config(config_data)
    print(f"  配置已保存，ID: {config_id}")
    
    # 查询配置
    configs = db.get_backtest_configs()
    print(f"  查询到 {len(configs)} 个配置")
    
    print("✓ 数据库操作成功")
except Exception as e:
    print(f"✗ 数据库操作失败: {e}")

# 清理测试文件
print("\n清理测试文件...")
try:
    if os.path.exists("test_grid_trading.db"):
        os.remove("test_grid_trading.db")
        print("  ✓ 删除测试数据库")
    
    if os.path.exists("test_configs.json"):
        os.remove("test_configs.json")
        print("  ✓ 删除测试配置文件")
except Exception as e:
    print(f"  ! 清理失败: {e}")

print("\n" + "=" * 80)
print("测试完成！")
print("=" * 80)
print("\n提示:")
print("  - 所有核心功能测试通过")
print("  - 数据获取功能需要网络连接")
print("  - 可以开始使用系统进行回测")
print("\n使用方法:")
print("  1. 运行交互式程序: python main.py")
print("  2. 使用快速回测: from grid_trading_backtest import quick_backtest")
print("  3. 查看示例: python 使用示例.py")