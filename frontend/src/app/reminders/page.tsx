"use client";

import { useEffect, useState } from "react";
import {
  BellRing,
  CheckCircle2,
  Clock,
  Eye,
  KeyRound,
  Mail,
  Save,
  Send,
  Smartphone,
  Volume2,
  XCircle,
} from "lucide-react";
import { apiFetch } from "@/lib/api";

interface ReminderSettings {
  enabled: boolean;
  recipient_email: string;
  smtp_host: string;
  smtp_port: number;
  smtp_user: string;
  has_password: boolean;
  smtp_password_masked: string;
  public_app_url: string;
  start_date: string;
  morning_time: string;
  morning_enabled: boolean;
  noon_time: string;
  noon_enabled: boolean;
  afternoon_time: string;
  afternoon_enabled: boolean;
  evening_time: string;
  evening_enabled: boolean;
  attach_audio: boolean;
  study_day: number;
  vn_time: string;
  vn_date: string;
}

interface ReminderLog {
  id: string;
  sent_date: string;
  slot: string;
  study_day: number;
  focus_type: string;
  recipient_email: string;
  subject: string;
  status: string;
  error_message: string;
  audio_attached: number;
  created_at: string;
}

interface PreviewRes {
  slot: string;
  study_day: number;
  focus_type: string;
  subject: string;
  html: string;
  has_audio_attachment: boolean;
}

const SLOTS = [
  { key: "morning", label: "07:00 Sáng · Giao tiếp Cuộc sống/IT" },
  { key: "noon", label: "12:00 Trưa · Nói Phản Xạ & Shadowing" },
  { key: "afternoon", label: "15:00 Chiều · Chuyên biệt Ôn TOEIC" },
  { key: "evening", label: "22:00 Tối · Chốt Phản Xạ Trước Ngủ" },
] as const;

