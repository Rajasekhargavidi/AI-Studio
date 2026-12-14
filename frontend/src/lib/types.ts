export type TemplateId =
  | "minimal_pro"
  | "social_burst"
  | "corporate"
  | "podcast"
  | "news_anchor";

export interface Template {
  id: TemplateId;
  name: string;
  desc: string;
  aspect: string;   // "16:9" | "1:1"
  accent: string;   // tailwind color class
  preview: string;  // emoji stand-in
}

export interface JobStatus {
  id: string;
  status: "queued" | "running" | "done" | "error";
  progress: number;        // 0–100
  stage: string;
  output_path?: string;
  error?: string;
  created_at: number;
  finished_at?: number;
}

export interface GeneratePayload {
  photo_path: string;
  voice_path: string;
  script: string;
  template: TemplateId;
  title: string;
  enhance_face: boolean;
  head_motion: "still" | "natural" | "expressive";
}
