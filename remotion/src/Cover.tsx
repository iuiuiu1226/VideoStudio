import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {CORAL, FONT, GOLD, GOLD_SOFT, Stars} from './Clip1';

// IG：九宮格以 3:4 裁切（中央 1080×1440，y 240–1680）；Reels 另需避開上 260、下 340 以上與左右 90
const Frame: React.FC<{children: React.ReactNode; n?: number}> = ({children, n = 1}) => (
  <AbsoluteFill
    style={{
      background: 'radial-gradient(ellipse at 50% 20%, #101a3e 0%, #080c22 55%, #04061a 100%)',
      fontFamily: FONT,
      color: '#fff',
    }}
  >
    <Stars />
    <div style={{position: 'absolute', left: 0, width: 1080, top: 300, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
      <Img src={staticFile('logo_outline.png')} style={{height: 128}} />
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
        拉低能量的五種行為・第 {n} 種
      </div>
    </div>
    <div style={{position: 'absolute', left: 0, width: 1080, top: 458, display: 'flex', justifyContent: 'center', gap: 22}}>
      {[1, 2, 3, 4, 5].map((i) => (
        <div key={i} style={{width: 20, height: 20, borderRadius: '50%', background: i === n ? GOLD : 'rgba(255,255,255,0.25)', boxShadow: i === n ? '0 0 16px rgba(242,195,91,0.9)' : undefined}} />
      ))}
    </div>
    {children}
  </AbsoluteFill>
);

const Title: React.FC<{l1: string; l2a?: string; hi: string; l2b?: string; size?: number}> = ({l1, l2a = '', hi, l2b = '', size = 112}) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      width: 1080,
      top: 1170,
      textAlign: 'center',
      fontSize: size,
      fontWeight: 900,
      lineHeight: 1.25,
      textShadow: '0 6px 24px rgba(0,0,0,0.55)',
    }}
  >
    {l1}
    <br />
    {l2a}
    <span style={{color: GOLD, textShadow: '0 0 30px rgba(242,195,91,0.6)'}}>{hi}</span>
    {l2b}
  </div>
);

const Sparkle: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <div style={{position: 'absolute', left: x, top: y, width: 26 * s, height: 26 * s, transform: 'translate(-50%,-50%) rotate(45deg)', background: '#fff7d6', boxShadow: '0 0 18px #ffe28a', borderRadius: 4}} />
);

// 方向 D：情境插畫風（小孩偷吃零食＝案例一）
export const CoverD: React.FC = () => (
  <Frame>
    <svg width="1080" height="600" viewBox="0 0 1080 600" style={{position: 'absolute', left: 0, top: 520}}>
      <defs>
        <linearGradient id="gd" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffe08a" />
          <stop offset="1" stopColor="#d99a1e" />
        </linearGradient>
        <filter id="gl"><feGaussianBlur stdDeviation="16" /></filter>
      </defs>
      <ellipse cx="640" cy="330" rx="230" ry="230" fill="rgba(242,195,91,0.2)" filter="url(#gl)" />
      {/* 小孩（躲在罐子後面偷看） */}
      <circle cx="330" cy="330" r="58" fill="#f6e3b0" />
      <circle cx="312" cy="322" r="7" fill="#080c22" />
      <circle cx="350" cy="322" r="7" fill="#080c22" />
      <path d="M306 352 Q330 340 354 352" stroke="#080c22" strokeWidth="6" fill="none" strokeLinecap="round" />
      <path d="M250 520 Q250 400 330 395 Q410 400 410 520 Z" fill="#f6e3b0" />
      <path d="M392 450 Q470 430 520 400" stroke="#f6e3b0" strokeWidth="26" strokeLinecap="round" fill="none" />
      {/* 零食罐 */}
      <rect x="470" y="150" width="340" height="68" rx="20" fill="rgba(242,195,91,0.25)" stroke="url(#gd)" strokeWidth="12" />
      <rect x="490" y="210" width="300" height="320" rx="56" fill="rgba(242,195,91,0.12)" stroke="url(#gd)" strokeWidth="12" />
      {[[560,470],[650,490],[735,460],[600,395],[700,385],[560,325]].map(([x,y],i)=>(
        <g key={i}>
          <circle cx={x} cy={y} r="44" fill="url(#gd)" />
          <circle cx={x-14} cy={y-10} r="6" fill="#8a5a0e" />
          <circle cx={x+12} cy={y+8} r="6" fill="#8a5a0e" />
          <circle cx={x-4} cy={y+20} r="5" fill="#8a5a0e" />
        </g>
      ))}
      {/* 問號：媽媽的聲音 */}
      <text x="900" y="250" fontSize="200" fontWeight="900" fill="#ff7a59" textAnchor="middle">？</text>
    </svg>
    <Title l1="小孩偷吃零食，" l2a="為什麼會" hi="說謊" l2b="？" size={108} />
  </Frame>
);

