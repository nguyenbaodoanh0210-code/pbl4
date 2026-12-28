import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  Image,
  Platform,
  Pressable,
  RefreshControl,
  ScrollView,
  Text,
  View,
} from "react-native";
import * as ImagePicker from "expo-image-picker";
import { Api, ApiError } from "./api";
import {
  cameraImageUri,
  cameraStatusLabel,
  measurement,
  RequestScope,
} from "./domain";
import type { Area, CameraLog, Device, Garden } from "./domain";
import { Button, colors, date, Note, s } from "./ui";

export function CameraPanel({
  api,
  garden,
  expired,
}: {
  api: Api;
  garden: Garden;
  expired: () => void;
}) {
  const [cameras, setCameras] = useState<Device[]>([]);
  const [areas, setAreas] = useState<Area[]>([]);
  const [logs, setLogs] = useState<CameraLog[]>([]);
  const [selectedCameraId, setSelectedCameraId] = useState("");
  const [selectedAreaId, setSelectedAreaId] = useState("");
  const [selectedLogId, setSelectedLogId] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [capturing, setCapturing] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const alive = useRef(true);
  const scope = useRef(new RequestScope());
  const pollTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const stopPolling = useCallback(() => {
    if (pollTimer.current) {
      clearTimeout(pollTimer.current);
      pollTimer.current = null;
    }
    setCapturing(false);
  }, []);

  const refresh = useCallback(async () => {
    if (!alive.current) return;
    const generation = scope.current.next();
    try {
      const path = `/api/greenhouses/${encodeURIComponent(garden.greenhouse_id)}`;
      const [allDevices, areaRows, logRows] = await Promise.all([
        api.list<Device>("/api/devices"),
        api.request<Area[]>(path + "/areas"),
        api.request<CameraLog[]>(
          `/api/camera/logs?greenhouse_id=${encodeURIComponent(garden.greenhouse_id)}&limit=20`,
        ),
      ]);
      if (!alive.current || !scope.current.current(generation)) return;
      const camNodes = allDevices.filter(
        (d) =>
          d.greenhouse_id === garden.greenhouse_id &&
          ["CAMERA_NODE", "CAMERA"].includes(d.device_type),
      );
      setCameras(camNodes);
      setAreas(areaRows);
      setLogs(Array.isArray(logRows) ? logRows : []);
      setSelectedCameraId((prev) =>
        camNodes.some((c) => c.device_id === prev)
          ? prev
          : camNodes[0]?.device_id || "",
      );
      setSelectedAreaId((prev) =>
        prev && areaRows.some((a) => a.area_id === prev)
          ? prev
          : areaRows[0]?.area_id || "",
      );
      setSelectedLogId((prev) =>
        prev && logRows.some((l) => l.log_id === prev)
          ? prev
          : logRows[0]?.log_id || "",
      );
      setError("");
    } catch (e) {
      if (!alive.current || !scope.current.current(generation)) return;
      if (e instanceof ApiError && e.status === 401) expired();
      else setError((e as Error).message);
    } finally {
      if (alive.current) setLoading(false);
    }
  }, [api, garden.greenhouse_id, expired]);

  useEffect(() => {
    alive.current = true;
    const requestScope = scope.current;
    // Initial network load: refresh only updates state after awaited requests settle.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void refresh();
    return () => {
      alive.current = false;
      requestScope.invalidate();
      stopPolling();
    };
  }, [refresh, stopPolling]);

  const areaName = (id?: string | null) =>
    id ? areas.find((a) => a.area_id === id)?.name || id : "Toàn vườn";

  async function uploadAsset(asset: ImagePicker.ImagePickerAsset) {
    setBusy(true);
    setError("");
    setNotice("Đang gửi ảnh lên máy chủ AI 6 lớp để chẩn đoán…");
    try {
      const form = new FormData();
      const mime = asset.mimeType || "image/jpeg";
      const ext = mime.includes("png") ? "png" : "jpg";
      const fileName = asset.fileName || `leaf_${Date.now()}.${ext}`;
      if (Platform.OS === "web") {
        const blob = await (await fetch(asset.uri)).blob();
        form.append("file", blob, fileName);
      } else {
        form.append("file", {
          uri: asset.uri,
          name: fileName,
          type: mime,
        } as unknown as Blob);
      }
      form.append("greenhouse_id", garden.greenhouse_id);
      if (selectedAreaId) form.append("area_id", selectedAreaId);
      form.append("trigger_type", "MANUAL");

      const result = await api.uploadForm<{ camera_log: CameraLog }>(
        "/api/camera/diagnose",
        form,
      );
      if (!alive.current) return;
      const created = result.camera_log;
      setLogs((prev) => [
        created,
        ...prev.filter((row) => row.log_id !== created.log_id),
      ]);
      setSelectedLogId(created.log_id);
      setNotice(
        `Đã phân tích xong: ${created.ai_diagnosis || created.cnn_diagnosis || "Hoàn tất"}.`,
      );
    } catch (e) {
      if (!alive.current) return;
      if (e instanceof ApiError && e.status === 401) expired();
      else {
        setError((e as Error).message);
        setNotice("");
      }
    } finally {
      if (alive.current) setBusy(false);
    }
  }

  async function pickFromPhone(useCamera: boolean) {
    if (busy || capturing) return;
    setError("");
    try {
      const perm = useCamera
        ? await ImagePicker.requestCameraPermissionsAsync()
        : await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!perm.granted) {
        setError(
          useCamera
            ? "Chưa có quyền máy ảnh. Vui lòng cấp quyền Camera cho PBL4 SmartGarden trong Cài đặt."
            : "Chưa có quyền thư viện ảnh. Vui lòng cấp quyền truy cập ảnh trong Cài đặt.",
        );
        return;
      }
      const options: ImagePicker.ImagePickerOptions = {
        mediaTypes: ["images"],
        quality: 0.8,
        allowsEditing: false,
      };
      const picked = useCamera
        ? await ImagePicker.launchCameraAsync(options)
        : await ImagePicker.launchImageLibraryAsync(options);
      if (picked.canceled || !picked.assets?.length) return;
      await uploadAsset(picked.assets[0]);
    } catch (e) {
      setError((e as Error).message || "Không mở được máy ảnh / thư viện ảnh.");
    }
  }

  async function triggerRemoteCapture() {
    if (busy || capturing || !selectedCameraId) return;
    const cam = cameras.find((c) => c.device_id === selectedCameraId);
    if (!cam) return;
    stopPolling();
    setCapturing(true);
    setError("");
    setNotice("Đang gửi lệnh chụp tới ESP32-CAM…");
    const generation = scope.current.next();
    try {
      const sent = await api.request<{
        dispatched: boolean;
        capture_id?: string;
        message?: string;
      }>(
        "/api/camera/capture-trigger",
        {
          greenhouse_id: garden.greenhouse_id,
          device_id: cam.device_id,
          area_id: cam.area_id,
        },
        "POST",
      );
      if (!alive.current || !scope.current.current(generation)) return;
      if (!sent.dispatched || !sent.capture_id) {
        setCapturing(false);
        setNotice("");
        setError(
          sent.message ||
            "Không gửi được lệnh chụp tới broker MQTT. Kiểm tra kết nối phần cứng.",
        );
        return;
      }
      const captureId = sent.capture_id;
      const startedAt = Date.now();
      setNotice(
        "Đã gửi lệnh tới ESP32-CAM. Đang chờ ảnh phản hồi (tối đa 90 giây)…",
      );
      const poll = async () => {
        if (!alive.current || !scope.current.current(generation)) return;
        try {
          const item = await api.request<CameraLog>(
            `/api/camera/logs/${encodeURIComponent(captureId)}`,
          );
          if (!alive.current || !scope.current.current(generation)) return;
          setLogs((prev) => [
            item,
            ...prev.filter((row) => row.log_id !== item.log_id),
          ]);
          setSelectedLogId(item.log_id);
          setCapturing(false);
          setNotice(
            `Đã nhận ảnh từ ESP32-CAM: ${item.ai_diagnosis || item.cnn_diagnosis || "Hoàn tất"}.`,
          );
          return;
        } catch (err) {
          if (err instanceof ApiError && err.status === 401) {
            stopPolling();
            expired();
            return;
          }
          if (!(err instanceof ApiError && err.status === 404)) {
            stopPolling();
            setError((err as Error).message);
            setNotice("");
            return;
          }
        }
        if (Date.now() - startedAt >= 90000) {
          stopPolling();
          setError(
            "Quá 90 giây chưa nhận được ảnh mới từ ESP32-CAM. Kiểm tra nguồn, Wi-Fi và cấu hình HTTPS của camera.",
          );
          setNotice("");
          return;
        }
        pollTimer.current = setTimeout(() => void poll(), 2500);
      };
      pollTimer.current = setTimeout(() => void poll(), 2000);
    } catch (e) {
      if (!alive.current || !scope.current.current(generation)) return;
      stopPolling();
      if (e instanceof ApiError && e.status === 401) expired();
      else {
        setError((e as Error).message);
        setNotice("");
      }
    }
  }

  async function updateStatus(log: CameraLog, status: "REVIEWED" | "RESOLVED") {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const updated = await api.request<CameraLog>(
        `/api/camera/logs/${encodeURIComponent(log.log_id)}/status`,
        { status },
        "PATCH",
      );
      if (!alive.current) return;
      setLogs((prev) =>
        prev.map((row) => (row.log_id === updated.log_id ? updated : row)),
      );
      setNotice(`Đã cập nhật trạng thái ảnh sang "${cameraStatusLabel(status)}".`);
    } catch (e) {
      if (!alive.current) return;
      if (e instanceof ApiError && e.status === 401) expired();
      else setError((e as Error).message);
    } finally {
      if (alive.current) setBusy(false);
    }
  }

  const activeLog = logs.find((l) => l.log_id === selectedLogId) || logs[0] || null;
  const isNoLeaf = (activeLog?.cnn_diagnosis || "").toLowerCase() === "no_leaf";
  const topScores = Object.entries(activeLog?.cnn_scores || {})
    .sort((a, b) => b[1] - a[1])
    .slice(0, 6);

  return (
    <ScrollView
      contentContainerStyle={s.content}
      refreshControl={
        <RefreshControl
          refreshing={loading}
          onRefresh={() => void refresh()}
          tintColor={colors.green}
        />
      }
    >
      <Text style={s.title}>Camera AI 8 lớp Xà lách</Text>
      <Text style={s.hint}>
        Nhận diện 7 lớp bệnh lá xà lách + phát hiện ảnh không có lá (`no_leaf`) kết hợp dữ
        liệu thời tiết.
      </Text>
      <Note text={error} error />
      <Note text={notice} />

      <View style={s.card}>
        <Text style={s.heading}>Chẩn đoán bằng điện thoại</Text>
        {areas.length > 0 && (
          <>
            <Text style={s.hint}>Khu vực gắn kèm (tùy chọn)</Text>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={{ gap: 8, paddingVertical: 4 }}
            >
              {areas.map((a) => (
                <Pressable
                  key={a.area_id}
                  accessibilityRole="button"
                  onPress={() => setSelectedAreaId(a.area_id)}
                  style={[
                    s.choice,
                    selectedAreaId === a.area_id && s.choiceSelected,
                  ]}
                >
                  <Text style={s.choiceText}>{a.name}</Text>
                </Pressable>
              ))}
            </ScrollView>
          </>
        )}
        <View style={s.rowButtons}>
          <View style={s.half}>
            <Button
              title={busy ? "Đang gửi…" : "Chụp bằng điện thoại"}
              onPress={() => void pickFromPhone(true)}
              disabled={busy || capturing}
            />
          </View>
          <View style={s.half}>
            <Button
              title="Chọn từ thư viện"
              secondary
              onPress={() => void pickFromPhone(false)}
              disabled={busy || capturing}
            />
          </View>
        </View>
      </View>

      <View style={s.card}>
        <Text style={s.heading}>Chụp từ xa ESP32-CAM</Text>
        {!cameras.length ? (
          <Text style={s.body}>
            Chưa có thiết bị CAMERA_NODE trong vườn này. Gắn camera trên web
            SmartGarden để chụp từ xa.
          </Text>
        ) : (
          <>
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={{ gap: 8, paddingVertical: 4 }}
            >
              {cameras.map((cam) => (
                <Pressable
                  key={cam.device_id}
                  accessibilityRole="button"
                  onPress={() => setSelectedCameraId(cam.device_id)}
                  style={[
                    s.choice,
                    selectedCameraId === cam.device_id && s.choiceSelected,
                  ]}
                >
                  <Text style={s.choiceText}>{cam.name || cam.device_id}</Text>
                </Pressable>
              ))}
            </ScrollView>
            <Button
              title={
                capturing
                  ? "Đang chờ ảnh từ ESP32-CAM…"
                  : "Gửi lệnh chụp ESP32-CAM"
              }
              secondary
              onPress={() => void triggerRemoteCapture()}
              disabled={busy || capturing || !selectedCameraId}
            />
            {capturing && (
              <View style={{ flexDirection: "row", alignItems: "center", gap: 8 }}>
                <ActivityIndicator color={colors.green} />
                <Text style={s.hint}>Đang lắng nghe ảnh khớp mã chụp…</Text>
              </View>
            )}
          </>
        )}
      </View>

      {activeLog && (
        <View style={s.card}>
          <Text style={s.heading}>Kết quả phân tích chi tiết</Text>
          <Image
            source={{
              uri: cameraImageUri(api.base, activeLog.log_id),
              headers: api.token
                ? { Authorization: `Bearer ${api.token}` }
                : undefined,
            }}
            style={s.photo}
            resizeMode="cover"
          />
          <View style={s.badgeRow}>
            <View
              style={[
                s.badge,
                isNoLeaf
                  ? s.badgeWarn
                  : (activeLog.cnn_diagnosis || "").toLowerCase() !== "healthy"
                    ? s.badgeDanger
                    : null,
              ]}
            >
              <Text
                style={[
                  s.badgeText,
                  isNoLeaf
                    ? s.badgeTextWarn
                    : (activeLog.cnn_diagnosis || "").toLowerCase() !==
                        "healthy"
                      ? s.badgeTextDanger
                      : null,
                ]}
              >
                {activeLog.ai_diagnosis || activeLog.cnn_diagnosis || "Chưa rõ"}
              </Text>
            </View>
            <View style={s.badge}>
              <Text style={s.badgeText}>
                {cameraStatusLabel(activeLog.status)}
              </Text>
            </View>
          </View>
          <Text style={s.hint}>
            {areaName(activeLog.area_id)} · {date(activeLog.timestamp)} · Độ tin
            cậy:{" "}
            {typeof activeLog.confidence_score === "number"
              ? `${Math.round(activeLog.confidence_score * 100)}%`
              : "—"}
          </Text>
          {!!activeLog.multimodal_reason && (
            <>
              <Text style={s.label}>Phân tích Multimodal</Text>
              <Text style={s.body}>{activeLog.multimodal_reason}</Text>
            </>
          )}
          {!!activeLog.recommended_action && (
            <>
              <Text style={s.label}>Khuyến nghị xử lý</Text>
              <Text style={s.body}>{activeLog.recommended_action}</Text>
            </>
          )}
          <Text style={s.hint}>
            Môi trường lúc chụp: Nhiệt độ{" "}
            {measurement(activeLog.temperature_at_capture, " °C")} · Ẩm KK{" "}
            {measurement(activeLog.humidity_at_capture, "%")} · Ánh sáng{" "}
            {measurement(activeLog.light_at_capture, " lux")}
          </Text>
          {topScores.length > 0 && (
            <View style={s.historyRow}>
              <Text style={s.label}>Phân bố xác suất 6 lớp (AI)</Text>
              {topScores.map(([cls, score]) => (
                <Text key={cls} style={s.hint}>
                  {cls}: {(score * 100).toFixed(1)}%
                </Text>
              ))}
            </View>
          )}
          <View style={s.rowButtons}>
            <View style={s.half}>
              <Button
                title="Đánh dấu đã xem"
                secondary
                disabled={busy || activeLog.status === "REVIEWED"}
                onPress={() => void updateStatus(activeLog, "REVIEWED")}
              />
            </View>
            <View style={s.half}>
              <Button
                title="Đã xử lý"
                disabled={busy || activeLog.status === "RESOLVED"}
                onPress={() => void updateStatus(activeLog, "RESOLVED")}
              />
            </View>
          </View>
        </View>
      )}

      <Text style={s.heading}>Lịch sử ảnh gần đây ({logs.length})</Text>
      {!logs.length && !loading && (
        <Text style={s.body}>
          Chưa có ảnh chẩn đoán nào cho khu vườn này.
        </Text>
      )}
      {logs.map((item) => (
        <Pressable
          key={item.log_id}
          accessibilityRole="button"
          onPress={() => setSelectedLogId(item.log_id)}
          style={[
            s.card,
            activeLog?.log_id === item.log_id && { borderColor: colors.green },
          ]}
        >
          <Text style={s.label}>
            {item.ai_diagnosis || item.cnn_diagnosis || "Bản ghi ảnh"} ·{" "}
            {cameraStatusLabel(item.status)}
          </Text>
          <Text style={s.hint}>
            {areaName(item.area_id)} · {date(item.timestamp)}
          </Text>
        </Pressable>
      ))}
    </ScrollView>
  );
}
