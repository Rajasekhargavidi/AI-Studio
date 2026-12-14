"use client";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Settings, CheckCircle, AlertCircle, ExternalLink, X } from "lucide-react";
import { getBackendUrl, setBackendUrl, checkHealth } from "@/lib/api";

interface Props {
  onStatusChange?: (ok: boolean) => void;
}

export default function BackendConfig({ onStatusChange }: Props) {
  const [open,     setOpen]     = useState(false);
  const [url,      setUrl]      = useState("");
  const [saved,    setSaved]    = useState("");
  const [status,   setStatus]   = useState<"idle"|"checking"|"ok"|"error">("idle");
  const [errorMsg, setErrorMsg] = useState("");

  useEffect(() => {
    const stored = getBackendUrl();
    setUrl(stored);
    setSaved(stored);
    if (stored) pingBackend(stored);
  }, []);

  const pingBackend = async (target?: string) => {
    setStatus("checking");
    setErrorMsg("");
    // Temporarily apply URL for the check
    const prev = getBackendUrl();
    if (target !== undefined) setBackendUrl(target);
    try {
      const h = await checkHealth();
      setStatus("ok");
      setSaved(target ?? prev);
      onStatusChange?.(true);
    } catch (e: any) {
      setStatus("error");
      setErrorMsg(e.message);
      onStatusChange?.(false);
      // Restore previous if check failed
      if (target !== undefined) setBackendUrl(prev);
    }
  };

  const handleSave = () => {
    setBackendUrl(url);
    setSaved(url);
    pingBackend(url);
    setOpen(false);
  };

  const handleClear = () => {
    setUrl("");
    setBackendUrl("");
    setSaved("");
    setStatus("idle");
    onStatusChange?.(false);
  };

  const statusIcon = {
    idle:     <div className="w-2 h-2 rounded-full bg-white/20" />,
    checking: <div className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse" />,
    ok:       <div className="w-2 h-2 rounded-full bg-green-400" />,
    error:    <div className="w-2 h-2 rounded-full bg-red-400" />,
  }[status];

  return (
    <>
      {/* Trigger button */}
      <button
        onClick={() => setOpen(true)}
        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs
                   bg-white/[0.04] border border-white/08 text-white/40
                   hover:text-white/70 hover:border-white/15 transition-all"
        title="Configure backend URL"
      >
        <Settings size={13} />
        {statusIcon}
        {status === "ok" ? "Connected" : status === "error" ? "Disconnected" : "Backend"}
      </button>

      {/* Modal */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60"
            onClick={(e) => e.target === e.currentTarget && setOpen(false)}
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0, y: 12 }}
              animate={{ scale: 1, opacity: 1, y: 0 }}
              exit={{ scale: 0.95, opacity: 0 }}
              className="glass rounded-2xl p-6 w-full max-w-lg space-y-5 shadow-2xl"
            >
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-white">Backend Configuration</h2>
                <button onClick={() => setOpen(false)} className="text-white/40 hover:text-white transition">
                  <X size={18} />
                </button>
              </div>

              {/* Explanation */}
              <div className="bg-purple-900/20 border border-purple-800/30 rounded-xl p-4 text-xs text-white/60 space-y-1">
                <p className="font-medium text-purple-300">How it works</p>
                <p>The AI models run in <strong className="text-white">Google Colab</strong> (free T4 GPU). Open the notebook, run all cells, then paste the public tunnel URL here.</p>
                <a
                  href="https://colab.research.google.com"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-purple-400 hover:text-purple-300 mt-1"
                >
                  Open Google Colab <ExternalLink size={11} />
                </a>
              </div>

              {/* URL input */}
              <div>
                <label className="text-sm text-white/60 block mb-2">
                  Colab Backend URL
                  <span className="text-white/30 ml-1">(e.g. https://abc-123.trycloudflare.com)</span>
                </label>
                <input
                  type="url"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://xxxx-xxxx.trycloudflare.com"
                  className="w-full bg-white/[0.04] border border-white/10 rounded-xl px-4 py-2.5
                             text-sm text-white placeholder-white/20 focus:outline-none
                             focus:border-purple-600/60 transition-colors font-mono"
                  onKeyDown={(e) => e.key === "Enter" && handleSave()}
                />
              </div>

              {/* Status */}
              {status !== "idle" && (
                <div className={`flex items-center gap-2 text-xs rounded-lg px-3 py-2
                  ${status === "ok"       ? "bg-green-900/20 text-green-300" :
                    status === "error"    ? "bg-red-900/20 text-red-300" :
                    "bg-white/[0.04] text-white/40"}`}
                >
                  {status === "ok"      && <CheckCircle size={14} />}
                  {status === "error"   && <AlertCircle size={14} />}
                  {status === "checking" && <div className="w-3 h-3 rounded-full border border-current border-t-transparent animate-spin" />}
                  {status === "ok"      && "Connected — backend is healthy"}
                  {status === "error"   && (errorMsg || "Cannot reach backend")}
                  {status === "checking" && "Checking connection…"}
                </div>
              )}

              {/* Actions */}
              <div className="flex gap-3 pt-1">
                <button
                  onClick={handleSave}
                  disabled={!url.trim() || status === "checking"}
                  className="btn-glow flex-1 py-2.5 rounded-xl text-sm font-semibold text-white
                             disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  {status === "checking" ? "Connecting…" : "Save & Connect"}
                </button>
                {saved && (
                  <button
                    onClick={handleClear}
                    className="px-4 py-2.5 rounded-xl text-sm text-white/40 hover:text-red-300
                               border border-white/08 hover:border-red-800/40 transition"
                  >
                    Clear
                  </button>
                )}
              </div>

              {/* Local dev note */}
              <p className="text-xs text-white/25 text-center">
                Leave empty for local development (backend on localhost:8000)
              </p>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
