import { GeneratePayload, JobStatus } from "./types";

const LOCAL_STORAGE_KEY = "avatar_studio_backend_url";

/**
 * Returns the backend base URL.
 * Priority:
 *   1. Value stored in localStorage (user pasted Colab URL)
 *   2. NEXT_PUBLIC_BACKEND_URL env var (set on Vercel for a fixed backend)
 *   3. "" (relative — works for local dev where next.config.js proxies /api)
 */
export function getBackendUrl(): string {
  if (typeof window !== "undefined") {
    const stored = localStorage.getItem(LOCAL_STORAGE_KEY);
    if (stored) return stored.replace(/\/$/, "");
  }
  if (process.env.NEXT_PUBLIC_BACKEND_URL) {
    return process.env.NEXT_PUBLIC_BACKEND_URL.replace(/\/$/, "");
  }
  return "";
}

export function setBackendUrl(url: string) {
  if (typeof window !== "undefined") {
    if (url.trim()) {
      localStorage.setItem(LOCAL_STORAGE_KEY, url.trim());
    } else {
      localStorage.removeItem(LOCAL_STORAGE_KEY);
    }
  }
}

function base() {
  const b = getBackendUrl();
  return b ? `${b}/api` : "/api";
}

export async function checkHealth(): Promise<{ status: string; ffmpeg: boolean; sadtalker: boolean }> {
  const url = getBackendUrl() ? `${getBackendUrl()}/health` : "/health";
  const res = await fetch(url);
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}

export async function uploadPhoto(file: File): Promise<{ path: string }> {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${base()}/upload/photo`, { method: "POST", body: fd });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadVoice(file: File): Promise<{ path: string }> {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${base()}/upload/voice`, { method: "POST", body: fd });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function startGeneration(payload: GeneratePayload): Promise<{ job_id: string }> {
  const res = await fetch(`${base()}/generate/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getJob(jobId: string): Promise<JobStatus> {
  const res = await fetch(`${base()}/jobs/${jobId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function downloadUrl(jobId: string): string {
  return `${base()}/jobs/${jobId}/download`;
}

export function outputVideoUrl(outputPath: string): string {
  const fname = outputPath.split(/[\\/]/).pop();
  const b = getBackendUrl();
  return b ? `${b}/outputs/${fname}` : `/outputs/${fname}`;
}
