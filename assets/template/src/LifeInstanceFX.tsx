import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { IntroTemplateKind, SubtitleCue } from "./types";

const FONT_STACK =
  '"Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", system-ui, sans-serif';

/**
 * 5 Original rensheng-fuben Intro Templates:
 * - page_flip (翻页快切)
 * - unfold (展开快切)
 * - horizontal_feather (横向羽化快闪)
 * - vertical_feather (纵向羽化快闪)
 * - staircase_mask (阶梯遮罩接力)
 */
export const IntroMontageOverlay: React.FC<{
  template: IntroTemplateKind;
  images: string[];
  durationFrames: number;
  title?: string;
}> = ({ template, images, durationFrames, title }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  if (template === "none" || images.length === 0 || durationFrames <= 0) return null;

  const usable = images.slice(0, Math.min(6, images.length));
  const segLen = Math.max(6, Math.floor(durationFrames / usable.length));
  const idx = Math.min(usable.length - 1, Math.floor(frame / segLen));
  const localFrame = frame - idx * segLen;
  const p = interpolate(localFrame, [0, Math.min(8, segLen)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  const fadeOut = interpolate(frame, [durationFrames - 8, durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  let clipPath: string | undefined;
  let transform = "scale(1.04)";

  if (template === "page_flip") {
    const rotY = interpolate(p, [0, 1], [-72, 0]);
    const scale = interpolate(p, [0, 1], [1.12, 1.02]);
    transform = `perspective(1200px) rotateY(${rotY.toFixed(1)}deg) scale(${scale.toFixed(3)})`;
  } else if (template === "unfold") {
    const insetX = interpolate(p, [0, 1], [48, 0]);
    clipPath = `inset(0% ${insetX.toFixed(1)}% 0% ${insetX.toFixed(1)}%)`;
    transform = `scale(${interpolate(p, [0, 1], [1.14, 1.02]).toFixed(3)})`;
  } else if (template === "horizontal_feather") {
    const tx = interpolate(p, [0, 1], [width * 0.28, 0]);
    transform = `translateX(${tx.toFixed(1)}px) scale(1.06)`;
  } else if (template === "vertical_feather") {
    const ty = interpolate(p, [0, 1], [height * 0.22, 0]);
    transform = `translateY(${ty.toFixed(1)}px) scale(1.06)`;
  } else if (template === "staircase_mask") {
    const step = Math.floor(p * 4) / 4;
    const insetTop = Math.max(0, (1 - step) * 65);
    clipPath = `inset(${insetTop.toFixed(1)}% 0% 0% 0%)`;
    transform = `scale(${interpolate(p, [0, 1], [1.1, 1.02]).toFixed(3)})`;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000", opacity: fadeOut, overflow: "hidden" }}>
      <Img
        src={staticFile(usable[idx])}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform,
          clipPath,
        }}
      />
      {title && (
        <AbsoluteFill
          style={{
            justifyContent: "center",
            alignItems: "center",
            pointerEvents: "none",
            background: "rgba(0,0,0,0.22)",
          }}
        >
          <div
            style={{
              fontFamily: FONT_STACK,
              fontSize: height > width ? 72 : 68,
              fontWeight: 900,
              color: "#FFFFFF",
              textAlign: "center",
              padding: "0 64px",
              letterSpacing: 3,
              WebkitTextStroke: "4px #0B0D12",
              paintOrder: "stroke fill",
              textShadow: "0 8px 28px rgba(0,0,0,0.85)",
            }}
          >
            {title}
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

/**
 * Broadcast-grade bold white-with-black-outline subtitles
 * matching the minimalist white-faced cartoon (极简大白脸) style.
 */
export const CinemaSubtitles: React.FC<{
  subtitles: SubtitleCue[];
  accent?: string;
}> = ({ subtitles, accent = "#FFD666" }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;

  const active = subtitles.find((c) => frame >= c.startFrame && frame <= c.endFrame);
  if (!active) return null;

  const fadeIn = interpolate(frame, [active.startFrame, active.startFrame + 3], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const fadeOut = interpolate(frame, [active.endFrame - 3, active.endFrame], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const renderHighlighted = (text: string, highlights?: string[]) => {
    if (!highlights || highlights.length === 0) return text;
    const escaped = highlights.filter(Boolean).map((h) => h.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    if (escaped.length === 0) return text;
    const regex = new RegExp(`(${escaped.join("|")})`, "g");
    const parts = text.split(regex);
    return parts.map((part, i) =>
      highlights.includes(part) ? (
        <span key={i} style={{ color: accent }}>
          {part}
        </span>
      ) : (
        <React.Fragment key={i}>{part}</React.Fragment>
      )
    );
  };

  return (
    <div
      style={{
        position: "absolute",
        bottom: isVertical ? 260 : 62,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        padding: isVertical ? "0 52px" : "0 100px",
        opacity: Math.min(fadeIn, fadeOut),
        pointerEvents: "none",
        fontFamily: FONT_STACK,
      }}
    >
      <div
        style={{
          color: "#FFFFFF",
          fontSize: isVertical ? 54 : 52,
          fontWeight: 900,
          lineHeight: 1.3,
          textAlign: "center",
          letterSpacing: 1.5,
          WebkitTextStroke: "3px #0B0D12",
          paintOrder: "stroke fill",
          textShadow:
            "0 3px 0 #0B0D12, 3px 0 0 #0B0D12, -3px 0 0 #0B0D12, 0 -3px 0 #0B0D12, 0 6px 16px rgba(0,0,0,0.75)",
        }}
      >
        {renderHighlighted(active.text, active.highlights)}
      </div>
    </div>
  );
};
