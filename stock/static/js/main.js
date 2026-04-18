/**
 * 股票查询主脚本
 */

/**
 * 查询股票
 */
async function queryStock() {
  const stockCode = document.getElementById("stockCode").value.trim();

  // 验证输入
  if (!stockCode) {
    showError("请输入股票代码");
    return;
  }

  if (!/^\d{6}$/.test(stockCode)) {
    showError("请输入6位数字的股票代码");
    return;
  }

  // 显示加载状态
  showLoading();
  hideError();
  hideResult();

  try {
    const response = await fetch("/api/stock", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ stock_code: stockCode }),
    });

    const data = await response.json();

    if (response.ok && data.success) {
      displayResult(data.data);
    } else {
      showError(data.error?.message || "查询失败，请稍后重试");
    }
  } catch (error) {
    console.error("查询错误:", error);
    showError("网络请求失败，请检查网络连接");
  } finally {
    hideLoading();
  }
}

/**
 * 显示查询结果
 * @param {Object} data - 股票数据
 */
function displayResult(data) {
  // 更新股票信息
  document.getElementById("stockName").textContent = data.stock_name;
  document.getElementById("stockCodeDisplay").textContent = data.stock_code;
  document.getElementById("currentPrice").textContent = `¥${data.current_price.toFixed(2)}`;

  // 涨跌幅
  const changePercent = data.change_percent;
  const changeElement = document.getElementById("changePercent");
  changeElement.textContent = `${changePercent >= 0 ? "+" : ""}${changePercent.toFixed(2)}%`;
  changeElement.style.color = changePercent >= 0 ? "#e74c3c" : "#27ae60";

  // 其他信息
  document.getElementById("openPrice").textContent = `¥${data.open_price.toFixed(2)}`;
  document.getElementById("highPrice").textContent = `¥${data.high_price.toFixed(2)}`;
  document.getElementById("lowPrice").textContent = `¥${data.low_price.toFixed(2)}`;
  document.getElementById("volume").textContent = formatVolume(data.volume);

  // 更新图表
  if (data.line_chart_url) {
    document.getElementById("lineChart").src = data.line_chart_url + "?t=" + Date.now();
  }

  if (data.kline_chart_url) {
    document.getElementById("klineChart").src = data.kline_chart_url + "?t=" + Date.now();
  }

  // 显示结果区域
  document.getElementById("result").style.display = "block";
}

/**
 * 格式化成交量
 * @param {number} volume - 成交量
 * @returns {string} 格式化后的字符串
 */
function formatVolume(volume) {
  if (volume >= 100000000) {
    return (volume / 100000000).toFixed(2) + " 亿";
  } else if (volume >= 10000) {
    return (volume / 10000).toFixed(2) + " 万";
  }
  return volume.toString();
}

/**
 * 显示加载状态
 */
function showLoading() {
  document.getElementById("loading").style.display = "block";
}

/**
 * 隐藏加载状态
 */
function hideLoading() {
  document.getElementById("loading").style.display = "none";
}

/**
 * 显示错误消息
 * @param {string} message - 错误消息
 */
function showError(message) {
  const errorDiv = document.getElementById("error");
  errorDiv.textContent = message;
  errorDiv.style.display = "block";
}

/**
 * 隐藏错误消息
 */
function hideError() {
  document.getElementById("error").style.display = "none";
}

/**
 * 隐藏结果区域
 */
function hideResult() {
  document.getElementById("result").style.display = "none";
}

// 页面加载完成后绑定回车键事件
document.addEventListener("DOMContentLoaded", function () {
  const input = document.getElementById("stockCode");
  input.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
      queryStock();
    }
  });
});
