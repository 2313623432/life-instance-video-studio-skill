import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { InstanceMeta, SceneItem, SubtitleCue } from "./types";

const FONT_STACK =
  '"Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", system-ui, sans-serif';

// Deterministic PRNG for flicker-free parallel Remotion rendering
function seeded(i: number, salt: number): number {
  const x = Math.sin(i * 127.1 + salt * 311.7) * 43758.5453123;
  return x - Math.floor(x);
}

/**
 * Floating cinematic dust / golden embers layer (100% deterministic).
 */
export const AtmosphereParticles: React.FC<{ accent?: string; count?: number }> = ({
  accent = "#F5B942",
  count = 26,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {Array.from({ length: count }).map((_, i) => {
        const baseX = seeded(i, 1) * width;
        const baseY = seeded(i, 2) * height;
        const speedY = 0.35 + seeded(i, 3) * 0.9;
        const driftX = Math.sin(frame * 0.025 + seeded(i, 4) * 6.28) * 18;
        const size = 2 + seeded(i, 5) * 4.2;
        const alpha = 0.18 + 0.32 * (0.5 + 0.5 * Math.sin(frame * 0.06 + i));
        const y = ((baseY - frame * speedY) % height + height) % height;
        const x = baseX + driftX;

        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: "50%",
              backgroundColor: i % 3 === 0 ? accent : "#FFF4D6",
              boxShadow: `0 0 ${size * 3}px ${accent}`,
              opacity: alpha,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/**
 * Warm anamorphic lens-flare flash on scene cuts.
 */
export const CinemaTransitionFlash: React.FC<{ flashFrames: number[]; accent?: string }> = ({
  flashFrames,
  accent = "#F5B942",
}) => {
  const frame = useCurrentFrame();

  let intensity = 0;
  for (const ff of flashFrames) {
    const dist = Math.abs(frame - ff);
    if (dist < 8) {
      const v = interpolate(dist, [0, 8], [0.55, 0], { extrapolateRight: "clamp" });
      if (v > intensity) intensity = v;
    }
  }
  if (intensity <= 0.01) return null;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        background: `radial-gradient(ellipse at 50% 50%, rgba(255,244,214,${intensity}) 0%, ${accent}44 38%, transparent 75%)`,
        mixBlendMode: "screen",
      }}
    />
  );
};

/**
 * Opening RPG/Cinema Quest Card ("[人生副本 · 已加载]")
 */
export const QuestOpeningCard: React.FC<{ meta: InstanceMeta; durationFrames: number }> = ({
  meta,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const accent = meta.accentColor || "#F5B942";

  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 150 },
  });
  const fadeOut = interpolate(frame, [durationFrames - 14, durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = interpolate(enter, [0, 1], [1.08, 1.0]);
  const lineW = interpolate(frame, [8, 28], [0, isVertical ? 680 : 880], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.exp),
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        opacity: fadeOut,
        pointerEvents: "none",
        fontFamily: FONT_STACK,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `scale(${scale})`,
          padding: "36px 56px",
          borderRadius: 18,
          background: "linear-gradient(180deg, rgba(10,12,18,0.72), rgba(10,12,18,0.48))",
          border: `1px solid ${accent}66`,
          backdropFilter: "blur(8px)",
          boxShadow: "0 20px 60px rgba(0,0,0,0.55)",
          maxWidth: isVertical ? "86%" : "72%",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            marginBottom: 14,
          }}
        >
          <span
            style={{
              padding: "4px 12px",
              borderRadius: 6,
              background: "rgba(217, 56, 41, 0.92)",
              color: "#FFF4D6",
              fontSize: isVertical ? 24 : 20,
              fontWeight: 800,
              letterSpacing: 3,
            }}
          >
            {meta.seal || "人生副本"}
          </span>
          <span
            style={{
              color: accent,
              fontSize: isVertical ? 24 : 20,
              fontWeight: 700,
              letterSpacing: 2,
            }}
          >
            {meta.difficulty || "S级 · 破局副本"}
          </span>
        </div>

        <div
          style={{
            fontSize: isVertical ? 68 : 76,
            fontWeight: 900,
            color: "#FFFFFF",
            textAlign: "center",
            letterSpacing: 4,
            lineHeight: 1.18,
            textShadow: "0 6px 28px rgba(0,0,0,0.8)",
          }}
        >
          {meta.title}
        </div>

        <div
          style={{
            width: lineW,
            height: 3,
            marginTop: 20,
            marginBottom: 18,
            background: `linear-gradient(90deg, transparent, ${accent}, transparent)`,
          }}
        />

        <div
          style={{
            fontSize: isVertical ? 30 : 28,
            fontWeight: 600,
            color: "#E8ECF2",
            textAlign: "center",
            letterSpacing: 2,
            opacity: interpolate(frame, [14, 26], [0, 0.95], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            }),
          }}
        >
          {meta.subtitle}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * Top-left RPG Instance HUD showing chapter, quest objective, and progress bar.
 */
