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

const ESP_STATE_LABELS = {
  IDLE: ['Chờ / Đủ ẩm', ''],
  WATERING_STANDARD: ['Đang tưới tiêu chuẩn', ''],
  WATERING_RESCUE: ['Đang tưới cứu nguy', 'error'],
  COOLDOWN: ['Chờ nước ngấm', 'pending'],
  LOCKED_ERROR: ['Khóa an toàn (Lỗi)', 'error'],
  MANUAL: ['Điều khiển thủ công', 'pending'],
};

function renderPumpControlCard(garden) {
  const { pump, logs, deviceStatus } = currentPumpData(garden.greenhouse_id);
  const mode = pump?.control_mode || 'AUTO';
  const isOn = Boolean(pump?.is_on);
  const isAuto = mode === 'AUTO';
  const busy = state.pumpBusy;
  const pumpAlert = latestPumpAlert(garden.greenhouse_id);
  const latestLog = logs[0] || null;
  const espState = deviceStatus?.state || (isAuto ? 'IDLE' : 'MANUAL');
  const [espStateLabel, espStateVariant] = ESP_STATE_LABELS[espState] || [espState, ''];
  const lockedError = Boolean(
    deviceStatus?.lockedError ?? deviceStatus?.locked_error ?? (espState === 'LOCKED_ERROR')
  );
  const cooldownSec = Number(
    deviceStatus?.cooldownRemainingSec ?? deviceStatus?.cooldown_remaining_sec ?? 0
  );
  const dhtInvalid = (deviceStatus?.dhtValid ?? deviceStatus?.dht_valid) === false;
  const soilInvalid = (deviceStatus?.soilValid ?? deviceStatus?.soil_valid) === false;
  const reasonCode = deviceStatus?.reasonCode || deviceStatus?.reason_code || 'LOCKED_ERROR';
  const reportedAt = deviceStatus?.reportedAt || deviceStatus?.reported_at || pump?.updated_at;

  const changedByMap = {
    USER: 'Điều khiển từ Web',
    ESP_DEVICE: 'Thiết bị ESP32-S3',
    AUTO_RULE: 'Luật tự động',
    AI: 'Đề xuất AI',
  };
  const changedByLabel = changedByMap[pump?.last_changed_by] || 'Hệ thống';

  const statusPillVariant = lockedError || pumpAlert?.severity === 'CRITICAL'
    ? 'error'
    : isOn
      ? ''
      : 'offline';
  const statusPillText = lockedError
    ? 'Đang khóa lỗi'
    : isOn
      ? 'Đang tưới'
      : 'Đang tắt';

  const lockBannerHtml = lockedError
    ? '<div class="banner danger pump-alert-box" role="alert">' +
      '<strong>Bơm đang bị khóa an toàn (' + esc(reasonCode) + ')</strong>' +
      '<span>' + esc(deviceStatus?.message || 'Phát hiện lỗi chạy khô hoặc cảm biến đất khi đang tưới.') + '</span>' +
      '<button type="button" class="primary-button pump-reset-btn" data-pump-reset="true" ' + (busy ? 'disabled' : '') + '>' +
      (busy ? 'Đang gửi lệnh mở khóa…' : 'Mở khóa & Reset lỗi bơm') +
      '</button>' +
      '</div>'
    : pumpAlert
      ? '<div class="banner ' + (pumpAlert.severity === 'CRITICAL' ? 'danger' : 'warning') + ' pump-alert-box" role="alert">' +
        '<strong>' + esc(pumpAlert.title) + '</strong>' +
        '<span>' + esc(pumpAlert.message) + ' · ' + esc(formatRelativeTime(pumpAlert.created_at)) + '</span>' +
        '</div>'
      : '';

  const sensorHealthHtml = (dhtInvalid || soilInvalid || (espState === 'COOLDOWN' && cooldownSec > 0))
    ? '<div class="pump-telemetry-notes">' +
      (espState === 'COOLDOWN' && cooldownSec > 0
        ? '<span class="pump-note-pill is-warn">Đang nghỉ chờ ngấm: còn ' + fmt(cooldownSec, 0) + 's</span>'
        : '') +
      (dhtInvalid ? '<span class="pump-note-pill is-err">DHT22 mất tín hiệu (vẫn chạy theo độ ẩm đất)</span>' : '') +
      (soilInvalid ? '<span class="pump-note-pill is-err">Cảm biến đất lỗi ADC</span>' : '') +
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
    '<div><div class="tag">ĐIỀU KHIỂN MÁY BƠM · ESP32-S3 FIREBASE</div><h3 id="pump-card-title" class="card-title">Bơm nước tưới vườn</h3></div>' +
    pill(statusPillText, statusPillVariant) +
    '</div>' +

    lockBannerHtml +
    sensorHealthHtml +

    '<div class="pump-status-meta">' +
    '<div><span>Trạng thái ESP32</span><strong>' + pill(espStateLabel, espStateVariant) + '</strong></div>' +
    '<div><span>Nguồn cập nhật</span><strong>' + esc(changedByLabel) + '</strong></div>' +
    '<div><span>Đồng bộ gần nhất</span><strong>' + esc(formatRelativeTime(reportedAt)) + '</strong></div>' +
    '<div><span>Trạng thái lệnh</span><strong>' +
    (latestLog ? (latestLog.ack_status === 'ACK' ? 'ESP đã xác nhận' : 'Đang chờ ESP phản hồi') : 'Sẵn sàng') +
    '</strong></div>' +
    (deviceStatus?.message
      ? '<div class="pump-meta-wide"><span>Thông điệp từ ESP32 (' + esc(reasonCode || 'NORMAL') + ')</span><strong>' + esc(deviceStatus.message) + '</strong></div>'
      : '') +
    '</div>' +

    '<div class="pump-mode-block">' +
    '<span class="field-label">Chế độ vận hành</span>' +
    '<div class="segmented pump-mode-toggle" role="group" aria-label="Chế độ điều khiển bơm nước">' +
    '<button type="button" data-pump-mode="AUTO" class="' + (isAuto ? 'selected' : '') + '" ' + (busy || isAuto ? 'disabled' : '') + '>Tự động (Auto)</button>' +
    '<button type="button" data-pump-mode="MANUAL" class="' + (!isAuto ? 'selected' : '') + '" ' + (busy || !isAuto ? 'disabled' : '') + '>Thủ công (Manual)</button>' +
    '</div>' +
    '</div>' +

    '<div class="pump-switch-panel ' + (isOn ? 'is-on' : 'is-off') + '">' +
    '<div class="pump-switch-copy">' +
    '<strong>' + (isOn ? 'Máy bơm đang BẬT' : 'Máy bơm đang TẮT') + '</strong>' +
    '<span class="tiny">' +
    (lockedError
      ? 'Hãy kiểm tra nguồn nước/cảm biến rồi bấm "Mở khóa & Reset lỗi bơm" ở trên.'
      : isAuto
        ? 'ESP32-S3 đang tự động điều phối · chuyển sang Thủ công để bật/tắt trực tiếp.'
        : 'An toàn: ESP32-S3 tự động ngắt bơm thủ công sau tối đa 5 phút.') +
    '</span>' +
    '</div>' +
    '<div class="pump-btn-row">' +
    '<button type="button" class="' + (isOn && !isAuto ? 'primary-button' : 'secondary-button') + ' pump-action-btn" ' +
    'data-pump-toggle="on" ' + (isAuto || busy || isOn || lockedError ? 'disabled' : '') + '>' +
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
        '<li><strong>Cứu nguy:</strong> Đất &lt; 15% → tự bật bơm 5s, nghỉ 10s rồi kiểm tra lại.</li>' +
        '<li><strong>Tiêu chuẩn:</strong> Đất 15–40% → bật bơm 5s, nghỉ 10s rồi kiểm tra lại (hoãn nếu &gt; 35°C, &lt; 15°C hoặc ẩm KK &gt; 85%).</li>' +
        '<li><strong>An toàn:</strong> Chống chạy khô (nếu sau 3 nhịp không tăng ≥ 5% → khóa lỗi) &amp; đạt 70% tự dừng.</li>' +
        '</ul>'
      : '') +

    feedbackHtml +
    recentLogsHtml +
    '</section>'
  );
}

