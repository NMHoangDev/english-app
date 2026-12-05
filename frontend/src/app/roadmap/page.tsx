"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Circle,
  Clock,
  Compass,
  FileCheck2,
  GraduationCap,
  Headphones,
  Mic,
  PenTool,
  Trophy,
} from "lucide-react";
import { apiFetch, RoadmapItem } from "@/lib/api";

interface RoadmapRes {
  items: RoadmapItem[];
  total: number;
  completed: number;
  percent: number;
}

const SKILL_ICON: Record<string, { icon: typeof Headphones; cls: string }> = {
  listening: { icon: Headphones, cls: "bg-blue-500/15 text-blue-600" },
  grammar: { icon: GraduationCap, cls: "bg-emerald-500/15 text-emerald-600" },
  reading: { icon: FileCheck2, cls: "bg-indigo-500/15 text-indigo-600" },
  speaking: { icon: Mic, cls: "bg-purple-500/15 text-purple-600" },
  writing: { icon: PenTool, cls: "bg-pink-500/15 text-pink-600" },
  vocab: { icon: BookOpen, cls: "bg-amber-500/15 text-amber-600" },
  mock_test: { icon: Trophy, cls: "bg-rose-500/15 text-rose-600" },
};

export default function RoadmapPage() {
  const [data, setData] = useState<RoadmapRes | null>(null);
  const [filterSkill, setFilterSkill] = useState("ALL");
  const [phaseFilter, setPhaseFilter] = useState<number>(1);

  const load = () => {
    apiFetch<RoadmapRes>("/api/roadmap").then(setData).catch(() => {});
  };

  useEffect(() => {
    load();
  }, []);

  const toggleItem = async (id: string) => {
    await apiFetch(`/api/roadmap/${id}/toggle`, { method: "POST" });
    load();
  };

  const items = (data?.items || []).filter((it) => {
    if (filterSkill !== "ALL" && it.focus_skill !== filterSkill) return false;
    if (phaseFilter === 1) return it.day_number >= 1 && it.day_number <= 30;
    if (phaseFilter === 2) return it.day_number >= 31 && it.day_number <= 60;
    if (phaseFilter === 3) return it.day_number >= 61 && it.day_number <= 90;
    if (phaseFilter === 4) return it.day_number >= 91 && it.day_number <= 120;
    return true;
  });
  const weeks = Array.from(new Set(items.map((i) => i.week_number))).sort((a, b) => a - b);

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="h-12 w-12 rounded-2xl bg-emerald-500/15 text-emerald-600 flex items-center justify-center shrink-0">
            <Compass className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Lộ trình chinh phục TOEIC &gt; 750</h1>
            <p className="text-xs font-semibold text-muted-foreground">120 Ngày liên tiếp · 15h–17h (2h) + 3 ca ôn 30p (Không ngày nghỉ)</p>
          </div>
        </div>
        <div className="min-w-[200px] rounded-2xl bg-secondary/70 p-4">
          <div className="flex justify-between text-xs font-bold mb-2">
            <span>Tiến độ</span>
            <span>{data?.completed ?? 0}/{data?.total ?? 24} ({data?.percent ?? 0}%)</span>
          </div>
          <div className="h-2.5 rounded-full bg-background overflow-hidden">
            <div className="h-full bg-emerald-500 transition-all" style={{ width: `${data?.percent ?? 0}%` }} />
          </div>
        </div>
      </div>

      {/* Phase Selector 120 Ngày */}
      <div className="flex flex-wrap gap-2">
        {[
          [1, "GĐ1: N1–30 (500→620)"],
          [2, "GĐ2: N31–60 (620→700)"],
          [3, "GĐ3: N61–90 (700→770)"],
          [4, "GĐ4: N91–120 (770→850+)"],
          [0, "Cả 120 Ngày"],
        ].map(([pNum, lbl]) => (
          <button
            key={String(pNum)}
            type="button"
            onClick={() => setPhaseFilter(Number(pNum))}
            className={`h-9 px-3.5 rounded-xl text-xs font-extrabold border transition-colors ${
              phaseFilter === pNum
                ? "bg-emerald-600 text-white border-emerald-600"
                : "bg-card border-border text-muted-foreground hover:text-foreground"
            }`}
          >
            {String(lbl)}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          ["ALL", "Tất cả", Compass],
          ["listening", "Nghe", Headphones],
          ["reading", "Đọc", FileCheck2],
          ["speaking", "Nói", Mic],
          ["writing", "Viết", PenTool],
          ["grammar", "Ngữ pháp", GraduationCap],
          ["mock_test", "Thi thử", Trophy],
        ].map(([k, label, IconComp]) => {
          const Icon = IconComp as typeof Compass;
          return (
            <button
              key={String(k)}
              type="button"
              onClick={() => setFilterSkill(String(k))}
              className={`h-10 px-4 rounded-xl text-xs font-bold border flex items-center gap-1.5 transition-colors ${
                filterSkill === k
                  ? "bg-primary text-primary-foreground border-primary"
                  : "bg-card border-border text-muted-foreground hover:text-foreground"
              }`}
            >
              <Icon className="h-4 w-4" />
              {String(label)}
            </button>
          );
        })}
      </div>

      <div className="space-y-5">
        {weeks.map((week) => {
          const weekItems = items.filter((i) => i.week_number === week);
          const phase = weekItems[0]?.phase_name || "";
          return (
            <div key={week} className="rounded-2xl border border-border bg-card overflow-hidden">
              <div className="px-5 py-4 border-b border-border bg-secondary/40 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="h-9 px-3 rounded-xl bg-primary/15 text-primary font-black text-sm flex items-center">
                    Tuần {week}
                  </span>
                  <span className="text-xs font-bold text-muted-foreground hidden sm:inline">{phase}</span>
                </div>
                <span className="text-xs font-bold text-emerald-600">
                  {weekItems.filter((w) => w.is_completed === 1).length}/{weekItems.length}
                </span>
              </div>

              <div className="divide-y divide-border">
                {weekItems.map((item) => {
                  const done = item.is_completed === 1;
                  const meta = SKILL_ICON[item.focus_skill] || SKILL_ICON.listening;
                  const SkillIcon = meta.icon;
                  return (
                    <div
                      key={item.id}
                      className={`p-4 sm:p-5 flex items-center justify-between gap-4 ${
                        done ? "bg-emerald-500/5" : ""
                      }`}
                    >
                      <div className="flex items-center gap-3.5 min-w-0">
                        <button
                          type="button"
                          onClick={() => toggleItem(item.id)}
                          aria-label="Hoàn thành"
                          className="shrink-0 hover:scale-110 transition-transform"
                        >
                          {done ? (
                            <CheckCircle2 className="h-6 w-6 text-emerald-600" />
                          ) : (
                            <Circle className="h-6 w-6 text-muted-foreground" />
                          )}
                        </button>
                        <div className={`h-10 w-10 rounded-xl flex items-center justify-center shrink-0 ${meta.cls}`}>
                          <SkillIcon className="h-5 w-5" />
                        </div>
                        <div className="min-w-0">
                          <h3 className={`font-bold text-base truncate ${done ? "line-through text-muted-foreground" : ""}`}>
                            {item.title}
                          </h3>
                          <div className="flex items-center gap-3 text-xs text-muted-foreground mt-0.5">
                            <span className="flex items-center gap-1">
                              <Clock className="h-3.5 w-3.5" /> {item.est_minutes}p
                            </span>
                            <span className="truncate hidden sm:inline">{item.description_vi}</span>
                          </div>
                        </div>
                      </div>

                      <Link
                        href={item.target_link}
                        title="Vào học ngay"
                        className="h-11 px-4 rounded-xl bg-secondary hover:bg-primary hover:text-primary-foreground text-xs font-bold flex items-center gap-1.5 shrink-0 transition-colors"
                      >
                        <span className="hidden sm:inline">Học</span>
                        <ArrowRight className="h-4 w-4" />
                      </Link>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
