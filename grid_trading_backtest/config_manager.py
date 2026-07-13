"""
配置管理模块
管理网格交易策略的配置参数
"""
import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class BacktestConfig:
    """回测配置"""
    symbol: str
    name: str = ""
    start_date: str = ""
    end_date: str = ""
    initial_capital: float = 100000.0
    grid_type: str = "arithmetic"
    upper_price: float = 0.0
    lower_price: float = 0.0
    grid_count: int = 10
    min_trade_amount: int = 100


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "grid_config.json"):
        self.config_file = config_file
        self.configs: Dict[str, BacktestConfig] = {}
        self.load_configs()
    
    def load_configs(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for name, config_dict in data.items():
                        self.configs[name] = BacktestConfig(**config_dict)
                print(f"已加载 {len(self.configs)} 个配置")
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                self.configs = {}
    
    def save_configs(self):
        """保存配置文件"""
        try:
            data = {name: asdict(config) for name, config in self.configs.items()}
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"配置已保存到 {self.config_file}")
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def add_config(self, name: str, config: BacktestConfig):
        """添加配置"""
        self.configs[name] = config
        self.save_configs()
    
    def remove_config(self, name: str):
        """删除配置"""
        if name in self.configs:
            del self.configs[name]
            self.save_configs()
    
    def get_config(self, name: str) -> Optional[BacktestConfig]:
        """获取配置"""
        return self.configs.get(name)
    
    def list_configs(self) -> Dict[str, BacktestConfig]:
        """列出所有配置"""
        return self.configs
    
    def update_config(self, name: str, updates: Dict[str, Any]):
        """更新配置"""
        if name in self.configs:
            config = self.configs[name]
            for key, value in updates.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            self.save_configs()
    
    def create_default_configs(self):
        """创建默认配置模板"""
        default_configs = {
            "浦发银行": BacktestConfig(
                symbol="sh600000",
                name="浦发银行",
                start_date="2023-01-01",
                end_date="2023-12-31",
                initial_capital=100000,
                grid_type="arithmetic",
                upper_price=12.0,
                lower_price=8.0,
                grid_count=10
            ),
            "沪深300ETF": BacktestConfig(
                symbol="sh510300",
                name="沪深300ETF",
                start_date="2023-01-01",
                end_date="2023-12-31",
                initial_capital=200000,
                grid_type="geometric",
                upper_price=5.5,
                lower_price=3.5,
                grid_count=15
            ),
            "创业板ETF": BacktestConfig(
                symbol="sz159915",
                name="创业板ETF",
                start_date="2023-01-01",
                end_date="2023-12-31",
                initial_capital=150000,
                grid_type="arithmetic",
                upper_price=2.5,
                lower_price=1.5,
                grid_count=12
            )
        }
        
        for name, config in default_configs.items():
            self.add_config(name, config)
    
    def export_config(self, name: str, export_file: str):
        """导出单个配置"""
        if name in self.configs:
            config = self.configs[name]
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(config), f, indent=4, ensure_ascii=False)
            print(f"配置 {name} 已导出到 {export_file}")
    
    def import_config(self, import_file: str, name: str):
        """导入配置"""
        try:
            with open(import_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                config = BacktestConfig(**data)
                self.add_config(name, config)
                print(f"配置已导入为 {name}")
        except Exception as e:
            print(f"导入配置失败: {e}")
    
    def print_config(self, name: str):
        """打印配置详情"""
        if name in self.configs:
            config = self.configs[name]
            print(f"\n配置名称: {name}")
            print(f"  标的代码: {config.symbol}")
            print(f"  标的名称: {config.name}")
            print(f"  回测开始日期: {config.start_date}")
            print(f"  回测结束日期: {config.end_date}")
            print(f"  初始资金: {config.initial_capital}")
            print(f"  网格类型: {'等差网格' if config.grid_type == 'arithmetic' else '等比网格'}")
            print(f"  价格上限: {config.upper_price}")
            print(f"  价格下限: {config.lower_price}")
            print(f"  网格数量: {config.grid_count}")
            print(f"  最小交易单位: {config.min_trade_amount}")
        else:
            print(f"配置 {name} 不存在")
    
    def print_all_configs(self):
        """打印所有配置"""
        if not self.configs:
            print("没有保存的配置")
        else:
            print("\n所有保存的配置:")
            print("-" * 80)
            for name in self.configs.keys():
                print(f"  {name}")
            print("-" * 80)


if __name__ == "__main__":
    # 测试代码
    manager = ConfigManager("test_config.json")
    
    # 创建默认配置
    manager.create_default_configs()
    
    # 列出所有配置
    manager.print_all_configs()
    
    # 打印单个配置
    manager.print_config("浦发银行")
    
    # 更新配置
    manager.update_config("浦发银行", {"grid_count": 15})
    manager.print_config("浦发银行")
    
    # 导出配置
    manager.export_config("浦发银行", "pufa_bank_config.json")
    
    # 导入配置
    manager.import_config("pufa_bank_config.json", "浦发银行复制版")
    
    # 删除配置
    manager.remove_config("浦发银行复制版")
    manager.print_all_configs()