function renderInlineAnalyticsCard(device) {
  const allSensorLogs = device ? (state.logs[device.device_id] || []) : [];
  const rows = getPeriodLogs(device);
  const latest = device ? latestReading(device.device_id) : null;
  const metricDef = OUTDOOR_METRICS.find((m) => m[0] === state.metric) || OUTDOOR_METRICS[0];
  const [metricKey, metricLabel, metricUnit] = metricDef;
  const decimals = metricKey === 'light_level' ? 0 : 1;
  const values = rows
    .map((r) => r[metricKey])
    .filter((v) => v != null && Number.isFinite(Number(v)))
    .map(Number);
  const avg = values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;

  const tailVal = rows.length ? rows.at(-1)[metricKey] : null;
  const latestVal =
    tailVal != null && Number.isFinite(Number(tailVal)) ? tailVal : latest?.[metricKey];
  const latestValid = latestVal != null && Number.isFinite(Number(latestVal));
  const noSensorHardware =
    metricKey === 'light_level' &&
    !allSensorLogs.some(
      (item) => item.light_level != null && Number.isFinite(Number(item.light_level))
    );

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
    (noSensorHardware
      ? '<div class="empty">Chưa lắp cảm biến ánh sáng cho thiết bị này.</div>'
      : rows.length
        ? '<div class="tiny">' + formatDate(rows[0].timestamp) + ' — ' + formatDate(rows.at(-1).timestamp) + ' (' + rows.length + ' điểm đo)</div>' +
          drawTrendChart(rows, metricDef) +
          '<div class="analytics-stats">' +
          '<div><span>Thấp nhất</span><strong>' + (values.length ? fmt(Math.min(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
          '<div><span>Trung bình</span><strong>' + (avg != null ? fmt(avg, decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
          '<div><span>Cao nhất</span><strong>' + (values.length ? fmt(Math.max(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
          '<div><span>Mới nhất</span><strong>' + (latestValid ? fmt(latestVal, decimals) + ' ' + esc(metricUnit) : '— (Lỗi cảm biến)') + '</strong></div>' +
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
  const allSensorLogs = sensor ? (state.logs[sensor.device_id] || []) : [];
  const hasLightData = allSensorLogs.some(
    (item) => item.light_level != null && Number.isFinite(Number(item.light_level))
  );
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
    OUTDOOR_METRICS.map((m) =>
      metricCard(m, latest?.[m[0]], thresholds, Boolean(latest), m[0] === 'light_level' ? hasLightData : true)
    ).join('') +
    '</div>' +
    '</section>' +

    '<div class="dashboard-analytics-split">' +
    renderInlineAnalyticsCard(sensor) +
    renderPumpControlCard(garden) +
    '</div>'
  );
}
