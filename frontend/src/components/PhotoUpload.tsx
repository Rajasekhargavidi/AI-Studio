"use client";
import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { motion, AnimatePresence } from "framer-motion";
import { ImageIcon, X, CheckCircle } from "lucide-react";
import { uploadPhoto } from "@/lib/api";

interface Props {
  onUploaded: (path: string, preview: string) => void;
  serverPath: string | null;
}

export default function PhotoUpload({ onUploaded, serverPath }: Props) {
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    async (files: File[]) => {
      const file = files[0];
      if (!file) return;
      setError(null);
      setLoading(true);
      const localUrl = URL.createObjectURL(file);
      setPreview(localUrl);
      try {
        const { path } = await uploadPhoto(file);
        onUploaded(path, localUrl);
      } catch (e: any) {
        setError(e.message);
        setPreview(null);
      } finally {
        setLoading(false);
      }
    },
    [onUploaded]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".jpg", ".jpeg", ".png", ".webp"] },
    maxFiles: 1,
  });

  return (
    <div className="space-y-3">
      <label className="text-sm font-medium text-white/70">Avatar Photo</label>

      <AnimatePresence mode="wait">
        {preview && serverPath ? (
          <motion.div
            key="preview"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0 }}
            className="relative group rounded-2xl overflow-hidden border border-purple-700/30 w-48 h-48"
          >
            <img src={preview} alt="Avatar" className="w-full h-full object-cover" />
            <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
              <button
                onClick={() => { setPreview(null); onUploaded("", ""); }}
                className="p-2 rounded-full bg-red-500/80 hover:bg-red-500 transition"
              >
                <X size={16} />
              </button>
            </div>
            <div className="absolute bottom-2 right-2 bg-green-500 rounded-full p-0.5">
              <CheckCircle size={14} />
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            {...(getRootProps() as any)}
            className={`flex flex-col items-center justify-center w-48 h-48 rounded-2xl border-2 border-dashed
              cursor-pointer transition-all select-none
              ${isDragActive
                ? "border-purple-500 bg-purple-900/20"
                : "border-white/15 bg-white/[0.02] hover:border-purple-600/50 hover:bg-white/[0.04]"
              }`}
          >
            <input {...getInputProps()} />
            {loading ? (
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-500" />
            ) : (
              <>
                <ImageIcon size={28} className="text-white/30 mb-2" />
                <p className="text-xs text-white/40 text-center px-3 leading-relaxed">
                  {isDragActive ? "Drop it here" : "Drag & drop or click\nJPG / PNG / WebP"}
                </p>
              </>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {error && <p className="text-xs text-red-400">{error}</p>}
      <p className="text-xs text-white/30">
        Tip: front-facing photo, good lighting, plain or blurred background works best.
      </p>
    </div>
  );
}