export const InstanceHudOverlay: React.FC<{
  meta: InstanceMeta;
  scenes: SceneItem[];
  totalFrames: number;
}> = ({ meta, scenes, totalFrames }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  const accent = meta.accentColor || "#F5B942";

  const activeScene =
    scenes.find((s) => frame >= s.startFrame && frame < s.startFrame + s.durationFrames) ||
    scenes[scenes.length - 1];

  const progressPct = Math.min(100, Math.max(0, (frame / Math.max(1, totalFrames)) * 100));
  const fade = interpolate(frame, [0, 15, totalFrames - 15, totalFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: isVertical ? 84 : 74,
        left: isVertical ? 44 : 56,
        opacity: fade * 0.92,
        fontFamily: FONT_STACK,
        pointerEvents: "none",
        display: "flex",
        flexDirection: "column",
        gap: 8,
        padding: "12px 18px",
        borderRadius: 10,
        background: "rgba(10, 12, 18, 0.52)",
        borderLeft: `4px solid ${accent}`,
        backdropFilter: "blur(6px)",
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 10,
          fontSize: isVertical ? 22 : 18,
          fontWeight: 800,
          color: accent,
          letterSpacing: 1.5,
        }}
      >
        <span>{activeScene?.chapter || "MAIN QUEST"}</span>
        <span style={{ color: "rgba(255,255,255,0.45)" }}>|</span>
        <span style={{ color: "#FFFFFF", fontWeight: 600 }}>{Math.round(progressPct)}%</span>
      </div>
      {activeScene?.objective && (
        <div
          style={{
            fontSize: isVertical ? 24 : 19,
            color: "#F1F5F9",
            fontWeight: 500,
            maxWidth: isVertical ? 680 : 540,
          }}
        >
          {activeScene.objective}
        </div>
      )}
      <div
        style={{
          width: isVertical ? 320 : 260,
          height: 4,
          borderRadius: 2,
          background: "rgba(255,255,255,0.18)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            background: `linear-gradient(90deg, ${accent}, #FFF4D6)`,
          }}
        />
      </div>
    </div>
  );
};

/**
 * Closing Quest Settlement Card ("[副本通关]")
 */
export const QuestFinaleCard: React.FC<{ meta: InstanceMeta; durationFrames: number }> = ({
  meta,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const isVertical = height > width;
  const accent = meta.accentColor || "#F5B942";

  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 140 },
  });
  const op = interpolate(frame, [0, 14, durationFrames - 12, durationFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        opacity: op,
        pointerEvents: "none",
        fontFamily: FONT_STACK,
      }}
    >
      <div
        style={{
          transform: `translateY(${interpolate(enter, [0, 1], [32, 0])}px)`,
          padding: "32px 48px",
          borderRadius: 16,
          background: "rgba(8, 10, 16, 0.72)",
          border: `1px solid ${accent}88`,
          backdropFilter: "blur(8px)",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 18,
          maxWidth: isVertical ? "86%" : "68%",
        }}
      >
        <div
          style={{
            color: accent,
            fontSize: isVertical ? 24 : 20,
            fontWeight: 800,
            letterSpacing: 4,
          }}
        >
          QUEST CLEARED · 副本结算
        </div>
        <div
          style={{
            color: "#FFFFFF",
            fontSize: isVertical ? 48 : 52,
            fontWeight: 900,
            textAlign: "center",
            lineHeight: 1.3,
            textShadow: "0 4px 20px rgba(0,0,0,0.85)",
          }}
        >
          {meta.closingLine}
        </div>
        {meta.settlementTags && meta.settlementTags.length > 0 && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: 12, justifyContent: "center" }}>
            {meta.settlementTags.map((tag, idx) => (
              <span
                key={idx}
                style={{
                  padding: "6px 16px",
                  borderRadius: 999,
                  background: `${accent}26`,
                  border: `1px solid ${accent}99`,
                  color: "#FFF4D6",
                  fontSize: isVertical ? 24 : 20,
                  fontWeight: 700,
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/**
 * Broadcast-grade synced subtitles (toggled via showSubtitles prop).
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

  const fadeIn = interpolate(frame, [active.startFrame, active.startFrame + 4], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const fadeOut = interpolate(frame, [active.endFrame - 4, active.endFrame], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Highlight any configured keywords in gold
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
        bottom: isVertical ? 220 : 62,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        padding: isVertical ? "0 48px" : "0 100px",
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
          lineHeight: 1.28,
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
