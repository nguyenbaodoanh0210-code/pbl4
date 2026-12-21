import React from "react";
import { Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { timestamp } from "./domain";
export const colors = {
  ink: "#25372f",
  muted: "#56675c",
  green: "#216b4b",
  light: "#e8f1e8",
  bg: "#f7f8f1",
  line: "#d6ded4",
  red: "#a12f2b",
};
export function Button({
  title,
  onPress,
  disabled = false,
  danger = false,
  secondary = false,
}: {
  title: string;
  onPress: () => void;
  disabled?: boolean;
  danger?: boolean;
  secondary?: boolean;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled }}
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [
        s.button,
        secondary && s.secondary,
        danger && s.danger,
        (pressed || disabled) && { opacity: disabled ? 0.45 : 0.75 },
      ]}
    >
      <Text style={[s.buttonText, secondary && { color: colors.green }]}>
        {title}
      </Text>
    </Pressable>
  );
}
export function Note({
  text,
  error = false,
}: {
  text: string;
  error?: boolean;
}) {
  return text ? (
    <Text
      accessibilityRole={error ? "alert" : undefined}
      accessibilityLiveRegion="polite"
      style={[s.note, error && s.error]}
    >
      {text}
    </Text>
  ) : null;
}
export function Field({
  label,
  value,
  onChange,
  password = false,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  password?: boolean;
}) {
  return (
    <View style={s.field}>
      <Text style={s.label}>{label}</Text>
      <TextInput
        accessibilityLabel={label}
        style={s.input}
        value={value}
        onChangeText={onChange}
        secureTextEntry={password}
        autoCapitalize={label.includes("Họ") ? "words" : "none"}
        autoCorrect={false}
        keyboardType={
          password
            ? "default"
            : label.includes("Email")
              ? "email-address"
              : label.includes("điện thoại")
                ? "phone-pad"
                : label.includes("API")
                  ? "url"
                  : "default"
        }
        placeholderTextColor={colors.muted}
      />
    </View>
  );
}
export function date(value?: string | null) {
  const millis = timestamp(value);
  return Number.isFinite(millis)
    ? new Date(millis).toLocaleString("vi-VN")
    : "Chưa có";
}
export const s = StyleSheet.create({
  flex: { flex: 1 },
  safe: { flex: 1, backgroundColor: colors.bg },
  loading: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    gap: 16,
    padding: 24,
  },
  login: {
    flexGrow: 1,
    padding: 24,
    paddingTop: 40,
    width: "100%",
    maxWidth: 620,
    alignSelf: "center",
  },
  content: {
    padding: 20,
    paddingBottom: 40,
    gap: 12,
    width: "100%",
    maxWidth: 720,
    alignSelf: "center",
  },
  brand: { fontSize: 20, fontWeight: "700", color: colors.green },
  title: {
    fontSize: 30,
    fontWeight: "700",
    color: colors.ink,
    marginTop: 12,
    marginBottom: 6,
  },
  heading: {
    fontSize: 21,
    fontWeight: "600",
    color: colors.ink,
    marginTop: 12,
    marginBottom: 6,
  },
  body: { fontSize: 16, lineHeight: 24, color: colors.ink },
  hint: { fontSize: 14, lineHeight: 21, color: colors.muted },
  section: {
    borderTopWidth: 1,
    borderColor: colors.line,
    marginTop: 20,
    paddingTop: 16,
    gap: 12,
  },
  field: { gap: 8, marginTop: 12 },
  label: { color: colors.ink, fontSize: 16, fontWeight: "600" },
  input: {
    borderWidth: 1,
    borderColor: "#8c9c8e",
    borderRadius: 10,
    minHeight: 52,
    padding: 14,
    backgroundColor: "#fff",
    color: colors.ink,
    fontSize: 16,
  },
  button: {
    backgroundColor: colors.green,
    borderRadius: 10,
    padding: 16,
    minHeight: 52,
    alignItems: "center",
    justifyContent: "center",
    marginTop: 4,
  },
  buttonText: {
    fontSize: 16,
    fontWeight: "600",
    color: "#fff",
    textAlign: "center",
  },
  secondary: { backgroundColor: colors.light },
  danger: { backgroundColor: colors.red },
  note: {
    backgroundColor: "#edf2e9",
    padding: 14,
    borderRadius: 10,
    color: colors.ink,
    fontSize: 15,
    lineHeight: 23,
  },
  error: { backgroundColor: "#fff0ee", color: "#912e29" },
  header: {
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderColor: colors.line,
  },
  gardenBar: { flexGrow: 0, flexShrink: 0, height: 72 },
  choices: { paddingHorizontal: 16, paddingVertical: 10, gap: 8 },
  choice: {
    paddingHorizontal: 16,
    paddingVertical: 14,
    borderRadius: 24,
    borderWidth: 1,
    borderColor: colors.line,
    minHeight: 48,
    justifyContent: "center",
  },
  choiceSelected: { backgroundColor: colors.light, borderColor: colors.green },
  choiceText: { color: colors.green, fontSize: 15, fontWeight: "600" },
  tabs: {
    flexDirection: "row",
    paddingVertical: 6,
    paddingHorizontal: 4,
    borderTopWidth: 1,
    borderColor: colors.line,
    backgroundColor: "#fff",
    gap: 2,
  },
  authTabs: {
    flexDirection: "row",
    gap: 8,
    marginTop: 16,
    marginBottom: 4,
  },
  authTab: {
    flex: 1,
    minHeight: 46,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: colors.line,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "#fff",
  },
  authTabSelected: {
    backgroundColor: colors.light,
    borderColor: colors.green,
  },
  authTabText: { color: colors.muted, fontSize: 15, fontWeight: "600" },
  tab: {
    flex: 1,
    minHeight: 48,
    paddingHorizontal: 2,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 10,
  },
  tabSelected: { backgroundColor: colors.light },
  tabText: {
    color: colors.muted,
    fontSize: 12,
    fontWeight: "600",
    textAlign: "center",
  },
  measureGrid: { flexDirection: "row", flexWrap: "wrap" },
  measure: { width: "50%", paddingVertical: 14, paddingRight: 12 },
  measureText: {
    fontSize: 28,
    fontWeight: "600",
    color: colors.ink,
    marginTop: 4,
    fontVariant: ["tabular-nums"],
  },
  pumpStatus: { fontSize: 24, fontWeight: "700", color: colors.green },
  details: { gap: 12 },
  detail: { gap: 2 },
  log: {
    borderBottomWidth: 1,
    borderColor: colors.line,
    paddingVertical: 12,
    gap: 4,
  },
  card: {
    backgroundColor: "#fff",
    borderWidth: 1,
    borderColor: colors.line,
    borderRadius: 12,
    padding: 14,
    gap: 8,
  },
  badgeRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    alignItems: "center",
    gap: 8,
  },
  badge: {
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
    backgroundColor: colors.light,
  },
  badgeWarn: { backgroundColor: "#fff4e5" },
  badgeDanger: { backgroundColor: "#fff0ee" },
  badgeText: { fontSize: 13, fontWeight: "600", color: colors.green },
  badgeTextWarn: { color: "#9a5b13" },
  badgeTextDanger: { color: colors.red },
  photo: {
    width: "100%",
    height: 220,
    borderRadius: 10,
    backgroundColor: "#e6ece4",
  },
  rowButtons: { flexDirection: "row", gap: 8 },
  half: { flex: 1 },
  historyRow: {
    borderTopWidth: 1,
    borderColor: colors.line,
    paddingTop: 8,
    marginTop: 4,
    gap: 2,
  },
});
