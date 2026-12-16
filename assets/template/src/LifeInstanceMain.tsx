import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { CinemaSubtitles, IntroMontageOverlay } from "./LifeInstanceFX";
import timelineRaw from "./timeline.json";
import { SceneItem, TimelineData } from "./types";

const timeline = timelineRaw as TimelineData;

export interface LifeInstanceProps {
  showSubtitles?: boolean;
}

const ShotLayer: React.FC<{ scene: SceneItem; index: number; isLast: boolean }> = ({
  scene,
  index,
  isLast,
}) => {
  const frame = useCurrentFrame();
  const dur = Math.max(1, scene.durationFrames);

  // Subtle deterministic Ken Burns motion per storyboard image
  const zoomFrom = scene.zoomFrom ?? (index % 2 === 0 ? 1.0 : 1.07);
  const zoomTo = scene.zoomTo ?? (index % 2 === 0 ? 1.08 : 1.0);
  const panXFrom = scene.panXFrom ?? (index % 2 === 0 ? -14 : 14);
  const panXTo = scene.panXTo ?? (index % 2 === 0 ? 14 : -14);

  const baseZoom = interpolate(frame, [0, dur], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const basePanX = interpolate(frame, [0, dur], [panXFrom, panXTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const transition = scene.transitionIn || (index === 0 ? "none" : "lightDissolve");
  let extraScale = 1;
  let tx = 0;
  let blurPx = 0;
  let opacity = 1;

  if (transition === "zoomFlash") {
    const p = interpolate(frame, [0, 8], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.exp),
    });
    extraScale = interpolate(p, [0, 1], [1.14, 1.0]);
    blurPx = interpolate(p, [0, 1], [8, 0]);
    opacity = interpolate(frame, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "whipPan") {
    const p = interpolate(frame, [0, 8], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.exp),
    });
    tx = interpolate(p, [0, 1], [140, 0]);
    blurPx = interpolate(p, [0, 1], [10, 0]);
    opacity = interpolate(frame, [0, 4], [0, 1], { extrapolateRight: "clamp" });
  } else if (transition === "lightDissolve") {
    opacity = interpolate(frame, [0, 10], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.quad),
    });
  }

  if (isLast) {
    opacity *= interpolate(frame, [dur - 16, dur - 1], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }

  return (
    <AbsoluteFill style={{ opacity, overflow: "hidden", backgroundColor: "#0D1017" }}>
      {scene.mediaFile ? (
        <Img
          src={staticFile(scene.mediaFile)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `translateX(${(basePanX + tx).toFixed(1)}px) scale(${(baseZoom * extraScale).toFixed(4)})`,
            filter: blurPx > 0.2 ? `blur(${blurPx.toFixed(1)}px)` : undefined,
          }}
        />
      ) : (
        <AbsoluteFill
          style={{
            background: "radial-gradient(circle at 50% 45%, #1E293B 0%, #0B0F19 75%)",
          }}
        />
      )}
    </AbsoluteFill>
  );
};

export const LifeInstanceMain: React.FC<LifeInstanceProps> = ({ showSubtitles = true }) => {
  const overlapFrames = 6;
  const introTemplate = timeline.meta.introTemplate || "none";
  const introFrames =
    introTemplate !== "none" ? timeline.meta.introDurationFrames || 45 : 0;
  const introImages = timeline.scenes
    .map((s) => s.mediaFile)
    .filter((f): f is string => Boolean(f));

  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      {/* Optional Original Intro Fast-Cut Montage */}
      {introFrames > 0 && introImages.length > 0 && (
        <Sequence from={0} durationInFrames={introFrames}>
          <IntroMontageOverlay
            template={introTemplate}
            images={introImages}
            durationFrames={introFrames}
            title={timeline.meta.title}
          />
        </Sequence>
      )}

      {/* Storyboard Image Timeline */}
      {timeline.scenes.map((scene, idx) => {
        const from = Math.max(0, scene.startFrame - (idx > 0 ? overlapFrames : 0));
        const dur = scene.durationFrames + (idx > 0 ? overlapFrames : 0);
        return (
          <Sequence key={scene.key} from={from} durationInFrames={dur}>
            <ShotLayer scene={scene} index={idx} isLast={idx === timeline.scenes.length - 1} />
          </Sequence>
        );
      })}

      {/* Synced Subtitles (toggled for Deliverable #1 vs Deliverable #2) */}
      {showSubtitles && (
        <CinemaSubtitles subtitles={timeline.subtitles} accent={timeline.meta.accentColor} />
      )}
    </AbsoluteFill>
  );
};
