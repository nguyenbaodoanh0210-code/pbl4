import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Alert,
  AppState,
  Platform,
  RefreshControl,
  ScrollView,
  Text,
  View,
} from "react-native";
import { Api, ApiError } from "./api";
import {
  isFresh,
  measurement,
  pumpCommand,
  pumpLabel,
  RequestScope,
} from "./domain";
import type {
  Area,
  Device,
  Garden,
  Pump,
  PumpPayload,
  Reading,
} from "./domain";
import { Button, colors, date, Note, s } from "./ui";

type Snapshot = {
  devices: Device[];
  areas: Area[];
  readings: Record<string, Reading | null>;
  sensorErrors: Record<string, string>;
  pumps: PumpPayload;
};
export function GardenPanel({
  api,
  garden,
  tab,
  expired,
}: {
  api: Api;
  garden: Garden;
  tab: string;
  expired: () => void;
}) {
  const [data, setData] = useState<Snapshot | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [commandBusy, setCommandBusy] = useState(false);
  const [now, setNow] = useState(() => Date.now());
  const alive = useRef(true);
  const reading = useRef(false);
  const sending = useRef(false);
  const scope = useRef(new RequestScope());
  const path = `/api/greenhouses/${encodeURIComponent(garden.greenhouse_id)}`;
  const refresh = useCallback(async () => {
    if (
      reading.current ||
      sending.current ||
      !alive.current ||
      AppState.currentState === "background"
    )
      return;
    const generation = scope.current.next();
    reading.current = true;
    try {
      const [allDevices, areas, pumps] = await Promise.all([
        api.list<Device>("/api/devices"),
        api.request<Area[]>(path + "/areas"),
        api.request<PumpPayload>(path + "/actuators"),
      ]);
      const devices = allDevices.filter(
        (d) =>
          d.greenhouse_id === garden.greenhouse_id &&
          ["SENSOR_NODE", "SENSOR"].includes(d.device_type),
      );
      const sensorErrors: Record<string, string> = {};
      const entries = await Promise.all(
        devices.map(async (d) => {
          try {
            return [
              d.device_id,
              await api.request<Reading>(
                `/api/sensors/${encodeURIComponent(d.device_id)}/latest`,
              ),
            ] as const;
          } catch (e) {
            if (e instanceof ApiError && e.status === 401) throw e;
            if (!(e instanceof ApiError && e.status === 404))
              sensorErrors[d.device_id] = (e as Error).message;
            return [d.device_id, null] as const;
          }
        }),
      );
      if (alive.current && scope.current.current(generation)) {
        setData({
          devices,
          areas,
          pumps,
          readings: Object.fromEntries(entries),
          sensorErrors,
        });
        setError("");
        setNow(Date.now());
      }
    } catch (e) {
      if (alive.current && scope.current.current(generation)) {
        if (e instanceof ApiError && e.status === 401) expired();
        else setError((e as Error).message);
      }
    } finally {
      reading.current = false;
      if (alive.current) setLoading(false);
    }
  }, [api, garden.greenhouse_id, path, expired]);
  useEffect(() => {
    alive.current = true;
    const requestScope = scope.current;
    // Initial network load: refresh only updates state after its awaited requests settle.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void refresh();
    const timer = setInterval(() => {
      if (AppState.currentState === "active" || Platform.OS === "web") {
        setNow(Date.now());
        void refresh();
      }
    }, 5000);
    const subscription = AppState.addEventListener("change", (state) => {
      if (state === "active") {
        setNow(Date.now());
        void refresh();
      }
    });
    return () => {
      alive.current = false;
      requestScope.invalidate();
      clearInterval(timer);
      subscription.remove();
    };
  }, [refresh]);
  async function send(pump: Pump, on: boolean) {
    if (sending.current || !alive.current) return;
    sending.current = true;
    scope.current.invalidate();
    setCommandBusy(true);
    setNotice("");
    try {
      const result = await api.request<{
        actuator: Pump;
        mqtt: { published: boolean; error?: string };
      }>(path + "/actuators/PUMP", pumpCommand(pump, on), "PUT");
      if (alive.current)
        setNotice(
          result.mqtt.published
            ? "Đã gửi lệnh. Đang chờ phần cứng xác nhận; theo dõi trạng thái bên dưới."
            : result.mqtt.error ||
                "Chưa có lệnh mới được gửi. Hãy kiểm tra trạng thái và kết nối phần cứng.",
        );
    } catch (e) {
      if (alive.current) {
        if (e instanceof ApiError && e.status === 401) expired();
        else setNotice((e as Error).message);
      }
    } finally {
      sending.current = false;
      if (alive.current) {
        setCommandBusy(false);
        void refresh();
      }
    }
  }
  const areaName = (id: string | null) =>
    id ? data?.areas.find((a) => a.area_id === id)?.name || id : "Toàn vườn";
  function confirmStart(pump: Pump) {
    const text = `${garden.name} · ${areaName(pump.area_id)}\nTối đa ${pump.auto_rules.max_run_seconds ?? 30} giây theo cấu hình máy chủ. Kiểm tra đường nước trước khi bật.`;
    if (Platform.OS === "web") {
      if (window.confirm(text)) void send(pump, true);
    } else
      Alert.alert("Bật máy bơm?", text, [
        { text: "Hủy", style: "cancel" },
        { text: "Bật bơm", onPress: () => void send(pump, true) },
      ]);
  }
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
      <Text style={s.title}>
        {tab === "Vườn" ? "Môi trường cây trồng" : "Tưới nước"}
      </Text>
      <Text style={s.hint}>Kéo xuống để cập nhật · Tự tải mỗi 5 giây</Text>
      <Note
        text={
          error
            ? error +
              (data
                ? "\nĐang giữ dữ liệu lần tải trước. Không coi đây là trạng thái hiện tại."
                : "")
            : ""
        }
        error
      />
      {!data && (
        <>
          <Text style={s.body}>
            {loading
              ? "Đang đọc cảm biến và trạng thái bơm…"
              : "Chưa tải được dữ liệu vườn."}
          </Text>
          {!loading && (
            <Button title="Thử lại" onPress={() => void refresh()} />
          )}
        </>
      )}
      {data && tab === "Vườn" && (
        <>
          {!data.devices.length && (
            <Note text="Chưa có cảm biến trong vườn này. Thêm và cấu hình thiết bị trên web SmartGarden." />
          )}
          {data.devices.map((device) => {
            const value = data.readings[device.device_id];
            return (
              <View key={device.device_id} style={s.section}>
                <Text style={s.heading}>{areaName(device.area_id)}</Text>
                <Text selectable style={s.hint}>
                  {device.name || device.device_id}
                </Text>
                <Note text={data.sensorErrors[device.device_id] || ""} error />
                <Note
                  text={
                    !value
                      ? "Chưa nhận được số đo từ thiết bị."
                      : isFresh(value.timestamp, now)
                        ? "Có số đo trong 2 phút gần nhất"
                        : "Số đo đã cũ. Kiểm tra nguồn và Wi-Fi của cảm biến."
                  }
                  error={!value || !isFresh(value.timestamp, now)}
                />
                <View style={s.measureGrid}>
                  {[
                    ["Độ ẩm đất", measurement(value?.soil_moisture, "%")],
                    ["Nhiệt độ", measurement(value?.temperature, " °C")],
                    ["Độ ẩm không khí", measurement(value?.humidity, "%")],
                    ["Ánh sáng", measurement(value?.light_level, " lux")],
                  ].map(([label, text]) => (
                    <View key={label} style={s.measure}>
                      <Text style={s.hint}>{label}</Text>
                      <Text style={s.measureText}>{text}</Text>
                    </View>
                  ))}
                </View>
                <Text style={s.hint}>Đo lúc {date(value?.timestamp)}</Text>
              </View>
            );
          })}
          <Text style={s.heading}>Dự báo theo khu vực</Text>
          {data.pumps.actuators.slice(0, 1).map((pump) =>
            pump.weather?.available ? (
              <View key={pump.actuator_id}>
                <Text style={s.hint}>
                  Nguồn {pump.weather.source} · Dự báo ngoài trời, không phải số
                  đo cảm biến
                </Text>
                {pump.weather.days?.map((day) => (
                  <Text key={day.date} style={s.body}>
                    {day.date}: cao nhất{" "}
                    {measurement(day.max_temperature_c, " °C")}, khả năng mưa{" "}
                    {measurement(day.rain_probability_pct, "%")}
                  </Text>
                ))}
              </View>
            ) : (
              <Text key={pump.actuator_id} style={s.body}>
                {pump.weather?.reason ||
                  "Chưa có dự báo. Cấu hình tọa độ vườn trên web."}
              </Text>
            ),
          )}
        </>
      )}
      {data && tab === "Máy bơm" && (
        <>
          <Note text={notice} />
          {!data.pumps.actuators.length && (
            <Note text="Chưa có máy bơm. Cấu hình thiết bị và khu vực trên web trước khi điều khiển." />
          )}
          {data.pumps.actuators
            .filter((pump) => pump.actuator_type === "PUMP")
            .map((pump) => (
              <View key={pump.actuator_id} style={s.section}>
                <Text style={s.heading}>{areaName(pump.area_id)}</Text>
                <Text style={s.pumpStatus}>{pumpLabel(pump, now)}</Text>
                <Button
                  title="Dừng bơm / về thủ công"
                  danger
                  disabled={commandBusy || !pump.device_id}
                  onPress={() => void send(pump, false)}
                />
                <Button
                  title={commandBusy ? "Đang gửi lệnh…" : "Bật bơm có thời hạn"}
                  disabled={
                    commandBusy ||
                    !!error ||
                    !pump.device_id ||
                    !pump.auto_rules.hardware_verified ||
                    pump.is_on ||
                    pump.status === "RUNNING" ||
                    pump.status === "PENDING_STOP"
                  }
                  onPress={() => confirmStart(pump)}
                />
                <Text style={s.body}>
                  Chế độ:{" "}
                  {pump.control_mode === "AUTO" ? "Tự động" : "Thủ công"}
                </Text>
                <Text style={s.hint}>
                  Phản hồi phần cứng: {date(pump.reported_at)}
                </Text>
                <View style={s.details}>
                  {[
                    ["Bắt đầu tưới", date(pump.started_at)],
                    ["Dự kiến tự ngắt", date(pump.scheduled_stop_at)],
                    ["Lần tưới gần nhất", date(pump.last_irrigation_at)],
                    [
                      "Lần tưới kế tiếp",
                      pump.next_irrigation_at
                        ? date(pump.next_irrigation_at)
                        : pump.next_irrigation_reason,
                    ],
                  ].map(([label, value]) => (
                    <View key={label} style={s.detail}>
                      <Text style={s.hint}>{label}</Text>
                      <Text style={s.body}>{value}</Text>
                    </View>
                  ))}
                </View>
                {!pump.auto_rules.hardware_verified && (
                  <Note text="Chưa xác nhận hiệu chuẩn và bộ tự ngắt của board. Hoàn tất cấu hình trên web trước khi bật bơm." />
                )}
                <Text style={s.hint}>
                  Lệnh dừng cần mạng để đến thiết bị. Nếu mất mạng, dùng công
                  tắc ngắt vật lý; board có giới hạn thời gian chạy.
                </Text>
                <Text style={s.heading}>Thống kê tưới</Text>
                {pump.daily_statistics?.length ? (
                  pump.daily_statistics.map((day) => (
                    <Text key={day.date} style={s.body}>
                      {day.date} · {day.starts} lần bật ·{" "}
                      {day.confirmed_seconds} giây đã xác nhận
                    </Text>
                  ))
                ) : (
                  <Text style={s.body}>
                    Chưa có lần tưới được phần cứng xác nhận.
                  </Text>
                )}
              </View>
            ))}
          <Text style={s.heading}>Lệnh gần đây</Text>
          {!data.pumps.recent_logs.length && (
            <Text style={s.body}>Chưa có lịch sử điều khiển.</Text>
          )}
          {data.pumps.recent_logs.map((log) => (
            <View key={log.log_id} style={s.log}>
              <Text style={s.label}>
                {log.action === "TURN_ON"
                  ? "Yêu cầu bật"
                  : log.action === "TURN_OFF"
                    ? "Yêu cầu dừng"
                    : log.action}{" "}
                ·{" "}
                {(
                  {
                    PENDING: "Chờ phản hồi",
                    ACK: "Đã xác nhận",
                    ACKED: "Đã xác nhận",
                    CONFIRMED: "Đã xác nhận",
                    FAILED: "Gửi thất bại",
                  } as Record<string, string>
                )[log.ack_status] || log.ack_status}
              </Text>
              <Text style={s.hint}>{date(log.created_at)}</Text>
              <Text style={s.body}>{log.reason}</Text>
            </View>
          ))}
        </>
      )}
    </ScrollView>
  );
}
