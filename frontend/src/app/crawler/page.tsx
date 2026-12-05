"use client";

import { useEffect, useState } from "react";
import { CloudDownload, Database, ExternalLink, Globe, RefreshCw, Search, Upload } from "lucide-react";
import { apiFetch } from "@/lib/api";

interface CrawlerSource {
  id: string;
  channel: string;
  title: string;
  url: string;
  topic: string;
  summary_vi: string;
}

export default function CrawlerAndSyncPage() {
  const [sources, setSources] = useState<CrawlerSource[]>([]);
  const [query, setQuery] = useState("TOEIC 650 grammar Part 5");
  const [channel, setChannel] = useState<"web" | "youtube">("web");
  const [loading, setLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");

  const loadSources = () => {
    apiFetch<CrawlerSource[]>("/api/crawler/sources").then(setSources).catch(() => {});
  };

  useEffect(() => {
    loadSources();
  }, []);

  const handleHarvest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setStatusMsg("");
    try {
      const res = await apiFetch<{ inserted: number }>("/api/crawler/harvest", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: query.trim(), channel, limit: 4 }),
      });
      setStatusMsg(`Đã thu thập ${res.inserted} nguồn từ ${channel.toUpperCase()}`);
      loadSources();
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Lỗi Agent-Reach");
    } finally {
      setLoading(false);
    }
  };

  const handleExportJson = async () => {
    const bundle = await apiFetch<Record<string, unknown>>("/api/export/bundle");
    const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `toeic650-firebase-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
    setStatusMsg("Đã tải JSON Backup chuẩn Firebase Firestore!");
  };

  const handleImportJson = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const bundle = JSON.parse(await file.text());
    const res = await apiFetch<{ vocab_items: number; roadmap_items: number }>("/api/import/bundle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(bundle),
    });
    setStatusMsg(`Khôi phục ${res.vocab_items} từ & ${res.roadmap_items} chặng`);
  };

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex items-center gap-4">
        <div className="h-12 w-12 rounded-2xl bg-primary/15 text-primary flex items-center justify-center shrink-0">
          <Globe className="h-6 w-6" />
        </div>
        <div>
          <h1 className="text-2xl font-black">Agent-Reach Collector & Dữ liệu</h1>
          <p className="text-xs font-semibold text-muted-foreground">SQLite Local + Xuất/Nhập JSON chuẩn Firebase</p>
        </div>
      </div>

      {statusMsg && (
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm font-bold text-emerald-700 dark:text-emerald-300">
          {statusMsg}
        </div>
      )}

      <section className="rounded-2xl border border-border bg-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Database className="h-6 w-6 text-emerald-600 shrink-0" />
          <div>
            <h2 className="font-extrabold text-base">Sao lưu Local & Đồng bộ Firebase</h2>
            <p className="text-xs text-muted-foreground">5 collections chuẩn Firestore</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <button
            type="button"
            onClick={handleExportJson}
            className="h-11 px-4 rounded-xl bg-primary text-primary-foreground text-xs font-bold flex items-center gap-2"
          >
            <CloudDownload className="h-4 w-4" /> Xuất JSON Firebase
          </button>
          <label className="h-11 px-4 rounded-xl border border-border bg-secondary/60 text-xs font-bold flex items-center gap-2 cursor-pointer">
            <Upload className="h-4 w-4" /> Nhập JSON
            <input type="file" accept="application/json" onChange={handleImportJson} className="hidden" />
          </label>
        </div>
      </section>

      <section className="rounded-2xl border border-border bg-card p-6 space-y-4">
        <div className="flex items-center gap-2 font-extrabold text-base">
          <Search className="h-5 w-5 text-blue-600" />
          Thu thập học liệu Agent-Reach
        </div>
        <form onSubmit={handleHarvest} className="flex flex-col sm:flex-row gap-2.5">
          <select
            value={channel}
            onChange={(e) => setChannel(e.target.value as "web" | "youtube")}
            className="h-11 rounded-xl border border-border bg-background px-3 text-sm font-bold"
          >
            <option value="web">Web</option>
            <option value="youtube">YouTube</option>
          </select>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="flex-1 h-11 rounded-xl border border-border bg-background px-4 text-sm"
          />
          <button
            type="submit"
            disabled={loading}
            className="h-11 px-5 rounded-xl bg-blue-600 text-white text-sm font-bold flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            {loading ? "..." : "Tìm"}
          </button>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {sources.map((s) => (
            <a
              key={s.id}
              href={s.url}
              target="_blank"
              rel="noreferrer"
              className="rounded-2xl border border-border bg-background hover:border-primary/50 p-4 flex items-start justify-between gap-3 transition-colors"
            >
              <div className="min-w-0">
                <span className="text-[10px] font-extrabold uppercase px-2 py-0.5 rounded bg-primary/10 text-primary">
                  {s.channel}
                </span>
                <h3 className="font-bold text-sm mt-1.5 line-clamp-2">{s.title}</h3>
              </div>
              <ExternalLink className="h-4 w-4 text-muted-foreground shrink-0 mt-1" />
            </a>
          ))}
        </div>
      </section>
    </div>
  );
}
