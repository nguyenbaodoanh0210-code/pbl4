/**
 * Frontend MVC — View 1: Environment Dashboard (Giao diện Giám sát Môi trường)
 * Displays real-time ESP32-S3 metrics (DHT22 Temp/Humidity + Soil Moisture + LDR Light),
 * inline Analytics trend chart, and outdoor Water Pump control (Manual & 4-tier Auto).
 */

import {
  OUTDOOR_METRICS,
  PERIODS,
  activeSensorDevice,
  areaForDevice,
  currentGarden,
  currentPumpData,
  esc,
  fmt,
  formatDate,
  formatRelativeTime,
  getPeriodLogs,
  latestPumpAlert,
  latestReading,
  state,
} from '../models/store.js';
import {
  drawTrendChart,
  gardenPicker,
  metricCard,
  pill,
  renderPumpLogItem,
  sensorNodePicker,
  sensorStatusBanner,
} from './components.js';
import { addGreenhouseButton } from './gardenView.js';

function renderPumpControlCard(garden) {
  const { pump, logs } = currentPumpData(garden.greenhouse_id);
  const mode = pump?.control_mode || 'AUTO';
  const isOn = Boolean(pump?.is_on);
  const isAuto = mode === 'AUTO';
  const busy = state.pumpBusy;
  const pumpAlert = latestPumpAlert(garden.greenhouse_id);
  const latestLog = logs[0] || null;

  const changedByMap = {
    USER: 'Điều khiển từ Web',
    ESP_DEVICE: 'Thiết bị ESP32-S3',
    AUTO_RULE: 'Luật tự động',
    AI: 'Đề xuất AI',
  };
  const changedByLabel = changedByMap[pump?.last_changed_by] || 'Hệ thống';

  const statusPillVariant = pumpAlert?.severity === 'CRITICAL'
    ? 'error'
    : isOn
      ? ''
      : 'offline';
  const statusPillText = pumpAlert?.severity === 'CRITICAL'
    ? 'Cảnh báo bơm'
    : isOn
      ? 'Đang tưới'
      : 'Đang tắt';

  const alertHtml = pumpAlert
    ? '<div class="banner ' + (pumpAlert.severity === 'CRITICAL' ? 'danger' : 'warning') + ' pump-alert-box" role="alert">' +
      '<strong>' + esc(pumpAlert.title) + '</strong>' +
      '<span>' + esc(pumpAlert.message) + ' · ' + esc(formatRelativeTime(pumpAlert.created_at)) + '</span>' +
      '</div>'
    : '';

  const feedbackHtml = state.pumpError
    ? '<div class="banner danger pump-feedback" role="alert">' + esc(state.pumpError) + '</div>'
    : state.pumpMessage
      ? '<div class="banner pump-feedback" role="status">' + esc(state.pumpMessage) + '</div>'
      : '';

  const recentLogsHtml = logs.length
    ? '<div class="pump-history">' +
      '<div class="pump-history-header">' +
      '<div class="pump-history-title">Lịch sử bơm &amp; tưới gần đây</div>' +
      '<button type="button" class="link-button" data-page="history">Xem tất cả →</button>' +
      '</div>' +
      logs.slice(0, 4).map(renderPumpLogItem).join('') +
      '</div>'
    : '<p class="tiny" style="margin-top:14px">Chưa có lịch sử phiên tưới hoặc bật/tắt bơm nước.</p>';

  return (
    '<section class="card pump-control-card" aria-labelledby="pump-card-title">' +
    '<div class="pump-card-header">' +
    '<div><div class="tag">ĐIỀU KHIỂN MÁY BƠM · ESP32-S3 MQTT</div><h3 id="pump-card-title" class="card-title">Bơm nước tưới vườn</h3></div>' +
    pill(statusPillText, statusPillVariant) +
    '</div>' +

    alertHtml +

    '<div class="pump-status-meta">' +
    '<div><span>Chế độ</span><strong>' + (isAuto ? 'Tự động (Auto)' : 'Thủ công (Manual)') + '</strong></div>' +
    '<div><span>Nguồn cập nhật</span><strong>' + esc(changedByLabel) + '</strong></div>' +
    '<div><span>Đồng bộ gần nhất</span><strong>' + esc(formatRelativeTime(pump?.updated_at)) + '</strong></div>' +
    '<div><span>Trạng thái MQTT</span><strong>' +
    (latestLog ? (latestLog.ack_status === 'ACK' ? 'Đã xác nhận' : 'Chờ phản hồi') : 'Sẵn sàng') +
    '</strong></div>' +
    '</div>' +

    '<div class="pump-mode-block">' +
    '<span class="field-label">Chế độ vận hành</span>' +
    '<div class="segmented pump-mode-toggle" role="group" aria-label="Chế độ điều khiển bơm nước">' +
    '<button type="button" data-pump-mode="AUTO" class="' + (isAuto ? 'selected' : '') + '" ' + (busy ? 'disabled' : '') + '>Tự động (Auto)</button>' +
    '<button type="button" data-pump-mode="MANUAL" class="' + (!isAuto ? 'selected' : '') + '" ' + (busy ? 'disabled' : '') + '>Thủ công (Manual)</button>' +
    '</div>' +
    '</div>' +

    '<div class="pump-switch-panel ' + (isOn ? 'is-on' : 'is-off') + '">' +
    '<div class="pump-switch-copy">' +
    '<strong>' + (isOn ? 'Máy bơm đang BẬT' : 'Máy bơm đang TẮT') + '</strong>' +
    '<span class="tiny">' +
    (isAuto
      ? 'Đang do ESP32-S3 tự động điều phối · chuyển sang Thủ công để bật/tắt trực tiếp.'
      : 'An toàn: ESP32-S3 tự động ngắt bơm thủ công sau tối đa 5 phút.') +
    '</span>' +
    '</div>' +
    '<div class="pump-btn-row">' +
    '<button type="button" class="' + (isOn && !isAuto ? 'primary-button' : 'secondary-button') + ' pump-action-btn" ' +
    'data-pump-toggle="on" ' + (isAuto || busy || isOn ? 'disabled' : '') + '>' +
    (busy ? 'Đang gửi…' : 'Bật bơm') +
    '</button>' +
    '<button type="button" class="secondary-button pump-stop-btn pump-action-btn" ' +
    'data-pump-toggle="off" ' + (isAuto || busy || !isOn ? 'disabled' : '') + '>' +
    (busy ? 'Đang gửi…' : 'Tắt bơm') +
    '</button>' +
    '</div>' +
    '</div>' +

    (isAuto
      ? '<ul class="pump-rules-list tiny">' +
        '<li><strong>Cứu nguy:</strong> Đất &lt; 15% → tự bơm 3 giây (ưu tiên cao nhất).</li>' +
        '<li><strong>Tiêu chuẩn:</strong> Đất 15–40% → tưới tới 70% (tạm hoãn nếu &gt; 35°C, &lt; 15°C hoặc ẩm KK &gt; 85%).</li>' +
        '<li><strong>An toàn:</strong> Chống chạy khô 15s (tăng &lt; 5% → khóa lỗi) &amp; nghỉ ngấm 5s.</li>' +
        '</ul>'
      : '') +

    feedbackHtml +
    recentLogsHtml +
    '</section>'
  );
}

