"""
结果查询和展示模块
从数据库查询回测结果并展示
"""
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from typing import List, Dict, Any, Optional
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端


class ResultViewer:
    """结果查看器"""
    
    def __init__(self, db):
        self.db = db
    
    def list_backtests(self, limit: int = 20):
        """列出所有回测"""
        configs = self.db.get_backtest_configs(limit)
        
        if not configs:
            print("没有回测记录")
            return
        
        print("\n回测记录列表:")
        print("-" * 100)
        print(f"{'ID':<6} {'代码':<10} {'名称':<15} {'开始日期':<12} {'结束日期':<12} {'创建时间':<20}")
        print("-" * 100)
        
        for config in configs:
            print(f"{config['id']:<6} {config['symbol']:<10} {config['name']:<15} "
                  f"{config['start_date']:<12} {config['end_date']:<12} {config['created_at']:<20}")
        
        print("-" * 100)
        print(f"总计: {len(configs)} 条记录")
    
    def view_result(self, config_id: int):
        """查看指定回测的结果"""
        # 获取配置信息
        configs = self.db.get_backtest_configs()
        config = None
        for c in configs:
            if c['id'] == config_id:
                config = c
                break
        
        if not config:
            print(f"未找到配置ID {config_id}")
            return
        
        # 获取回测结果
        result = self.db.get_backtest_result(config_id)
        
        if not result:
            print(f"未找到回测结果 (配置ID: {config_id})")
            return
        
        print("\n" + "=" * 80)
        print("回测详情")
        print("=" * 80)
        print(f"配置ID: {config_id}")
        print(f"标的代码: {config['symbol']}")
        print(f"标的名称: {config['name']}")
        print(f"回测时间: {config['start_date']} 到 {config['end_date']}")
        print(f"创建时间: {config['created_at']}")
        print("-" * 80)
        print(f"初始资金: {config['initial_capital']:,.2f} 元")
        print(f"最终资产: {result['final_value']:,.2f} 元")
        print(f"总收益: {result['total_return']:,.2f} 元")
        print(f"总收益率: {result['total_return_rate']:.2f}%")
        print(f"年化收益率: {result['annualized_return']:.2f}%")
        print("-" * 80)
        print(f"最大回撤: {result['max_drawdown']:,.2f} 元")
        print(f"最大回撤率: {result['max_drawdown_rate']:.2f}%")
        print(f"夏普比率: {result['sharpe_ratio']:.3f}")
        print("-" * 80)
        print(f"总交易次数: {result['total_trades']}")
        print(f"盈利交易: {result['winning_trades']}")
        print(f"亏损交易: {result['losing_trades']}")
        print(f"胜率: {result['win_rate']:.2f}%")
        print(f"已实现盈亏: {result['realized_profit']:,.2f} 元")
        print("=" * 80)
    
    def view_trades(self, config_id: int, limit: int = 20):
        """查看交易记录"""
        trades = self.db.get_trade_records(config_id)
        
        if not trades:
            print(f"未找到交易记录 (配置ID: {config_id})")
            return
        
        print(f"\n交易记录 (配置ID: {config_id}):")
        print("-" * 90)
        print(f"{'日期':<12} {'类型':<6} {'价格':<10} {'数量':<8} {'金额':<12} {'网格层级':<10} {'盈亏':<10}")
        print("-" * 90)
        
        for trade in trades[:limit]:
            profit_str = f"{trade['profit']:.2f}" if trade['profit'] else "-"
            print(f"{trade['trade_time']:<12} {trade['trade_type']:<6} {trade['price']:<10.3f} "
                  f"{trade['quantity']:<8} {trade['amount']:<12.2f} {trade['grid_level']:<10} {profit_str:<10}")
        
        print("-" * 90)
        print(f"显示前 {limit} 条，总计 {len(trades)} 条交易记录")
    
    def view_positions(self, config_id: int, limit: int = 20):
        """查看每日持仓"""
        positions = self.db.get_daily_positions(config_id)
        
        if not positions:
            print(f"未找到持仓记录 (配置ID: {config_id})")
            return
        
        print(f"\n每日持仓 (配置ID: {config_id}):")
        print("-" * 80)
        print(f"{'日期':<12} {'持股数':<10} {'现金':<15} {'市值':<15} {'总资产':<15}")
        print("-" * 80)
        
        for pos in positions[:limit]:
            print(f"{pos['date']:<12} {pos['position_quantity']:<10} {pos['cash']:<15,.2f} "
                  f"{pos['market_value']:<15,.2f} {pos['total_value']:<15,.2f}")
        
        print("-" * 80)
        print(f"显示前 {limit} 条，总计 {len(positions)} 条持仓记录")
    
    def plot_position_curve(self, config_id: int, save_path: str = None):
        """绘制资产曲线"""
        positions = self.db.get_daily_positions(config_id)
        
        if not positions:
            print(f"未找到持仓记录 (配置ID: {config_id})")
            return
        
        # 准备数据
        dates = [datetime.strptime(p['date'], '%Y-%m-%d') for p in positions]
        total_values = [p['total_value'] for p in positions]
        cash = [p['cash'] for p in positions]
        market_values = [p['market_value'] for p in positions]
        
        # 绘制图表
        plt.figure(figsize=(12, 6))
        
        plt.plot(dates, total_values, label='总资产', linewidth=2)
        plt.plot(dates, cash, label='现金', alpha=0.7)
        plt.plot(dates, market_values, label='市值', alpha=0.7)
        
        plt.xlabel('日期')
        plt.ylabel('金额 (元)')
        plt.title('资产变化曲线')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # 调整日期显示
        plt.gcf().autofmt_xdate()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图表已保存到 {save_path}")
        else:
            plt.savefig(f'position_curve_{config_id}.png', dpi=300, bbox_inches='tight')
            print(f"图表已保存到 position_curve_{config_id}.png")
        
        plt.close()
    
    def compare_backtests(self, config_ids: List[int]):
        """对比多个回测结果"""
        results = []
        for config_id in config_ids:
            result = self.db.get_backtest_result(config_id)
            if result:
                configs = self.db.get_backtest_configs()
                config = None
                for c in configs:
                    if c['id'] == config_id:
                        config = c
                        break
                
                if config:
                    results.append({
                        'config_id': config_id,
                        'symbol': config['symbol'],
                        'name': config['name'],
                        **result
                    })
        
        if not results:
            print("没有找到回测结果")
            return
        
        print("\n回测对比:")
        print("-" * 120)
        print(f"{'配置ID':<8} {'代码':<10} {'名称':<15} {'总收益率':<12} {'年化收益':<12} "
              f"{'最大回撤':<12} {'夏普比率':<10} {'交易次数':<10} {'胜率':<10}")
        print("-" * 120)
        
        for r in results:
            print(f"{r['config_id']:<8} {r['symbol']:<10} {r['name']:<15} "
                  f"{r['total_return_rate']:<12.2f}% {r['annualized_return']:<12.2f}% "
                  f"{r['max_drawdown_rate']:<12.2f}% {r['sharpe_ratio']:<10.3f} "
                  f"{r['total_trades']:<10} {r['win_rate']:<10.2f}%")
        
        print("-" * 120)
    
    def export_result(self, config_id: int, export_dir: str = "export"):
        """导出回测结果到CSV"""
        import os
        
        # 创建导出目录
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)
        
        # 获取配置信息
        configs = self.db.get_backtest_configs()
        config = None
        for c in configs:
            if c['id'] == config_id:
                config = c
                break
        
        if not config:
            print(f"未找到配置ID {config_id}")
            return
        
        # 获取结果
        result = self.db.get_backtest_result(config_id)
        trades = self.db.get_trade_records(config_id)
        positions = self.db.get_daily_positions(config_id)
        
        if not result:
            print(f"未找到回测结果 (配置ID: {config_id})")
            return
        
        # 导出结果摘要
        result_file = os.path.join(export_dir, f"{config['symbol']}_{config_id}_result.csv")
        result_df = pd.DataFrame([{
            '配置ID': config_id,
            '代码': config['symbol'],
            '名称': config['name'],
            '开始日期': config['start_date'],
            '结束日期': config['end_date'],
            '初始资金': config['initial_capital'],
            '最终资产': result['final_value'],
            '总收益': result['total_return'],
            '总收益率': result['total_return_rate'],
            '年化收益率': result['annualized_return'],
            '最大回撤': result['max_drawdown'],
            '最大回撤率': result['max_drawdown_rate'],
            '夏普比率': result['sharpe_ratio'],
            '总交易次数': result['total_trades'],
            '盈利交易': result['winning_trades'],
            '亏损交易': result['losing_trades'],
            '胜率': result['win_rate']
        }])
        result_df.to_csv(result_file, index=False, encoding='utf-8-sig')
        print(f"结果摘要已导出到 {result_file}")
        
        # 导出交易记录
        if trades:
            trades_file = os.path.join(export_dir, f"{config['symbol']}_{config_id}_trades.csv")
            trades_df = pd.DataFrame(trades)
            trades_df.to_csv(trades_file, index=False, encoding='utf-8-sig')
            print(f"交易记录已导出到 {trades_file}")
        
        # 导出持仓记录
        if positions:
            positions_file = os.path.join(export_dir, f"{config['symbol']}_{config_id}_positions.csv")
            positions_df = pd.DataFrame(positions)
            positions_df.to_csv(positions_file, index=False, encoding='utf-8-sig')
            print(f"持仓记录已导出到 {positions_file}")


if __name__ == "__main__":
    # 测试代码
    from database import Database
    
    db = Database("grid_trading.db")
    viewer = ResultViewer(db)
    
    # 列出所有回测
    viewer.list_backtests()
    
    # 如果有回测记录，查看详情
    configs = db.get_backtest_configs(1)
    if configs:
        config_id = configs[0]['id']
        viewer.view_result(config_id)
        viewer.view_trades(config_id)
        viewer.view_positions(config_id)
        viewer.plot_position_curve(config_id)