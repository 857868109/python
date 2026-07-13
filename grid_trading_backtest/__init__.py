"""
网格交易回测系统
用于回测股票和场内ETF网格交易策略的投资收益
"""

from .database import Database
from .data_fetcher import DataFetcher
from .grid_strategy import GridStrategy, GridType
from .backtest_engine import BacktestEngine
from .config_manager import ConfigManager, BacktestConfig
from .result_viewer import ResultViewer

__version__ = '1.0.0'
__author__ = 'Grid Trading Team'

__all__ = [
    'Database',
    'DataFetcher',
    'GridStrategy',
    'GridType',
    'BacktestEngine',
    'ConfigManager',
    'BacktestConfig',
    'ResultViewer',
    'quick_backtest'
]


def quick_backtest(symbol: str,
                   start_date: str,
                   end_date: str,
                   initial_capital: float = 100000,
                   grid_type: str = "arithmetic",
                   upper_price: float = None,
                   lower_price: float = None,
                   grid_count: int = 10):
    """
    快速回测函数
    
    :param symbol: 股票/ETF代码（如 'sh600000', 'sz159915'）
    :param start_date: 开始日期（格式：YYYY-MM-DD）
    :param end_date: 结束日期（格式：YYYY-MM-DD）
    :param initial_capital: 初始资金（默认：100000）
    :param grid_type: 网格类型 'arithmetic'（等差） 或 'geometric'（等比）
    :param upper_price: 价格上限（可选，自动计算）
    :param lower_price: 价格下限（可选，自动计算）
    :param grid_count: 网格数量（默认：10）
    
    使用示例:
        from grid_trading_backtest import quick_backtest
        
        result = quick_backtest(
            symbol='sh600000',
            start_date='2023-01-01',
            end_date='2023-12-31',
            initial_capital=100000,
            grid_type='arithmetic',
            grid_count=10
        )
    """
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    from main import quick_backtest as _quick_backtest
    return _quick_backtest(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        initial_capital=initial_capital,
        grid_type=grid_type,
        upper_price=upper_price,
        lower_price=lower_price,
        grid_count=grid_count
    )