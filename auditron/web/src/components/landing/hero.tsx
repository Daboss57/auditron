"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const codeLines = [
  { text: "from ledger_sdk import LedgerClient", delay: 0 },
  { text: "", delay: 0.05 },
  { text: 'client = LedgerClient(', delay: 0.1 },
  { text: '    base_url="https://api.getledger.dev",', delay: 0.15 },
  { text: '    api_key="sk_live_...",', delay: 0.2 },
  { text: '    workspace_slug="acme"', delay: 0.25 },
  { text: ")", delay: 0.3 },
  { text: "", delay: 0.35 },
  { text: "client.log_action(", delay: 0.4 },
  { text: '    agent_id="support-agent-v2",', delay: 0.45 },
  { text: '    action_type="email.send",', delay: 0.5 },
  { text: '    context={"recipient": "user@corp.com"},', delay: 0.55 },
  { text: '    output={"status": "delivered"},', delay: 0.6 },
  { text: '    business_rule="SOC2-CC7.1"', delay: 0.65 },
  { text: ")", delay: 0.7 },
];

function colorize(text: string) {
  if (!text) return <span>&nbsp;</span>;

  const keywords = ["from", "import", "client", "True", "False", "None"];
  const parts: React.ReactNode[] = [];
  let remaining = text;
  let key = 0;

  while (remaining.length > 0) {
    // String literals
    const strMatch = remaining.match(/^("[^"]*"|'[^']*')/);
    if (strMatch) {
      parts.push(
        <span key={key++} className="text-emerald-400">
          {strMatch[0]}
        </span>,
      );
      remaining = remaining.slice(strMatch[0].length);
      continue;
    }

    // Keywords
    const kwMatch = remaining.match(
      /^(from|import|def|class|return|True|False|None)\b/,
    );
    if (kwMatch) {
      parts.push(
        <span key={key++} className="text-purple-400">
          {kwMatch[0]}
        </span>,
      );
      remaining = remaining.slice(kwMatch[0].length);
      continue;
    }

    // Function calls
    const fnMatch = remaining.match(/^(\w+)(?=\()/);
    if (fnMatch) {
      parts.push(
        <span key={key++} className="text-blue-400">
          {fnMatch[0]}
        </span>,
      );
      remaining = remaining.slice(fnMatch[0].length);
      continue;
    }

    // Named parameter
    const paramMatch = remaining.match(/^(\w+)(?==)/);
    if (paramMatch) {
      parts.push(
        <span key={key++} className="text-orange-300/80">
          {paramMatch[0]}
        </span>,
      );
      remaining = remaining.slice(paramMatch[0].length);
      continue;
    }

    // Everything else
    parts.push(
      <span key={key++} className="text-zinc-400">
        {remaining[0]}
      </span>,
    );
    remaining = remaining.slice(1);
  }

  return <>{parts}</>;
}

function CodeBlock() {
  const [visible, setVisible] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setVisible((v) => {
        if (v >= codeLines.length) {
          clearInterval(timer);
          return v;
        }
        return v + 1;
      });
    }, 120);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="relative overflow-hidden rounded-2xl border border-zinc-800/60 bg-zinc-950/80 p-5 font-mono text-[13px] leading-6 shadow-2xl backdrop-blur-sm">
      {/* Window chrome */}
      <div className="mb-4 flex items-center gap-2">
        <div className="h-3 w-3 rounded-full bg-zinc-700/80" />
        <div className="h-3 w-3 rounded-full bg-zinc-700/80" />
        <div className="h-3 w-3 rounded-full bg-zinc-700/80" />
        <span className="ml-2 text-[11px] text-zinc-600">main.py</span>
      </div>
      <div className="space-y-0">
        {codeLines.slice(0, visible).map((line, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.2 }}
          >
            <span className="mr-4 inline-block w-4 select-none text-right text-zinc-700">
              {i + 1}
            </span>
            {colorize(line.text)}
          </motion.div>
        ))}
        {visible < codeLines.length && (
          <span className="ml-8 animate-pulse text-primary">▌</span>
        )}
      </div>
      {/* Glow */}
      <div className="pointer-events-none absolute -bottom-20 -right-20 h-40 w-40 rounded-full bg-primary/10 blur-3xl" />
    </div>
  );
}

