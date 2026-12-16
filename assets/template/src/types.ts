export type TransitionKind = "zoomFlash" | "whipPan" | "lightDissolve" | "glitchCut" | "none";

export type IntroTemplateKind =
  | "none"
  | "page_flip"
  | "unfold"
  | "horizontal_feather"
  | "vertical_feather"
  | "staircase_mask";

export interface InstanceMeta {
  title: string;
  subtitle?: string;
  stylePreset?: string;
  introTemplate?: IntroTemplateKind;
  introDurationFrames?: number;
  accentColor?: string;
}

export interface SceneItem {
  id: number;
  key: string;
  punch?: string;
  voiceover: string;
  visual?: string;
  imagePrompt?: string;
  videoPrompt?: string;
  audioFile: string;
  mediaFile?: string; // relative to public/, e.g. "media/shot_001.png"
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
