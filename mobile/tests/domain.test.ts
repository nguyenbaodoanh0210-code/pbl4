import { test } from "node:test";
import assert from "node:assert/strict";
import {
  cameraImageUri,
  cameraStatusLabel,
  isFresh,
  measurement,
  normalizeServer,
  pumpCommand,
  pumpLabel,
  RequestScope,
  severityLabel,
  summarizeReadings,
  timestamp,
  validateRegistration,
} from "../src/domain.ts";
import type { Pump } from "../src/domain.ts";

test("server origin excludes embedded secrets, paths and other protocols", () => {
  assert.equal(
    normalizeServer(" http://192.168.1.2:8000/ "),
    "http://192.168.1.2:8000",
  );
  for (const bad of [
    "file:///etc",
    "https://name:secret@example.com",
    "http://host/docs",
    "http://host?token=secret",
    "http://host#foo",
  ])
    assert.throws(() => normalizeServer(bad));
});
test("missing, invalid and zero measurements remain distinct", () => {
  for (const value of [null, undefined, NaN, Infinity, "44"])
    assert.equal(measurement(value, "%"), "—");
  assert.equal(measurement(0, "%"), "0%");
});
test("sensor staleness includes future clock errors and timestamp without UTC offset", () => {
  const now = Date.parse("2026-12-03T10:00:00Z");
  assert.equal(timestamp("2026-12-03T10:00:00"), now);
  assert.equal(isFresh("2026-12-03T09:59:00Z", now), true);
  for (const value of [
    null,
    "invalid",
    "2026-12-03T09:57:59Z",
    "2026-12-03T10:02:00Z",
  ])
    assert.equal(isFresh(value, now), false);
});
test("desired ON does not count as hardware confirmation; old ACK becomes unknown", () => {
  const now = Date.parse("2026-12-03T10:00:00Z");
  const pump = {
    status: "PENDING",
    is_on: true,
    reported_at: null,
    area_id: "area-2",
  } as Pump;
  assert.equal(pumpLabel(pump, now), "Đang chờ xác nhận bật");
  assert.equal(
    pumpLabel(
      { ...pump, status: "RUNNING", reported_at: "2026-12-03T09:50:00Z" },
      now,
    ),
    "Chưa rõ trạng thái bơm",
  );
  assert.equal(
    pumpLabel(
      { ...pump, status: "STOPPED", reported_at: "2026-12-03T10:00:00Z" },
      now,
    ),
    "Bơm đã dừng",
  );
});
test("stop command keeps area, exits AUTO and never replaces safety policy", () => {
  const command = pumpCommand(
    { area_id: "area-2", control_mode: "AUTO" } as Pump,
    false,
  );
  assert.deepEqual(command, {
    area_id: "area-2",
    control_mode: "MANUAL",
    is_on: false,
    reason: "Dừng từ app điện thoại",
  });
  assert.equal("auto_rules" in command, false);
});
test("late responses are invalidated by session or garden change", () => {
  const scope = new RequestScope();
  const old = scope.next();
  scope.invalidate();
  assert.equal(scope.current(old), false);
  assert.equal(scope.current(scope.next()), true);
});
test("registration validation enforces minimum password length, confirmation and clean payload", () => {
  assert.deepEqual(
    validateRegistration({
      fullName: "  Nguyễn Văn A ",
      email: "  farmer@smartgarden.vn ",
      password: "SmartGarden@2026",
      confirmPassword: "SmartGarden@2026",
      phoneNumber: " 0901234567 ",
    }),
    {
      full_name: "Nguyễn Văn A",
      email: "farmer@smartgarden.vn",
      password: "SmartGarden@2026",
      phone_number: "0901234567",
    },
  );
  assert.equal(
    "phone_number" in
      validateRegistration({
        fullName: "Nông dân",
        email: "a@b.com",
        password: "SmartGarden@2026",
        confirmPassword: "SmartGarden@2026",
        phoneNumber: "   ",
      }),
    false,
  );
  assert.throws(
    () =>
      validateRegistration({
        fullName: "",
        email: "a@b.com",
        password: "SmartGarden@2026",
        confirmPassword: "SmartGarden@2026",
      }),
    /họ và tên/,
  );
  assert.throws(
    () =>
      validateRegistration({
        fullName: "Nông dân",
        email: "a@b.com",
        password: "short",
        confirmPassword: "short",
      }),
    /12 ký tự/,
  );
  assert.throws(
    () =>
      validateRegistration({
        fullName: "Nông dân",
        email: "a@b.com",
        password: "SmartGarden@2026",
        confirmPassword: "Different@2026",
      }),
    /không khớp/,
  );
});
test("sensor history summary and camera/alert label helpers handle missing values safely", () => {
  const summary = summarizeReadings([
    {
      timestamp: "2026-12-21T01:00:00Z",
      soil_moisture: 40,
      temperature: 26,
      humidity: 70,
      light_level: null,
    },
    {
      timestamp: "2026-12-21T01:05:00Z",
      soil_moisture: 50,
      temperature: 28,
      humidity: null,
      light_level: null,
    },
  ]);
  assert.equal(summary.count, 2);
  assert.deepEqual(summary.soil_moisture, {
    min: 40,
    avg: 45,
    max: 50,
    count: 2,
  });
  assert.equal(summary.light_level, null);
  assert.equal(
    cameraImageUri("https://pbl4-greenhouse-api.onrender.com/", "cam-1"),
    "https://pbl4-greenhouse-api.onrender.com/api/camera/logs/cam-1/image",
  );
  assert.equal(cameraStatusLabel("RESOLVED"), "Đã xử lý");
  assert.equal(severityLabel("CRITICAL"), "Khẩn cấp");
});
