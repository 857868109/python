# 网格交易回测系统

一个完整的Python网格交易回测系统，支持股票和场内ETF的网格交易策略回测。

## 功能特点

- **自动数据获取**: 从网络获取股票和ETF的历史数据
- **两种网格类型**: 支持等差网格和等比网格
- **自定义参数**: 用户可自行设置网格参数
- **完整回测**: 包含完整的交易模拟和统计分析
- **数据持久化**: 回测结果自动保存到本地SQLite数据库
- **可视化展示**: 支持资产曲线图表生成
- **配置管理**: 可保存、导入、导出配置参数
- **结果对比**: 支持多个回测结果对比分析

## 系统结构

```
grid_trading_backtest/
├── database.py           # 数据库管理模块
├── data_fetcher.py       # 数据获取模块
├── grid_strategy.py      # 网格策略核心逻辑
├── backtest_engine.py    # 回测引擎
├── config_manager.py     # 配置管理模块
├── result_viewer.py      # 结果查看模块
├── main.py               # 主程序入口
├── __init__.py           # 包初始化文件
├── requirements.txt      # 依赖包列表
├── 使用示例.py           # 使用示例代码
└── README.md             # 说明文档
```

## 安装依赖

```bash
pip install -r requirements.txt
```

依赖包:
- requests: 用于网络数据获取
- pandas: 数据处理和分析
- numpy: 数值计算
- matplotlib: 图表生成

## 使用方法

### 1. 交互式使用

运行主程序，通过菜单选择操作:

```bash
python main.py
```

或

```python
from grid_trading_backtest.main import GridTradingBacktest

app = GridTradingBacktest()
app.run()
```

### 2. 快速回测函数

使用快速回测函数，无需交互:

```python
from grid_trading_backtest import quick_backtest

# 回测浦发银行
result = quick_backtest(
    symbol='sh600000',        # 股票代码
    start_date='2023-01-01', # 开始日期
    end_date='2023-12-31',   # 结束日期
    initial_capital=100000,  # 初始资金
    grid_type='arithmetic',  # 网格类型
    upper_price=12.0,        # 价格上限
    lower_price=8.0,         # 价格下限
    grid_count=10            # 网格数量
)
```

### 3. 查看回测结果

```python
from grid_trading_backtest import Database, ResultViewer

db = Database("grid_trading.db")
viewer = ResultViewer(db)

# 列出所有回测
viewer.list_backtests()

# 查看某个回测的详细结果
viewer.view_result(config_id=1)

# 查看交易记录
viewer.view_trades(config_id=1)

# 查看每日持仓
viewer.view_positions(config_id=1)

# 绘制资产曲线
viewer.plot_position_curve(config_id=1)

# 导出结果到CSV
viewer.export_result(config_id=1, export_dir="export")
```

## 网格参数说明

### 网格类型

- **等差网格 (arithmetic)**: 价格间距相等，适合价格波动较为均匀的标的
- **等比网格 (geometric)**: 价格间距按比例递增，适合价格波动较大的标的

### 参数设置建议

1. **价格区间设置**: 
   - 上限建议设置为历史最高价的1.05倍
   - 下限建议设置为历史最低价的0.95倍
   - 如果不设置，系统会自动根据历史数据计算

2. **网格数量**:
   - 一般设置为10-20格
   - 网格越多，交易频率越高，但单笔利润减少
   - 网格越少，交易频率越低，但单笔利润增加

3. **初始资金**:
   - 根据实际情况设置
   - 建议至少能覆盖所有网格的资金需求

## 数据库表结构

系统使用SQLite数据库保存所有回测数据:

### backtest_configs (回测配置表)
- id: 配置ID
- symbol: 股票/ETF代码
- name: 标的名称
- start_date: 回测开始日期
- end_date: 回测结束日期
- initial_capital: 初始资金
- grid_type: 网格类型
- grid_params: 网格参数JSON
- created_at: 创建时间

### backtest_results (回测结果表)
- config_id: 配置ID
- total_return: 总收益
- total_return_rate: 总收益率
- max_drawdown: 最大回撤
- max_drawdown_rate: 最大回撤率
- total_trades: 总交易次数
- winning_trades: 盈利交易次数
- losing_trades: 亏损交易次数
- win_rate: 胜率
- sharpe_ratio: 夏普比率
- annualized_return: 年化收益率

### trade_records (交易记录表)
- config_id: 配置ID
- trade_time: 交易时间
- trade_type: 交易类型 (buy/sell)
- price: 交易价格
- quantity: 交易数量
- amount: 交易金额
- grid_level: 网格层级
- profit: 本次交易盈亏

### daily_positions (每日持仓表)
- config_id: 配置ID
- date: 日期
- position_quantity: 持股数量
- cash: 现金
- market_value: 市值
- total_value: 总资产

## 使用示例

查看 `使用示例.py` 文件了解更多使用示例:

- 示例1: 股票网格交易回测
- 示例2: ETF网格交易回测
- 示例3: 自动价格区间回测
- 示例4: 查看历史回测结果
- 示例5: 批量回测多个标的
- 示例6: 对比不同网格类型
- 示例7: 参数优化测试

```bash
python 使用示例.py
```

## 注意事项

1. **网络连接**: 运行回测需要网络连接以获取历史数据
2. **股票代码格式**: 
   - 上交所股票/ETF: sh + 6位代码 (如 sh600000, sh510300)
   - 深交所股票/ETF: sz + 6位代码 (如 sz000001, sz159915)
3. **数据来源**: 数据从新浪财经和东方财富获取，可能存在延迟
4. **回测限制**: 这是历史数据回测，实际交易结果可能不同

## 技术指标说明

- **总收益率**: (最终资产 - 初始资金) / 初始资金 * 100%
- **年化收益率**: 将总收益率按时间折算为年度收益率
- **最大回撤**: 从峰值到谷值的最大跌幅
- **夏普比率**: 衡量风险调整后的收益，越高越好
- **胜率**: 盈利交易次数 / 总交易次数 * 100%

## 扩展功能

系统支持以下扩展功能:

1. **配置导入导出**: 可以导入导出JSON格式的配置文件
2. **结果对比**: 可以对比多个回测结果
3. **数据导出**: 可以将回测结果导出为CSV文件
4. **图表生成**: 自动生成资产变化曲线图

## 开发信息

- 版本: 1.0.0
- 开发语言: Python 3
- 数据库: SQLite
- 数据源: 新浪财经、东方财富

## 常见问题

**Q: 如何修改网格参数?**
A: 在创建回测时可以自定义所有参数，也可以通过配置管理模块保存常用配置。

**Q: 数据获取失败怎么办?**
A: 系统会尝试多个数据源，如果都失败可能是网络问题或股票代码错误。

**Q: 如何删除回测记录?**
A: 在主菜单选择"删除回测记录"，输入配置ID即可删除。

**Q: 支持哪些标的?**
A: 支持所有A股股票和场内ETF，只要能从公开数据源获取历史数据。

## 许可协议

本系统仅供学习和研究使用，不构成投资建议。使用本系统进行实际投资需自行承担风险。