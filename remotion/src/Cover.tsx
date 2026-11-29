import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {CORAL, FONT, GOLD, GOLD_SOFT, Stars} from './Clip1';

// IG：九宮格以 3:4 裁切（中央 1080×1440，y 240–1680）；Reels 另需避開上 260、下 340 以上與左右 90
const X0 = 90;
const W = 900;
const px = (v: number) => X0 + (v / 400) * W;

export const Cover1: React.FC = () => (
  <AbsoluteFill
    style={{
      background: 'radial-gradient(ellipse at 50% 20%, #101a3e 0%, #080c22 55%, #04061a 100%)',
      fontFamily: FONT,
      color: '#fff',
    }}
  >
    <Stars />

    {/* logo + 標籤 */}
    <div style={{position: 'absolute', left: 0, width: 1080, top: 300, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 24}}>
      <div style={{background: '#fff', borderRadius: 30, padding: 14, boxShadow: '0 0 36px rgba(255,255,255,0.35)', display: 'flex'}}>
        <Img src={staticFile('logo_white.png')} style={{height: 124, borderRadius: 18}} />
      </div>
      <div
        style={{
          padding: '14px 34px',
          border: `2px solid ${GOLD_SOFT}`,
          borderRadius: 999,
          fontSize: 34,
          fontWeight: 600,
          color: GOLD,
          background: 'rgba(20,24,50,0.6)',
        }}
      >
        拉低能量的五種行為・第 1 種
      </div>
    </div>

    {/* 能量條：說謊落在 200 臨界線的左邊 */}
    <div style={{position: 'absolute', left: 0, top: 560, width: 1080, height: 470}}>
      <div style={{position: 'absolute', left: px(200), top: 0, transform: 'translateX(-50%)', fontSize: 60, fontWeight: 800, color: GOLD, letterSpacing: 4, whiteSpace: 'nowrap'}}>
        200 臨界線
      </div>
      <div style={{position: 'absolute', left: px(200) - 3, top: 80, width: 6, height: 250, background: GOLD, boxShadow: '0 0 20px rgba(242,195,91,0.9)'}} />
      <div style={{position: 'absolute', left: (X0 + px(200)) / 2, top: 120, transform: 'translateX(-50%)', fontSize: 52, fontWeight: 800, color: 'rgba(255,255,255,0.75)'}}>低頻</div>
      <div style={{position: 'absolute', left: (px(200) + X0 + W) / 2, top: 120, transform: 'translateX(-50%)', fontSize: 52, fontWeight: 800, color: GOLD, textShadow: '0 0 24px rgba(242,195,91,0.7)', whiteSpace: 'nowrap'}}>高頻・正向</div>
      <div
        style={{
          position: 'absolute',
          left: X0,
          top: 270,
          width: W,
          height: 56,
          borderRadius: 28,
          background: 'linear-gradient(90deg,#b8322a,#e0822b 30%,#f2c35b 52%,#bfe3ff 100%)',
        }}
      />
      <div style={{position: 'absolute', left: X0, top: 270, width: px(200) - X0, height: 56, borderRadius: '28px 0 0 28px', background: 'rgba(80,0,0,0.35)', border: `4px solid ${CORAL}`, boxShadow: '0 0 40px rgba(255,90,60,0.8)', boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200), top: 270, width: X0 + W - px(200), height: 56, borderRadius: '0 28px 28px 0', border: `4px solid ${GOLD}`, boxShadow: '0 0 40px rgba(242,195,91,0.8)', boxSizing: 'border-box'}} />
      <div
        style={{
          position: 'absolute',
          left: px(112.5) - 36,
          top: 298 - 36,
          width: 72,
          height: 72,
          borderRadius: '50%',
          background: CORAL,
          border: '6px solid #fff',
          boxShadow: `0 0 50px ${CORAL}`,
        }}
      />
      <div style={{position: 'absolute', left: px(112.5) - 50, top: 195, transform: 'translateX(-50%)', fontSize: 54, fontWeight: 900, color: CORAL, letterSpacing: 3, whiteSpace: 'nowrap', textShadow: '0 4px 16px rgba(0,0,0,0.6)'}}>
        說謊 100–125
      </div>
      <svg width="1080" height="470" style={{position: 'absolute', left: 0, top: 0}}>
        <path d={`M ${px(125)} 385 L ${px(125)} 410 L ${px(200)} 410 L ${px(200)} 385`} stroke={GOLD} strokeWidth="6" fill="none" />
      </svg>
      <div style={{position: 'absolute', left: (px(125) + px(200)) / 2, top: 425, transform: 'translateX(-50%)', fontSize: 52, fontWeight: 800, color: GOLD, whiteSpace: 'nowrap'}}>
        還差 75–100 分
      </div>
    </div>

    {/* 標題 */}
    <div
      style={{
        position: 'absolute',
        left: 0,
        width: 1080,
        top: 1110,
        textAlign: 'center',
        fontSize: 118,
        fontWeight: 900,
        lineHeight: 1.25,
        textShadow: '0 6px 24px rgba(0,0,0,0.55)',
      }}
    >
      說謊，會讓能量
      <br />
      <span style={{color: GOLD, textShadow: '0 0 30px rgba(242,195,91,0.6)'}}>掉到多低</span>？
    </div>
  </AbsoluteFill>
);
