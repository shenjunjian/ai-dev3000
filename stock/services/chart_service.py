from config import Config
from datetime import datetime
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import os
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端


class ChartService:
    """图表生成服务"""

    @staticmethod
    def _setup_chinese_font():
        """设置中文字体"""
        # Windows 系统字体
        plt.rcParams['font.sans-serif'] = ['SimHei',
                                           'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

    @staticmethod
    def _clear_old_charts(stock_code: str, chart_type: str):
        """清理旧图表文件

        Args:
            stock_code: 股票代码
            chart_type: 图表类型 (line/kline)
        """
        if chart_type == 'line':
            chart_dir = Config.LINE_CHART_DIR
        else:
            chart_dir = Config.KLINE_CHART_DIR

        # 删除该股票的旧图表
        for filename in os.listdir(chart_dir):
            if filename.startswith(f"{stock_code}_"):
                filepath = os.path.join(chart_dir, filename)
                try:
                    os.remove(filepath)
                except Exception as e:
                    print(f"删除旧图表失败: {e}")

    @staticmethod
    def generate_line_chart(stock_code: str, stock_name: str,
                            price_data: list, save_path: str = None) -> str:
        """生成实时价格折线图

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            price_data: 价格数据列表 [(timestamp, price), ...]
            save_path: 保存路径，为空则自动生成

        Returns:
            str: 图表文件相对路径
        """
        ChartService._setup_chinese_font()

        if not price_data:
            return ""

        # 解析数据
        timestamps = []
        prices = []
        for ts, price in price_data:
            try:
                dt = datetime.strptime(ts, '%Y-%m-%d %H:%M:%S')
                timestamps.append(dt)
                prices.append(price)
            except:
                continue

        if not timestamps:
            return ""

        # 创建图表
        fig, ax = plt.subplots(
            figsize=Config.LINE_CHART_FIGSIZE, dpi=Config.CHART_DPI)

        # 绘制折线
        ax.plot(timestamps, prices, color='#1f77b4', linewidth=2, label='价格')

        # 填充区域
        ax.fill_between(timestamps, prices, alpha=0.1, color='#1f77b4')

        # 设置标题和标签
        ax.set_title(f'{stock_name} ({stock_code}) - 价格走势',
                     fontsize=16, fontweight='bold')
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('价格 (元)', fontsize=12)

        # 格式化 X 轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d %H:%M'))
        plt.xticks(rotation=45)

        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3, color='gray')

        # 添加图例
        ax.legend(loc='upper left')

        # 自动调整布局
        plt.tight_layout()

        # 生成文件名
        if not save_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{stock_code}_{timestamp}.png"
            save_path = os.path.join(Config.LINE_CHART_DIR, filename)

        # 确保目录存在
        os.makedirs(os.path.dirname(save_path), exist_ok=True)

        # 保存图表
        fig.savefig(save_path, bbox_inches='tight')
        plt.close(fig)

        # 返回相对路径
        rel_path = os.path.relpath(save_path, Config.BASE_DIR)
        return f"/static/{rel_path.replace(os.sep, '/')}"

    @staticmethod
    def generate_kline_chart(stock_code: str, stock_name: str,
                             kline_data: list, save_path: str = None) -> str:
        """生成 K 线蜡烛图

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            kline_data: K 线数据列表 [{date, open, high, low, close, volume}, ...]
            save_path: 保存路径，为空则自动生成

        Returns:
            str: 图表文件相对路径
        """
        ChartService._setup_chinese_font()

        if not kline_data:
            return ""

        # 解析数据
        dates = []
        opens = []
        highs = []
        lows = []
        closes = []
        volumes = []

        for item in kline_data:
            try:
                date_str = item.get('date', '')
                if isinstance(date_str, str) and len(date_str) >= 10:
                    dt = datetime.strptime(date_str[:10], '%Y-%m-%d')
                else:
                    dt = datetime.now()
                dates.append(dt)
                opens.append(item.get('open', 0))
                highs.append(item.get('high', 0))
                lows.append(item.get('low', 0))
                closes.append(item.get('close', 0))
                volumes.append(item.get('volume', 0))
            except:
                continue

        if not dates:
            return ""

        # 创建图表（上下两个子图）
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=Config.KLINE_CHART_FIGSIZE,
                                       dpi=Config.CHART_DPI,
                                       gridspec_kw={'height_ratios': [3, 1]})

        # 绘制 K 线图
        up_color = '#ff0000'  # 红色：上涨
        down_color = '#00ff00'  # 绿色：下跌

        for i in range(len(dates)):
            if closes[i] >= opens[i]:
                # 上涨：红色
                color = up_color
                # 实体
                ax1.bar(dates[i], closes[i] - opens[i], bottom=opens[i],
                        width=0.6, color=color, edgecolor=color, alpha=0.8)
                # 影线
                ax1.plot([dates[i], dates[i]], [lows[i], highs[i]],
                         color=color, linewidth=1)
            else:
                # 下跌：绿色
                color = down_color
                # 实体
                ax1.bar(dates[i], closes[i] - opens[i], bottom=opens[i],
                        width=0.6, color=color, edgecolor=color, alpha=0.8)
                # 影线
                ax1.plot([dates[i], dates[i]], [lows[i], highs[i]],
                         color=color, linewidth=1)

        # K 线图设置
        ax1.set_title(f'{stock_name} ({stock_code}) - K 线图',
                      fontsize=16, fontweight='bold')
        ax1.set_ylabel('价格 (元)', fontsize=12)
        ax1.grid(True, linestyle='--', alpha=0.3, color='gray')
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))

        # 绘制成交量图
        for i in range(len(dates)):
            color = up_color if closes[i] >= opens[i] else down_color
            ax2.bar(dates[i], volumes[i], width=0.6, color=color, alpha=0.6)

        # 成交量图设置
        ax2.set_xlabel('日期', fontsize=12)
        ax2.set_ylabel('成交量', fontsize=12)
        ax2.grid(True, linestyle='--', alpha=0.3, color='gray')
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))

        # 旋转 X 轴标签
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # 自动调整布局
        plt.tight_layout()

        # 生成文件名
        if not save_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{stock_code}_{timestamp}.png"
            save_path = os.path.join(Config.KLINE_CHART_DIR, filename)

        # 确保目录存在
        os.makedirs(os.path.dirname(save_path), exist_ok=True)

        # 保存图表
        fig.savefig(save_path, bbox_inches='tight')
        plt.close(fig)

        # 返回相对路径
        rel_path = os.path.relpath(save_path, Config.BASE_DIR)
        return f"/static/{rel_path.replace(os.sep, '/')}"