// ── Stats Counter ─────────────────────────────────────────────────────

function AnimatedNumber({ target }: { target: number }) {
  const [val, setVal] = useState(0);

  useEffect(() => {
    let frame: number;
    const duration = 2000;
    const start = performance.now();

    const step = (now: number) => {
      const t = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - t, 3); // ease-out cubic
      setVal(Math.floor(eased * target));
      if (t < 1) frame = requestAnimationFrame(step);
    };

    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [target]);

  return <>{val.toLocaleString()}</>;
}

// ── Hero ──────────────────────────────────────────────────────────────

export function Hero() {
  return (
    <section className="relative flex min-h-screen items-center overflow-hidden pt-16">
      {/* Animated gradient background */}
      <div className="gradient-mesh" />
      <div className="orb orb-cyan" style={{ top: "30%", left: "50%" }} />

      {/* Grid overlay */}
      <div className="bg-grid bg-grid-fade absolute inset-0" />

      {/* Radial fade to black at edges */}
      <div
        className="pointer-events-none absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse at 50% 50%, transparent 30%, hsl(240 10% 3.9%) 75%)",
        }}
      />

      <div className="relative z-10 mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <div className="grid items-center gap-12 lg:grid-cols-2 lg:gap-16">
          {/* Left column — copy */}
          <div className="max-w-2xl">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <Badge
                variant="outline"
                className="mb-6 gap-1.5 border-primary/30 bg-primary/5 px-3 py-1 text-primary"
              >
                <Sparkles className="h-3.5 w-3.5" />
                Now in Public Beta
              </Badge>
            </motion.div>

            <motion.h1
              className="text-gradient text-5xl font-bold leading-[1.1] tracking-tight sm:text-6xl lg:text-7xl"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15, duration: 0.6 }}
            >
              The Compliance Layer{" "}
              <span className="text-gradient-brand">for AI Agents</span>
            </motion.h1>

            <motion.p
              className="mt-6 max-w-lg text-lg leading-relaxed text-muted-foreground sm:text-xl"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.25, duration: 0.6 }}
            >
              Immutable audit trails. SOC&nbsp;2-ready reports. Real-time
              monitoring. Built for teams shipping AI&nbsp;fast.
            </motion.p>

            <motion.div
              className="mt-8 flex flex-wrap gap-4"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.35, duration: 0.6 }}
            >
              <Link href="/sign-up">
                <Button size="lg" className="gap-2 shadow-lg shadow-primary/20">
                  Start Free
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="#how-it-works">
                <Button size="lg" variant="outline">
                  See How It Works
                </Button>
              </Link>
            </motion.div>

            {/* Mini stats */}
            <motion.div
              className="mt-12 flex gap-8 border-t border-border/50 pt-8"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.6 }}
            >
              {[
                { value: 12000, label: "Actions logged" },
                { value: 350, label: "Agents monitored" },
                { value: 99, suffix: "%", label: "Uptime" },
              ].map(({ value, label, suffix }) => (
                <div key={label}>
                  <div className="text-2xl font-bold text-foreground">
                    <AnimatedNumber target={value} />
                    {suffix}
                  </div>
                  <div className="text-xs text-muted-foreground">{label}</div>
                </div>
              ))}
            </motion.div>
          </div>

          {/* Right column — code demo */}
          <motion.div
            className="hidden lg:block"
            initial={{ opacity: 0, scale: 0.95, x: 40 }}
            animate={{ opacity: 1, scale: 1, x: 0 }}
            transition={{ delay: 0.4, duration: 0.8, type: "spring" }}
          >
            <CodeBlock />
          </motion.div>
        </div>
      </div>
    </section>
  );
}
