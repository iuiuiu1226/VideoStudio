import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {Clip2} from './Clip2';
import {SeriesS2} from './Cover';

// 影片最前面放 1 秒封面（IG 預設會抓第一張畫面當封面），之後直接切入正片（淡出會讓兩個畫面的字疊在一起，不好看）
export const COVER_FRAMES2 = 30;
const FADE = 0;

const CoverFade: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: f < COVER_FRAMES2 ? 1 : 0}}>
      <SeriesS2 />
    </AbsoluteFill>
  );
};

export const Clip2Final: React.FC = () => (
  <AbsoluteFill>
    <Sequence from={COVER_FRAMES2}>
      <Clip2 />
    </Sequence>
    <Sequence from={0} durationInFrames={COVER_FRAMES2 + FADE}>
      <CoverFade />
    </Sequence>
  </AbsoluteFill>
);
