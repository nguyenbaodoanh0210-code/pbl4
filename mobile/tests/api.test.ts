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
