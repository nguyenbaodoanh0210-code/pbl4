/**
 * Frontend MVC — History & Analytics View
 * Synchronized with ESP32-S3 sensors (DHT22 + Soil Moisture + LDR Light)
 * and MQTT pump watering history (smart_garden/<gh_id>/history).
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
  gardenSensorDevices,
  getPeriodLogs,
  isSensorStale,
  latestReading,
  state,
} from '../models/store.js';
import { drawTrendChart, gardenPicker, pill, renderPumpLogItem } from './components.js';

export function renderHistoryView() {
  const sensor = activeSensorDevice();
  const garden = currentGarden();
  if (!sensor) {
    return (
      '<div class="page-toolbar"><div class="garden-picker">' + gardenPicker() + '</div></div>' +
      '<div class="card empty empty-state">Chưa có thiết bị cảm biến nào để hiển thị lịch sử đo.</div>'
    );
  }

  const allSensorLogs = state.logs[sensor.device_id] || [];
  const rows = getPeriodLogs(sensor);
  const latest = latestReading(sensor.device_id);
  const metricDef = OUTDOOR_METRICS.find((x) => x[0] === state.metric) || OUTDOOR_METRICS[0];
  const [metricKey, metricLabel, metricUnit, , sensorCaption] = metricDef;
  const decimals = metricKey === 'light_level' ? 0 : 1;
  const values = rows
    .map((x) => x[metricKey])
    .filter((x) => x != null && Number.isFinite(Number(x)))
    .map(Number);
  const avg = values.length ? values.reduce((a, b) => a + b, 0) / values.length : null;
  const area = areaForDevice(sensor);
  const { pump, logs: pumpLogs, deviceStatus } = currentPumpData(garden?.greenhouse_id);
  const completedSessions = pumpLogs.filter((l) => l.action === 'WATERING_DONE').length;
  const tailVal = rows.length ? rows.at(-1)[metricKey] : null;
  const latestVal =
    tailVal != null && Number.isFinite(Number(tailVal)) ? tailVal : latest?.[metricKey];
  const latestValid = latestVal != null && Number.isFinite(Number(latestVal));
  const noSensorHardware =
    metricKey === 'light_level' &&
    !allSensorLogs.some(
      (item) => item.light_level != null && Number.isFinite(Number(item.light_level))
    );
  const lockedError = Boolean(deviceStatus?.lockedError ?? deviceStatus?.locked_error);
  const stale = isSensorStale(sensor, latest);
  const devPillLabel = !sensor.is_online || stale
    ? 'Thông số lưu trên Firebase RTDB'
    : 'Đang trực tuyến';
  const devPillVariant = !sensor.is_online || stale ? 'pending' : '';

  return (
    '<div class="history-layout">' +
    '<section class="history-main">' +
    '<div class="page-toolbar">' +
    '<div class="garden-picker">' + gardenPicker() + '</div>' +
    '<div class="segmented">' +
    PERIODS.map(
      (x) =>
        '<button type="button" data-period="' + x[0] + '" class="' + (state.period === x[0] ? 'selected' : '') + '">' + x[1] + '</button>'
    ).join('') +
    '</div>' +
    '</div>' +
    '<div class="section-heading"><h2>Diễn biến môi trường ngoài trời</h2><span>' + rows.length + ' bản ghi</span></div>' +
    '<div class="tabs-chip">' +
    OUTDOOR_METRICS.map(
      (x) =>
        '<button type="button" class="chip ' + (state.metric === x[0] ? 'selected' : '') + '" data-metric="' + x[0] + '">' + esc(x[1]) + '</button>'
    ).join('') +
    '</div>' +
    (noSensorHardware
      ? '<div class="card empty empty-state">Chưa lắp cảm biến ánh sáng cho thiết bị này.</div>'
      : rows.length
        ? '<div class="card chart-card">' +
          '<div class="card-title">' + esc(metricLabel) + ' <span class="tiny">· ' + esc(sensorCaption) + '</span></div>' +
          '<div class="tiny">' + formatDate(rows[0].timestamp) + ' — ' + formatDate(rows.at(-1).timestamp) + '</div>' +
          drawTrendChart(rows, metricDef) +
          '<div class="row"><span>Số đo mới nhất</span><strong>' +
          (latestValid ? fmt(latestVal, decimals) + ' ' + esc(metricUnit) : '— (Lỗi cảm biến)') +
          '</strong></div>' +
          '</div>'
        : '<div class="card empty empty-state">Chưa có lịch sử quan trắc trong khoảng thời gian này.</div>') +

    '<div class="section-heading"><h2>Lịch sử tưới nước &amp; điều khiển bơm</h2><span>' + completedSessions + ' phiên tưới · ' + pumpLogs.length + ' sự kiện</span></div>' +
    '<section class="card history-pump-card">' +
    '<div class="history-pump-head">' +
    '<div><div class="tag">ĐỒNG BỘ FIREBASE RTDB · HISTORY &amp; STATUS</div><div class="card-title">Nhật ký máy bơm ESP32-S3</div></div>' +
    '<div class="history-pump-pills">' +
    (lockedError ? pill('Đang khóa lỗi', 'error') : '') +
    pill(pump?.control_mode === 'MANUAL' ? 'Thủ công' : 'Tự động', pump?.control_mode === 'MANUAL' ? 'pending' : '') +
    pill(pump?.is_on ? 'Đang tưới' : 'Đang tắt', pump?.is_on ? '' : 'offline') +
    '</div>' +
    '</div>' +
    (pumpLogs.length
      ? '<div class="history-pump-list">' + pumpLogs.map(renderPumpLogItem).join('') + '</div>'
      : '<div class="empty">Chưa có phiên tưới nước nào được ghi nhận từ ESP32-S3 (mỗi phiên bơm ≥ 2 giây sẽ tự lưu lịch sử).</div>') +
    '</section>' +
    '</section>' +
    '<aside class="history-aside">' +
    '<section class="card history-filters">' +
    '<div class="card-title">Trạng thái thiết bị</div>' +
    '<label for="device" class="field-label">Bộ cảm biến theo dõi</label>' +
    '<div class="select-wrap"><select id="device" class="select">' +
    gardenSensorDevices()
      .map(
        (x) =>
          '<option value="' + esc(x.device_id) + '" ' + (x.device_id === sensor.device_id ? 'selected' : '') + '>' + esc(x.device_id) + '</option>'
      )
      .join('') +
    '</select></div>' +
    '<p class="tiny">' + esc(garden?.name) + (area ? ' · ' + esc(area.name) : '') + '</p>' +
    '<div class="history-status-row">' +
    pill(devPillLabel, devPillVariant) +
    '<span class="tiny">' + esc(formatRelativeTime(latest?.timestamp || sensor.last_updated)) + '</span>' +
    '</div>' +
    '</section>' +
    '<section class="card history-summary">' +
    '<div class="card-title">Trong khoảng đã chọn</div>' +
    '<div class="row"><span>Thấp nhất</span><strong>' + (values.length ? fmt(Math.min(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
    '<div class="row"><span>Trung bình</span><strong>' + (avg != null ? fmt(avg, decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
    '<div class="row"><span>Cao nhất</span><strong>' + (values.length ? fmt(Math.max(...values), decimals) : '—') + ' ' + esc(metricUnit) + '</strong></div>' +
    '<p class="tiny">' + esc(metricLabel) + ' · ' + rows.length + ' bản ghi đã lưu</p>' +
    '</section>' +
    '<button type="button" class="secondary-button" data-action="refresh">↻ &nbsp;Tải lại dữ liệu</button>' +
    '</aside>' +
    '</div>'
  );
}