function renderInlineAnalyticsCard(device) {
  const rows = getPeriodLogs(device);
  const metricDef = OUTDOOR_METRICS.find((m) => m[0] === state.metric) || OUTDOOR_METRICS[0];
  const [metricKey, metricLabel, metricUnit] = metricDef;
  const decimals = metricKey === 'light_level' ? 0 : 1;
  const values = rows
    .map((r) => r[metricKey])
    .filter((v) => v != null && Number.isFinite(Number(v)))
    .map(Number);
  const avg = values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;

  return (
    '<section class="card analytics-card">' +
    '<div class="analytics-header">' +
    '<div><div class="tag">BIỂU ĐỒ THEO DÕI THỜI TIẾT</div><h3 class="card-title">' + esc(metricLabel) + '</h3></div>' +
    '<div class="segmented analytics-periods">' +
    PERIODS.map(
      (p) =>
        '<button type="button" data-period="' + p[0] + '" class="' + (state.period === p[0] ? 'selected' : '') + '">' + p[1] + '</button>'
    ).join('') +
    '</div>' +
    '</div>' +
    '<div class="tabs-chip">' +
    OUTDOOR_METRICS.map(
      (m) =>
        '<button type="button" class="chip ' + (state.metric === m[0] ? 'selected' : '') + '" data-metric="' + m[0] + '">' + esc(m[1]) + '</button>'
    ).join('') +
    '</div>' +
    (rows.length
      ? '<div class="tiny">' + formatDate(rows[0].timestamp) + ' — ' + formatDate(rows.at(-1).timestamp) + ' (' + rows.length + ' điểm đo)</div>' +
        drawTrendChart(rows, metricDef) +
        '<div class="analytics-stats">' +
        '<div><span>Thấp nhất</span><strong>' + (values.length ? fmt(Math.min(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
        '<div><span>Trung bình</span><strong>' + (avg != null ? fmt(avg, decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
        '<div><span>Cao nhất</span><strong>' + (values.length ? fmt(Math.max(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
        '<div><span>Mới nhất</span><strong>' + fmt(rows.at(-1)[metricKey], decimals) + ' ' + esc(metricUnit) + '</strong></div>' +
        '</div>'
      : '<div class="empty">Chưa có dữ liệu quan trắc trong khoảng thời gian đã chọn.</div>') +
    '<div class="analytics-footer">' +
    '<button type="button" class="link-button" data-page="history">Mở toàn bộ lịch sử quan trắc →</button>' +
    '<button type="button" class="link-button" data-action="refresh">↻ Làm mới số đo</button>' +
    '</div>' +
    '</section>'
  );
}

export function renderDashboardView() {
  const garden = currentGarden();
  if (!garden) {
    return (
      '<div class="card empty empty-state">Thêm khu vườn đầu tiên để bắt đầu theo dõi môi trường và điều khiển tưới nước.</div>' +
      '<div class="management-notice">' + addGreenhouseButton() + '</div>'
    );
  }

  const sensor = activeSensorDevice();
  const latest = sensor ? latestReading(sensor.device_id) : null;
  const area = areaForDevice(sensor);
  const thresholds = area?.effective_thresholds || null;
  const cropSummary = thresholds
    ? esc(thresholds.crop_name) + ' · Ngưỡng ẩm nấm ≥ ' + fmt(thresholds.fungal_humidity_threshold, 0) + '%'
    : 'Khu vườn trồng ngoài trời';

  return (
    '<div class="page-toolbar dashboard-toolbar">' +
    '<div class="garden-picker">' + gardenPicker() + '</div>' +
    (sensor ? '<div class="garden-picker">' + sensorNodePicker() + '</div>' : '') +
    '<div class="toolbar-note">' + sensorStatusBanner(sensor, latest) + '</div>' +
    '</div>' +

    '<section class="dashboard-overview">' +
    '<div class="section-heading"><h2>Thông số môi trường thời gian thực</h2><span>' + cropSummary + ' · ' + formatDate(latest?.timestamp) + '</span></div>' +
    '<div class="metric-grid metric-grid-4">' +
    OUTDOOR_METRICS.map((m) => metricCard(m, latest?.[m[0]], thresholds)).join('') +
    '</div>' +
    '</section>' +

    '<div class="dashboard-analytics-split">' +
    renderInlineAnalyticsCard(sensor) +
    renderPumpControlCard(garden) +
    '</div>'
  );
}
