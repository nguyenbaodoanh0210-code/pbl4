import { test } from "node:test";
import assert from "node:assert/strict";
import { Api, ApiError } from "../src/api.ts";
test("authenticated calls, pagination and server validation errors use the existing API contract", async () => {
  const original = globalThis.fetch;
  const calls: { url: string; init?: RequestInit }[] = [];
  globalThis.fetch = async (input, init) => {
    calls.push({ url: String(input), init });
    if (String(input).includes("offset=0"))
      return new Response(
        JSON.stringify(Array.from({ length: 500 }, (_, id) => ({ id }))),
      );
    if (String(input).includes("offset=500")) return new Response("[]");
    return new Response(JSON.stringify({ detail: "Cảm biến chưa sẵn sàng" }), {
      status: 409,
    });
  };
  try {
    const api = new Api("https://example.com", "test-token");
    assert.equal((await api.list("/api/devices")).length, 500);
    assert.equal(
      (calls[0].init?.headers as Record<string, string>).Authorization,
      "Bearer test-token",
    );
    assert.equal(calls[0].init?.redirect, "error");
    await assert.rejects(
      api.request("/api/greenhouses/g/actuators/PUMP", { is_on: true }, "PUT"),
      (e) =>
        e instanceof ApiError &&
        e.status === 409 &&
        e.message.includes("Cảm biến"),
    );
    assert.equal(calls.length, 3);
  } finally {
    globalThis.fetch = original;
  }
});
test("failed mutations are not retried; uncertainty is shown to the user", async () => {
  const original = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => {
    calls++;
    throw new TypeError("network");
  };
  try {
    await assert.rejects(
      new Api("http://localhost:8000").request(
        "/api/greenhouses/g/actuators/PUMP",
        { is_on: true },
        "PUT",
      ),
      /lệnh có thể đã tới máy chủ/,
    );
    assert.equal(calls, 1);
  } finally {
    globalThis.fetch = original;
  }
});
test("uploadForm sends multipart FormData with Bearer token and without overriding Content-Type", async () => {
  const original = globalThis.fetch;
  let capturedInit: RequestInit | undefined;
  globalThis.fetch = async (_input, init) => {
    capturedInit = init;
    return new Response(
      JSON.stringify({ camera_log: { log_id: "cam-1", status: "NEW" } }),
      { status: 201 },
    );
  };
  try {
    const form = new FormData();
    form.append("greenhouse_id", "g1");
    const res = await new Api("https://example.com", "tok").uploadForm<{
      camera_log: { log_id: string };
    }>("/api/camera/diagnose", form);
    assert.equal(res.camera_log.log_id, "cam-1");
    const headers = capturedInit?.headers as Record<string, string>;
    assert.equal(headers.Authorization, "Bearer tok");
    assert.equal("Content-Type" in headers, false);
  } finally {
    globalThis.fetch = original;
  }
});
