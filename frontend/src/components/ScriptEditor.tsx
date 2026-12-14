"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { Wand2 } from "lucide-react";

interface Props {
  value: string;
  onChange: (v: string) => void;
  title: string;
  onTitleChange: (v: string) => void;
}

const EXAMPLES = [
  "Welcome to our latest update! We're thrilled to share the exciting new features we've been building for you.",
  "Hey everyone! Today I'm going to walk you through five strategies that helped us triple our engagement in just 30 days.",
  "This quarter we achieved record growth across all our key metrics. Here's a quick summary of what we accomplished.",
];

const MAX = 1500;

export default function ScriptEditor({ value, onChange, title, onTitleChange }: Props) {
  const [focused, setFocused] = useState(false);
  const remaining = MAX - value.length;
  const tooLong = remaining < 0;

  return (
    <div className="space-y-4">
      {/* Video title */}
      <div>
        <label className="text-sm font-medium text-white/70 block mb-2">Video Title <span className="text-white/30">(shown in template)</span></label>
        <input
          type="text"
          value={title}
          onChange={(e) => onTitleChange(e.target.value)}
          placeholder="e.g. Q3 Product Update — October 2026"
          className="w-full bg-white/[0.03] border border-white/10 rounded-xl px-4 py-2.5
                     text-sm text-white placeholder-white/25 focus:outline-none focus:border-purple-600/60
                     transition-colors"
        />
      </div>

      {/* Script textarea */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-white/70">Script</label>
          <span className={`text-xs font-mono ${tooLong ? "text-red-400" : "text-white/30"}`}>
            {remaining} / {MAX} chars
          </span>
        </div>

        <div className={`relative rounded-2xl transition-shadow ${focused ? "shadow-[0_0_0_2px_rgba(124,58,237,0.5)]" : ""}`}>
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value.slice(0, MAX))}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            rows={6}
            placeholder="Type or paste your script here…&#10;&#10;Tip: write as you would naturally speak — no bullet points, commas for pauses."
            className="w-full bg-white/[0.03] border border-white/10 rounded-2xl px-4 py-3
                       text-sm text-white placeholder-white/25 leading-relaxed resize-y
                       focus:outline-none transition-colors"
          />
        </div>

        {tooLong && (
          <p className="text-xs text-red-400 mt-1">Script exceeds {MAX} characters — shorten it or split into multiple videos.</p>
        )}
      </div>

      {/* Example prompts */}
      <div>
        <p className="text-xs text-white/35 mb-2 flex items-center gap-1">
          <Wand2 size={12} /> Quick examples:
        </p>
        <div className="flex flex-wrap gap-2">
          {EXAMPLES.map((ex, i) => (
            <motion.button
              key={i}
              whileTap={{ scale: 0.97 }}
              onClick={() => onChange(ex)}
              className="text-xs px-3 py-1.5 rounded-lg bg-white/[0.04] border border-white/10
                         text-white/50 hover:text-white/80 hover:border-purple-700/40 transition-all
                         text-left truncate max-w-[260px]"
            >
              {ex.slice(0, 60)}…
            </motion.button>
          ))}
        </div>
      </div>
    </div>
  );
}
