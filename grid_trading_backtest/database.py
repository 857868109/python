"""
数据库模型和初始化脚本
支持保存网格交易回测结果和交易记录
"""
import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """数据库管理类"""
    
    def __init__(self, db_path: str = "grid_trading.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 回测配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backtest_configs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                name TEXT,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                initial_capital REAL NOT NULL,
                grid_type TEXT NOT NULL,
                grid_params TEXT NOT NULL,
                created_at TEXT NOT NULL,
                description TEXT
            )
        ''')
        
        # 回测结果表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backtest_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                config_id INTEGER NOT NULL,
                total_return REAL NOT NULL,
                total_return_rate REAL NOT NULL,
                max_drawdown REAL NOT NULL,
                max_drawdown_rate REAL NOT NULL,
                total_trades INTEGER NOT NULL,
                winning_trades INTEGER NOT NULL,
                losing_trades INTEGER NOT NULL,
                win_rate REAL NOT NULL,
                sharpe_ratio REAL,
                annualized_return REAL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (config_id) REFERENCES backtest_configs(id)
            )
        ''')
        
        # 交易记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trade_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                config_id INTEGER NOT NULL,
                trade_time TEXT NOT NULL,
                trade_type TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                amount REAL NOT NULL,
                grid_level INTEGER,
                profit REAL,
                FOREIGN KEY (config_id) REFERENCES backtest_configs(id)
            )
        ''')
        
        # 每日持仓记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                config_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                position_quantity INTEGER NOT NULL,
                cash REAL NOT NULL,
                market_value REAL NOT NULL,
                total_value REAL NOT NULL,
                FOREIGN KEY (config_id) REFERENCES backtest_configs(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_backtest_config(self, config_data: Dict[str, Any]) -> int:
        """保存回测配置，返回配置ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO backtest_configs 
            (symbol, name, start_date, end_date, initial_capital, grid_type, grid_params, created_at, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            config_data['symbol'],
            config_data.get('name', ''),
            config_data['start_date'],
            config_data['end_date'],
            config_data['initial_capital'],
            config_data['grid_type'],
            config_data['grid_params'],
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            config_data.get('description', '')
        ))
        
        config_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return config_id
    
    def save_backtest_result(self, result_data: Dict[str, Any]) -> int:
        """保存回测结果，返回结果ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO backtest_results 
            (config_id, total_return, total_return_rate, max_drawdown, max_drawdown_rate,
             total_trades, winning_trades, losing_trades, win_rate, sharpe_ratio,
             annualized_return, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            result_data['config_id'],
            result_data['total_return'],
            result_data['total_return_rate'],
            result_data['max_drawdown'],
            result_data['max_drawdown_rate'],
            result_data['total_trades'],
            result_data['winning_trades'],
            result_data['losing_trades'],
            result_data['win_rate'],
            result_data.get('sharpe_ratio'),
            result_data.get('annualized_return'),
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))
        
        result_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return result_id
    
    def save_trade_record(self, trade_data: Dict[str, Any]) -> int:
        """保存交易记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO trade_records 
            (config_id, trade_time, trade_type, price, quantity, amount, grid_level, profit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            trade_data['config_id'],
            trade_data['trade_time'],
            trade_data['trade_type'],
            trade_data['price'],
            trade_data['quantity'],
            trade_data['amount'],
            trade_data.get('grid_level'),
            trade_data.get('profit')
        ))
        
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return trade_id
    
    def save_daily_position(self, position_data: Dict[str, Any]) -> int:
        """保存每日持仓记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO daily_positions 
            (config_id, date, position_quantity, cash, market_value, total_value)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            position_data['config_id'],
            position_data['date'],
            position_data['position_quantity'],
            position_data['cash'],
            position_data['market_value'],
            position_data['total_value']
        ))
        
        position_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return position_id
    
    def get_backtest_configs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取回测配置列表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM backtest_configs 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,))
        
        configs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return configs
    
    def get_backtest_result(self, config_id: int) -> Optional[Dict[str, Any]]:
        """获取指定配置的回测结果"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM backtest_results 
            WHERE config_id = ?
        ''', (config_id,))
        
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def get_trade_records(self, config_id: int) -> List[Dict[str, Any]]:
        """获取指定配置的交易记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM trade_records 
            WHERE config_id = ?
            ORDER BY trade_time ASC
        ''', (config_id,))
        
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return records
    
    def get_daily_positions(self, config_id: int) -> List[Dict[str, Any]]:
        """获取指定配置的每日持仓"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM daily_positions 
            WHERE config_id = ?
            ORDER BY date ASC
        ''', (config_id,))
        
        positions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return positions
    
    def delete_backtest(self, config_id: int):
        """删除指定的回测记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM trade_records WHERE config_id = ?', (config_id,))
        cursor.execute('DELETE FROM daily_positions WHERE config_id = ?', (config_id,))
        cursor.execute('DELETE FROM backtest_results WHERE config_id = ?', (config_id,))
        cursor.execute('DELETE FROM backtest_configs WHERE id = ?', (config_id,))
        
        conn.commit()
        conn.close()