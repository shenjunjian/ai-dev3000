from services.chart_service import ChartService
from services.stock_data_service import StockDataService
from models.database import DatabaseManager
from config import Config
from flask import Flask, render_template, request, jsonify
import sys
import os

# 添加 stock 目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def create_app():
    """创建 Flask 应用"""
    app = Flask(__name__,
                static_folder='static',
                template_folder='templates')

    # 初始化配置
    Config.init_app()

    # 初始化数据库
    db_manager = DatabaseManager()
    db_manager.initialize()

    # 注册路由
    register_routes(app, db_manager)

    return app


def register_routes(app, db_manager):
    """注册路由"""

    @app.route('/')
    def index():
        """首页"""
        return render_template('index.html')

    @app.route('/api/stock', methods=['POST'])
    def query_stock():
        """查询股票并生成图表"""
        try:
            data = request.get_json()
            stock_code = data.get('stock_code', '').strip()

            # 验证股票代码
            if not StockDataService.validate_stock_code(stock_code):
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'INVALID_STOCK_CODE',
                        'message': '无效的股票代码格式，请输入6位数字的A股代码'
                    }
                }), 400

            # 获取实时行情
            realtime_data = StockDataService.fetch_realtime_quote(stock_code)
            if not realtime_data:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'STOCK_NOT_FOUND',
                        'message': f'未找到股票 {stock_code} 的信息'
                    }
                }), 404

            stock_name = realtime_data['stock_name']

            # 保存到数据库
            formatted_data = StockDataService.format_stock_data_for_db(
                realtime_data)
            db_manager.save_stock_data(stock_code, stock_name, formatted_data)

            # 获取历史价格序列（用于折线图）
            price_series = db_manager.get_price_series(stock_code, limit=100)

            # 生成折线图
            line_chart_url = ChartService.generate_line_chart(
                stock_code, stock_name, price_series
            )

            # 获取历史 K 线数据
            kline_data = StockDataService.fetch_historical_kline(
                stock_code, days=60)

            # 保存 K 线数据到数据库
            for item in kline_data:
                db_data = {
                    'price': item['close'],
                    'open': item['open'],
                    'high': item['high'],
                    'low': item['low'],
                    'close': item['close'],
                    'volume': item['volume'],
                    'amount': item['amount'],
                    'timestamp': item['date']
                }
                db_manager.save_stock_data(stock_code, stock_name, db_data)

            # 生成 K 线图
            kline_chart_url = ChartService.generate_kline_chart(
                stock_code, stock_name, kline_data
            )

            # 返回结果
            return jsonify({
                'success': True,
                'data': {
                    'stock_code': stock_code,
                    'stock_name': stock_name,
                    'current_price': realtime_data['price'],
                    'change_percent': realtime_data['change_percent'],
                    'open_price': realtime_data['open'],
                    'high_price': realtime_data['high'],
                    'low_price': realtime_data['low'],
                    'volume': realtime_data['volume'],
                    'amount': realtime_data['amount'],
                    'timestamp': realtime_data['timestamp'],
                    'line_chart_url': line_chart_url,
                    'kline_chart_url': kline_chart_url
                }
            })

        except Exception as e:
            print(f"查询股票失败: {e}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INTERNAL_ERROR',
                    'message': f'服务器内部错误: {str(e)}'
                }
            }), 500

    @app.route('/api/stock/<stock_code>', methods=['GET'])
    def get_stock_info(stock_code):
        """获取股票最新信息"""
        try:
            latest = db_manager.get_latest_price(stock_code)
            if not latest:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': '未找到该股票的历史记录'
                    }
                }), 404

            return jsonify({
                'success': True,
                'data': latest
            })

        except Exception as e:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'DATABASE_ERROR',
                    'message': str(e)
                }
            }), 500


# 创建应用实例
app = create_app()


if __name__ == '__main__':
    print("=" * 50)
    print("股票实时价格查询系统")
    print("=" * 50)
    print("访问地址: http://127.0.0.1:5000")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    app.run(debug=True, host='127.0.0.1', port=5000)
