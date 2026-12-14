"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  BookMarked,
  BookOpen,
  Compass,
  FileCheck2,
  Globe,
  GraduationCap,
  LayoutDashboard,
  Mail,
  Menu,
  MessageSquare,
  Mic,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  PenTool,
  Sparkles,
  Sun,
  Target,
  Volume2,
  X,
} from "lucide-react";
import { BrainwaveWidget } from "@/components/BrainwaveWidget";
import { SoundscapeProvider } from "@/components/SoundscapeProvider";

const NAV_ITEMS = [
  { href: "/today", label: "Hôm nay", icon: Sparkles },
  { href: "/syllabus", label: "Đề cương", icon: BookMarked },
  { href: "/communication", label: "Giao tiếp & IT", icon: MessageSquare },
  { href: "/", label: "Tổng quan", icon: LayoutDashboard },
  { href: "/roadmap", label: "Lộ trình", icon: Compass },
  { href: "/practice", label: "Luyện đề", icon: FileCheck2 },
  { href: "/grammar", label: "Ngữ pháp", icon: GraduationCap },
  { href: "/speaking", label: "Luyện nói", icon: Mic },
  { href: "/writing", label: "Luyện viết", icon: PenTool },
  { href: "/vocabulary", label: "Từ vựng", icon: BookOpen },
  { href: "/reminders", label: "Nhắc Email", icon: Mail },
  { href: "/crawler", label: "Dữ liệu", icon: Globe },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [dark, setDark] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("toeic_theme");
    const isDark = saved === "dark";
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
  }, []);

  useEffect(() => {
    setMobileOpen(false);
  }, [pathname]);

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("toeic_theme", next ? "dark" : "light");
  };

  const renderNavLinks = (isCollapsed: boolean) => (
    <nav className="flex-1 space-y-1 px-3 py-3 overflow-y-auto">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        return (
          <Link
            key={item.href}
            href={item.href}
            title={item.label}
            className={`flex items-center ${
              isCollapsed ? "justify-center px-0" : "gap-3.5 px-4"
            } h-11 rounded-2xl text-sm font-semibold transition-all ${
              active
                ? "bg-primary text-primary-foreground shadow-md shadow-blue-600/20"
                : "text-muted-foreground hover:bg-secondary hover:text-foreground"
            }`}
          >
            <Icon className="h-5 w-5 shrink-0" />
            {!isCollapsed && <span className="truncate">{item.label}</span>}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <SoundscapeProvider>
    <div className="min-h-screen flex bg-background text-foreground">
      {/* Desktop Left Sidebar */}
      <aside
        className={`hidden lg:flex flex-col sticky top-0 h-screen border-r border-border bg-card transition-all duration-200 shrink-0 ${
          collapsed ? "w-20" : "w-64"
        }`}
      >
        <div
          className={`h-16 border-b border-border flex items-center ${
            collapsed ? "justify-center px-2" : "justify-between px-4"
          }`}
        >
          <Link href="/" className="flex items-center gap-2.5 font-extrabold text-lg">
            <span className="h-10 w-10 rounded-xl bg-primary text-primary-foreground flex items-center justify-center shadow-sm shrink-0">
              <Volume2 className="h-5 w-5" />
            </span>
            {!collapsed && <span>TOEIC 650+</span>}
          </Link>
          {!collapsed && (
            <button
              type="button"
              onClick={() => setCollapsed(true)}
              title="Thu gọn thanh bên"
              className="h-9 w-9 rounded-xl hover:bg-secondary flex items-center justify-center text-muted-foreground"
            >
              <PanelLeftClose className="h-4 w-4" />
            </button>
          )}
        </div>

        {renderNavLinks(collapsed)}

        <div className="p-3 border-t border-border space-y-2">
          <BrainwaveWidget collapsed={collapsed} />

          {!collapsed && (
            <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/25 px-3.5 py-2 flex items-center gap-2.5">
              <Target className="h-4 w-4 text-emerald-600 shrink-0" />
              <div className="text-xs font-bold text-emerald-700 dark:text-emerald-300">Mục tiêu &gt; 750</div>
            </div>
          )}

          <div className={`flex items-center ${collapsed ? "flex-col gap-2" : "justify-between gap-2"}`}>
            {collapsed && (
              <button
                type="button"
                onClick={() => setCollapsed(false)}
                title="Mở rộng thanh bên"
                className="h-11 w-11 rounded-xl border border-border bg-secondary/50 flex items-center justify-center hover:bg-secondary"
              >
                <PanelLeftOpen className="h-5 w-5" />
              </button>
            )}
            <button
              type="button"
              onClick={toggleTheme}
              title={dark ? "Chế độ sáng" : "Chế độ tối"}
              className={`${
                collapsed ? "h-11 w-11" : "flex-1 h-11 px-3"
              } rounded-xl border border-border bg-secondary/50 flex items-center justify-center gap-2 text-sm font-semibold hover:bg-secondary transition-colors`}
            >
              {dark ? <Sun className="h-5 w-5 text-amber-400" /> : <Moon className="h-5 w-5" />}
              {!collapsed && <span>{dark ? "Sáng" : "Tối"}</span>}
            </button>
          </div>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/50 backdrop-blur-xs" onClick={() => setMobileOpen(false)} />
          <aside className="relative w-72 max-w-[85vw] bg-card h-full flex flex-col border-r border-border shadow-2xl">
            <div className="h-16 border-b border-border px-4 flex items-center justify-between">
              <Link href="/" className="flex items-center gap-2.5 font-extrabold text-lg">
                <span className="h-10 w-10 rounded-xl bg-primary text-primary-foreground flex items-center justify-center">
                  <Volume2 className="h-5 w-5" />
                </span>
                <span>TOEIC 650+</span>
              </Link>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                className="h-10 w-10 rounded-xl hover:bg-secondary flex items-center justify-center"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {renderNavLinks(false)}
            <div className="p-4 border-t border-border space-y-2.5">
              <BrainwaveWidget />
              <button
                type="button"
                onClick={toggleTheme}
                className="w-full h-11 rounded-xl border border-border bg-secondary/50 flex items-center justify-center gap-2 text-sm font-semibold"
              >
                {dark ? <Sun className="h-5 w-5 text-amber-400" /> : <Moon className="h-5 w-5" />}
                <span>{dark ? "Giao diện Sáng" : "Giao diện Tối"}</span>
              </button>
            </div>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="lg:hidden sticky top-0 z-40 h-14 border-b border-border bg-card/90 backdrop-blur px-4 flex items-center justify-between">
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            aria-label="Mở menu"
            className="h-10 w-10 rounded-xl border border-border flex items-center justify-center"
          >
            <Menu className="h-5 w-5" />
          </button>
          <Link href="/today" className="font-extrabold text-base flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-primary" /> Hôm nay
          </Link>
          <div className="flex items-center gap-1.5">
            <BrainwaveWidget compactMobile />
            <button
              type="button"
              onClick={toggleTheme}
              className="h-10 w-10 rounded-xl border border-border flex items-center justify-center"
            >
              {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </header>

        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">{children}</main>
      </div>
    </div>
    </SoundscapeProvider>
  );
}