// 方向 E：對話框風
const Bubble: React.FC<{left: number; top: number; width: number; fill: string; text: string; size: number; tail: 'l' | 'r'}> = ({left, top, width, fill, text, size, tail}) => (
  <div
    style={{
      position: 'absolute',
      left,
      top,
      width,
      padding: '30px 44px',
      borderRadius: 52,
      background: fill,
      color: '#10163a',
      fontSize: size,
      fontWeight: 900,
      boxShadow: '0 12px 40px rgba(0,0,0,0.45)',
    }}
  >
    {text}
    <div
      style={{
        position: 'absolute',
        bottom: -26,
        [tail === 'l' ? 'left' : 'right']: 60,
        width: 0,
        height: 0,
        borderLeft: tail === 'l' ? '0 solid transparent' : '44px solid transparent',
        borderRight: tail === 'l' ? '44px solid transparent' : '0 solid transparent',
        borderTop: `42px solid ${fill}`,
      }}
    />
  </div>
);
export const CoverE: React.FC = () => (
  <Frame>
    <Bubble left={100} top={560} width={640} fill="#ffffff" text="零食是你吃的嗎？" size={62} tail="l" />
    <Bubble left={330} top={800} width={650} fill="#f2c35b" text="不是我！" size={78} tail="r" />
    <div style={{position: 'absolute', left: 130, top: 990, fontSize: 64, color: 'rgba(255,255,255,0.55)', letterSpacing: 10}}>• • •</div>
    <Title l1="為什麼人，" l2a="總是忍不住" hi="說謊" l2b="？" size={112} />
  </Frame>
);

// 方向 F：問號＋下降折線（沿用你「投資前先問自己」封面的圖示語言）
export const CoverF: React.FC = () => (
  <Frame>
    <svg width="1080" height="560" viewBox="0 0 1080 560" style={{position: 'absolute', left: 0, top: 540}}>
      <defs>
        <linearGradient id="gf" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffe08a" />
          <stop offset="1" stopColor="#d99a1e" />
        </linearGradient>
        <filter id="gf2"><feGaussianBlur stdDeviation="18" /></filter>
      </defs>
      <ellipse cx="420" cy="260" rx="170" ry="210" fill="rgba(242,195,91,0.28)" filter="url(#gf2)" />
      <text x="420" y="430" fontSize="470" fontWeight="900" fill="url(#gf)" textAnchor="middle">？</text>
      <polyline points="560,150 650,215 720,190 810,300 880,340" fill="none" stroke="#ffffff" strokeWidth="16" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M915 372 L828 372 L900 304 Z" fill={CORAL} stroke={CORAL} strokeWidth="8" strokeLinejoin="round" />
    </svg>
    <Title l1="說謊，為什麼" hi="拉低能量" l2b="？" size={112} />
  </Frame>
);

// 系列版型：固定畫面，只換對話與標題
const Series: React.FC<{n: number; q: string; a: string; l1: string; l2a?: string; hi: string; l2b?: string}> = ({n, q, a, l1, l2a, hi, l2b}) => (
  <Frame n={n}>
    <Bubble left={90} top={580} width={q.length > 9 ? 820 : 680} fill="#ffffff" text={q} size={q.length > 9 ? 56 : 60} tail="l" />
    <Bubble left={300} top={820} width={680} fill="#f2c35b" text={a} size={72} tail="r" />
    <Title l1={l1} l2a={l2a} hi={hi} l2b={l2b} size={112} />
  </Frame>
);
export const SeriesS1: React.FC = () => <Series n={1} q="零食是你吃的嗎？" a="不是我！" l1="為什麼人，" l2a="總是忍不住" hi="說謊" l2b="？" />;
export const SeriesS2: React.FC = () => <Series n={2} q="老闆，再算便宜一點啦！" a="好啦好啦～" l1="貪小便宜，" l2a="其實是" hi="匱乏" l2b="？" />;
export const SeriesS5: React.FC = () => <Series n={5} q="他剛剛那句話，什麼意思？" a="你想太多了啦" l1="疑心，" l2a="其實是" hi="恐懼" l2b="？" />;
export const SeriesS4: React.FC = () => <Series n={4} q="我怎麼可能會錯？" a="聽我的就對了" l1="高傲自傲，" l2a="其實是" hi="脆弱" l2b="？" />;
export const SeriesS3: React.FC = () => <Series n={3} q="你怎麼穿成這樣？" a="我只是說說而已" l1="愛損人，" l2a="其實是" hi="不安全感" l2b="？" />;
