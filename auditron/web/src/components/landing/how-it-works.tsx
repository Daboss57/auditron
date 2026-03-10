"use client";

import { motion } from "framer-motion";
import { Terminal, BarChart3, Download } from "lucide-react";

const steps = [
  {
    number: "01",
    icon: Terminal,
    title: "Install the SDK",
    description:
      "Add the Python SDK to your project. Works with any agent framework — LangChain, CrewAI, AutoGen, or vanilla Python.",
    code: "pip install ledger-sdk",
  },
  {
    number: "02",
    icon: BarChart3,
    title: "Log every action",
    description:
      "Instrument your agent's critical operations. Each call creates a cryptographically signed, immutable audit entry.",
    code: 'client.log_action(\n    agent_id="billing-agent",\n    action_type="payment.refund",\n    context={"order": "ORD-9812"}\n)',
  },
  {
    number: "03",
    icon: Download,
    title: "Generate compliance reports",
    description:
      "Pull SOC 2 Type II evidence reports mapped to Trust Service Criteria. One-click PDF download for your auditors.",
    code: "POST /api/v1/workspaces/acme/reports/soc2\n→ 200 OK (application/pdf)",
  },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="relative py-32">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <motion.div
          className="mx-auto mb-20 max-w-2xl text-center"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.5 }}
        >
          <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-primary">
            How It Works
          </p>
          <h2 className="text-gradient text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            Compliance in three steps
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            From zero to audit-ready in under five minutes.
          </p>
        </motion.div>

        <div className="relative">
          {/* Connector line */}
          <div className="absolute left-8 top-0 hidden h-full w-px bg-gradient-to-b from-primary/40 via-primary/20 to-transparent lg:left-1/2 lg:block" />

          <div className="space-y-16 lg:space-y-24">
            {steps.map((step, i) => (
              <motion.div
                key={step.number}
                initial={{ opacity: 0, y: 40 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.6, delay: i * 0.1 }}
                className={`relative grid items-center gap-8 lg:grid-cols-2 lg:gap-16 ${
                  i % 2 === 1 ? "lg:direction-rtl" : ""
                }`}
              >
                {/* Number badge on the connector */}
                <div className="absolute left-8 z-10 hidden h-10 w-10 -translate-x-1/2 items-center justify-center rounded-full border border-primary/40 bg-background text-sm font-bold text-primary lg:left-1/2 lg:flex">
                  {step.number}
                </div>

                {/* Text */}
                <div className={i % 2 === 1 ? "lg:order-2 lg:text-left" : ""}>
                  <div className="mb-4 inline-flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 ring-1 ring-primary/20 lg:hidden">
                      <span className="text-sm font-bold text-primary">
                        {step.number}
                      </span>
                    </div>
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 ring-1 ring-primary/20">
                      <step.icon className="h-5 w-5 text-primary" />
                    </div>
                  </div>
                  <h3 className="mb-2 text-xl font-semibold">{step.title}</h3>
                  <p className="max-w-md text-muted-foreground">
                    {step.description}
                  </p>
                </div>

                {/* Code block */}
                <div className={i % 2 === 1 ? "lg:order-1" : ""}>
                  <div className="overflow-hidden rounded-xl border border-zinc-800/60 bg-zinc-950/80 p-5 font-mono text-sm backdrop-blur-sm">
                    <div className="mb-3 flex gap-1.5">
                      <div className="h-2.5 w-2.5 rounded-full bg-zinc-700/80" />
                      <div className="h-2.5 w-2.5 rounded-full bg-zinc-700/80" />
                      <div className="h-2.5 w-2.5 rounded-full bg-zinc-700/80" />
                    </div>
                    <pre className="whitespace-pre-wrap text-zinc-400">
                      {step.code}
                    </pre>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
