"""
网格交易回测系统 - 使用示例
展示如何使用系统进行股票和ETF网格交易回测
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
from grid_trading_backtest import quick_backtest, Database, ResultViewer


def example_1_stock_backtest():
    """示例1: 浦发银行网格交易回测"""
    print("\n" + "=" * 80)
    print("示例1: 浦发银行(sh600000)网格交易回测")
    print("=" * 80)
    
    result = quick_backtest(
        symbol='sh600000',           # 浦发银行
        start_date='2023-01-01',    # 开始日期
        end_date='2023-12-31',      # 结束日期
        initial_capital=100000,     # 初始资金10万元
        grid_type='arithmetic',     # 等差网格
        upper_price=12.0,           # 价格上限
        lower_price=8.0,            # 价格下限
        grid_count=10               # 10个网格
    )
    
    return result


def example_2_etf_backtest():
    """示例2: 沪深300ETF网格交易回测"""
    print("\n" + "=" * 80)
    print("示例2: 沪深300ETF(sh510300)网格交易回测")
    print("=" * 80)
    
    result = quick_backtest(
        symbol='sh510300',           # 沪深300ETF
        start_date='2023-01-01',     # 开始日期
        end_date='2023-12-31',       # 结束日期
        initial_capital=200000,      # 初始资金20万元
        grid_type='geometric',       # 等比网格
        upper_price=5.5,             # 价格上限
        lower_price=3.5,             # 价格下限
        grid_count=15                # 15个网格
    )
    
    return result


def example_3_custom_backtest():
    """示例3: 自定义参数回测（自动计算价格区间）"""
    print("\n" + "=" * 80)
    print("示例3: 创业板ETF(sz159915)自动价格区间回测")
    print("=" * 80)
    
    # 不指定价格区间，系统自动根据历史数据计算
    result = quick_backtest(
        symbol='sz159915',           # 创业板ETF
        start_date='2023-01-01',     # 开始日期
        end_date='2023-12-31',       # 结束日期
        initial_capital=150000,      # 初始资金15万元
        grid_type='arithmetic',      # 等差网格
        grid_count=12                # 12个网格
        # upper_price 和 lower_price 未设置，系统自动计算
    )
    
    return result


def example_4_view_results():
    """示例4: 查看数据库中的回测结果"""
    print("\n" + "=" * 80)
    print("示例4: 查看历史回测结果")
    print("=" * 80)
    
    # 创建数据库连接
    db = Database("grid_trading.db")
    viewer = ResultViewer(db)
    
    # 列出所有回测记录
    viewer.list_backtests()
    
    # 获取最新的回测记录
    configs = db.get_backtest_configs(1)
    
    if configs:
        config_id = configs[0]['id']
        
        # 查看详细结果
        viewer.view_result(config_id)
        
        # 查看交易记录
        viewer.view_trades(config_id, limit=10)
        
        # 查看持仓记录
        viewer.view_positions(config_id, limit=10)
        
        # 绘制资产曲线
        viewer.plot_position_curve(config_id)


def example_5_batch_backtest():
    """示例5: 批量回测多个标的"""
    print("\n" + "=" * 80)
    print("示例5: 批量回测多个标的")
    print("=" * 80)
    
    # 定义多个标的和参数
    targets = [
        {
            'symbol': 'sh600000',
            'name': '浦发银行',
            'upper': 12.0,
            'lower': 8.0
        },
        {
            'symbol': 'sh510300',
            'name': '沪深300ETF',
            'upper': 5.5,
            'lower': 3.5
        },
        {
            'symbol': 'sz159915',
            'name': '创业板ETF',
            'upper': 2.5,
            'lower': 1.5
        }
    ]
    
    # 执行批量回测
    results = []
    for target in targets:
        print(f"\n正在回测: {target['name']} ({target['symbol']})")
        
        result = quick_backtest(
            symbol=target['symbol'],
            start_date='2023-01-01',
            end_date='2023-12-31',
            initial_capital=100000,
            grid_type='arithmetic',
            upper_price=target['upper'],
            lower_price=target['lower'],
            grid_count=10
        )
        
        results.append({
            'symbol': target['symbol'],
            'name': target['name'],
            'result': result
        })
    
    # 打印对比结果
    print("\n" + "=" * 80)
    print("批量回测结果对比")
    print("=" * 80)
    print(f"{'标的':<15} {'总收益率':<12} {'年化收益':<12} {'最大回撤率':<12} {'夏普比率':<10}")
    print("-" * 80)
    
    for r in results:
        result = r['result']
        print(f"{r['name']:<15} {result['total_return_rate']:<12.2f}% "
              f"{result['annualized_return']:<12.2f}% "
              f"{result['max_drawdown_rate']:<12.2f}% "
              f"{result['sharpe_ratio']:<10.3f}")


def example_6_different_grid_types():
    """示例6: 对比不同网格类型的效果"""
    print("\n" + "=" * 80)
    print("示例6: 对比等差网格和等比网格的效果")
    print("=" * 80)
    
    symbol = 'sh600000'
    start_date = '2023-01-01'
    end_date = '2023-12-31'
    
    # 等差网格回测
    print(f"\n等差网格回测 ({symbol})")
    result_arithmetic = quick_backtest(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        initial_capital=100000,
        grid_type='arithmetic',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10
    )
    
    # 等比网格回测
    print(f"\n等比网格回测 ({symbol})")
    result_geometric = quick_backtest(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        initial_capital=100000,
        grid_type='geometric',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10
    )
    
    # 打印对比结果
    print("\n" + "=" * 80)
    print("网格类型对比结果")
    print("=" * 80)
    print(f"{'网格类型':<12} {'总收益率':<12} {'年化收益':<12} {'交易次数':<10} {'胜率':<10}")
    print("-" * 80)
    print(f"{'等差网格':<12} {result_arithmetic['total_return_rate']:<12.2f}% "
          f"{result_arithmetic['annualized_return']:<12.2f}% "
          f"{result_arithmetic['total_trades']:<10} "
          f"{result_arithmetic['win_rate']:<10.2f}%")
    print(f"{'等比网格':<12} {result_geometric['total_return_rate']:<12.2f}% "
          f"{result_geometric['annualized_return']:<12.2f}% "
          f"{result_geometric['total_trades']:<10} "
          f"{result_geometric['win_rate']:<10.2f}%")


def example_7_parameter_optimization():
    """示例7: 参数优化 - 测试不同网格数量"""
    print("\n" + "=" * 80)
    print("示例7: 测试不同网格数量的效果")
    print("=" * 80)
    
    symbol = 'sh600000'
    start_date = '2023-01-01'
    end_date = '2023-12-31'
    
    # 测试不同的网格数量
    grid_counts = [5, 10, 15, 20, 25]
    
    results = []
    for grid_count in grid_counts:
        print(f"\n测试网格数量: {grid_count}")
        
        result = quick_backtest(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_capital=100000,
            grid_type='arithmetic',
            upper_price=12.0,
            lower_price=8.0,
            grid_count=grid_count
        )
        
        results.append({
            'grid_count': grid_count,
            'result': result
        })
    
    # 打印对比结果
    print("\n" + "=" * 80)
    print("网格数量对比结果")
    print("=" * 80)
    print(f"{'网格数量':<10} {'总收益率':<12} {'交易次数':<10} {'胜率':<10} {'夏普比率':<10}")
    print("-" * 80)
    
    for r in results:
        result = r['result']
        print(f"{r['grid_count']:<10} {result['total_return_rate']:<12.2f}% "
              f"{result['total_trades']:<10} "
              f"{result['win_rate']:<10.2f}% "
              f"{result['sharpe_ratio']:<10.3f}")


def run_all_examples():
    """运行所有示例"""
    print("\n" + "=" * 80)
    print("运行所有使用示例")
    print("=" * 80)
    
    # 示例1: 股票回测
    example_1_stock_backtest()
    
    # 示例2: ETF回测
    example_2_etf_backtest()
    
    # 示例3: 自动价格区间
    example_3_custom_backtest()
    
    # 示例4: 查看结果
    example_4_view_results()
    
    # 示例5: 批量回测
    example_5_batch_backtest()
    
    # 示例6: 网格类型对比
    example_6_different_grid_types()
    
    # 示例7: 参数优化
    example_7_parameter_optimization()


if __name__ == "__main__":
    # 运行所有示例
    # 注意: 实际运行时需要确保网络连接正常，能够获取数据
    
    print("网格交易回测系统使用示例")
    print("提示: 运行示例需要网络连接以获取历史数据")
    
    # 选择性运行示例
    print("\n请选择要运行的示例:")
    print("  1. 股票回测示例")
    print("  2. ETF回测示例")
    print("  3. 自动价格区间示例")
    print("  4. 查看结果示例")
    print("  5. 批量回测示例")
    print("  6. 网格类型对比示例")
    print("  7. 参数优化示例")
    print("  8. 运行所有示例")
    print("  9. 退出")
    
    choice = input("\n请选择 (1-9): ").strip()
    
    if choice == '1':
        example_1_stock_backtest()
    elif choice == '2':
        example_2_etf_backtest()
    elif choice == '3':
        example_3_custom_backtest()
    elif choice == '4':
        example_4_view_results()
    elif choice == '5':
        example_5_batch_backtest()
    elif choice == '6':
        example_6_different_grid_types()
    elif choice == '7':
        example_7_parameter_optimization()
    elif choice == '8':
        run_all_examples()
    elif choice == '9':
        print("退出")
    else:
        print("无效选择")