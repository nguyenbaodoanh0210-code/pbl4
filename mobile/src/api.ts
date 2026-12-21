import { normalizeServer } from "./domain.ts";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}
export class Api {
  base: string;
  token: string;
  constructor(base: string, token = "") {
    this.base = normalizeServer(base);
    this.token = token;
  }
  async request<T>(path: string, body?: unknown, method = "GET"): Promise<T> {
    if (!path.startsWith("/api/") && path !== "/health")
      throw new Error("Đường dẫn API không hợp lệ");
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetch(this.base + path, {
        method,
        signal: controller.signal,
        redirect: "error",
        headers: {
          Accept: "application/json",
          ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
          ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
        },
        ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
      });
      const payload = await response.json().catch(() => null);
      if (!response.ok) {
        const detail = payload?.detail;
        const message =
          typeof detail === "string"
            ? detail
            : Array.isArray(detail)
              ? detail
                  .map(
                    (e: { loc?: string[]; msg?: string }) =>
                      `${e.loc?.slice(1).join(".") || "Dữ liệu"}: ${e.msg || "Không hợp lệ"}`,
                  )
                  .join("\n")
              : `Máy chủ trả lỗi ${response.status}.`;
        throw new ApiError(message, response.status);
      }
      if (payload === null)
        throw new Error(
          "Máy chủ không trả dữ liệu JSON. Kiểm tra địa chỉ API.",
        );
      return payload as T;
    } catch (error) {
      if (error instanceof ApiError) throw error;
      if (error instanceof Error && error.message.includes("JSON")) throw error;
      throw new Error(
        method === "GET"
          ? "Không liên lạc được máy chủ. Kiểm tra Wi-Fi, địa chỉ và API đang chạy."
          : "Chưa xác nhận được kết quả gửi. Hãy tải lại trạng thái trước khi thử lại; lệnh có thể đã tới máy chủ.",
      );
    } finally {
      clearTimeout(timer);
    }
  }
  async list<T>(path: string): Promise<T[]> {
    const all: T[] = [];
    for (let offset = 0; offset < 100000; offset += 500) {
      const page = await this.request<T[]>(
        `${path}?limit=500&offset=${offset}`,
      );
      if (!Array.isArray(page))
        throw new Error("Danh sách trả về không hợp lệ.");
      all.push(...page);
      if (page.length < 500) return all;
    }
    throw new Error("Danh sách quá lớn. Vui lòng dùng giao diện web.");
  }
  async uploadForm<T>(
    path: string,
    formData: FormData,
    timeoutMs = 45000,
  ): Promise<T> {
    if (!path.startsWith("/api/"))
      throw new Error("Đường dẫn API không hợp lệ");
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const response = await fetch(this.base + path, {
        method: "POST",
        signal: controller.signal,
        redirect: "error",
        headers: {
          Accept: "application/json",
          ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
        },
        body: formData,
      });
      const payload = await response.json().catch(() => null);
      if (!response.ok) {
        const detail = payload?.detail;
        const message =
          typeof detail === "string"
            ? detail
            : `Máy chủ trả lỗi ${response.status}.`;
        throw new ApiError(message, response.status);
      }
      if (payload === null)
        throw new Error(
          "Máy chủ không trả dữ liệu JSON. Kiểm tra địa chỉ API.",
        );
      return payload as T;
    } catch (error) {
      if (error instanceof ApiError) throw error;
      if (error instanceof Error && error.message.includes("JSON")) throw error;
      throw new Error(
        "Không tải ảnh lên được. Kiểm tra mạng và thử lại (Render Free có thể cần ~30 giây để khởi động lại).",
      );
    } finally {
      clearTimeout(timer);
    }
  }
}
