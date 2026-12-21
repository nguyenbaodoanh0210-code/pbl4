export type Garden = { greenhouse_id: string; name: string };
export type Area = { area_id: string; name: string };
export type Device = {
  device_id: string;
  greenhouse_id: string;
  area_id: string | null;
  device_type: string;
  name?: string;
};
export type Reading = {
  timestamp: string;
  temperature: number | null;
  humidity: number | null;
  soil_moisture: number | null;
  light_level: number | null;
};
export type User = { user_id: string; full_name: string; email: string };
export type Session = { base: string; token: string; user: User };
export type Pump = {
  actuator_id: string;
  area_id: string | null;
  device_id: string | null;
  actuator_type: string;
  status: string;
  control_mode: string;
  is_on: boolean;
  reported_at: string | null;
  started_at: string | null;
  scheduled_stop_at: string | null;
  last_irrigation_at: string | null;
  next_irrigation_at: string | null;
  next_irrigation_reason: string;
  auto_rules: {
    hardware_verified?: boolean;
    max_run_seconds?: number;
    sensor_device_id?: string;
  };
  daily_statistics?: {
    date: string;
    starts: number;
    confirmed_seconds: number;
  }[];
  weather?: {
    available: boolean;
    reason?: string;
    source?: string;
    days?: {
      date: string;
      max_temperature_c: number;
      rain_probability_pct: number;
    }[];
  };
};
export type PumpLog = {
  log_id: string;
  actuator_id: string;
  action: string;
  ack_status: string;
  reason: string;
  created_at: string;
};
export type PumpPayload = { actuators: Pump[]; recent_logs: PumpLog[] };
export type CameraLog = {
  log_id: string;
  device_id: string | null;
  greenhouse_id: string;
  area_id: string | null;
  image_endpoint?: string;
  timestamp: string | null;
  trigger_type?: string;
  cnn_diagnosis?: string | null;
  cnn_confidence?: number | null;
  cnn_scores?: Record<string, number>;
  ai_diagnosis?: string | null;
  confidence_score?: number | null;
  multimodal_reason?: string | null;
  recommended_action?: string | null;
  temperature_at_capture?: number | null;
  humidity_at_capture?: number | null;
  light_at_capture?: number | null;
  model_version?: string | null;
  status: string;
};
export type RecommendationItem = {
  rec_id: string;
  device_id: string | null;
  area_id: string | null;
  camera_log_id?: string | null;
  source_type?: string | null;
  created_at: string;
  condition_diagnosis: string;
  fertilizer_action: string;
  action_note?: string | null;
  status: string;
};
export type NotificationItem = {
  notification_id: string;
  greenhouse_id: string | null;
  area_id: string | null;
  device_id: string | null;
  title: string;
  message: string;
  severity: string;
  category?: string | null;
  status: string;
  created_at: string;
  read_at?: string | null;
};
export type MetricRange = { min: number; avg: number; max: number; count: number };
export type ReadingSummary = {
  count: number;
  soil_moisture: MetricRange | null;
  temperature: MetricRange | null;
  humidity: MetricRange | null;
  light_level: MetricRange | null;
};

export function normalizeServer(input: string): string {
  const value = input.trim();
  let url: URL;
  try {
    url = new URL(value);
  } catch {
    throw new Error("Nhập địa chỉ đầy đủ, ví dụ http://192.168.1.10:8000");
  }
  if (
    !["http:", "https:"].includes(url.protocol) ||
    url.username ||
    url.password ||
    url.search ||
    url.hash ||
    (url.pathname !== "/" && url.pathname !== "")
  ) {
    throw new Error(
      "Chỉ nhập địa chỉ máy chủ và cổng; không thêm /docs, /api hoặc mật khẩu.",
    );
  }
  return url.origin;
}

