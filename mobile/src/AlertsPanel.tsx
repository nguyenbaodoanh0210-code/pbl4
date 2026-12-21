import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Pressable,
  RefreshControl,
  ScrollView,
  Text,
  View,
} from "react-native";
import { Api, ApiError } from "./api";
import { RequestScope, severityLabel } from "./domain";
import type {
  Area,
  Device,
  Garden,
  NotificationItem,
  RecommendationItem,
} from "./domain";
import { Button, colors, date, Note, s } from "./ui";

export function AlertsPanel({
  api,
  garden,
  expired,
}: {
  api: Api;
  garden: Garden;
  expired: () => void;
}) {
  const [section, setSection] = useState<"recs" | "notifs">("recs");
  const [recs, setRecs] = useState<RecommendationItem[]>([]);
  const [notifs, setNotifs] = useState<NotificationItem[]>([]);
  const [areas, setAreas] = useState<Area[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const alive = useRef(true);
  const scope = useRef(new RequestScope());

  const refresh = useCallback(async () => {
    if (!alive.current) return;
    const generation = scope.current.next();
    try {
      const path = `/api/greenhouses/${encodeURIComponent(garden.greenhouse_id)}`;
      const [allDevices, areaRows, recRows, notifRows] = await Promise.all([
        api.list<Device>("/api/devices"),
        api.request<Area[]>(path + "/areas"),
        api.request<RecommendationItem[]>("/api/recommendations?limit=50"),
        api.request<NotificationItem[]>(
          `/api/notifications?greenhouse_id=${encodeURIComponent(garden.greenhouse_id)}&limit=50`,
        ),
      ]);
      if (!alive.current || !scope.current.current(generation)) return;
      const gardenDeviceIds = new Set(
        allDevices
          .filter((d) => d.greenhouse_id === garden.greenhouse_id)
          .map((d) => d.device_id),
      );
      const gardenAreaIds = new Set(areaRows.map((a) => a.area_id));
      const filteredRecs = (Array.isArray(recRows) ? recRows : []).filter(
        (r) =>
          (r.device_id && gardenDeviceIds.has(r.device_id)) ||
          (r.area_id && gardenAreaIds.has(r.area_id)) ||
          (!r.device_id && !r.area_id),
      );
      setAreas(areaRows);
      setRecs(filteredRecs);
      setNotifs(Array.isArray(notifRows) ? notifRows : []);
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
    };
  }, [refresh]);

  const areaName = (id?: string | null) =>
    id ? areas.find((a) => a.area_id === id)?.name || id : "Toàn vườn";

  async function applyRec(rec: RecommendationItem) {
    if (busyId) return;
    setBusyId(rec.rec_id);
    setError("");
    try {
      await api.request(
        `/api/recommendations/${encodeURIComponent(rec.rec_id)}/apply`,
        undefined,
        "PUT",
      );
      if (!alive.current) return;
      setRecs((prev) =>
        prev.map((row) =>
          row.rec_id === rec.rec_id ? { ...row, status: "APPLIED" } : row,
        ),
      );
      setNotice("Đã đánh dấu khuyến nghị là đã áp dụng.");
    } catch (e) {
      if (!alive.current) return;
      if (e instanceof ApiError && e.status === 401) expired();
      else setError((e as Error).message);
    } finally {
      if (alive.current) setBusyId("");
    }
  }

  async function markRead(item: NotificationItem) {
    if (busyId) return;
    setBusyId(item.notification_id);
    setError("");
    try {
      await api.request(
        `/api/notifications/${encodeURIComponent(item.notification_id)}/read`,
        undefined,
        "PATCH",
      );
      if (!alive.current) return;
      setNotifs((prev) =>
        prev.map((row) =>
          row.notification_id === item.notification_id
            ? { ...row, status: "READ" }
            : row,
        ),
      );
    } catch (e) {
      if (!alive.current) return;
      if (e instanceof ApiError && e.status === 401) expired();
      else setError((e as Error).message);
    } finally {
      if (alive.current) setBusyId("");
    }
  }

  const unreadCount = notifs.filter((n) => n.status === "UNREAD").length;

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
      <Text style={s.title}>Khuyến nghị & Cảnh báo</Text>
      <Text style={s.hint}>Kéo xuống để cập nhật mới nhất cho {garden.name}</Text>

      <View style={s.authTabs}>
        <Pressable
          accessibilityRole="tab"
          accessibilityState={{ selected: section === "recs" }}
          onPress={() => setSection("recs")}
          style={[s.authTab, section === "recs" && s.authTabSelected]}
        >
          <Text
            style={[
              s.authTabText,
              section === "recs" && { color: colors.green },
            ]}
          >
            Khuyến nghị ({recs.length})
          </Text>
        </Pressable>
        <Pressable
          accessibilityRole="tab"
          accessibilityState={{ selected: section === "notifs" }}
          onPress={() => setSection("notifs")}
          style={[s.authTab, section === "notifs" && s.authTabSelected]}
        >
          <Text
            style={[
              s.authTabText,
              section === "notifs" && { color: colors.green },
            ]}
          >
            Thông báo ({unreadCount > 0 ? `${unreadCount} mới` : notifs.length})
          </Text>
        </Pressable>
      </View>

      <Note text={error} error />
      <Note text={notice} />

      {section === "recs" && (
        <>
          {!recs.length && !loading && (
            <Note text="Chưa có khuyến nghị chăm sóc nào cho khu vườn này." />
          )}
          {recs.map((rec) => {
            const applied = rec.status === "APPLIED";
            return (
              <View key={rec.rec_id} style={s.card}>
                <View style={s.badgeRow}>
                  <View style={[s.badge, !applied && s.badgeWarn]}>
                    <Text style={[s.badgeText, !applied && s.badgeTextWarn]}>
                      {applied
                        ? "Đã áp dụng"
                        : rec.status === "IGNORED"
                          ? "Đã bỏ qua"
                          : "Chờ xử lý"}
                    </Text>
                  </View>
                  <Text style={s.hint}>{areaName(rec.area_id)}</Text>
                </View>
                <Text style={s.label}>{rec.condition_diagnosis}</Text>
                <Text style={s.body}>{rec.fertilizer_action}</Text>
                {!!rec.action_note && (
                  <Text style={s.hint}>{rec.action_note}</Text>
                )}
                <Text style={s.hint}>{date(rec.created_at)}</Text>
                {!applied && (
                  <Button
                    title={
                      busyId === rec.rec_id
                        ? "Đang cập nhật…"
                        : "Đánh dấu đã áp dụng"
                    }
                    secondary
                    disabled={!!busyId}
                    onPress={() => void applyRec(rec)}
                  />
                )}
              </View>
            );
          })}
        </>
      )}

      {section === "notifs" && (
        <>
          {!notifs.length && !loading && (
            <Note text="Chưa có thông báo cảnh báo nào cho khu vườn này." />
          )}
          {notifs.map((item) => {
            const sev = (item.severity || "INFO").toUpperCase();
            const isCritical = sev === "CRITICAL";
            const isWarning = sev === "WARNING";
            const unread = item.status === "UNREAD";
            return (
              <View
                key={item.notification_id}
                style={[s.card, unread && { borderColor: colors.green }]}
              >
                <View style={s.badgeRow}>
                  <View
                    style={[
                      s.badge,
                      isCritical
                        ? s.badgeDanger
                        : isWarning
                          ? s.badgeWarn
                          : null,
                    ]}
                  >
                    <Text
                      style={[
                        s.badgeText,
                        isCritical
                          ? s.badgeTextDanger
                          : isWarning
                            ? s.badgeTextWarn
                            : null,
                      ]}
                    >
                      {severityLabel(item.severity)}
                    </Text>
                  </View>
                  <Text style={s.hint}>
                    {unread ? "Chưa đọc" : "Đã đọc"} · {areaName(item.area_id)}
                  </Text>
                </View>
                <Text style={s.label}>{item.title}</Text>
                <Text style={s.body}>{item.message}</Text>
                <Text style={s.hint}>{date(item.created_at)}</Text>
                {unread && (
                  <Button
                    title={
                      busyId === item.notification_id
                        ? "Đang cập nhật…"
                        : "Đánh dấu đã đọc"
                    }
                    secondary
                    disabled={!!busyId}
                    onPress={() => void markRead(item)}
                  />
                )}
              </View>
            );
          })}
        </>
      )}
    </ScrollView>
  );
}
