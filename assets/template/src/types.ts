export type TransitionKind = "zoomFlash" | "whipPan" | "lightDissolve" | "glitchCut" | "none";

export interface InstanceMeta {
  title: string;
  subtitle: string;
  difficulty: string; // e.g. "★★★★★" or "S级 · 逆袭副本"
  seal: string; // 2-4 Chinese chars e.g. "人生副本"
  closingLine: string;
  settlementTags?: string[]; // e.g. ["心智 +50", "破局 +100", "新主线已解锁"]
  accentColor?: string; // default "#F5B942"
}

export interface SceneItem {
  key: string;
  chapter?: string; // e.g. "STAGE 01 · 副本开启"
  objective?: string; // e.g. "主线任务：打破平庸循环"
  text: string;
  caption: string;
  audioFile: string;
  mediaFile?: string; // relative to public/, e.g. "media/scene1.mp4" or "media/scene1.jpg"
  mediaType?: "video" | "image" | "none";
  startFrame: number;
  durationFrames: number;
  audioDurationSec: number;
  transitionIn?: TransitionKind;
  zoomFrom?: number;
  zoomTo?: number;
  panXFrom?: number;
  panXTo?: number;
  highlightWords?: string[];
}

export interface SubtitleCue {
  index: number;
  startFrame: number;
  endFrame: number;
  startSec: number;
  endSec: number;
  text: string;
  highlights?: string[];
}

export interface TimelineData {
  fps: number;
  width: number;
  height: number;
  totalFrames: number;
  meta: InstanceMeta;
  scenes: SceneItem[];
  subtitles: SubtitleCue[];
}