export default function RemindersPage() {
  const [settings, setSettings] = useState<ReminderSettings | null>(null);
  const [logs, setLogs] = useState<ReminderLog[]>([]);
  const [passwordInput, setPasswordInput] = useState("");
  const [saving, setSaving] = useState(false);
  const [sending, setSending] = useState(false);
  const [banner, setBanner] = useState<{ ok: boolean; text: string } | null>(null);

  const [previewSlot, setPreviewSlot] = useState<string>("morning");
  const [previewDay, setPreviewDay] = useState<number>(1);
  const [preview, setPreview] = useState<PreviewRes | null>(null);

  const loadSettings = () => {
    apiFetch<{ settings: ReminderSettings; logs: ReminderLog[] }>("/api/reminders/settings")
      .then((res) => {
        setSettings(res.settings);
        setLogs(res.logs);
        setPreviewDay(res.settings.study_day || 1);
      })
      .catch(() => {});
  };

  useEffect(() => {
    loadSettings();
  }, []);

  useEffect(() => {
    apiFetch<PreviewRes>(`/api/reminders/preview?slot=${previewSlot}&day=${previewDay}`)
      .then(setPreview)
      .catch(() => {});
  }, [previewSlot, previewDay]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;
    setSaving(true);
    setBanner(null);
    try {
      const res = await apiFetch<{ settings: ReminderSettings }>("/api/reminders/settings", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          enabled: settings.enabled,
          recipient_email: settings.recipient_email,
          smtp_host: settings.smtp_host,
          smtp_port: Number(settings.smtp_port) || 587,
          smtp_user: settings.smtp_user,
          smtp_password: passwordInput.trim(),
          public_app_url: settings.public_app_url,
          start_date: settings.start_date,
          morning_time: settings.morning_time,
          morning_enabled: settings.morning_enabled,
          noon_time: settings.noon_time,
          noon_enabled: settings.noon_enabled,
          afternoon_time: settings.afternoon_time,
          afternoon_enabled: settings.afternoon_enabled,
          evening_time: settings.evening_time,
          evening_enabled: settings.evening_enabled,
          attach_audio: settings.attach_audio,
        }),
      });
      setSettings(res.settings);
      setPasswordInput("");
      setBanner({ ok: true, text: "Đã lưu cấu hình SMTP & Lịch nhắc 4 khung giờ!" });
    } catch (err) {
      setBanner({ ok: false, text: err instanceof Error ? err.message : "Lỗi lưu cấu hình" });
    } finally {
      setSaving(false);
    }
  };

  const handleSendTest = async () => {
    if (!settings) return;
    setSending(true);
    setBanner(null);
    try {
      // Lưu nhanh các thay đổi hiện tại trước khi gửi test
      await apiFetch("/api/reminders/settings", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          enabled: settings.enabled,
          recipient_email: settings.recipient_email,
          smtp_host: settings.smtp_host,
          smtp_port: Number(settings.smtp_port) || 587,
          smtp_user: settings.smtp_user,
          smtp_password: passwordInput.trim(),
          public_app_url: settings.public_app_url,
          start_date: settings.start_date,
          morning_time: settings.morning_time,
          morning_enabled: settings.morning_enabled,
          noon_time: settings.noon_time,
          noon_enabled: settings.noon_enabled,
          afternoon_time: settings.afternoon_time,
          afternoon_enabled: settings.afternoon_enabled,
          evening_time: settings.evening_time,
          evening_enabled: settings.evening_enabled,
          attach_audio: settings.attach_audio,
        }),
      });
      setPasswordInput("");

      const res = await apiFetch<{ ok: boolean; status: string; error?: string; subject?: string }>(
        "/api/reminders/send-test",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            slot: previewSlot,
            day: previewDay,
            to_email: settings.recipient_email,
          }),
        }
      );
      if (res.ok) {
        setBanner({ ok: true, text: `Đã gửi thành công email: ${res.subject}` });
      } else {
        setBanner({ ok: false, text: res.error || "Chưa gửi được email" });
      }
      loadSettings();
    } catch (err) {
      setBanner({ ok: false, text: err instanceof Error ? err.message : "Lỗi gửi email thử" });
    } finally {
      setSending(false);
    }
  };

  if (!settings) {
    return (
      <div className="py-12 text-center text-sm font-bold text-muted-foreground">
        Đang tải cấu hình nhắc học qua Email...
      </div>
    );
  }

  return (
    <div className="space-y-6 pb-10">
      <section className="rounded-3xl border border-border bg-card p-6 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="h-12 w-12 rounded-2xl bg-primary/15 text-primary flex items-center justify-center shrink-0">
            <Mail className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Nhắc Học Tự Động Qua Email</h1>
            <p className="text-xs font-semibold text-muted-foreground">
              Giờ VN: {settings.vn_time} ({settings.vn_date}) · Chu kỳ Ngày {settings.study_day}/120
            </p>
          </div>
        </div>
        <label className="flex items-center gap-2.5 px-4 py-2.5 rounded-2xl border border-border bg-secondary/50 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={settings.enabled}
            onChange={(e) => setSettings({ ...settings, enabled: e.target.checked })}
            className="h-5 w-5 accent-primary"
          />
          <span className="text-sm font-extrabold">
            {settings.enabled ? "Đang BẬT gửi tự động" : "Đang TẮT tự động"}
          </span>
        </label>
      </section>

      {banner && (
        <div
          className={`rounded-2xl border p-4 text-sm font-bold flex items-center gap-2.5 ${
            banner.ok
              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
              : "border-red-500/30 bg-red-500/10 text-red-700 dark:text-red-300"
          }`}
        >
          {banner.ok ? <CheckCircle2 className="h-5 w-5 shrink-0" /> : <XCircle className="h-5 w-5 shrink-0" />}
          <span>{banner.text}</span>
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Cột trái: Cấu hình SMTP & 4 khung giờ */}
        <form onSubmit={handleSave} className="xl:col-span-7 space-y-5">
          <div className="rounded-3xl border border-border bg-card p-6 space-y-4">
            <div className="flex items-center gap-2 font-black text-base">
              <KeyRound className="h-5 w-5 text-primary" />
              Kết nối Gmail SMTP (App Password 16 ký tự)
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <label className="space-y-1 text-xs font-bold">
                <span>Email nhận bài học</span>
                <input
                  type="email"
                  value={settings.recipient_email}
                  onChange={(e) => setSettings({ ...settings, recipient_email: e.target.value })}
                  placeholder="tenban@gmail.com"
                  className="w-full h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                />
              </label>

              <label className="space-y-1 text-xs font-bold">
                <span>Gmail gửi (SMTP User)</span>
                <input
                  type="email"
                  value={settings.smtp_user}
                  onChange={(e) => setSettings({ ...settings, smtp_user: e.target.value })}
                  placeholder="tenban@gmail.com"
                  className="w-full h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                />
              </label>

              <label className="space-y-1 text-xs font-bold">
                <span>
                  Gmail App Password{" "}
                  {settings.has_password ? `(đã lưu ${settings.smtp_password_masked})` : "(chưa lưu)"}
                </span>
                <input
                  type="password"
                  value={passwordInput}
                  onChange={(e) => setPasswordInput(e.target.value)}
                  placeholder={settings.has_password ? "Để trống nếu giữ nguyên" : "xxxx xxxx xxxx xxxx"}
                  className="w-full h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                />
              </label>

              <label className="space-y-1 text-xs font-bold">
                <span>Ngày bắt đầu chu kỳ 120 ngày</span>
                <input
                  type="date"
                  value={settings.start_date}
                  onChange={(e) => setSettings({ ...settings, start_date: e.target.value })}
                  className="w-full h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                />
              </label>

              <label className="space-y-1 text-xs font-bold min-w-0">
                <span>SMTP Host / Port</span>
                <div className="flex gap-2 min-w-0">
                  <input
                    value={settings.smtp_host}
                    onChange={(e) => setSettings({ ...settings, smtp_host: e.target.value })}
                    className="min-w-0 flex-1 h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                  />
                  <input
                    type="number"
                    value={settings.smtp_port}
                    onChange={(e) => setSettings({ ...settings, smtp_port: Number(e.target.value) })}
                    className="w-20 shrink-0 h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                  />
                </div>
              </label>

              <label className="space-y-1 text-xs font-bold min-w-0">
                <span>Link Web mở trên điện thoại</span>
                <input
                  value={settings.public_app_url}
                  onChange={(e) => setSettings({ ...settings, public_app_url: e.target.value })}
                  placeholder="http://192.168.1.2:3020"
                  className="w-full h-11 rounded-xl border border-border bg-background px-3 text-sm font-medium"
                />
              </label>
            </div>

            <label className="flex items-center gap-2.5 text-sm font-bold pt-1 cursor-pointer">
              <input
                type="checkbox"
                checked={settings.attach_audio}
                onChange={(e) => setSettings({ ...settings, attach_audio: e.target.checked })}
                className="h-4 w-4 accent-primary"
              />
              <Volume2 className="h-4 w-4 text-emerald-600" />
              Đính kèm file MP3 luyện nghe mỗi ngày trực tiếp vào Email
            </label>
          </div>

          <div className="rounded-3xl border border-border bg-card p-6 space-y-4">
            <div className="flex items-center gap-2 font-black text-base">
              <Clock className="h-5 w-5 text-emerald-600" />
              4 Khung Giờ Nhắc Học Khoa Học (Giờ Việt Nam)
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div className="rounded-2xl border border-border p-3.5 flex items-center justify-between gap-2">
                <label className="flex items-center gap-2 text-xs font-extrabold cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.morning_enabled}
                    onChange={(e) => setSettings({ ...settings, morning_enabled: e.target.checked })}
                    className="h-4 w-4 accent-primary"
                  />
                  🌅 Sáng (Giao tiếp Cuộc sống/IT + Mẫu câu)
                </label>
                <input
                  type="time"
                  value={settings.morning_time}
                  onChange={(e) => setSettings({ ...settings, morning_time: e.target.value })}
                  className="h-9 rounded-lg border border-border bg-background px-2 text-xs font-bold"
                />
              </div>

              <div className="rounded-2xl border border-border p-3.5 flex items-center justify-between gap-2">
                <label className="flex items-center gap-2 text-xs font-extrabold cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.noon_enabled}
                    onChange={(e) => setSettings({ ...settings, noon_enabled: e.target.checked })}
                    className="h-4 w-4 accent-primary"
                  />
                  ☀️ Trưa (Luyện Nói Phản Xạ &amp; Shadowing)
                </label>
                <input
                  type="time"
                  value={settings.noon_time}
                  onChange={(e) => setSettings({ ...settings, noon_time: e.target.value })}
                  className="h-9 rounded-lg border border-border bg-background px-2 text-xs font-bold"
                />
              </div>

              <div className="rounded-2xl border border-border p-3.5 flex items-center justify-between gap-2">
                <label className="flex items-center gap-2 text-xs font-extrabold cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.afternoon_enabled}
                    onChange={(e) => setSettings({ ...settings, afternoon_enabled: e.target.checked })}
                    className="h-4 w-4 accent-primary"
                  />
                  🎯 Chiều (15h–17h Chuyên biệt Ôn TOEIC)
                </label>
                <input
                  type="time"
                  value={settings.afternoon_time}
                  onChange={(e) => setSettings({ ...settings, afternoon_time: e.target.value })}
                  className="h-9 rounded-lg border border-border bg-background px-2 text-xs font-bold"
                />
              </div>

              <div className="rounded-2xl border border-border p-3.5 flex items-center justify-between gap-2">
                <label className="flex items-center gap-2 text-xs font-extrabold cursor-pointer">
                  <input
                    type="checkbox"
                    checked={settings.evening_enabled}
                    onChange={(e) => setSettings({ ...settings, evening_enabled: e.target.checked })}
                    className="h-4 w-4 accent-primary"
                  />
                  🌙 Tối (Chốt phản xạ Giao tiếp + Nghe ngủ)
                </label>
                <input
                  type="time"
                  value={settings.evening_time}
                  onChange={(e) => setSettings({ ...settings, evening_time: e.target.value })}
                  className="h-9 rounded-lg border border-border bg-background px-2 text-xs font-bold"
                />
              </div>
            </div>

            <div className="flex flex-wrap gap-3 pt-2">
              <button
                type="submit"
                disabled={saving}
                className="h-12 px-6 rounded-2xl bg-primary text-primary-foreground text-sm font-black flex items-center gap-2 hover:opacity-90 disabled:opacity-50"
              >
                <Save className="h-4 w-4" /> {saving ? "Đang lưu..." : "Lưu Cấu Hình"}
              </button>
              <button
                type="button"
                disabled={sending}
                onClick={handleSendTest}
                className="h-12 px-6 rounded-2xl bg-emerald-600 text-white text-sm font-black flex items-center gap-2 hover:opacity-90 disabled:opacity-50"
              >
                <Send className="h-4 w-4" /> {sending ? "Đang gửi..." : "Gửi Email Thử Ngay"}
              </button>
            </div>
          </div>

          {/* Nhật ký gửi Email */}
          <div className="rounded-3xl border border-border bg-card p-6 space-y-3">
            <div className="flex items-center gap-2 font-black text-sm">
              <BellRing className="h-4 w-4 text-primary" />
              Nhật ký gửi gần đây
            </div>
            {logs.length === 0 ? (
              <p className="text-xs text-muted-foreground">Chưa có lượt gửi nào.</p>
            ) : (
              <div className="space-y-2 max-h-56 overflow-y-auto">
                {logs.map((lg) => (
                  <div
                    key={lg.id}
                    className="rounded-xl border border-border bg-background p-3 text-xs flex items-center justify-between gap-2"
                  >
                    <div className="min-w-0">
                      <div className="font-bold truncate">{lg.subject}</div>
                      <div className="text-muted-foreground">
                        {lg.sent_date} · {lg.slot} · N{lg.study_day} {lg.error_message ? `— ${lg.error_message}` : ""}
                      </div>
                    </div>
                    <span
                      className={`px-2 py-0.5 rounded-full font-extrabold shrink-0 ${
                        lg.status === "sent"
                          ? "bg-emerald-500/15 text-emerald-600"
                          : "bg-red-500/15 text-red-600"
                      }`}
                    >
                      {lg.status.toUpperCase()}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </form>

        {/* Cột phải: Xem trước Email trên khung màn hình Điện thoại */}
        <section className="xl:col-span-5 rounded-3xl border border-border bg-card p-5 space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-base">
              <Smartphone className="h-5 w-5 text-primary" />
              Xem Trước Giao Diện Mobile
            </div>
            <span className="text-xs font-bold text-muted-foreground flex items-center gap-1">
              <Eye className="h-3.5 w-3.5" /> Ngày {previewDay}
            </span>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {SLOTS.map((s) => (
              <button
                key={s.key}
                type="button"
                onClick={() => setPreviewSlot(s.key)}
                className={`h-9 px-3 rounded-xl text-xs font-bold border transition-all ${
                  previewSlot === s.key
                    ? "bg-primary text-primary-foreground border-primary"
                    : "bg-background border-border"
                }`}
              >
                {s.label.split(" · ")[0]}
              </button>
            ))}
            <select
              value={previewDay}
              onChange={(e) => setPreviewDay(Number(e.target.value))}
              className="h-9 rounded-xl border border-border bg-background px-2 text-xs font-bold"
            >
              {Array.from({ length: 120 }, (_, i) => i + 1).map((d) => (
                <option key={d} value={d}>
                  Ngày {d}
                </option>
              ))}
            </select>
          </div>

          {preview && (
            <div className="space-y-2">
              <div className="rounded-xl bg-secondary/60 px-3 py-2 text-xs font-bold truncate">
                Tiêu đề: {preview.subject}
              </div>
              <div className="mx-auto max-w-[420px] rounded-[28px] border-4 border-slate-800 bg-slate-100 overflow-hidden shadow-lg">
                <iframe
                  title="Email Mobile Preview"
                  srcDoc={preview.html}
                  className="w-full h-[640px] bg-white border-0"
                />
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
