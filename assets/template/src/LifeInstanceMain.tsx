import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  AtmosphereParticles,
  CinemaSubtitles,
  CinemaTransitionFlash,
  InstanceHudOverlay,
  QuestFinaleCard,
  QuestOpeningCard,
} from "./LifeInstanceFX";
import timelineRaw from "./timeline.json";
import { SceneItem, TimelineData } from "./types";

const timeline = timelineRaw as TimelineData;

export interface LifeInstanceProps {
  showSubtitles?: boolean;
  showHud?: boolean;
  showLetterbox?: boolean;
}

const isVideoFile = (path?: string) =>
  Boolean(path && /\.(mp4|mov|webm|mkv)$/i.test(path));

const ShotLayer: React.FC<{ scene: SceneItem; index: number; isLast: boolean }> = ({
  scene,
  index,
  isLast,
}) => {
  const frame = useCurrentFrame();
  const dur = Math.max(1, scene.durationFrames);

  const zoomFrom = scene.zoomFrom ?? (index % 2 === 0 ? 1.0 : 1.08);
  const zoomTo = scene.zoomTo ?? (index % 2 === 0 ? 1.09 : 1.0);
  const panXFrom = scene.panXFrom ?? (index % 2 === 0 ? -12 : 12);
  const panXTo = scene.panXTo ?? (index % 2 === 0 ? 12 : -12);

  const baseZoom = interpolate(frame, [0, dur], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const basePanX = interpolate(frame, [0, dur], [panXFrom, panXTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const transition = scene.transitionIn || (index === 0 ? "none" : "zoomFlash");
  let extraScale = 1;
  let tx = 0;
  let blurPx = 0;
  let opacity = 1;

  if (transition === "zoomFlash") {
    const p = interpolate(frame, [0, 10], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.exp),
    });
    extraScale = interpolate(p, [0, 1], [1.18, 1.0]);
    blurPx = interpolate(p, [0, 1], [10, 0]);
    opacity = interpolate(frame, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "whipPan") {
    const p = interpolate(frame, [0, 9], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.exp),
    });
    tx = interpolate(p, [0, 1], [180, 0]);
    blurPx = interpolate(p, [0, 1], [14, 0]);
    opacity = interpolate(frame, [0, 4], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "glitchCut") {
    const p = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });
    tx = p < 1 ? (frame % 2 === 0 ? 18 : -18) * (1 - p) : 0;
    extraScale = interpolate(p, [0, 1], [1.08, 1.0]);
    opacity = interpolate(frame, [0, 3], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "lightDissolve") {
    opacity = interpolate(frame, [0, 12], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.quad),
    });
  }

  if (index === 0) {
    opacity *= interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" });
  }
  if (isLast) {
    opacity *= interpolate(frame, [dur - 18, dur - 1], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }

  const mediaStyle: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    transform: `translateX(${(basePanX + tx).toFixed(1)}px) scale(${(baseZoom * extraScale).toFixed(4)})`,
    filter: blurPx > 0.2 ? `blur(${blurPx.toFixed(1)}px)` : undefined,
  };

  const hasMedia = Boolean(scene.mediaFile && scene.mediaType !== "none");
  const useVideo =
    hasMedia && (scene.mediaType === "video" || isVideoFile(scene.mediaFile));

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden", backgroundColor: "#080A10" }}>
      {hasMedia && scene.mediaFile ? (
        useVideo ? (
          <OffthreadVideo src={staticFile(scene.mediaFile)} muted style={mediaStyle} />
        ) : (
          <Img src={staticFile(scene.mediaFile)} style={mediaStyle} />
        )
      ) : (
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(circle at 50% 40%, #1E293B 0%, #0B0F19 65%, #05070B 100%)",
          }}
        />
      )}

      {/* Subtle cinematic vignette for readability */}
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background:
            "radial-gradient(ellipse at center, transparent 48%, rgba(0,0,0,0.58) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

export const LifeInstanceMain: React.FC<LifeInstanceProps> = ({
  showSubtitles = true,
  showHud = true,
  showLetterbox = true,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const isLandscape = width > height;

  const overlapFrames = 6;
  const flashFrames = timeline.scenes
    .slice(1)
    .map((s) => s.startFrame)
    .filter((f) => f > 0);

  const openingDur = Math.min(Math.round(fps * 2.8), timeline.scenes[0]?.durationFrames || fps * 3);
  const finaleDur = Math.round(fps * 2.6);
  const finaleStart = Math.max(0, timeline.totalFrames - finaleDur);

  const barHeight =
    showLetterbox && isLandscape
      ? interpolate(frame, [0, 18], [120, 52], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.out(Easing.cubic),
        })
      : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {/* Base Media Timeline */}
      {timeline.scenes.map((scene, idx) => {
        const from = Math.max(0, scene.startFrame - (idx > 0 ? overlapFrames : 0));
        const dur = scene.durationFrames + (idx > 0 ? overlapFrames : 0);
        return (
          <Sequence key={scene.key} from={from} durationInFrames={dur}>
            <ShotLayer scene={scene} index={idx} isLast={idx === timeline.scenes.length - 1} />
          </Sequence>
        );
      })}

      {/* Atmospheric particles & lens-flare cut flashes */}
      <AtmosphereParticles accent={timeline.meta.accentColor} />
      <CinemaTransitionFlash flashFrames={flashFrames} accent={timeline.meta.accentColor} />

      {/* Opening Quest Title Card */}
      <Sequence from={0} durationInFrames={openingDur}>
        <QuestOpeningCard meta={timeline.meta} durationFrames={openingDur} />
      </Sequence>

      {/* RPG Instance HUD */}
      {showHud && (
        <InstanceHudOverlay
          meta={timeline.meta}
          scenes={timeline.scenes}
          totalFrames={timeline.totalFrames}
        />
      )}

      {/* Closing Quest Settlement Card */}
      {timeline.meta.closingLine && (
        <Sequence from={finaleStart} durationInFrames={finaleDur}>
          <QuestFinaleCard meta={timeline.meta} durationFrames={finaleDur} />
        </Sequence>
      )}

      {/* Cinema Letterbox Bars (16:9 only) */}
      {barHeight > 0 && (
        <>
          <div
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              right: 0,
              height: barHeight,
              backgroundColor: "#000000",
              pointerEvents: "none",
            }}
          />
          <div
            style={{
              position: "absolute",
              bottom: 0,
              left: 0,
              right: 0,
              height: barHeight,
              backgroundColor: "#000000",
              pointerEvents: "none",
            }}
          />
        </>
      )}

      {/* Synced Subtitles (toggled for Deliverable #1 vs Deliverable #2) */}
      {showSubtitles && (
        <CinemaSubtitles subtitles={timeline.subtitles} accent={timeline.meta.accentColor} />
      )}
    </AbsoluteFill>
  );
};
