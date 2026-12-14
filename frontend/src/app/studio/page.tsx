"use client";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronRight, ChevronLeft, Rocket, Settings2 } from "lucide-react";

import BackendConfig    from "@/components/BackendConfig";
import PhotoUpload      from "@/components/PhotoUpload";
import VoiceRecorder    from "@/components/VoiceRecorder";
import ScriptEditor     from "@/components/ScriptEditor";
import TemplateSelector from "@/components/TemplateSelector";
import GenerationProgress from "@/components/GenerationProgress";
import VideoPreview     from "@/components/VideoPreview";

import { startGeneration } from "@/lib/api";
import { TemplateId, GeneratePayload } from "@/lib/types";

type Step = "setup" | "generating" | "done" | "error";

export default function StudioPage() {
  // ── Form state ──────────────────────────────────────────────────────
  const [photoPath,  setPhotoPath]  = useState("");
  const [voicePath,  setVoicePath]  = useState("");
  const [photoPreview, setPhotoPreview] = useState("");
  const [script,     setScript]     = useState("");
  const [title,      setTitle]      = useState("");
  const [template,   setTemplate]   = useState<TemplateId>("minimal_pro");

  // Advanced
  const [enhance,    setEnhance]    = useState(true);
  const [motion_,    setMotion_]    = useState<"still"|"natural"|"expressive">("natural");
  const [showAdv,    setShowAdv]    = useState(false);

  // ── Status ──────────────────────────────────────────────────────────
  const [step,       setStep]       = useState<Step>("setup");
  const [jobId,      setJobId]      = useState("");
  const [videoSrc,   setVideoSrc]   = useState("");
  const [errorMsg,   setErrorMsg]   = useState("");
  const [submitting, setSubmitting] = useState(false);

  // ── Validation ──────────────────────────────────────────────────────
  const canGenerate = photoPath && voicePath && script.trim().length > 10;

  const handleGenerate = async () => {
    if (!canGenerate) return;
    setSubmitting(true);
    try {
      const payload: GeneratePayload = {
        photo_path:   photoPath,
        voice_path:   voicePath,
        script:       script.trim(),
        template,
        title:        title.trim(),
        enhance_face: enhance,
        head_motion:  motion_,
      };
      const { job_id } = await startGeneration(payload);
      setJobId(job_id);
      setStep("generating");
    } catch (e: any) {
      setErrorMsg(e.message);
      setStep("error");
    } finally {
      setSubmitting(false);
    }
  };

  const reset = () => {
    setStep("setup");
    setJobId("");
    setVideoSrc("");
    setErrorMsg("");
  };

  return (
    <div className="min-h-screen bg-[#080812]">
      {/* Nav */}
      <nav className="border-b border-white/[0.06] px-6 py-4 flex items-center justify-between max-w-6xl mx-auto">
        <a href="/" className="text-sm font-semibold text-white/70 hover:text-white transition flex items-center gap-2">
          <span className="text-purple-400">◈</span> AI Avatar Studio
        </a>
        <BackendConfig />
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-10">
        <AnimatePresence mode="wait">

          {/* ── Setup Form ─────────────────────────────────────────── */}
          {step === "setup" && (
            <motion.div
              key="setup"
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="space-y-10"
            >
              <div>
                <h1 className="text-3xl font-extrabold text-white mb-1">Create Video</h1>
                <p className="text-white/40 text-sm">Upload your photo + voice, write a script, pick a template.</p>
              </div>

              {/* Row 1: photo + voice */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div className="glass rounded-2xl p-6">
                  <PhotoUpload
                    onUploaded={(path, preview) => { setPhotoPath(path); setPhotoPreview(preview); }}
                    serverPath={photoPath}
                  />
                </div>
                <div className="glass rounded-2xl p-6">
                  <VoiceRecorder
                    onUploaded={setVoicePath}
                    serverPath={voicePath}
                  />
                </div>
              </div>

              {/* Row 2: script */}
              <div className="glass rounded-2xl p-6">
                <ScriptEditor
                  value={script}
                  onChange={setScript}
                  title={title}
                  onTitleChange={setTitle}
                />
              </div>

              {/* Row 3: templates */}
              <div className="glass rounded-2xl p-6">
                <TemplateSelector selected={template} onSelect={setTemplate} />
              </div>

              {/* Advanced toggle */}
              <div className="glass rounded-2xl p-6">
                <button
                  onClick={() => setShowAdv((v) => !v)}
                  className="flex items-center gap-2 text-sm text-white/50 hover:text-white/80 transition"
                >
                  <Settings2 size={15} />
                  Advanced settings
                  <ChevronRight size={15} className={`transition-transform ${showAdv ? "rotate-90" : ""}`} />
                </button>

                {showAdv && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-6"
                  >
                    {/* Face enhance */}
                    <div>
                      <label className="text-sm text-white/60 block mb-2">Face Enhancement (GFPGAN)</label>
                      <div className="flex gap-2">
                        {([true, false] as const).map((v) => (
                          <button
                            key={String(v)}
                            onClick={() => setEnhance(v)}
                            className={`px-4 py-1.5 rounded-lg text-sm transition ${
                              enhance === v
                                ? "bg-purple-700/60 border border-purple-600/60 text-white"
                                : "bg-white/[0.04] border border-white/08 text-white/40 hover:text-white/70"
                            }`}
                          >
                            {v ? "On (recommended)" : "Off (faster)"}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Head motion */}
                    <div>
                      <label className="text-sm text-white/60 block mb-2">Head Motion</label>
                      <div className="flex gap-2">
                        {(["still","natural","expressive"] as const).map((v) => (
                          <button
                            key={v}
                            onClick={() => setMotion_(v)}
                            className={`px-3 py-1.5 rounded-lg text-sm capitalize transition ${
                              motion_ === v
                                ? "bg-purple-700/60 border border-purple-600/60 text-white"
                                : "bg-white/[0.04] border border-white/08 text-white/40 hover:text-white/70"
                            }`}
                          >
                            {v}
                          </button>
                        ))}
                      </div>
                    </div>
                  </motion.div>
                )}
              </div>

              {/* Generate button */}
              <div className="flex items-center gap-4">
                <motion.button
                  whileHover={canGenerate ? { scale: 1.02 } : {}}
                  whileTap={canGenerate ? { scale: 0.98 } : {}}
                  onClick={handleGenerate}
                  disabled={!canGenerate || submitting}
                  className={`btn-glow flex items-center gap-2 px-8 py-3.5 rounded-xl font-semibold text-base text-white
                    transition disabled:opacity-40 disabled:cursor-not-allowed`}
                >
                  {submitting
                    ? <div className="animate-spin h-4 w-4 rounded-full border-b-2 border-white" />
                    : <Rocket size={18} />
                  }
                  {submitting ? "Starting…" : "Generate Video"}
                </motion.button>

                {!canGenerate && (
                  <p className="text-xs text-white/35">
                    {!photoPath && "↑ Upload a photo  "}
                    {!voicePath && "↑ Add a voice sample  "}
                    {script.trim().length <= 10 && "↑ Write a script"}
                  </p>
                )}
              </div>
            </motion.div>
          )}

          {/* ── Generating ─────────────────────────────────────────── */}
          {step === "generating" && (
            <motion.div
              key="generating"
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="max-w-2xl mx-auto space-y-8 mt-20"
            >
              <div className="text-center">
                <div className="inline-block mb-4 text-5xl animate-pulse_soft">🎬</div>
                <h2 className="text-2xl font-bold text-white mb-2">Generating your video</h2>
                <p className="text-white/40 text-sm">
                  First run takes longer (model loading). Subsequent videos are faster.
                </p>
              </div>

              <div className="glass rounded-2xl p-6">
                <GenerationProgress
                  jobId={jobId}
                  onDone={(src, id) => { setVideoSrc(src); setStep("done"); }}
                  onError={(msg) => { setErrorMsg(msg); setStep("error"); }}
                />
              </div>

              {/* Preview of photo while waiting */}
              {photoPreview && (
                <div className="flex justify-center">
                  <div className="relative w-32 h-32 rounded-full overflow-hidden border-2 border-purple-600/50">
                    <img src={photoPreview} alt="Your avatar" className="w-full h-full object-cover" />
                    <div className="absolute inset-0 flex items-end justify-center pb-2">
                      <div className="flex gap-0.5 items-end h-5">
                        {Array.from({ length: 8 }).map((_, i) => (
                          <div key={i} className="wave-bar" style={{ animationDelay: `${i * 0.1}s`, height: "4px" }} />
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </motion.div>
          )}

          {/* ── Done ───────────────────────────────────────────────── */}
          {step === "done" && (
            <motion.div
              key="done"
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              className="max-w-3xl mx-auto"
            >
              <VideoPreview videoSrc={videoSrc} jobId={jobId} onReset={reset} />
            </motion.div>
          )}

          {/* ── Error ──────────────────────────────────────────────── */}
          {step === "error" && (
            <motion.div
              key="error"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="max-w-2xl mx-auto mt-20 glass rounded-2xl p-8 text-center space-y-4"
            >
              <div className="text-4xl">⚠️</div>
              <h2 className="text-xl font-bold text-red-300">Generation failed</h2>
              <p className="text-sm text-white/50">{errorMsg}</p>
              <button
                onClick={reset}
                className="btn-glow inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold text-white"
              >
                <ChevronLeft size={16} /> Back to Studio
              </button>
            </motion.div>
          )}

        </AnimatePresence>
      </main>
    </div>
  );
}
