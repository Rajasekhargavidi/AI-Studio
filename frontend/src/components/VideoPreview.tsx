"use client";
import { motion } from "framer-motion";
import { Download, Share2, RotateCcw } from "lucide-react";
import { downloadUrl } from "@/lib/api";

interface Props {
  videoSrc: string;
  jobId: string;
  onReset: () => void;
}

export default function VideoPreview({ videoSrc, jobId, onReset }: Props) {
  const handleShare = async () => {
    if (navigator.share) {
      await navigator.share({ title: "AI Avatar Video", url: window.location.href });
    } else {
      await navigator.clipboard.writeText(window.location.origin + videoSrc);
      alert("Video URL copied to clipboard!");
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-4"
    >
      <h3 className="text-lg font-semibold text-white">Your video is ready 🎉</h3>

      {/* Video player */}
      <div className="relative rounded-2xl overflow-hidden border border-white/10 bg-black">
        <video
          src={videoSrc}
          controls
          autoPlay={false}
          className="w-full max-h-[480px] object-contain"
        />
      </div>

      {/* Action bar */}
      <div className="flex gap-3 flex-wrap">
        <a
          href={downloadUrl(jobId)}
          download
          className="btn-glow flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold text-white"
        >
          <Download size={16} /> Download MP4
        </a>

        <button
          onClick={handleShare}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium
                     bg-white/[0.06] border border-white/10 text-white/80 hover:bg-white/[0.1] transition"
        >
          <Share2 size={16} /> Share
        </button>

        <button
          onClick={onReset}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium
                     bg-white/[0.04] border border-white/08 text-white/50 hover:text-white/80 transition"
        >
          <RotateCcw size={16} /> New video
        </button>
      </div>

      <p className="text-xs text-white/25">
        Share responsibly — consider adding an AI-generated label as required by some platform policies.
      </p>
    </motion.div>
  );
}
