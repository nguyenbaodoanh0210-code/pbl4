import * as SecureStore from "expo-secure-store";
import { Platform } from "react-native";
import type { Session } from "./domain";
const key = "pbl4.mobile.session.v1";
export async function saveSession(session: Session | null) {
  if (Platform.OS === "web") {
    // Browser preview is session-only; installed apps use the OS keychain.
    if (session) sessionStorage.setItem(key, JSON.stringify(session));
    else sessionStorage.removeItem(key);
  } else if (session)
    await SecureStore.setItemAsync(key, JSON.stringify(session));
  else await SecureStore.deleteItemAsync(key);
}
export async function loadSession(): Promise<Session | null> {
  const raw =
    Platform.OS === "web"
      ? sessionStorage.getItem(key)
      : await SecureStore.getItemAsync(key);
  if (!raw) return null;
  try {
    const data = JSON.parse(raw);
    return typeof data.base === "string" &&
      typeof data.token === "string" &&
      data.user?.user_id
      ? data
      : null;
  } catch {
    return null;
  }
}
