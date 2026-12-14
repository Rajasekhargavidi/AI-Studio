"use client";
import { motion } from "framer-motion";
import { TemplateId, Template } from "@/lib/types";

const TEMPLATES: Template[] = [
  {
    id: "minimal_pro",
    name: "Minimal Pro",
    desc: "Dark bg, purple lower-third bar. Best for LinkedIn / corporate reels.",
    aspect: "16:9",
    accent: "bg-purple-600",
    preview: "🎬",
  },
  {
    id: "social_burst",
    name: "Social Burst",
    desc: "Square 1:1, neon pink border, bold caption. Built for Instagram / TikTok.",
    aspect: "1:1",
    accent: "bg-pink-500",
    preview: "⚡",
  },
  {
    id: "corporate",
    name: "Corporate",
    desc: "Clean white/grey, blue accent stripe. Perfect for presentations and reports.",
    aspect: "16:9",
    accent: "bg-blue-600",
    preview: "🏢",
  },
  {
    id: "podcast",
    name: "Podcast Studio",
    desc: "Dark studio feel, cyan title treatment. Great for thought-leadership clips.",
    aspect: "16:9",
    accent: "bg-cyan-500",
    preview: "🎙️",
  },
  {
    id: "news_anchor",
    name: "News Anchor",
    desc: "Breaking-news scrolling ticker and red accent. High-impact announcements.",
    aspect: "16:9",
    accent: "bg-red-500",
    preview: "📺",
  },
];

interface Props {
  selected: TemplateId;
  onSelect: (id: TemplateId) => void;
}

export default function TemplateSelector({ selected, onSelect }: Props) {
  return (
    <div className="space-y-3">
      <label className="text-sm font-medium text-white/70">Template</label>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {TEMPLATES.map((tpl) => {
          const active = tpl.id === selected;
          return (
            <motion.button
              key={tpl.id}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => onSelect(tpl.id)}
              className={`relative flex items-start gap-3 p-4 rounded-2xl text-left transition-all
                border ${active
                  ? "border-purple-600/70 bg-purple-900/20 shadow-[0_0_0_1px_rgba(124,58,237,0.3)]"
                  : "border-white/08 bg-white/[0.02] hover:border-white/15 hover:bg-white/[0.04]"
                }`}
            >
              {/* Active ring */}
              {active && (
                <motion.span
                  layoutId="active-ring"
                  className="absolute inset-0 rounded-2xl border-2 border-purple-500/60"
                />
              )}

              {/* Preview emoji */}
              <div className={`text-2xl flex-shrink-0 w-10 h-10 rounded-lg flex items-center justify-center ${tpl.accent} bg-opacity-20`}>
                {tpl.preview}
              </div>

              <div className="min-w-0">
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="text-sm font-semibold text-white">{tpl.name}</span>
                  <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-white/10 text-white/50 font-mono">
                    {tpl.aspect}
                  </span>
                </div>
                <p className="text-xs text-white/45 leading-snug">{tpl.desc}</p>
              </div>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
