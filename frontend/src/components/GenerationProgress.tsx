"use client";
import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import { getJob, downloadUrl, outputVideoUrl } from "@/lib/api";
import { JobStatus } from "@/lib/types";

interface Props {
  jobId: string;
  onDone: (videoSrc: string, jobId: string) => void;
  onError: (msg: string) => void;
}

const STAGES = [
  { label: "Cloning voice", at: 15 },
  { label: "Synthesising speech", at: 35 },
  { label: "Generating lipsync", at: 80 },
  { label: "Applying template", at: 95 },
  { label: "Finalising", at: 100 },
];

export default function GenerationProgress({ jobId, onDone, onError }: Props) {
  const [job, setJob] = useState<JobStatus | null>(null);

  useEffect(() => {
    let interval: ReturnType<typeof setInterval>;
    const poll = async () => {
      try {
        const j = await getJob(jobId);
        setJob(j);
        if (j.status === "done" && j.output_path) {
          clearInterval(interval);
          onDone(outputVideoUrl(j.output_path), jobId);
        }
        if (j.status === "error") {
          clearInterval(interval);
          onError(j.error ?? "Unknown error");
        }
      } catch (e: any) {
        clearInterval(interval);
        onError(e.message);
      }
    };
    poll();
    interval = setInterval(poll, 2000);
    return () => clearInterval(interval);
  }, [jobId]);

  if (!job) return <div className="flex items-center gap-2 text-white/40"><Loader2 size={16} className="animate-spin" /> Connecting…</div>;

  const pct = job.progress;
  const done = job.status === "done";
  const err  = job.status === "error";

  return (
    <div className="space-y-4">
      {/* Progress bar */}
      <div className="relative h-2 bg-white/[0.06] rounded-full overflow-hidden">
        <motion.div
          className={`absolute left-0 top-0 h-full rounded-full ${err ? "bg-red-500" : "bg-gradient-to-r from-purple-600 to-blue-500"}`}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        />
      </div>

      {/* Stage label */}
      <div className="flex items-center gap-2 text-sm">
        {err
          ? <AlertCircle size={16} className="text-red-400" />
          : done
            ? <CheckCircle size={16} className="text-green-400" />
            : <Loader2 size={16} className="text-purple-400 animate-spin" />
        }
        <span className={done ? "text-green-300" : err ? "text-red-300" : "text-white/70"}>
          {job.stage}
        </span>
        <span className="ml-auto font-mono text-xs text-white/30">{pct}%</span>
      </div>

      {/* Stage steps */}
      <div className="flex gap-2 flex-wrap">
        {STAGES.map((s) => {
          const reached = pct >= s.at || done;
          return (
            <span
              key={s.label}
              className={`text-xs px-2.5 py-1 rounded-full border transition-all ${
                reached
                  ? "border-purple-600/50 bg-purple-900/30 text-purple-300"
                  : "border-white/08 bg-white/[0.02] text-white/25"
              }`}
            >
              {reached && "✓ "}{s.label}
            </span>
          );
        })}
      </div>

      {err && (
        <div className="p-3 rounded-xl bg-red-900/20 border border-red-800/40 text-xs text-red-300">
          {job.error}
        </div>
      )}
    </div>
  );
}