// PostgreSQL timestamps without an offset are UTC in the existing API.
export function timestamp(value?: string | null): number {
  if (!value) return NaN;
  return Date.parse(
    /[zZ]$|[+-]\d{2}:?\d{2}$/.test(value) ? value : value + "Z",
  );
}
export function isFresh(value?: string | null, now = Date.now()): boolean {
  const age = now - timestamp(value);
  return Number.isFinite(age) && age >= -30000 && age <= 120000;
}
export function measurement(value: unknown, unit = ""): string {
  return typeof value === "number" && Number.isFinite(value)
    ? `${Math.round(value * 10) / 10}${unit}`
    : "—";
}
export function pumpLabel(pump: Pump, now = Date.now()): string {
  if (pump.status === "PENDING_STOP") return "Đang chờ xác nhận dừng";
  if (pump.status === "PENDING") return "Đang chờ xác nhận bật";
  if (!isFresh(pump.reported_at, now)) return "Chưa rõ trạng thái bơm";
  return (
    (
      { RUNNING: "Bơm đang chạy", STOPPED: "Bơm đã dừng" } as Record<
        string,
        string
      >
    )[pump.status] || "Chưa rõ trạng thái bơm"
  );
}
export function pumpCommand(pump: Pump, on: boolean) {
  return {
    area_id: pump.area_id,
    control_mode: "MANUAL",
    is_on: on,
    reason: on ? "Bật có thời hạn từ app điện thoại" : "Dừng từ app điện thoại",
  };
}
export function validateRegistration(input: {
  fullName: string;
  email: string;
  password: string;
  confirmPassword: string;
  phoneNumber?: string;
}) {
  const full_name = input.fullName.trim();
  const email = input.email.trim();
  const phone_number = (input.phoneNumber || "").trim();
  if (!full_name) throw new Error("Vui lòng nhập họ và tên.");
  if (!email || !email.includes("@"))
    throw new Error("Vui lòng nhập địa chỉ email hợp lệ.");
  if (input.password.length < 12)
    throw new Error("Mật khẩu đăng ký phải có ít nhất 12 ký tự.");
  if (input.password.length > 128)
    throw new Error("Mật khẩu tối đa 128 ký tự.");
  if (input.password !== input.confirmPassword)
    throw new Error("Mật khẩu xác nhận không khớp.");
  return {
    full_name,
    email,
    password: input.password,
    ...(phone_number ? { phone_number } : {}),
  };
}
// Each view/session owns its response generation; late replies cannot overwrite another garden.
export class RequestScope {
  private generation = 0;
  next() {
    return ++this.generation;
  }
  current(value: number) {
    return value === this.generation;
  }
  invalidate() {
    ++this.generation;
  }
}

function metricRange(values: (number | null | undefined)[]): MetricRange | null {
  const nums = values.filter(
    (v): v is number => typeof v === "number" && Number.isFinite(v),
  );
  if (!nums.length) return null;
  const sum = nums.reduce((a, b) => a + b, 0);
  return {
    min: Math.round(Math.min(...nums) * 10) / 10,
    avg: Math.round((sum / nums.length) * 10) / 10,
    max: Math.round(Math.max(...nums) * 10) / 10,
    count: nums.length,
  };
}
export function summarizeReadings(rows: Reading[]): ReadingSummary {
  return {
    count: rows.length,
    soil_moisture: metricRange(rows.map((r) => r.soil_moisture)),
    temperature: metricRange(rows.map((r) => r.temperature)),
    humidity: metricRange(rows.map((r) => r.humidity)),
    light_level: metricRange(rows.map((r) => r.light_level)),
  };
}
export function cameraImageUri(base: string, logId: string): string {
  return `${normalizeServer(base)}/api/camera/logs/${encodeURIComponent(logId)}/image`;
}
export function cameraStatusLabel(status?: string | null): string {
  return (
    (
      {
        NEW: "Mới",
        REVIEWED: "Đã xem",
        RESOLVED: "Đã xử lý",
      } as Record<string, string>
    )[(status || "").toUpperCase()] ||
    status ||
    "Mới"
  );
}
export function severityLabel(severity?: string | null): string {
  return (
    (
      {
        CRITICAL: "Khẩn cấp",
        WARNING: "Cảnh báo",
        INFO: "Thông tin",
      } as Record<string, string>
    )[(severity || "").toUpperCase()] ||
    severity ||
    "Thông tin"
  );
}
