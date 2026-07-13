"""
网格交易回测系统 - 主程序入口
提供用户交互界面，允许用户设置参数并执行回测
"""
import sys
import os
from datetime import datetime, timedelta

# 添加模块路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Database
from data_fetcher import DataFetcher
from grid_strategy import GridStrategy
from backtest_engine import BacktestEngine
from config_manager import ConfigManager
from result_viewer import ResultViewer


class GridTradingBacktest:
    """网格交易回测系统主类"""
    
    def __init__(self):
        self.db = Database("grid_trading.db")
        self.fetcher = DataFetcher()
        self.config_manager = ConfigManager("grid_configs.json")
        self.result_viewer = ResultViewer(self.db)
    
    def run(self):
        """运行主程序"""
        print("\n" + "=" * 80)
        print("网格交易回测系统")
        print("=" * 80)
        
        while True:
            self._print_menu()
            choice = input("\n请选择操作 (1-9): ").strip()
            
            if choice == '1':
                self._create_new_backtest()
            elif choice == '2':
                self._run_saved_config()
            elif choice == '3':
                self._view_results()
            elif choice == '4':
                self._manage_configs()
            elif choice == '5':
                self._compare_results()
            elif choice == '6':
                self._export_results()
            elif choice == '7':
                self._delete_backtest()
            elif choice == '8':
                self._create_default_configs()
            elif choice == '9':
                print("\n感谢使用网格交易回测系统！")
                break
            else:
                print("\n无效选择，请重新输入")
    
    def _print_menu(self):
        """打印主菜单"""
        print("\n" + "-" * 80)
        print("主菜单:")
        print("-" * 80)
        print("  1. 创建新回测")
        print("  2. 运行已保存的配置")
        print("  3. 查看回测结果")
        print("  4. 管理配置")
        print("  5. 对比多个回测结果")
        print("  6. 导出回测结果")
        print("  7. 删除回测记录")
        print("  8. 创建默认配置模板")
        print("  9. 退出")
        print("-" * 80)
    
    def _create_new_backtest(self):
        """创建新回测"""
        print("\n" + "=" * 80)
        print("创建新回测")
        print("=" * 80)
        
        try:
            # 输入基本信息
            symbol = input("\n请输入股票/ETF代码 (如 sh600000 或 sz159915): ").strip()
            name = input("请输入标的名称 (可选): ").strip()
            
            if not symbol:
                print("股票/ETF代码不能为空")
                return
            
            # 输入回测时间范围
            print("\n回测时间范围:")
            print("  格式: YYYY-MM-DD")
            
            start_date = input("请输入开始日期: ").strip()
            end_date = input("请输入结束日期: ").strip()
            
            if not start_date or not end_date:
                print("日期不能为空")
                return
            
            # 输入初始资金
            initial_capital = input("\n请输入初始资金 (默认 100000): ").strip()
            if not initial_capital:
                initial_capital = 100000.0
            else:
                initial_capital = float(initial_capital)
            
            # 输入网格参数
            print("\n网格参数设置:")
            print("  网格类型: arithmetic (等差) 或 geometric (等比)")
            
            grid_type = input("请输入网格类型 (默认 arithmetic): ").strip()
            if not grid_type:
                grid_type = "arithmetic"
            
            upper_price = float(input("请输入价格上限: ").strip())
            lower_price = float(input("请输入价格下限: ").strip())
            grid_count = int(input("请输入网格数量 (默认 10): ").strip() or "10")
            
            # 获取数据
            print(f"\n正在获取 {symbol} 的历史数据...")
            data = self.fetcher.fetch_stock_data(symbol, start_date, end_date)
            print(f"成功获取 {len(data)} 条数据")
            
            # 创建网格策略
            strategy = GridStrategy(
                grid_type=grid_type,
                upper_price=upper_price,
                lower_price=lower_price,
                grid_count=grid_count,
                total_investment=initial_capital
            )
            
            strategy.print_grid_info()
            
            # 保存回测配置到数据库
            config_data = {
                'symbol': symbol,
                'name': name,
                'start_date': start_date,
                'end_date': end_date,
                'initial_capital': initial_capital,
                'grid_type': grid_type,
                'grid_params': strategy.grid_params
            }
            
            config_id = self.db.save_backtest_config(config_data)
            
            # 执行回测
            engine = BacktestEngine(
                symbol=symbol,
                data=data,
                strategy=strategy,
                initial_capital=initial_capital,
                db=self.db
            )
            
            result = engine.run(config_id)
            engine.print_result()
            
            # 询问是否保存配置
            save_config = input("\n是否保存此配置以便下次使用？(y/n): ").strip().lower()
            if save_config == 'y':
                config_name = input("请输入配置名称: ").strip()
                if config_name:
                    from config_manager import BacktestConfig
                    backtest_config = BacktestConfig(
                        symbol=symbol,
                        name=name,
                        start_date=start_date,
                        end_date=end_date,
                        initial_capital=initial_capital,
                        grid_type=grid_type,
                        upper_price=upper_price,
                        lower_price=lower_price,
                        grid_count=grid_count
                    )
                    self.config_manager.add_config(config_name, backtest_config)
                    print(f"配置已保存为 '{config_name}'")
            
        except ValueError as e:
            print(f"\n输入错误: {e}")
        except Exception as e:
            print(f"\n回测失败: {e}")
    
    def _run_saved_config(self):
        """运行已保存的配置"""
        print("\n" + "=" * 80)
        print("运行已保存的配置")
        print("=" * 80)
        
        configs = self.config_manager.list_configs()
        
        if not configs:
            print("\n没有保存的配置")
            return
        
        print("\n已保存的配置:")
        print("-" * 80)
        for i, (name, config) in enumerate(configs.items(), 1):
            print(f"{i}. {name} - {config.symbol}")
        print("-" * 80)
        
        choice = input("\n请选择配置编号: ").strip()
        
        try:
            index = int(choice) - 1
            if index < 0 or index >= len(configs):
                print("无效的选择")
                return
            
            config_name = list(configs.keys())[index]
            config = configs[config_name]
            
            print(f"\n选择的配置: {config_name}")
            self.config_manager.print_config(config_name)
            
            # 获取数据
            print(f"\n正在获取 {config.symbol} 的历史数据...")
            data = self.fetcher.fetch_stock_data(
                config.symbol,
                config.start_date,
                config.end_date
            )
            print(f"成功获取 {len(data)} 条数据")
            
            # 创建网格策略
            strategy = GridStrategy(
                grid_type=config.grid_type,
                upper_price=config.upper_price,
                lower_price=config.lower_price,
                grid_count=config.grid_count,
                total_investment=config.initial_capital
            )
            
            # 保存回测配置到数据库
            config_data = {
                'symbol': config.symbol,
                'name': config.name,
                'start_date': config.start_date,
                'end_date': config.end_date,
                'initial_capital': config.initial_capital,
                'grid_type': config.grid_type,
                'grid_params': strategy.grid_params
            }
            
            config_id = self.db.save_backtest_config(config_data)
            
            # 执行回测
            engine = BacktestEngine(
                symbol=config.symbol,
                data=data,
                strategy=strategy,
                initial_capital=config.initial_capital,
                db=self.db
            )
            
            result = engine.run(config_id)
            engine.print_result()
            
        except ValueError as e:
            print(f"\n输入错误: {e}")
        except Exception as e:
            print(f"\n回测失败: {e}")
    
    def _view_results(self):
        """查看回测结果"""
        print("\n" + "=" * 80)
        print("查看回测结果")
        print("=" * 80)
        
        self.result_viewer.list_backtests()
        
        configs = self.db.get_backtest_configs()
        if not configs:
            return
        
        choice = input("\n请输入配置ID查看详情: ").strip()
        
        try:
            config_id = int(choice)
            
            self.result_viewer.view_result(config_id)
            
            # 询问是否查看更多详情
            print("\n更多选项:")
            print("  1. 查看交易记录")
            print("  2. 查看每日持仓")
            print("  3. 绘制资产曲线")
            print("  4. 返回")
            
            sub_choice = input("\n请选择 (1-4): ").strip()
            
            if sub_choice == '1':
                self.result_viewer.view_trades(config_id)
            elif sub_choice == '2':
                self.result_viewer.view_positions(config_id)
            elif sub_choice == '3':
                self.result_viewer.plot_position_curve(config_id)
            
        except ValueError:
            print("无效的配置ID")
    
    def _manage_configs(self):
        """管理配置"""
        print("\n" + "=" * 80)
        print("管理配置")
        print("=" * 80)
        
        print("\n配置管理菜单:")
        print("  1. 列出所有配置")
        print("  2. 查看配置详情")
        print("  3. 更新配置")
        print("  4. 删除配置")
        print("  5. 导出配置")
        print("  6. 导入配置")
        print("  7. 返回")
        
        choice = input("\n请选择 (1-7): ").strip()
        
        if choice == '1':
            self.config_manager.print_all_configs()
        elif choice == '2':
            name = input("请输入配置名称: ").strip()
            self.config_manager.print_config(name)
        elif choice == '3':
            name = input("请输入配置名称: ").strip()
            print("\n可更新的字段: symbol, name, start_date, end_date, initial_capital, grid_type, upper_price, lower_price, grid_count")
            field = input("请输入要更新的字段: ").strip()
            value = input("请输入新的值: ").strip()
            self.config_manager.update_config(name, {field: value})
        elif choice == '4':
            name = input("请输入配置名称: ").strip()
            self.config_manager.remove_config(name)
        elif choice == '5':
            name = input("请输入配置名称: ").strip()
            file = input("请输入导出文件名: ").strip()
            self.config_manager.export_config(name, file)
        elif choice == '6':
            file = input("请输入导入文件名: ").strip()
            name = input("请输入配置名称: ").strip()
            self.config_manager.import_config(file, name)
    
    def _compare_results(self):
        """对比多个回测结果"""
        print("\n" + "=" * 80)
        print("对比多个回测结果")
        print("=" * 80)
        
        self.result_viewer.list_backtests()
        
        configs = self.db.get_backtest_configs()
        if not configs:
            return
        
        choice = input("\n请输入要对比的配置ID（多个ID用逗号分隔）: ").strip()
        
        try:
            config_ids = [int(id.strip()) for id in choice.split(',')]
            self.result_viewer.compare_backtests(config_ids)
        except ValueError:
            print("无效的配置ID")
    
    def _export_results(self):
        """导出回测结果"""
        print("\n" + "=" * 80)
        print("导出回测结果")
        print("=" * 80)
        
        self.result_viewer.list_backtests()
        
        configs = self.db.get_backtest_configs()
        if not configs:
            return
        
        choice = input("\n请输入配置ID: ").strip()
        export_dir = input("请输入导出目录 (默认 export): ").strip() or "export"
        
        try:
            config_id = int(choice)
            self.result_viewer.export_result(config_id, export_dir)
        except ValueError:
            print("无效的配置ID")
    
    def _delete_backtest(self):
        """删除回测记录"""
        print("\n" + "=" * 80)
        print("删除回测记录")
        print("=" * 80)
        
        self.result_viewer.list_backtests()
        
        configs = self.db.get_backtest_configs()
        if not configs:
            return
        
        choice = input("\n请输入要删除的配置ID: ").strip()
        
        try:
            config_id = int(choice)
            confirm = input(f"\n确认删除配置ID {config_id} 的所有记录？(y/n): ").strip().lower()
            if confirm == 'y':
                self.db.delete_backtest(config_id)
                print(f"已删除配置ID {config_id} 的所有记录")
        except ValueError:
            print("无效的配置ID")
    
    def _create_default_configs(self):
        """创建默认配置模板"""
        print("\n创建默认配置模板...")
        self.config_manager.create_default_configs()
        self.config_manager.print_all_configs()


