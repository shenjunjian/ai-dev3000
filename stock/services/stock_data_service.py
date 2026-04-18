import akshare as ak
import pandas as pd
from datetime import datetime
from typing import Optional


class StockDataService:
    """股票数据服务，封装 akshare API 调用"""

    # A 股有效代码前缀
    VALID_PREFIXES = [
        '600', '601', '603', '605', '688', '689',  # 上交所
        '000', '001', '002', '003', '300', '301'   # 深交所
    ]

    @staticmethod
    def validate_stock_code(stock_code: str) -> bool:
        """验证股票代码格式

        Args:
            stock_code: 股票代码

        Returns:
            bool: 是否为有效的 A 股代码
        """
        if not stock_code or len(stock_code) != 6:
            return False
        if not stock_code.isdigit():
            return False
        return any(stock_code.startswith(prefix) for prefix in StockDataService.VALID_PREFIXES)

    @staticmethod
    def fetch_realtime_quote(stock_code: str) -> Optional[dict]:
        """获取实时行情

        Args:
            stock_code: 股票代码（如 "600519"）

        Returns:
            dict: 包含实时行情数据的字典，失败返回 None
        """
        try:
            # 使用东方财富接口获取实时行情
            df = ak.stock_zh_a_spot_em()

            # 过滤指定股票
            stock_data = df[df['代码'] == stock_code]

            if stock_data.empty:
                print(f"未找到股票 {stock_code} 的数据")
                return None

            row = stock_data.iloc[0]

            return {
                'stock_code': stock_code,
                'stock_name': row.get('名称', ''),
                'price': float(row.get('最新价', 0)),
                'open': float(row.get('今开', 0)),
                'high': float(row.get('最高', 0)),
                'low': float(row.get('最低', 0)),
                'close': float(row.get('昨收', 0)),
                'volume': int(row.get('成交量', 0)),
                'amount': float(row.get('成交额', 0)),
                'change_percent': float(row.get('涨跌幅', 0)),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

        except Exception as e:
            print(f"获取实时行情失败: {e}")
            return None

    @staticmethod
    def fetch_historical_kline(stock_code: str, period: str = "daily",
                               adjust: str = "qfq", days: int = 60) -> list:
        """获取历史 K 线数据

        Args:
            stock_code: 股票代码
            period: 周期 (daily/weekly/monthly)
            adjust: 复权类型 (qfq-前复权/hfq-后复权/none-不复权)
            days: 获取天数

        Returns:
            list: K 线数据列表，每条包含 {date, open, high, low, close, volume}
        """
        try:
            # 获取历史日 K 线数据
            df = ak.stock_zh_a_hist(
                symbol=stock_code,
                period=period,
                adjust=adjust
            )

            if df.empty:
                print(f"未找到股票 {stock_code} 的历史数据")
                return []

            # 取最近 N 天数据
            df = df.tail(days)

            result = []
            for _, row in df.iterrows():
                result.append({
                    'date': str(row.get('日期', '')),
                    'open': float(row.get('开盘', 0)),
                    'high': float(row.get('最高', 0)),
                    'low': float(row.get('最低', 0)),
                    'close': float(row.get('收盘', 0)),
                    'volume': int(row.get('成交量', 0)),
                    'amount': float(row.get('成交额', 0))
                })

            return result

        except Exception as e:
            print(f"获取历史 K 线数据失败: {e}")
            return []

    @staticmethod
    def format_stock_data_for_db(realtime_data: dict) -> dict:
        """格式化实时数据用于数据库存储

        Args:
            realtime_data: 实时行情数据字典

        Returns:
            dict: 格式化后的数据
        """
        return {
            'price': realtime_data.get('price', 0),
            'open': realtime_data.get('open', 0),
            'high': realtime_data.get('high', 0),
            'low': realtime_data.get('low', 0),
            'close': realtime_data.get('close', 0),
            'volume': realtime_data.get('volume', 0),
            'amount': realtime_data.get('amount', 0),
            'timestamp': realtime_data.get('timestamp', '')
        }
