import os


class Config:
    """应用配置类"""

    # 基础路径
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # 数据库配置
    DATABASE_PATH = os.path.join(BASE_DIR, 'instance', 'stock.db')

    # 图表存储配置
    CHART_SAVE_DIR = os.path.join(BASE_DIR, 'static', 'charts')
    LINE_CHART_DIR = os.path.join(CHART_SAVE_DIR, 'line')
    KLINE_CHART_DIR = os.path.join(CHART_SAVE_DIR, 'kline')

    # 图表样式配置
    CHART_DPI = 100
    LINE_CHART_FIGSIZE = (12, 6)  # 1200x600 px
    KLINE_CHART_FIGSIZE = (14, 8)  # 1400x800 px

    # 数据配置
    MAX_HISTORY_DAYS = 60  # K线图最大历史天数

    @staticmethod
    def init_app():
        """初始化应用，确保必要目录存在"""
        os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
        os.makedirs(Config.LINE_CHART_DIR, exist_ok=True)
        os.makedirs(Config.KLINE_CHART_DIR, exist_ok=True)
