import { test } from "node:test";
import assert from "node:assert/strict";
import {
  isFresh,
  measurement,
  normalizeServer,
  pumpCommand,
  pumpLabel,
  RequestScope,
  timestamp,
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
