"""图表生成模块测试"""
from config import Config
from services.chart_service import ChartService
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def test_generate_line_chart_creates_file():
    """测试生成折线图"""
    # 准备测试数据
    price_data = [
        ('2024-01-15 09:30:00', 1820.00),
        ('2024-01-15 10:00:00', 1825.50),
        ('2024-01-15 10:30:00', 1830.00),
        ('2024-01-15 11:00:00', 1828.00),
        ('2024-01-15 11:30:00', 1835.00),
        ('2024-01-15 13:00:00', 1840.00),
        ('2024-01-15 13:30:00', 1845.00),
        ('2024-01-15 14:00:00', 1850.00),
        ('2024-01-15 14:30:00', 1848.00),
        ('2024-01-15 15:00:00', 1850.00),
    ]

    chart_url = ChartService.generate_line_chart(
        '600519', '贵州茅台', price_data
    )

    assert chart_url != "", "应该生成图表 URL"
    assert chart_url.startswith('/static/'), "URL 应该以 /static/ 开头"

    # 检查文件是否存在
    rel_path = chart_url.replace('/static/', '').replace('/', os.sep)
    file_path = os.path.join(Config.BASE_DIR, rel_path)
    assert os.path.exists(file_path), f"图表文件应该存在: {file_path}"

    print(f"[PASS] 折线图生成成功: {chart_url}")


def test_generate_kline_chart_creates_file():
    """测试生成 K 线图"""
    # 准备测试数据
    kline_data = [
        {'date': '2024-01-10', 'open': 1800, 'high': 1820,
            'low': 1795, 'close': 1815, 'volume': 1000000},
        {'date': '2024-01-11', 'open': 1815, 'high': 1830,
            'low': 1810, 'close': 1825, 'volume': 1100000},
        {'date': '2024-01-12', 'open': 1825, 'high': 1840,
            'low': 1820, 'close': 1835, 'volume': 1200000},
        {'date': '2024-01-15', 'open': 1835, 'high': 1850,
            'low': 1830, 'close': 1845, 'volume': 1300000},
        {'date': '2024-01-16', 'open': 1845, 'high': 1860,
            'low': 1840, 'close': 1850, 'volume': 1250000},
    ]

    chart_url = ChartService.generate_kline_chart(
        '600519', '贵州茅台', kline_data
    )

    assert chart_url != "", "应该生成图表 URL"
    assert chart_url.startswith('/static/'), "URL 应该以 /static/ 开头"

    # 检查文件是否存在
    rel_path = chart_url.replace('/static/', '').replace('/', os.sep)
    file_path = os.path.join(Config.BASE_DIR, rel_path)
    assert os.path.exists(file_path), f"图表文件应该存在: {file_path}"

    print(f"[PASS] K 线图生成成功: {chart_url}")


if __name__ == '__main__':
    print("运行图表生成模块测试...\n")
    test_generate_line_chart_creates_file()
    test_generate_kline_chart_creates_file()
    print("\n测试完成！")
