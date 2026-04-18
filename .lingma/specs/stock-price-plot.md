# 股票实时价格系统 - 实现方案

## Context（背景）

用户需要开发一个 A 股股票实时价格查询和可视化系统。当前项目 `ai-dev3000` 是一个空项目，仅有 README.md 和一个空的 `stock/` 目录。系统需要从 akshare 获取 A 股实时数据，使用 matplotlib 绘制折线图和 K 线图，并通过 Flask Web 应用展示给用户。

## 推荐方案

### 技术栈
- **Web 框架**: Flask
- **数据源**: akshare (A 股实时和历史数据)
- **图表库**: matplotlib (折线图 + K 线蜡烛图)
- **数据存储**: SQLite (历史价格数据持久化)
- **数据处理**: pandas

### 核心功能
1. Web 界面输入股票代码查询
2. 调用 akshare 获取 A 股实时行情和历史 K 线数据
3. 生成实时价格折线图和 K 线蜡烛图
4. 手动刷新模式（用户点击按钮获取最新数据）
5. SQLite 存储历史价格数据供后续分析

## 项目结构

```
ai-dev3000/
├── requirements.txt              # Python 依赖
├── .gitignore
├── stock/
│   ├── __init__.py
│   ├── app.py                    # Flask 应用入口和路由
│   ├── config.py                 # 配置管理
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py           # SQLite 数据库操作
│   ├── services/
│   │   ├── __init__.py
│   │   ├── stock_data_service.py # akshare 数据获取
│   │   └── chart_service.py      # matplotlib 图表生成
│   ├── static/
│   │   ├── css/style.css
│   │   ├── js/main.js
│   │   └── charts/
│   │       ├── line/             # 折线图存储
│   │       └── kline/            # K 线图存储
│   └── templates/
│       ├── base.html
│       └── index.html
└── tests/
    ├── __init__.py
    ├── test_stock_data.py
    ├── test_database.py
    └── test_chart.py
```

## 关键实现细节

### 1. 数据库设计 (stock/models/database.py)

**表结构 `stock_prices`:**
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `stock_code`: TEXT NOT NULL (股票代码，如 "600519")
- `stock_name`: TEXT NOT NULL (股票名称)
- `price`: REAL NOT NULL (当前价格)
- `open_price`, `high_price`, `low_price`, `close_price`: REAL NOT NULL (OHLC)
- `volume`: INTEGER NOT NULL (成交量)
- `amount`: REAL NOT NULL (成交额)
- `timestamp`: DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
- `trade_date`: DATE NOT NULL

**索引:** `(stock_code, timestamp)` 复合索引加速查询

### 2. 数据服务 (stock/services/stock_data_service.py)

**核心方法:**
- `fetch_realtime_quote(stock_code)`: 使用 `ak.stock_zh_a_spot_em()` 获取实时行情
- `fetch_historical_kline(stock_code, period="daily", adjust="qfq")`: 使用 `ak.stock_zh_a_hist()` 获取 K 线数据
- `validate_stock_code(stock_code)`: 验证 A 股代码格式 (600xxx, 601xxx, 603xxx, 688xxx, 000xxx, 002xxx, 300xxx 等)

### 3. 图表服务 (stock/services/chart_service.py)

**核心方法:**
- `generate_line_chart()`: 生成价格折线图，1200x600px，蓝色线条，半透明填充
- `generate_kline_chart()`: 生成 K 线蜡烛图，1400x800px，红涨绿跌，含成交量柱状图
- `_setup_chinese_font()`: 配置中文字体 (SimHei/Microsoft YaHei)

### 4. Flask 路由 (stock/app.py)

**API 端点:**
- `GET /`: 首页，显示查询表单
- `POST /api/stock`: 查询股票并生成图表，接收 `{stock_code}`，返回图表 URL 和价格信息
- `GET /api/stock/<stock_code>`: 获取股票最新信息

**响应格式:**
```json
{
  "success": true,
  "data": {
    "stock_code": "600519",
    "stock_name": "贵州茅台",
    "current_price": 1850.00,
    "change_percent": 2.5,
    "line_chart_url": "/static/charts/line/600519_xxx.png",
    "kline_chart_url": "/static/charts/kline/600519_xxx.png"
  }
}
```

### 5. 前端交互 (templates/index.html + static/js/main.js)

**页面布局:**
- 顶部：股票代码输入框 + 查询按钮
- 中部：股票信息展示区（名称、价格、涨跌幅）
- 下部：折线图和 K 线图并排或上下排列

**交互流程:**
1. 用户输入股票代码点击查询
2. AJAX POST 请求到 `/api/stock`
3. 显示加载状态
4. 接收响应后动态更新图表 `<img>` 标签的 src 属性
5. 错误时显示友好提示

## 依赖安装

```txt
flask>=3.0.0
akshare>=1.12.0
matplotlib>=3.8.0
pandas>=2.1.0
```

## 运行方式

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python stock/app.py

# 访问 http://127.0.0.1:5000
```

## 验证步骤

1. **环境检查**: 确认 Python 3.13+ 已安装，pip 可用
2. **依赖安装**: 运行 `pip install -r requirements.txt`，确认无错误
3. **启动应用**: 运行 `python stock/app.py`，确认 Flask 服务启动成功
4. **功能测试**:
   - 访问 http://127.0.0.1:5000，页面正常加载
   - 输入有效股票代码 (如 600519)，点击查询
   - 验证股票信息显示正确
   - 验证折线图和 K 线图正常生成并显示
   - 验证数据库中保存了查询记录
5. **错误处理测试**:
   - 输入无效代码 (如 999999)，验证错误提示
   - 输入非数字 (如 ABCDEF)，验证格式校验
   - 断网情况下查询，验证超时处理

## 边界情况和注意事项

- **akshare API 限流**: 添加请求间隔，避免频繁调用被封
- **中文字体**: Windows 使用 SimHei，需处理字体缺失情况
- **A 股交易时间**: 非交易时间获取的是最近一次收盘价
- **数据延迟**: akshare 数据可能有 15 分钟延迟，界面需标注"仅供参考"
- **股票代码验证**: 严格校验 6 位数字格式和有效前缀
- **图表文件管理**: 使用时间戳命名避免冲突，定期清理旧图表
