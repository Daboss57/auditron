"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  List,
  Play,
  Download,
  FileBarChart,
  Shield,
  Rocket,
  RotateCcw,
} from "lucide-react";

const items = [
  { href: "/dashboard", icon: LayoutDashboard, label: "Overview" },
  { href: "/dashboard/onboarding", icon: Rocket, label: "Onboarding" },
  { href: "/dashboard/actions", icon: List, label: "Actions" },
  { href: "/dashboard/replay", icon: Play, label: "Replay" },
  { href: "/dashboard/remediation", icon: RotateCcw, label: "Remediation" },
  { href: "/dashboard/export", icon: Download, label: "Export" },
  { href: "/dashboard/reports", icon: FileBarChart, label: "Reports" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-60 shrink-0 flex-col border-r border-border/50 bg-card/30 backdrop-blur-sm">
      {/* Brand */}
      <Link
        href="/"
        className="flex h-16 items-center gap-2.5 border-b border-border/50 px-5 font-bold"
      >
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10 ring-1 ring-primary/20">
          <Shield className="h-4 w-4 text-primary" />
        </div>
        Ledger
      </Link>

      {/* Nav */}
      <nav className="flex-1 space-y-1 p-3">
        {items.map((item) => {
          const active =
            item.href === "/dashboard"
              ? pathname === "/dashboard"
              : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
                active
                  ? "bg-primary/10 text-primary font-medium"
                  : "text-muted-foreground hover:bg-muted/50 hover:text-foreground"
              }`}
            >
              <item.icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
