import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { Slot, router, usePathname } from "expo-router";
import {
  ActivityIndicator,
  BackHandler,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  Text,
  View,
} from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { Api, ApiError } from "./api";
import { normalizeServer, validateRegistration } from "./domain";
import type { Garden, Session, User } from "./domain";
import { loadSession, saveSession } from "./storage";
import { Button, colors, Field, Note, s } from "./ui";
import { GardenPanel } from "./GardenPanel";
import { CameraPanel } from "./CameraPanel";
import { AlertsPanel } from "./AlertsPanel";

function checkedServer(base: string) {
  const server = normalizeServer(base);
  if (Platform.OS === "android" && server.startsWith("http:")) {
    const configured = process.env.EXPO_PUBLIC_API_URL;
    if (
      !configured ||
      new URL(server).hostname !== new URL(configured).hostname
    ) {
      throw new Error(
        "Bản APK này chỉ cho HTTP tới máy chủ nội bộ đã cấu hình khi build. Dùng địa chỉ HTTPS hoặc build lại cho IP mới.",
      );
    }
  }
  return server;
}

export default function AppShell() {
  const [session, setSession] = useState<Session | null>(null);
  const [booting, setBooting] = useState(true);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [base, setBase] = useState(
    process.env.EXPO_PUBLIC_API_URL || "https://pbl4-greenhouse-api.onrender.com",
  );
  const [fullName, setFullName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [checking, setChecking] = useState(false);
  const [connection, setConnection] = useState("");
  useEffect(() => {
    let mounted = true;
    loadSession()
      .then((saved) => {
        if (mounted && saved) {
          setBase(saved.base);
          setSession(saved);
        }
      })
      .catch(() => {
        if (mounted)
          setError("Không đọc được phiên đăng nhập. Hãy đăng nhập lại.");
      })
      .finally(() => {
        if (mounted) setBooting(false);
      });
    return () => {
      mounted = false;
    };
  }, []);
  const logout = useCallback(async (message = "") => {
    setSession(null);
    setPassword("");
    setConfirmPassword("");
    setError(message);
    try {
      await saveSession(null);
    } catch {
      setError(
        "Không xóa được phiên đã lưu. Hãy xóa dữ liệu app trong cài đặt điện thoại.",
      );
    }
  }, []);
  async function login() {
    if (busy || checking) return;
    setBusy(true);
    setError("");
    try {
      const server = checkedServer(base);
      const result = await new Api(server).request<{
        access_token: string;
        user: User;
      }>("/api/auth/login", { email: email.trim(), password }, "POST");
      if (!result.access_token || !result.user?.user_id)
        throw new Error(
          "Phản hồi đăng nhập không hợp lệ. Kiểm tra lại máy chủ.",
        );
      const next = {
        base: server,
        token: result.access_token,
        user: result.user,
      };
      await saveSession(next);
      setSession(next);
      setPassword("");
      setConfirmPassword("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function register() {
    if (busy || checking) return;
    setBusy(true);
    setError("");
    try {
      const server = checkedServer(base);
      const payload = validateRegistration({
        fullName,
        email,
        password,
        confirmPassword,
        phoneNumber,
      });
      const result = await new Api(server).request<{
        access_token: string;
        user: User;
      }>("/api/auth/register", payload, "POST");
      if (!result.access_token || !result.user?.user_id)
        throw new Error(
          "Phản hồi đăng ký không hợp lệ. Kiểm tra lại máy chủ.",
        );
      const next = {
        base: server,
        token: result.access_token,
        user: result.user,
      };
      await saveSession(next);
      setSession(next);
      setPassword("");
      setConfirmPassword("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function checkConnection() {
    if (checking || busy) return;
    setChecking(true);
    setConnection("");
    setError("");
    try {
      const result = await new Api(checkedServer(base)).request<{
        status: string;
      }>("/health");
      if (result.status !== "ok")
        throw new Error("Máy chủ chưa báo sẵn sàng. Kiểm tra API rồi thử lại.");
      setConnection(
        "API đã phản hồi qua mạng. Bạn có thể đăng nhập; kết quả này chưa kiểm tra cảm biến và máy bơm.",
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setChecking(false);
    }
  }
  return (
    <SafeAreaProvider>
      <SafeAreaView style={s.safe}>
        <StatusBar style="dark" />
        {booting ? (
          <View style={s.loading}>
            <ActivityIndicator color={colors.green} />
            <Text style={s.body}>Đang mở ứng dụng…</Text>
          </View>
        ) : session ? (
          <Workspace
            key={session.token + session.base}
            session={session}
            logout={logout}
          />
        ) : (
          <KeyboardAvoidingView
            style={s.flex}
            behavior={Platform.OS === "ios" ? "padding" : undefined}
          >
            <ScrollView
              keyboardShouldPersistTaps="handled"
              contentContainerStyle={s.login}
            >
              <Text style={s.brand}>PBL4 SmartGarden</Text>
              <Text style={s.title}>Khu vườn trong tay bạn.</Text>
              <Text style={s.body}>
                Theo dõi cảm biến và tưới cây từ điện thoại.
              </Text>
              <View style={s.authTabs}>
                {(
                  [
                    ["login", "Đăng nhập"],
                    ["register", "Đăng ký"],
                  ] as const
                ).map(([mode, label]) => (
                  <Pressable
                    key={mode}
                    accessibilityRole="tab"
                    accessibilityState={{ selected: authMode === mode }}
                    onPress={() => {
                      setAuthMode(mode);
                      setError("");
                    }}
                    style={[s.authTab, authMode === mode && s.authTabSelected]}
                  >
                    <Text
                      style={[
                        s.authTabText,
                        authMode === mode && { color: colors.green },
                      ]}
                    >
                      {label}
                    </Text>
                  </Pressable>
                ))}
              </View>
              <View style={s.section}>
                <Field
                  label="Địa chỉ máy chủ API"
                  value={base}
                  onChange={(value) => {
                    setBase(value);
                    setConnection("");
                  }}
                />
                <Text style={s.hint}>
                  Mặc định dùng máy chủ HTTPS của SmartGarden. Nếu chạy nội bộ,
                  nhập IP LAN máy tính cùng Wi-Fi.
                </Text>
                <Button
                  title={checking ? "Đang kiểm tra…" : "Kiểm tra kết nối"}
                  secondary
                  onPress={checkConnection}
                  disabled={checking || busy}
                />
                <Note text={connection} />
                {authMode === "register" && (
                  <Field
                    label="Họ và tên"
                    value={fullName}
                    onChange={setFullName}
                  />
                )}
                <Field label="Email" value={email} onChange={setEmail} />
                {authMode === "register" && (
                  <Field
                    label="Số điện thoại (tùy chọn)"
                    value={phoneNumber}
                    onChange={setPhoneNumber}
                  />
                )}
                <Field
                  label={
                    authMode === "register"
                      ? "Mật khẩu (tối thiểu 12 ký tự)"
                      : "Mật khẩu"
                  }
                  value={password}
                  onChange={setPassword}
                  password
                />
                {authMode === "register" && (
                  <Field
                    label="Xác nhận mật khẩu"
                    value={confirmPassword}
                    onChange={setConfirmPassword}
                    password
                  />
                )}
                <Note text={error} error />
                {authMode === "register" ? (
                  <Button
                    title={busy ? "Đang tạo tài khoản…" : "Tạo tài khoản"}
                    onPress={register}
                    disabled={
                      busy ||
                      checking ||
                      !fullName.trim() ||
                      !email.trim() ||
                      !password ||
                      !confirmPassword
                    }
                  />
                ) : (
                  <Button
                    title={busy ? "Đang đăng nhập…" : "Đăng nhập"}
                    onPress={login}
                    disabled={busy || checking || !email.trim() || !password}
                  />
                )}
              </View>
              <Text style={[s.hint, { marginTop: 24 }]}>
                Tài khoản dùng chung giữa ứng dụng di động và web SmartGarden.
              </Text>
            </ScrollView>
          </KeyboardAvoidingView>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

type WorkspaceState = {
  api: Api;
  session: Session;
  gardens: Garden[];
  gardenId: string;
  error: string;
  busy: boolean;
  reload: () => void;
  logout: (message?: string) => Promise<void>;
};
const WorkspaceContext = createContext<WorkspaceState | null>(null);
function useWorkspace() {
  const value = useContext(WorkspaceContext);
  if (!value) throw new Error("Workspace chưa sẵn sàng.");
  return value;
}

function Workspace({
  session,
  logout,
}: {
  session: Session;
  logout: (message?: string) => Promise<void>;
}) {
  const api = useMemo(() => new Api(session.base, session.token), [session]);
  const [gardens, setGardens] = useState<Garden[]>([]);
  const [gardenId, setGardenId] = useState("");
  const pathname = usePathname();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const subscription = BackHandler.addEventListener(
      "hardwareBackPress",
      () => {
        if (pathname === "/") return false;
        router.replace("/");
        return true;
      },
    );
    return () => subscription.remove();
  }, [pathname]);
  useEffect(() => {
    let alive = true;
    Promise.all([
      api.request<User>("/api/auth/me"),
      api.list<Garden>("/api/greenhouses"),
    ])
      .then(([, rows]) => {
        if (!alive) return;
        setGardens(rows);
        setGardenId((previous) =>
          rows.some((row) => row.greenhouse_id === previous)
            ? previous
            : rows[0]?.greenhouse_id || "",
        );
      })
      .catch((e) => {
        if (!alive) return;
        if (e instanceof ApiError && e.status === 401)
          void logout("Phiên đã hết hạn. Hãy đăng nhập lại.");
        else setError(e.message);
      })
      .finally(() => {
        if (alive) setBusy(false);
      });
    return () => {
      alive = false;
    };
  }, [api, retry, logout]);
  const state = {
    api,
    session,
    gardens,
    gardenId,
    error,
    busy,
    reload: () => {
      setBusy(true);
      setError("");
      setRetry((value) => value + 1);
    },
    logout,
  };
  const tabs = [
    { name: "Vườn", href: "/" },
    { name: "Máy bơm", href: "/pump" },
    { name: "Camera AI", href: "/camera" },
    { name: "Cảnh báo", href: "/alerts" },
    { name: "Kết nối", href: "/connection" },
  ] as const;
  return (
    <WorkspaceContext.Provider value={state}>
      <View style={s.flex}>
        <View style={s.header}>
          <Text style={s.brand}>PBL4 SmartGarden</Text>
          <Text style={s.hint}>{session.user.full_name}</Text>
        </View>
        {pathname !== "/connection" &&
          !busy &&
          !error &&
          gardens.length > 0 && (
            <ScrollView
              horizontal
              style={s.gardenBar}
              contentContainerStyle={s.choices}
              showsHorizontalScrollIndicator={false}
            >
              {gardens.map((g) => (
                <Pressable
                  key={g.greenhouse_id}
                  accessibilityRole="button"
                  accessibilityState={{
                    selected: gardenId === g.greenhouse_id,
                  }}
                  onPress={() => setGardenId(g.greenhouse_id)}
                  style={[
                    s.choice,
                    gardenId === g.greenhouse_id && s.choiceSelected,
                  ]}
                >
                  <Text style={s.choiceText}>{g.name}</Text>
                </Pressable>
              ))}
            </ScrollView>
          )}
        <Slot />
        <View style={s.tabs}>
          {tabs.map(({ name, href }) => (
            <Pressable
              key={name}
              accessibilityRole="tab"
              accessibilityState={{ selected: pathname === href }}
              onPress={() => router.replace(href)}
              style={[s.tab, pathname === href && s.tabSelected]}
            >
              <Text
                style={[
                  s.tabText,
                  pathname === href && { color: colors.green },
                ]}
              >
                {name}
              </Text>
            </Pressable>
          ))}
        </View>
      </View>
    </WorkspaceContext.Provider>
  );
}

export function GardenScreen({ pump = false }: { pump?: boolean }) {
  const { api, gardens, gardenId, busy, error, reload, logout } =
    useWorkspace();
  const expired = useCallback(() => {
    void logout("Phiên đã hết hạn. Hãy đăng nhập lại.");
  }, [logout]);
  if (busy)
    return (
      <View style={s.loading}>
        <ActivityIndicator color={colors.green} />
        <Text style={s.body}>Đang tải vườn của bạn…</Text>
      </View>
    );
  if (error)
    return (
      <View style={s.content}>
        <Note text={error} error />
        <Button title="Thử tải lại" onPress={reload} />
      </View>
    );
  const garden = gardens.find((g) => g.greenhouse_id === gardenId);
  if (!garden)
    return (
      <View style={s.content}>
        <Text style={s.title}>Chưa có vườn</Text>
        <Text style={s.body}>
          Tạo vườn trên web SmartGarden bằng tài khoản này, sau đó tải lại.
        </Text>
        <Button title="Tải lại" onPress={reload} />
      </View>
    );
  return (
    <GardenPanel
      key={gardenId}
      api={api}
      garden={garden}
      tab={pump ? "Máy bơm" : "Vườn"}
      expired={expired}
    />
  );
}

export function CameraScreen() {
  const { api, gardens, gardenId, busy, error, reload, logout } =
    useWorkspace();
  const expired = useCallback(() => {
    void logout("Phiên đã hết hạn. Hãy đăng nhập lại.");
  }, [logout]);
  if (busy)
    return (
      <View style={s.loading}>
        <ActivityIndicator color={colors.green} />
        <Text style={s.body}>Đang tải vườn của bạn…</Text>
      </View>
    );
  if (error)
    return (
      <View style={s.content}>
        <Note text={error} error />
        <Button title="Thử tải lại" onPress={reload} />
      </View>
    );
  const garden = gardens.find((g) => g.greenhouse_id === gardenId);
  if (!garden)
    return (
      <View style={s.content}>
        <Text style={s.title}>Chưa có vườn</Text>
        <Text style={s.body}>
          Tạo vườn trên web SmartGarden bằng tài khoản này, sau đó tải lại.
        </Text>
        <Button title="Tải lại" onPress={reload} />
      </View>
    );
  return <CameraPanel key={gardenId} api={api} garden={garden} expired={expired} />;
}

export function AlertsScreen() {
  const { api, gardens, gardenId, busy, error, reload, logout } =
    useWorkspace();
  const expired = useCallback(() => {
    void logout("Phiên đã hết hạn. Hãy đăng nhập lại.");
  }, [logout]);
  if (busy)
    return (
      <View style={s.loading}>
        <ActivityIndicator color={colors.green} />
        <Text style={s.body}>Đang tải vườn của bạn…</Text>
      </View>
    );
  if (error)
    return (
      <View style={s.content}>
        <Note text={error} error />
        <Button title="Thử tải lại" onPress={reload} />
      </View>
    );
  const garden = gardens.find((g) => g.greenhouse_id === gardenId);
  if (!garden)
    return (
      <View style={s.content}>
        <Text style={s.title}>Chưa có vườn</Text>
        <Text style={s.body}>
          Tạo vườn trên web SmartGarden bằng tài khoản này, sau đó tải lại.
        </Text>
        <Button title="Tải lại" onPress={reload} />
      </View>
    );
  return <AlertsPanel key={gardenId} api={api} garden={garden} expired={expired} />;
}

export function ConnectionScreen() {
  const { session, reload, logout } = useWorkspace();
  return (
    <ScrollView contentContainerStyle={s.content}>
      <Text style={s.title}>Kết nối của bạn</Text>
      <Text style={s.label}>Máy chủ API</Text>
      <Text selectable style={s.body}>
        {session.base}
      </Text>
      <Text style={s.label}>Tài khoản</Text>
      <Text style={s.body}>{session.user.email}</Text>
      <Text style={s.body}>
        App tự tải số đo mỗi 5 giây khi đang mở. Không cần dây USB nếu điện
        thoại truy cập được API qua Wi-Fi.
      </Text>
      <Note text="API và dịch vụ nhận dữ liệu phần cứng phải đang chạy. Việc đăng nhập thành công không xác nhận máy bơm đã kết nối." />
      <Button
        title="Tải lại danh sách vườn"
        secondary
        onPress={() => {
          reload();
          router.replace("/");
        }}
      />
      <Button
        title="Đăng xuất / đổi máy chủ"
        secondary
        onPress={() => void logout()}
      />
    </ScrollView>
  );
}