def quick_backtest(symbol: str, 
                   start_date: str,
                   end_date: str,
                   initial_capital: float = 100000,
                   grid_type: str = "arithmetic",
                   upper_price: float = None,
                   lower_price: float = None,
                   grid_count: int = 10):
    """
    快速回测函数（无需交互）
    :param symbol: 股票/ETF代码
    :param start_date: 开始日期
    :param end_date: 结束日期
    :param initial_capital: 初始资金
    :param grid_type: 网格类型
    :param upper_price: 价格上限（如果不设置，将根据数据自动计算）
    :param lower_price: 价格下限（如果不设置，将根据数据自动计算）
    :param grid_count: 网格数量
    :return: 回测结果
    """
    # 创建必要组件
    db = Database("grid_trading.db")
    fetcher = DataFetcher()
    
    # 获取数据
    print(f"正在获取 {symbol} 的历史数据...")
    data = fetcher.fetch_stock_data(symbol, start_date, end_date)
    print(f"成功获取 {len(data)} 条数据")
    
    # 自动计算价格区间（如果未设置）
    if upper_price is None:
        upper_price = float(data['high'].max()) * 1.05
    
    if lower_price is None:
        lower_price = float(data['low'].min()) * 0.95
    
    # 创建网格策略
    strategy = GridStrategy(
        grid_type=grid_type,
        upper_price=upper_price,
        lower_price=lower_price,
        grid_count=grid_count,
        total_investment=initial_capital
    )
    
    strategy.print_grid_info()
    
    # 保存配置
    config_data = {
        'symbol': symbol,
        'name': '',
        'start_date': start_date,
        'end_date': end_date,
        'initial_capital': initial_capital,
        'grid_type': grid_type,
        'grid_params': strategy.grid_params
    }
    
    config_id = db.save_backtest_config(config_data)
    
    # 执行回测
    engine = BacktestEngine(
        symbol=symbol,
        data=data,
        strategy=strategy,
        initial_capital=initial_capital,
        db=db
    )
    
    result = engine.run(config_id)
    engine.print_result()
    
    return result


if __name__ == "__main__":
    # 运行交互式主程序
    app = GridTradingBacktest()
    app.run()
    
    # 或者使用快速回测示例：
    # quick_backtest(
    #     symbol='sh600000',
    #     start_date='2023-01-01',
    #     end_date='2023-12-31',
    #     initial_capital=100000,
    #     grid_type='arithmetic',
    #     grid_count=10
    # )