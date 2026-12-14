"use client";
import Link from "next/link";
import { motion } from "framer-motion";
import { Sparkles, Mic, Film, Zap, ArrowRight } from "lucide-react";

const features = [
  { icon: Sparkles, title: "Voice Cloning",       desc: "10 seconds of your voice is enough to synthesise any script in your exact tone." },
  { icon: Mic,      title: "Natural Lipsync",      desc: "SadTalker 3-D facial model: eye blinks, natural head pose, real expressions." },
  { icon: Film,     title: "Modern Templates",     desc: "5 cinematic layouts — Minimal Pro, Social Burst, Corporate, Podcast, News Anchor." },
  { icon: Zap,      title: "100 % Local",           desc: "No API fees, no subscriptions. GPU stays on your machine; data never leaves." },
];

export default function Home() {
  return (
    <main className="relative min-h-screen flex flex-col items-center justify-center overflow-hidden px-6">
      {/* Background glow */}
      <div className="pointer-events-none absolute inset-0 bg-radial-glow" />

      {/* Hero */}
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="text-center max-w-3xl"
      >
        <span className="inline-block mb-4 px-3 py-1 rounded-full text-xs font-semibold
                         bg-purple-900/40 border border-purple-700/40 text-purple-300 tracking-wider uppercase">
          Open-Source · Runs Locally
        </span>

        <h1 className="text-5xl sm:text-6xl font-extrabold leading-tight mb-6 bg-clip-text text-transparent
                       bg-gradient-to-br from-white via-violet-200 to-blue-400">
          Your Face.&nbsp; Your Voice.
          <br />Any Script.
        </h1>

        <p className="text-lg text-white/60 mb-10 max-w-xl mx-auto">
          AI Avatar Studio clones your voice and animates your photo into a natural, lip-synced video —
          ready for social media in minutes, with zero cloud costs.
        </p>

        <Link href="/studio">
          <motion.button
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.98 }}
            className="btn-glow inline-flex items-center gap-2 px-8 py-4 rounded-xl
                       text-white font-semibold text-lg"
          >
            Open Studio <ArrowRight size={20} />
          </motion.button>
        </Link>
      </motion.div>

      {/* Feature cards */}
      <motion.div
        initial={{ opacity: 0, y: 32 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.6 }}
        className="mt-20 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 max-w-5xl w-full"
      >
        {features.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="glass rounded-2xl p-6 hover:border-purple-700/40 transition-colors">
            <div className="mb-3 inline-flex p-2.5 rounded-lg bg-purple-900/30 text-purple-400">
              <Icon size={20} />
            </div>
            <h3 className="font-semibold text-white mb-1">{title}</h3>
            <p className="text-sm text-white/50 leading-relaxed">{desc}</p>
          </div>
        ))}
      </motion.div>

      {/* Disclaimer */}
      <p className="mt-12 text-xs text-white/25 text-center max-w-lg">
        Use only your own face and voice, or with explicit written consent from the subject.
        Check model licenses before commercial distribution. AI content disclosures may be required by platform policies.
      </p>
    </main>
  );
}
