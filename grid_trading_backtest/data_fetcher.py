"""
数据获取模块
支持从网络获取股票和ETF的历史数据
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import time


class DataFetcher:
    """数据获取类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_stock_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取股票历史数据
        :param symbol: 股票代码，如 '000001' 或 'sh000001' 或 'sz000001'
        :param start_date: 开始日期，格式 'YYYY-MM-DD'
        :param end_date: 结束日期，格式 'YYYY-MM-DD'
        :return: DataFrame包含开高低收量等数据
        """
        # 标准化股票代码
        symbol = self._normalize_symbol(symbol)
        
        # 尝试多个数据源
        df = self._fetch_from_sina(symbol, start_date, end_date)
        
        if df is None or df.empty:
            df = self._fetch_from_eastmoney(symbol, start_date, end_date)
        
        if df is None or df.empty:
            raise ValueError(f"无法获取股票 {symbol} 的数据")
        
        return df
    
    def _normalize_symbol(self, symbol: str) -> str:
        """标准化股票代码"""
        symbol = symbol.strip()
        
        # 如果已经包含市场前缀
        if symbol.startswith('sh') or symbol.startswith('sz'):
            return symbol
        
        # 根据代码判断市场
        if symbol.startswith(('6', '9')):
            return f'sh{symbol}'
        else:
            return f'sz{symbol}'
    
    def _fetch_from_sina(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """从新浪财经获取数据"""
        try:
            # 转换日期格式
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            # 计算时间范围
            url = f"http://finance.sina.com.cn/realstock/company/{symbol}/hisdata.shtml"
            
            params = {
                'from': start.strftime('%Y-%m-%d'),
                'to': end.strftime('%Y-%m-%d'),
            }
            
            # 新浪财经历史数据API
            api_url = f"http://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData"
            
            params = {
                'symbol': symbol,
                'scale': '240',  # 日线
                'ma': 'no',
                'datalen': str((end - start).days + 1)
            }
            
            response = self.session.get(api_url, params=params, timeout=10)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            if not data or not isinstance(data, list):
                return None
            
            df = pd.DataFrame(data)
            df['date'] = pd.to_datetime(df['day'])
            df.set_index('date', inplace=True)
            
            # 重命名列
            df.rename(columns={
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'close': 'close',
                'volume': 'volume'
            }, inplace=True)
            
            # 过滤日期范围
            df = df[(df.index >= start_date) & (df.index <= end_date)]
            
            return df[['open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            print(f"从新浪获取数据失败: {e}")
            return None
    
    def _fetch_from_eastmoney(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """从东方财富获取数据"""
        try:
            # 提取市场代码
            if symbol.startswith('sh'):
                market = '1'
                code = symbol[2:]
            else:
                market = '0'
                code = symbol[2:]
            
            # 转换日期格式
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            # 东方财富API
            url = "http://push2his.eastmoney.com/api/qt/stock/kline/get"
            
            params = {
                'cb': '',
                'secid': f'{market}.{code}',
                'fields1': 'f1,f2,f3,f4,f5,f6',
                'fields2': 'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61',
                'klt': '101',  # 日线
                'fqt': '1',    # 前复权
                'beg': start.strftime('%Y%m%d'),
                'end': end.strftime('%Y%m%d'),
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                return None
            
            # 解析返回数据
            data_str = response.text.strip()
            if not data_str:
                return None
            
            data = response.json()
            
            if not data or 'data' not in data or 'klines' not in data['data']:
                return None
            
            klines = data['data']['klines']
            
            # 解析K线数据
            rows = []
            for kline in klines:
                parts = kline.split(',')
                if len(parts) >= 6:
                    rows.append({
                        'date': pd.to_datetime(parts[0]),
                        'open': float(parts[1]),
                        'close': float(parts[2]),
                        'high': float(parts[3]),
                        'low': float(parts[4]),
                        'volume': float(parts[5]),
                    })
            
            if not rows:
                return None
            
            df = pd.DataFrame(rows)
            df.set_index('date', inplace=True)
            
            # 过滤日期范围
            df = df[(df.index >= start_date) & (df.index <= end_date)]
            
            return df[['open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            print(f"从东方财富获取数据失败: {e}")
            return None
    
    def fetch_etf_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取ETF历史数据
        ETF数据获取与股票相同
        """
        return self.fetch_stock_data(symbol, start_date, end_date)
    
    def get_realtime_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        获取实时行情
        :param symbol: 股票/ETF代码
        :return: 实时行情数据
        """
        symbol = self._normalize_symbol(symbol)
        
        try:
            # 新浪实时行情接口
            url = f"http://hq.sinajs.cn/list={symbol}"
            
            response = self.session.get(url, timeout=5)
            
            if response.status_code != 200:
                return None
            
            # 解析数据
            data_str = response.text.split('="')[1].rstrip('";')
            
            if not data_str:
                return None
            
            parts = data_str.split(',')
            
            return {
                'symbol': symbol,
                'name': parts[0],
                'open': float(parts[1]) if parts[1] else 0,
                'last_close': float(parts[2]) if parts[2] else 0,
                'price': float(parts[3]) if parts[3] else 0,
                'high': float(parts[4]) if parts[4] else 0,
                'low': float(parts[5]) if parts[5] else 0,
                'volume': float(parts[8]) if parts[8] else 0,
                'amount': float(parts[9]) if parts[9] else 0,
                'date': parts[30],
                'time': parts[31]
            }
            
        except Exception as e:
            print(f"获取实时行情失败: {e}")
            return None
    
    def validate_symbol(self, symbol: str) -> bool:
        """
        验证股票/ETF代码是否有效
        :param symbol: 股票/ETF代码
        :return: 是否有效
        """
        try:
            quote = self.get_realtime_quote(symbol)
            return quote is not None and quote.get('price', 0) > 0
        except:
            return False


if __name__ == "__main__":
    # 测试代码
    fetcher = DataFetcher()
    
    # 测试获取数据
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    
    print(f"测试获取数据: {start_date} 到 {end_date}")
    
    try:
        df = fetcher.fetch_stock_data('sh600000', start_date, end_date)
        print("\n股票数据示例:")
        print(df.head())
        print(f"\n数据行数: {len(df)}")
    except Exception as e:
        print(f"错误: {e}")