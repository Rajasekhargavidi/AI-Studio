"use client";
import { useCallback, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Mic, MicOff, Upload, CheckCircle, Trash2 } from "lucide-react";
import { useDropzone } from "react-dropzone";
import { uploadVoice } from "@/lib/api";

interface Props {
  onUploaded: (path: string) => void;
  serverPath: string | null;
}

export default function VoiceRecorder({ onUploaded, serverPath }: Props) {
  const [recording, setRecording] = useState(false);
  const [loading, setLoading] = useState(false);
  const [fileName, setFileName] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [seconds, setSeconds] = useState(0);

  const mediaRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);
  const timerRef = useRef<number | null>(null);

  // ── Record ──────────────────────────────────────────────────────────
  const startRecording = async () => {
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mr = new MediaRecorder(stream, { mimeType: "audio/webm" });
      chunksRef.current = [];
      mr.ondataavailable = (e) => chunksRef.current.push(e.data);
      mr.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        const file = new File([blob], "voice_sample.webm", { type: "audio/webm" });
        await uploadAndSet(file, "Recorded clip");
      };
      mr.start(100);
      mediaRef.current = mr;
      setRecording(true);
      setSeconds(0);
      timerRef.current = window.setInterval(() => setSeconds((s) => s + 1), 1000);
    } catch (e: any) {
      setError("Microphone access denied: " + e.message);
    }
  };

  const stopRecording = () => {
    mediaRef.current?.stop();
    mediaRef.current?.stream?.getTracks().forEach((t) => t.stop());
    setRecording(false);
    if (timerRef.current) clearInterval(timerRef.current);
  };

  // ── Upload from file ─────────────────────────────────────────────────
  const onDrop = useCallback(async (files: File[]) => {
    const file = files[0];
    if (file) await uploadAndSet(file, file.name);
  }, []);

  const uploadAndSet = async (file: File, label: string) => {
    setLoading(true);
    setError(null);
    try {
      const { path } = await uploadVoice(file);
      setFileName(label);
      onUploaded(path);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "audio/*": [".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"] },
    maxFiles: 1,
    noClick: recording,
  });

  const clear = () => { setFileName(null); onUploaded(""); };

  return (
    <div className="space-y-3">
      <label className="text-sm font-medium text-white/70">Voice Sample</label>
      <p className="text-xs text-white/35">
        Record 10–30 s of natural speech (no music/noise), or upload a WAV/MP3 file.
      </p>

      {/* Waveform bars while recording */}
      <AnimatePresence>
        {recording && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="flex items-end gap-0.5 h-8"
          >
            {Array.from({ length: 24 }).map((_, i) => (
              <div
                key={i}
                className="wave-bar"
                style={{ animationDelay: `${i * 0.07}s` }}
              />
            ))}
            <span className="ml-3 text-sm text-cyan-400 font-mono">{seconds}s</span>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="flex gap-3 flex-wrap">
        {/* Record button */}
        <button
          onClick={recording ? stopRecording : startRecording}
          disabled={loading}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium transition-all
            ${recording
              ? "bg-red-500/90 hover:bg-red-500 text-white animate-pulse_soft"
              : "bg-white/[0.06] hover:bg-white/[0.1] border border-white/10 text-white/80"
            }`}
        >
          {recording ? <MicOff size={16} /> : <Mic size={16} />}
          {recording ? `Stop (${seconds}s)` : "Record"}
        </button>

        {/* Upload button */}
        <div
          {...getRootProps()}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium cursor-pointer transition-all
            border border-dashed
            ${isDragActive
              ? "border-purple-500 bg-purple-900/20 text-purple-300"
              : "border-white/10 bg-white/[0.03] hover:border-white/20 text-white/60"
            }`}
        >
          <input {...getInputProps()} />
          {loading
            ? <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-purple-500" />
            : <Upload size={16} />
          }
          {loading ? "Uploading…" : "Upload file"}
        </div>
      </div>

      {/* Uploaded badge */}
      {fileName && serverPath && (
        <motion.div
          initial={{ opacity: 0, x: -8 }}
          animate={{ opacity: 1, x: 0 }}
          className="flex items-center gap-2 text-sm text-green-400"
        >
          <CheckCircle size={16} />
          <span className="truncate max-w-[200px]">{fileName}</span>
          <button onClick={clear} className="text-white/30 hover:text-red-400 transition">
            <Trash2 size={14} />
          </button>
        </motion.div>
      )}

      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  );
}
