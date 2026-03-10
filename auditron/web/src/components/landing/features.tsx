"use client";

import { motion } from "framer-motion";
import {
  Shield,
  Link2,
  FileBarChart,
  Activity,
  MessageSquareWarning,
  Code2,
} from "lucide-react";

const features = [
  {
    icon: Shield,
    title: "Immutable Audit Logs",
    description:
      "Every agent action is recorded in an append-only, tamper-proof log. No edits, no deletions — ever.",
    span: "col-span-1",
  },
  {
    icon: Link2,
    title: "Hash Chain Integrity",
    description:
      "SHA-256 hash chains link every entry to its predecessor. HMAC-SHA256 signatures seal each record. Detect tampering instantly.",
    span: "col-span-1",
  },
  {
    icon: FileBarChart,
    title: "SOC 2 Report Engine",
    description:
      "Auto-generate SOC 2 Type II evidence reports mapped to Trust Service Criteria. One click to a signed PDF.",
    span: "col-span-1 md:col-span-2 lg:col-span-1",
  },
  {
    icon: Activity,
    title: "Real-time Monitoring",
    description:
      "Track agent actions across your fleet in real time. Filter by agent, action type, time range, and approval status.",
    span: "col-span-1",
  },
  {
    icon: MessageSquareWarning,
    title: "Slack Approval Gates",
    description:
      "High-risk actions trigger approval requests in Slack. Human-in-the-loop for production-sensitive operations.",
    span: "col-span-1",
  },
  {
    icon: Code2,
    title: "SDK in 3 Lines",
    description:
      "Drop-in Python SDK. Connect any agent framework — LangChain, CrewAI, custom — in under a minute.",
    span: "col-span-1 md:col-span-2 lg:col-span-1",
  },
];

const container = {
  hidden: {},
  show: {
    transition: { staggerChildren: 0.08 },
  },
};

const item = {
  hidden: { opacity: 0, y: 30 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } },
};

export function Features() {
  return (
    <section id="features" className="relative py-32">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        {/* Section heading */}
        <motion.div
          className="mx-auto mb-16 max-w-2xl text-center"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.5 }}
        >
          <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-primary">
            Features
          </p>
          <h2 className="text-gradient text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            Everything you need to ship compliant AI
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            From immutable logging to auto-generated audit reports — Ledger
            covers every compliance requirement so you can focus on your product.
          </p>
        </motion.div>

        {/* Bento grid */}
        <motion.div
          className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
          variants={container}
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, margin: "-80px" }}
        >
          {features.map((f) => (
            <motion.div
              key={f.title}
              variants={item}
              className={`group glow-border relative overflow-hidden rounded-2xl border border-border/60 bg-card/50 p-6 backdrop-blur-sm transition-all duration-300 hover:-translate-y-1 hover:border-primary/20 hover:shadow-xl hover:shadow-primary/5 ${f.span}`}
            >
              <div className="mb-4 inline-flex rounded-xl bg-primary/10 p-3 ring-1 ring-primary/20">
                <f.icon className="h-5 w-5 text-primary" />
              </div>
              <h3 className="mb-2 text-lg font-semibold text-foreground">
                {f.title}
              </h3>
              <p className="text-sm leading-relaxed text-muted-foreground">
                {f.description}
              </p>

              {/* Hover glow */}
              <div className="pointer-events-none absolute -right-10 -top-10 h-32 w-32 rounded-full bg-primary/5 opacity-0 blur-2xl transition-opacity duration-500 group-hover:opacity-100" />
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
