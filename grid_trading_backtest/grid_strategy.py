"""
网格交易策略核心逻辑
支持等差网格和等比网格两种模式
"""
from typing import List, Dict, Any, Tuple
from enum import Enum
import json


class GridType(Enum):
    """网格类型"""
    ARITHMETIC = "arithmetic"  # 等差网格
    GEOMETRIC = "geometric"    # 等比网格


class GridStrategy:
    """网格交易策略类"""
    
    def __init__(self, 
                 grid_type: str,
                 upper_price: float,
                 lower_price: float,
                 grid_count: int,
                 total_investment: float,
                 min_trade_amount: int = 100):
        """
        初始化网格策略
        :param grid_type: 网格类型 ('arithmetic' 或 'geometric')
        :param upper_price: 网格上限价格
        :param lower_price: 网格下限价格
        :param grid_count: 网格数量
        :param total_investment: 总投资金额
        :param min_trade_amount: 最小交易股数（通常为100股）
        """
        self.grid_type = GridType(grid_type)
        self.upper_price = upper_price
        self.lower_price = lower_price
        self.grid_count = grid_count
        self.total_investment = total_investment
        self.min_trade_amount = min_trade_amount
        
        # 计算网格价格线
        self.grid_prices = self._calculate_grid_prices()
        
        # 计算每格资金量
        self.amount_per_grid = total_investment / grid_count
        
        # 网格参数JSON（用于保存到数据库）
        self.grid_params = json.dumps({
            'grid_type': grid_type,
            'upper_price': upper_price,
            'lower_price': lower_price,
            'grid_count': grid_count,
            'total_investment': total_investment,
            'min_trade_amount': min_trade_amount
        })
    
    def _calculate_grid_prices(self) -> List[float]:
        """计算网格价格线"""
        if self.grid_type == GridType.ARITHMETIC:
            # 等差网格
            step = (self.upper_price - self.lower_price) / self.grid_count
            return [self.lower_price + i * step for i in range(self.grid_count + 1)]
        else:
            # 等比网格
            ratio = (self.upper_price / self.lower_price) ** (1 / self.grid_count)
            return [self.lower_price * (ratio ** i) for i in range(self.grid_count + 1)]
    
    def get_grid_level(self, price: float) -> int:
        """
        根据价格获取当前网格层级
        :param price: 当前价格
        :return: 网格层级（0到grid_count）
        """
        if price <= self.lower_price:
            return 0
        elif price >= self.upper_price:
            return self.grid_count
        else:
            for i in range(len(self.grid_prices) - 1):
                if self.grid_prices[i] <= price < self.grid_prices[i + 1]:
                    return i
            return self.grid_count - 1
    
    def should_buy(self, current_level: int, previous_level: int) -> bool:
        """
        判断是否应该买入
        :param current_level: 当前网格层级
        :param previous_level: 上一时刻网格层级
        :return: 是否买入
        """
        return current_level < previous_level
    
    def should_sell(self, current_level: int, previous_level: int) -> bool:
        """
        判断是否应该卖出
        :param current_level: 当前网格层级
        :param previous_level: 上一时刻网格层级
        :return: 是否卖出
        """
        return current_level > previous_level
    
    def calculate_trade_quantity(self, price: float, is_buy: bool) -> int:
        """
        计算交易数量
        :param price: 交易价格
        :param is_buy: 是否买入
        :return: 交易股数（向下取整到100股）
        """
        amount = self.amount_per_grid / 2  # 每次交易使用一半的资金
        
        if is_buy:
            # 买入时，按当前价格计算能买多少股
            quantity = int(amount / price / self.min_trade_amount) * self.min_trade_amount
        else:
            # 卖出时，返回一个固定的数量（需要结合持仓）
            quantity = int(amount / price / self.min_trade_amount) * self.min_trade_amount
        
        return max(quantity, self.min_trade_amount)
    
    def get_grid_info(self) -> Dict[str, Any]:
        """
        获取网格信息
        :return: 网格配置信息
        """
        return {
            'grid_type': self.grid_type.value,
            'upper_price': self.upper_price,
            'lower_price': self.lower_price,
            'grid_count': self.grid_count,
            'total_investment': self.total_investment,
            'amount_per_grid': self.amount_per_grid,
            'grid_prices': self.grid_prices
        }
    
    @staticmethod
    def from_json(params_json: str) -> 'GridStrategy':
        """
        从JSON字符串创建网格策略实例
        :param params_json: 参数JSON字符串
        :return: 网格策略实例
        """
        params = json.loads(params_json)
        return GridStrategy(
            grid_type=params['grid_type'],
            upper_price=params['upper_price'],
            lower_price=params['lower_price'],
            grid_count=params['grid_count'],
            total_investment=params['total_investment'],
            min_trade_amount=params.get('min_trade_amount', 100)
        )
    
    def print_grid_info(self):
        """打印网格信息"""
        print(f"\n网格交易策略配置:")
        print(f"  网格类型: {'等差网格' if self.grid_type == GridType.ARITHMETIC else '等比网格'}")
        print(f"  价格区间: {self.lower_price:.3f} - {self.upper_price:.3f}")
        print(f"  网格数量: {self.grid_count}")
        print(f"  总投资金额: {self.total_investment:.2f}")
        print(f"  每格资金量: {self.amount_per_grid:.2f}")
        print(f"\n网格价格线:")
        for i, price in enumerate(self.grid_prices):
            print(f"  第{i:2d}档: {price:.3f}")


if __name__ == "__main__":
    # 测试代码
    print("=== 等差网格测试 ===")
    strategy1 = GridStrategy(
        grid_type='arithmetic',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10,
        total_investment=100000
    )
    strategy1.print_grid_info()
    
    print("\n\n=== 等比网格测试 ===")
    strategy2 = GridStrategy(
        grid_type='geometric',
        upper_price=12.0,
        lower_price=8.0,
        grid_count=10,
        total_investment=100000
    )
    strategy2.print_grid_info()
    
    # 测试网格层级判断
    print("\n\n=== 网格层级测试 ===")
    test_prices = [8.5, 9.0, 10.0, 10.5, 11.5]
    for price in test_prices:
        level = strategy1.get_grid_level(price)
        print(f"价格 {price:.2f} -> 网格层级 {level}")
    
    # 测试交易信号
    print("\n\n=== 交易信号测试 ===")
    print("从层级5到层级3 ->", "买入" if strategy1.should_buy(3, 5) else "不操作")
    print("从层级3到层级5 ->", "卖出" if strategy1.should_sell(5, 3) else "不操作")