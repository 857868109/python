"""
回测引擎
执行网格交易策略的回测
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass, field

from grid_strategy import GridStrategy
from database import Database


@dataclass
class Position:
    """持仓信息"""
    quantity: int = 0  # 持仓股数
    cash: float = 0.0  # 现金
    market_value: float = 0.0  # 市值
    total_value: float = 0.0  # 总资产
    cost_price: float = 0.0  # 成本价
    realized_profit: float = 0.0  # 已实现盈亏
    total_trades: int = 0  # 总交易次数
    winning_trades: int = 0  # 盈利交易次数
    losing_trades: int = 0  # 亏损交易次数


@dataclass
class Trade:
    """交易记录"""
    time: str
    type: str  # 'buy' or 'sell'
    price: float
    quantity: int
    amount: float
    grid_level: int
    profit: float = 0.0


class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, 
                 symbol: str,
                 data: pd.DataFrame,
                 strategy: GridStrategy,
                 initial_capital: float,
                 db: Database = None):
        """
        初始化回测引擎
        :param symbol: 股票/ETF代码
        :param data: 历史行情数据（DataFrame，需包含open/high/low/close/volume）
        :param strategy: 网格策略实例
        :param initial_capital: 初始资金
        :param db: 数据库实例（可选）
        """
        self.symbol = symbol
        self.data = data
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.db = db
        
        # 初始化持仓
        self.position = Position(cash=initial_capital)
        
        # 交易记录
        self.trades: List[Trade] = []
        
        # 每日持仓记录
        self.daily_positions: List[Dict[str, Any]] = []
        
        # 回测结果
        self.result: Dict[str, Any] = {}
    
    def run(self, config_id: int = None) -> Dict[str, Any]:
        """
        执行回测
        :param config_id: 回测配置ID（用于保存到数据库）
        :return: 回测结果
        """
        print(f"\n开始回测 {self.symbol}...")
        print(f"回测时间范围: {self.data.index[0].strftime('%Y-%m-%d')} 到 {self.data.index[-1].strftime('%Y-%m-%d')}")
        print(f"数据总行数: {len(self.data)}")
        
        # 初始化
        previous_level = None
        first_price = None
        
        # 遍历每个交易日
        for i, (date, row) in enumerate(self.data.iterrows()):
            # 使用收盘价作为交易价格
            current_price = row['close']
            
            # 初始化：第一天的处理
            if previous_level is None:
                first_price = current_price
                # 根据初始价格建立初始仓位
                self._initialize_position(current_price, date)
                previous_level = self.strategy.get_grid_level(current_price)
                continue
            
            # 判断当前网格层级
            current_level = self.strategy.get_grid_level(current_price)
            
            # 检查是否跨越网格
            if current_level != previous_level:
                # 买入信号：价格下跌，网格层级下降
                if self.strategy.should_buy(current_level, previous_level):
                    # 计算跨越的网格数
                    levels_crossed = previous_level - current_level
                    self._execute_buy(current_price, date, levels_crossed)
                
                # 卖出信号：价格上涨，网格层级上升
                elif self.strategy.should_sell(current_level, previous_level):
                    # 计算跨越的网格数
                    levels_crossed = current_level - previous_level
                    self._execute_sell(current_price, date, levels_crossed)
                
                previous_level = current_level
            
            # 记录每日持仓
            self._record_daily_position(date, current_price)
        
        # 计算回测结果
        self._calculate_result()
        
        # 保存到数据库
        if self.db and config_id:
            self._save_to_database(config_id)
        
        return self.result
    
    def _initialize_position(self, price: float, date):
        """初始化仓位"""
        # 在初始价格附近建立半仓
        amount = self.initial_capital * 0.5
        quantity = int(amount / price / 100) * 100  # 向下取整到100股
        
        if quantity > 0:
            self.position.quantity = quantity
            self.position.cash = self.initial_capital - quantity * price
            self.position.cost_price = price
            self.position.market_value = quantity * price
            self.position.total_value = self.position.cash + self.position.market_value
            
            # 记录初始买入
            trade = Trade(
                time=date.strftime('%Y-%m-%d'),
                type='buy',
                price=price,
                quantity=quantity,
                amount=quantity * price,
                grid_level=self.strategy.get_grid_level(price)
            )
            self.trades.append(trade)
    
    def _execute_buy(self, price: float, date, levels_crossed: int = 1):
        """执行买入"""
        # 每跨越一个网格买入一笔
        for _ in range(levels_crossed):
            # 计算买入数量
            quantity = self.strategy.calculate_trade_quantity(price, is_buy=True)
            amount = quantity * price
            
            # 检查资金是否足够
            if self.position.cash >= amount:
                # 更新成本价
                total_cost = self.position.cost_price * self.position.quantity + amount
                self.position.quantity += quantity
                self.position.cost_price = total_cost / self.position.quantity
                
                # 更新现金
                self.position.cash -= amount
                
                # 记录交易
                trade = Trade(
                    time=date.strftime('%Y-%m-%d'),
                    type='buy',
                    price=price,
                    quantity=quantity,
                    amount=amount,
                    grid_level=self.strategy.get_grid_level(price)
                )
                self.trades.append(trade)
                self.position.total_trades += 1
    
    def _execute_sell(self, price: float, date, levels_crossed: int = 1):
        """执行卖出"""
        # 每跨越一个网格卖出一笔
        for _ in range(levels_crossed):
            # 计算卖出数量
            quantity = self.strategy.calculate_trade_quantity(price, is_buy=False)
            
            # 检查持仓是否足够
            if self.position.quantity >= quantity:
                amount = quantity * price
                
                # 计算本次交易盈亏
                profit = (price - self.position.cost_price) * quantity
                
                # 更新持仓
                self.position.quantity -= quantity
                
                # 如果卖光了，成本价重置
                if self.position.quantity == 0:
                    self.position.cost_price = 0
                
                # 更新现金
                self.position.cash += amount
                
                # 更新盈亏统计
                self.position.realized_profit += profit
                self.position.total_trades += 1
                if profit >= 0:
                    self.position.winning_trades += 1
                else:
                    self.position.losing_trades += 1
                
                # 记录交易
                trade = Trade(
                    time=date.strftime('%Y-%m-%d'),
                    type='sell',
                    price=price,
                    quantity=quantity,
                    amount=amount,
                    grid_level=self.strategy.get_grid_level(price),
                    profit=profit
                )
                self.trades.append(trade)
    
    def _record_daily_position(self, date, price: float):
        """记录每日持仓"""
        self.position.market_value = self.position.quantity * price
        self.position.total_value = self.position.cash + self.position.market_value
        
        self.daily_positions.append({
            'date': date.strftime('%Y-%m-%d'),
            'position_quantity': self.position.quantity,
            'cash': self.position.cash,
            'market_value': self.position.market_value,
            'total_value': self.position.total_value
        })
    
    def _calculate_result(self):
        """计算回测结果"""
        # 总收益率
        final_value = self.position.total_value
        total_return = final_value - self.initial_capital
        total_return_rate = (total_return / self.initial_capital) * 100
        
        # 最大回撤
        max_drawdown, max_drawdown_rate = self._calculate_max_drawdown()
        
        # 胜率
        win_rate = 0.0
        if self.position.total_trades > 0:
            win_rate = (self.position.winning_trades / self.position.total_trades) * 100
        
        # 夏普比率
        sharpe_ratio = self._calculate_sharpe_ratio()
        
        # 年化收益率
        annualized_return = self._calculate_annualized_return()
        
        self.result = {
            'total_return': total_return,
            'total_return_rate': total_return_rate,
            'max_drawdown': max_drawdown,
            'max_drawdown_rate': max_drawdown_rate,
            'total_trades': self.position.total_trades,
            'winning_trades': self.position.winning_trades,
            'losing_trades': self.position.losing_trades,
            'win_rate': win_rate,
            'sharpe_ratio': sharpe_ratio,
            'annualized_return': annualized_return,
            'final_value': final_value,
            'realized_profit': self.position.realized_profit,
            'total_buy_trades': len([t for t in self.trades if t.type == 'buy']),
            'total_sell_trades': len([t for t in self.trades if t.type == 'sell'])
        }
    
    def _calculate_max_drawdown(self) -> Tuple[float, float]:
        """计算最大回撤"""
        if not self.daily_positions:
            return 0.0, 0.0
        
        values = [p['total_value'] for p in self.daily_positions]
        peak = values[0]
        max_drawdown = 0.0
        max_drawdown_rate = 0.0
        
        for value in values:
            if value > peak:
                peak = value
            
            drawdown = peak - value
            if drawdown > max_drawdown:
                max_drawdown = drawdown
                max_drawdown_rate = (drawdown / peak) * 100
        
        return max_drawdown, max_drawdown_rate
    
    def _calculate_sharpe_ratio(self, risk_free_rate: float = 0.03) -> float:
        """计算夏普比率"""
        if len(self.daily_positions) < 2:
            return 0.0
        
        # 计算日收益率
        values = [p['total_value'] for p in self.daily_positions]
        returns = []
        for i in range(1, len(values)):
            daily_return = (values[i] - values[i-1]) / values[i-1]
            returns.append(daily_return)
        
        if not returns:
            return 0.0
        
        # 计算夏普比率
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
        
        # 年化夏普比率
        daily_risk_free = risk_free_rate / 252
        sharpe_ratio = (avg_return - daily_risk_free) / std_return * np.sqrt(252)
        
        return sharpe_ratio
    
    def _calculate_annualized_return(self) -> float:
        """计算年化收益率"""
        if not self.daily_positions:
            return 0.0
        
        # 计算天数
        start_date = self.daily_positions[0]['date']
        end_date = self.daily_positions[-1]['date']
        
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        days = (end - start).days
        
        if days == 0:
            return 0.0
        
        # 计算年化收益率
        final_value = self.daily_positions[-1]['total_value']
        total_return_rate = (final_value - self.initial_capital) / self.initial_capital
        annualized_return = ((1 + total_return_rate) ** (365 / days) - 1) * 100
        
        return annualized_return
    
    def _save_to_database(self, config_id: int):
        """保存回测结果到数据库"""
        if not self.db:
            return
        
        # 保存回测结果
        result_data = {
            'config_id': config_id,
            **self.result
        }
        self.db.save_backtest_result(result_data)
        
        # 保存交易记录
        for trade in self.trades:
            trade_data = {
                'config_id': config_id,
                'trade_time': trade.time,
                'trade_type': trade.type,
                'price': trade.price,
                'quantity': trade.quantity,
                'amount': trade.amount,
                'grid_level': trade.grid_level,
                'profit': trade.profit
            }
            self.db.save_trade_record(trade_data)
        
        # 保存每日持仓
        for position in self.daily_positions:
            position_data = {
                'config_id': config_id,
                **position
            }
            self.db.save_daily_position(position_data)
        
        print(f"\n回测结果已保存到数据库 (配置ID: {config_id})")
    
    def print_result(self):
        """打印回测结果"""
        print("\n" + "=" * 60)
        print("回测结果汇总")
        print("=" * 60)
        print(f"初始资金: {self.initial_capital:,.2f} 元")
        print(f"最终资产: {self.result['final_value']:,.2f} 元")
        print(f"总收益: {self.result['total_return']:,.2f} 元")
        print(f"总收益率: {self.result['total_return_rate']:.2f}%")
        print(f"年化收益率: {self.result['annualized_return']:.2f}%")
        print(f"最大回撤: {self.result['max_drawdown']:,.2f} 元")
        print(f"最大回撤率: {self.result['max_drawdown_rate']:.2f}%")
        print(f"夏普比率: {self.result['sharpe_ratio']:.3f}")
        print(f"总交易次数: {self.result['total_trades']}")
        print(f"  买入次数: {self.result['total_buy_trades']}")
        print(f"  卖出次数: {self.result['total_sell_trades']}")
        print(f"盈利次数: {self.result['winning_trades']}")
        print(f"亏损次数: {self.result['losing_trades']}")
        print(f"胜率: {self.result['win_rate']:.2f}%")
        print(f"已实现盈亏: {self.result['realized_profit']:,.2f} 元")
        print("=" * 60)
    
    def print_trades(self, limit: int = 10):
        """打印交易记录"""
        print(f"\n最近 {min(limit, len(self.trades))} 条交易记录:")
        print("-" * 80)
        print(f"{'日期':<12} {'类型':<6} {'价格':<10} {'数量':<8} {'金额':<12} {'盈亏':<10}")
        print("-" * 80)
        
        for trade in self.trades[-limit:]:
            profit_str = f"{trade.profit:.2f}" if trade.profit != 0 else "-"
            print(f"{trade.time:<12} {trade.type:<6} {trade.price:<10.3f} {trade.quantity:<8} {trade.amount:<12.2f} {profit_str:<10}")


if __name__ == "__main__":
    # 测试代码
    from data_fetcher import DataFetcher
    from datetime import datetime, timedelta
    
    # 获取数据
    fetcher = DataFetcher()
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    
    print(f"获取数据: {start_date} 到 {end_date}")
    data = fetcher.fetch_stock_data('sh600000', start_date, end_date)
    
    # 创建网格策略
    strategy = GridStrategy(
        grid_type='arithmetic',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10,
        total_investment=100000
    )
    
    # 创建回测引擎
    engine = BacktestEngine(
        symbol='sh600000',
        data=data,
        strategy=strategy,
        initial_capital=100000
    )
    
    # 执行回测
    result = engine.run()
    
    # 打印结果
    engine.print_result()
    engine.print_trades(20)