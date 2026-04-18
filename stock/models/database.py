import sqlite3
from datetime import datetime, date
from typing import Optional
from config import Config


class DatabaseManager:
    """SQLite 数据库管理"""

    def __init__(self):
        self.conn = None
        self.cursor = None

    def initialize(self):
        """初始化数据库，创建表和索引"""
        self.conn = sqlite3.connect(Config.DATABASE_PATH)
        self.cursor = self.conn.cursor()

        # 启用 WAL 模式以提高并发性能
        self.cursor.execute("PRAGMA journal_mode=WAL")

        # 创建股票价格表
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_code TEXT NOT NULL,
                stock_name TEXT NOT NULL,
                price REAL NOT NULL,
                open_price REAL NOT NULL,
                high_price REAL NOT NULL,
                low_price REAL NOT NULL,
                close_price REAL NOT NULL,
                volume INTEGER NOT NULL,
                amount REAL NOT NULL,
                timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                trade_date DATE NOT NULL
            )
        """)

        # 创建索引
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_stock_code ON stock_prices(stock_code)"
        )
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_stock_time ON stock_prices(stock_code, timestamp)"
        )

        self.conn.commit()

    def save_stock_data(self, stock_code: str, stock_name: str, data_dict: dict) -> bool:
        """保存股票数据到数据库

        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            data_dict: 包含价格信息的字典

        Returns:
            bool: 是否保存成功
        """
        try:
            self.cursor.execute("""
                INSERT INTO stock_prices 
                (stock_code, stock_name, price, open_price, high_price, low_price, 
                 close_price, volume, amount, timestamp, trade_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                stock_code,
                stock_name,
                data_dict.get('price', 0),
                data_dict.get('open', 0),
                data_dict.get('high', 0),
                data_dict.get('low', 0),
                data_dict.get('close', 0),
                data_dict.get('volume', 0),
                data_dict.get('amount', 0),
                data_dict.get('timestamp', datetime.now().strftime(
                    '%Y-%m-%d %H:%M:%S')),
                date.today().isoformat()
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False

    def get_latest_price(self, stock_code: str) -> Optional[dict]:
        """获取最新价格

        Args:
            stock_code: 股票代码

        Returns:
            dict or None: 最新价格记录
        """
        try:
            self.cursor.execute("""
                SELECT * FROM stock_prices 
                WHERE stock_code = ? 
                ORDER BY timestamp DESC 
                LIMIT 1
            """, (stock_code,))

            row = self.cursor.fetchone()
            if row:
                columns = [desc[0] for desc in self.cursor.description]
                return dict(zip(columns, row))
            return None
        except Exception as e:
            print(f"查询最新价格失败: {e}")
            return None

    def get_history_data(self, stock_code: str, days: int = 60) -> list:
        """获取历史数据（用于 K 线图）

        Args:
            stock_code: 股票代码
            days: 天数

        Returns:
            list: 历史数据列表
        """
        try:
            self.cursor.execute("""
                SELECT trade_date, open_price, high_price, low_price, 
                       close_price, volume, amount
                FROM stock_prices 
                WHERE stock_code = ? 
                ORDER BY trade_date ASC
                LIMIT ?
            """, (stock_code, days))

            rows = self.cursor.fetchall()
            result = []
            for row in rows:
                result.append({
                    'date': row[0],
                    'open': row[1],
                    'high': row[2],
                    'low': row[3],
                    'close': row[4],
                    'volume': row[5],
                    'amount': row[6]
                })
            return result
        except Exception as e:
            print(f"查询历史数据失败: {e}")
            return []

    def get_price_series(self, stock_code: str, limit: int = 100) -> list:
        """获取价格序列（用于折线图）

        Args:
            stock_code: 股票代码
            limit: 限制条数

        Returns:
            list: 价格序列 [(timestamp, price), ...]
        """
        try:
            self.cursor.execute("""
                SELECT timestamp, price 
                FROM stock_prices 
                WHERE stock_code = ? 
                ORDER BY timestamp ASC 
                LIMIT ?
            """, (stock_code, limit))

            rows = self.cursor.fetchall()
            return [(row[0], row[1]) for row in rows]
        except Exception as e:
            print(f"查询价格序列失败: {e}")
            return []

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
