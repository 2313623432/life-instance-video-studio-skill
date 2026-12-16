import React from "react";
import { Composition } from "remotion";
import { LifeInstanceMain } from "./LifeInstanceMain";
import timelineData from "./timeline.json";

export const RemotionRoot: React.FC = () => {
  const fps = timelineData.fps || 30;
  const width = timelineData.width || 1920;
  const height = timelineData.height || 1080;
  const durationInFrames = Math.max(fps * 3, timelineData.totalFrames || fps * 30);

  return (
    <Composition
      id="LifeInstanceMain"
      component={LifeInstanceMain}
      durationInFrames={durationInFrames}
      fps={fps}
      width={width}
      height={height}
      defaultProps={{
        showSubtitles: true,
        showHud: false,
        showLetterbox: false,
      }}
    />
  );
};
