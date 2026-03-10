"use client";

import { useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Check, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const plans = [
  {
    name: "Starter",
    price: { monthly: 0, annual: 0 },
    description: "For indie hackers testing the waters.",
    features: [
      "1,000 actions / month",
      "1 workspace",
      "Hash chain verification",
      "Community support",
      "7-day data retention",
    ],
    cta: "Start Free",
    href: "/sign-up",
    popular: false,
  },
  {
    name: "Pro",
    price: { monthly: 49, annual: 39 },
    description: "For teams going to production.",
    features: [
      "50,000 actions / month",
      "Unlimited workspaces",
      "SOC 2 report generation",
      "Slack approval gates",
      "90-day data retention",
      "Email support",
      "Custom action rules",
    ],
    cta: "Start Free Trial",
    href: "/sign-up",
    popular: true,
  },
  {
    name: "Enterprise",
    price: { monthly: null, annual: null },
    description: "For orgs with strict compliance needs.",
    features: [
      "Unlimited actions",
      "Unlimited workspaces",
      "HIPAA + EU AI Act reports",
      "Custom integrations",
      "Unlimited data retention",
      "Dedicated support",
      "SLA guarantee",
      "On-prem option",
    ],
    cta: "Talk to Sales",
    href: "mailto:noelbobby01@gmail.com",
    popular: false,
  },
];

export function Pricing() {
  const [annual, setAnnual] = useState(true);

  return (
    <section id="pricing" className="relative py-32">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <motion.div
          className="mx-auto mb-12 max-w-2xl text-center"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.5 }}
        >
          <p className="mb-3 text-sm font-semibold uppercase tracking-widest text-primary">
            Pricing
          </p>
          <h2 className="text-gradient text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            Start free, scale as you grow
          </h2>
          <p className="mt-4 text-lg text-muted-foreground">
            No credit card required. Upgrade when you&rsquo;re ready.
          </p>
        </motion.div>

        {/* Toggle */}
        <div className="mb-12 flex items-center justify-center gap-3">
          <span
            className={`text-sm ${!annual ? "text-foreground" : "text-muted-foreground"}`}
          >
            Monthly
          </span>
          <button
            onClick={() => setAnnual(!annual)}
            className={`relative h-7 w-12 rounded-full transition-colors ${
              annual ? "bg-primary" : "bg-secondary"
            }`}
          >
            <div
              className={`absolute top-0.5 h-6 w-6 rounded-full bg-white shadow-sm transition-transform ${
                annual ? "translate-x-5.5" : "translate-x-0.5"
              }`}
            />
          </button>
          <span
            className={`text-sm ${annual ? "text-foreground" : "text-muted-foreground"}`}
          >
            Annual
          </span>
          {annual && (
            <Badge variant="success" className="ml-1">
              Save 20%
            </Badge>
          )}
        </div>

        {/* Cards */}
        <motion.div
          className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3"
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, margin: "-60px" }}
          variants={{ hidden: {}, show: { transition: { staggerChildren: 0.1 } } }}
        >
          {plans.map((plan) => (
            <motion.div
              key={plan.name}
              variants={{
                hidden: { opacity: 0, y: 30 },
                show: { opacity: 1, y: 0 },
              }}
              className={`relative flex flex-col rounded-2xl border p-8 ${
                plan.popular
                  ? "border-primary/40 bg-primary/[0.03] shadow-lg shadow-primary/10"
                  : "border-border/60 bg-card/50"
              }`}
            >
              {plan.popular && (
                <Badge className="absolute -top-3 left-6" variant="default">
                  Most Popular
                </Badge>
              )}

              <h3 className="text-xl font-semibold">{plan.name}</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                {plan.description}
              </p>

              <div className="mt-6">
                {plan.price.monthly !== null ? (
                  <div className="flex items-end gap-1">
                    <span className="text-4xl font-bold">
                      ${annual ? plan.price.annual : plan.price.monthly}
                    </span>
                    <span className="mb-1 text-muted-foreground">/mo</span>
                  </div>
                ) : (
                  <div className="text-4xl font-bold">Custom</div>
                )}
              </div>

              <ul className="mt-8 flex-1 space-y-3">
                {plan.features.map((feature) => (
                  <li
                    key={feature}
                    className="flex items-start gap-2 text-sm text-muted-foreground"
                  >
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
                    {feature}
                  </li>
                ))}
              </ul>

              <Link href={plan.href} className="mt-8">
                <Button
                  className="w-full gap-2"
                  variant={plan.popular ? "default" : "outline"}
                  size="lg"
                >
                  {plan.cta}
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
