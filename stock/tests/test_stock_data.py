"""股票数据服务测试"""
from services.stock_data_service import StockDataService
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def test_validate_stock_code_valid():
    """测试有效的股票代码"""
    valid_codes = ['600519', '601318', '000001', '000858', '300750', '688981']
    for code in valid_codes:
        assert StockDataService.validate_stock_code(
            code) == True, f"代码 {code} 应该有效"
    print("[PASS] 有效股票代码验证通过")


def test_validate_stock_code_invalid():
    """测试无效的股票代码"""
    invalid_codes = ['123', 'abcdef', '999999', '1234567', '', 'ABC123']
    for code in invalid_codes:
        assert StockDataService.validate_stock_code(
            code) == False, f"代码 {code} 应该无效"
    print("[PASS] 无效股票代码验证通过")


def test_fetch_realtime_quote():
    """测试获取实时行情（需要网络）"""
    # 测试贵州茅台
    data = StockDataService.fetch_realtime_quote('600519')
    if data:
        assert 'stock_code' in data
        assert 'stock_name' in data
        assert 'price' in data
        print(f"[PASS] 实时行情获取成功: {data['stock_name']} - {data['price']}")
    else:
        print("[WARN] 实时行情获取失败（可能是网络问题或 API 限制）")


if __name__ == '__main__':
    print("运行股票数据服务测试...\n")
    test_validate_stock_code_valid()
    test_validate_stock_code_invalid()
    test_fetch_realtime_quote()
    print("\n测试完成！")
