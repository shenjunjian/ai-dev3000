"""数据库模块测试"""
from config import Config
from models.database import DatabaseManager
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def test_initialize_creates_table():
    """测试初始化创建表"""
    db = DatabaseManager()
    db.initialize()

    # 检查表是否存在
    db.cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='stock_prices'
    """)
    result = db.cursor.fetchone()
    assert result is not None, "stock_prices 表应该被创建"
    print("[PASS] 数据库表创建成功")

    db.close()


def test_save_and_retrieve_data():
    """测试保存和查询数据"""
    db = DatabaseManager()
    db.initialize()

    # 保存测试数据
    test_data = {
        'price': 1850.00,
        'open': 1820.00,
        'high': 1860.00,
        'low': 1815.00,
        'close': 1845.00,
        'volume': 1234567,
        'amount': 2283456789.00,
        'timestamp': '2024-01-15 14:30:00'
    }

    success = db.save_stock_data('600519', '贵州茅台', test_data)
    assert success == True, "数据应该保存成功"
    print("[PASS] 数据保存成功")

    # 查询最新价格
    latest = db.get_latest_price('600519')
    assert latest is not None, "应该能查询到最新价格"
    assert latest['price'] == 1850.00, "价格应该匹配"
    print(f"[PASS] 数据查询成功: {latest['stock_name']} - {latest['price']}")

    db.close()


def test_get_history_data_ordering():
    """测试历史数据排序"""
    db = DatabaseManager()
    db.initialize()

    # 插入多条测试数据
    for i in range(5):
        test_data = {
            'price': 100 + i * 10,
            'open': 100 + i * 10,
            'high': 110 + i * 10,
            'low': 95 + i * 10,
            'close': 105 + i * 10,
            'volume': 1000000,
            'amount': 100000000.00,
            'timestamp': f'2024-01-{15+i:02d} 14:30:00'
        }
        db.save_stock_data('000001', '平安银行', test_data)

    # 获取历史数据
    history = db.get_history_data('000001', days=10)
    assert len(history) > 0, "应该能获取到历史数据"

    # 验证按日期排序
    for i in range(1, len(history)):
        assert history[i]['date'] >= history[i-1]['date'], "历史数据应该按日期升序排列"

    print(f"[PASS] 历史数据排序正确，共 {len(history)} 条记录")

    db.close()


if __name__ == '__main__':
    print("运行数据库模块测试...\n")
    test_initialize_creates_table()
    test_save_and_retrieve_data()
    test_get_history_data_ordering()
    print("\n测试完成！")
