import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {CORAL, FONT, GOLD, GOLD_SOFT, Stars, label, Mountains} from './Clip1';
import {END_CARD_FRAMES, FPS, MAIN_FRAMES, SCENES, SUBS, Vis} from './clip5Data';

void END_CARD_FRAMES;
const CAM = {x: 1105, y: 0, size: 120};
const CAMD = 220;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
// 動畫進場放慢（約 1.8 倍時間）並加上緩動，避免一句一個動畫跑太快
const ease = (x: number) => x * x * (3 - 2 * x);
const ap = (f: number, at: number | undefined, d = 12) => (at === undefined ? 0 : ease(interpolate(f, [at * FPS, at * FPS + d * 1.8], [0, 1], clamp)));
const pulse = (f: number, s = 7) => 1 + 0.04 * Math.sin(f / s);

const Orb2: React.FC<{cx: number; cy: number; text: string; color: string; v: number; f: number; size?: number}> = ({cx, cy, text, color, v, f, size = 250}) => (
  <div
    style={{
      position: 'absolute',
      left: cx - size / 2,
      top: cy - size / 2,
      width: size,
      height: size,
      borderRadius: '50%',
      background: `radial-gradient(circle at 35% 30%, ${color}, rgba(10,12,40,0.9) 80%)`,
      border: `5px solid ${GOLD}`,
      boxShadow: `0 0 ${50 * v}px ${color}`,
      opacity: v,
      transform: `scale(${(0.6 + 0.4 * v) * pulse(f)})`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontSize: text.length >= 4 ? 44 : size > 240 ? 60 : 50,
      whiteSpace: 'pre-line',
      fontWeight: 900,
      letterSpacing: 3,
      textShadow: '0 4px 14px rgba(0,0,0,0.7)',
      textAlign: 'center',
      lineHeight: 1.15,
    }}
  >
    {text}
  </div>
);

const Bubble2: React.FC<{left: number; top: number; width: number; fill: string; text: string; size: number; v: number; tail: 'l' | 'r'}> = ({left, top, width, fill, text, size, v, tail}) => (
  <div
    style={{
      position: 'absolute',
      left,
      top: top + (1 - v) * 24,
      width,
      padding: '30px 52px',
      borderRadius: 52,
      background: fill,
      color: '#10163a',
      fontSize: size,
      fontWeight: 900,
      opacity: v,
      boxShadow: '0 12px 40px rgba(0,0,0,0.45)',
    }}
  >
    {text}
    <div
      style={{
        position: 'absolute',
        bottom: -24,
        [tail === 'l' ? 'left' : 'right']: 56,
        width: 0,
        height: 0,
        borderLeft: tail === 'l' ? '0 solid transparent' : '40px solid transparent',
        borderRight: tail === 'l' ? '40px solid transparent' : '0 solid transparent',
        borderTop: `38px solid ${fill}`,
      }}
    />
  </div>
);
const Sparkle2: React.FC<{x: number; y: number; f: number; ph: number}> = ({x, y, f, ph}) => {
  const s = 0.5 + 0.5 * Math.sin(f / 6 + ph);
  return <div style={{position: 'absolute', left: x, top: y, width: 26, height: 26, transform: `translate(-50%,-50%) scale(${0.4 + s}) rotate(45deg)`, background: '#fff7d6', boxShadow: '0 0 18px #ffe28a', opacity: 0.4 + 0.6 * s, borderRadius: 4}} />;
};

const Glass5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const people = ap(f, 0.05, 16);
  const glass = ap(f, vis.a1, 20); // 玻璃
  const person = (cx: number, text: string, color: string) => (
    <>
      <div style={{position: 'absolute', left: cx - 80, top: 170, width: 160, height: 160, borderRadius: '50%', border: `6px solid ${color}`, background: 'rgba(255,255,255,0.08)', opacity: people, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 64, fontWeight: 900}}>{text}</div>
    </>
  );
  return (
    <>
      {person(190, '我', GOLD)}
      {person(890, '他', '#ffffff')}
      <div style={{position: 'absolute', left: 500, top: 70, width: 80, height: 380, borderRadius: 14, border: '4px solid rgba(190,227,255,0.9)', background: 'linear-gradient(115deg, rgba(190,227,255,0.38), rgba(190,227,255,0.10) 60%, rgba(255,255,255,0.30))', boxShadow: `0 0 ${40 * glass}px rgba(190,227,255,0.7)`, opacity: glass, transform: `scaleY(${0.6 + 0.4 * glass})`}} />
      <div style={{...label(52, '#bfe3ff'), left: 540, top: 410, transform: 'translateX(-50%)', opacity: glass, whiteSpace: 'nowrap'}}>隔著一層玻璃</div>
    </>
  );
};

const Meter5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const X0 = 90;
  const W = 900;
  const px = (v: number) => X0 + (v / 400) * W;
  const base = interpolate(f, [0, 14], [0, 1], clamp);
  const mv = vis.mv ?? 100;
  const dropT = vis.a1 === undefined ? 0 : interpolate(f, [vis.a1 * FPS, vis.a1 * FPS + 26], [0, 1], clamp);
  const bounce = dropT < 1 ? 0 : Math.sin((f - (vis.a1 ?? 0) * FPS - 26) / 5) * Math.max(0, 8 - (f - (vis.a1 ?? 0) * FPS - 26) * 0.25);
  const band = ap(f, vis.a2, 14);
  const lab = ap(f, vis.a3, 14);
  const faded = band > 0 ? 1 - 0.35 * band : 1;
  const hiV = vis.hv ?? 350;
  const chips = vis.chips ?? [];
  const cin = [ap(f, vis.a4, 14), ap(f, vis.a5, 14)];
  return (
    <>
      <div style={{position: 'absolute', left: X0, top: 300, width: W, height: 40, borderRadius: 20, background: 'linear-gradient(90deg,#b8322a,#e0822b 30%,#f2c35b 52%,#bfe3ff 100%)', opacity: base}} />
      <div style={{position: 'absolute', left: X0, top: 300, width: px(200) - X0, height: 40, borderRadius: '20px 0 0 20px', background: 'rgba(80,0,0,0.35)', border: `3px solid rgba(255,122,89,${base})`, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200), top: 300, width: X0 + W - px(200), height: 40, borderRadius: '0 20px 20px 0', border: `3px solid rgba(242,195,91,${base})`, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200), top: 296, width: px(hiV) - px(200), height: 48, borderRadius: 8, border: `5px solid ${GOLD}`, background: 'rgba(242,195,91,0.25)', boxShadow: `0 0 ${40 * band}px rgba(242,195,91,0.9)`, opacity: band, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200) - 2, top: 100, width: 4, height: 270, background: GOLD, boxShadow: '0 0 16px rgba(242,195,91,0.8)', opacity: base}} />
      <div style={{...label(46, GOLD), left: px(200), top: 30, transform: 'translateX(-50%)', opacity: base}}>200 臨界線</div>
      <div style={{...label(44, CORAL), left: (X0 + px(200)) / 2, top: 120, transform: 'translateX(-50%)', opacity: base * 0.9}}>低頻</div>
      <div style={{...label(44, GOLD), left: (px(200) + X0 + W) / 2, top: 120, transform: 'translateX(-50%)', opacity: base}}>高頻・正向</div>
      <div style={{position: 'absolute', left: px(mv) - 24, top: 320 - 24 + (1 - dropT) * -110 + bounce, width: 48, height: 48, borderRadius: '50%', background: CORAL, boxShadow: `0 0 ${36 * dropT * (0.6 + 0.4 * Math.sin(f / 6))}px ${CORAL}`, border: '4px solid #fff', opacity: dropT * faded}} />
      <div style={{...label(48, '#fff'), left: px(mv) - 20, top: 205, transform: 'translateX(-50%)', opacity: dropT * faded, whiteSpace: 'nowrap'}}>{vis.t1} <span style={{color: CORAL}}>{mv}</span></div>
      <div style={{...label(52, '#fff'), left: (px(200) + px(hiV)) / 2, top: 205, transform: `translateX(-50%) scale(${0.85 + 0.15 * lab})`, opacity: lab, whiteSpace: 'nowrap'}}>{vis.l1}</div>
      <div style={{...label(52, GOLD), left: (px(200) + px(hiV)) / 2, top: 385, transform: `translateX(-50%) scale(${0.85 + 0.15 * lab})`, opacity: lab, textShadow: '0 0 24px rgba(242,195,91,0.7)', whiteSpace: 'nowrap'}}>{vis.l2}</div>
      {chips.map((t, i) => (
        <div key={i} style={{position: 'absolute', left: i === 0 ? 90 : 360, top: 385, width: 240, height: 70, borderRadius: 35, border: `4px solid ${CORAL}`, background: 'rgba(255,122,89,0.16)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40, fontWeight: 800, opacity: cin[i] * faded, transform: `translateY(${(1 - cin[i]) * 16}px)`, whiteSpace: 'nowrap'}}>{t}</div>
      ))}
    </>
  );
};

const Subtext5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const tag = ap(f, 0.05, 14);
  const b1 = ap(f, vis.a1, 14);
  const b2 = ap(f, vis.a2, 16);
  return (
    <>
      <div style={{position: 'absolute', left: 60, top: 20, padding: '4px 30px', border: `4px solid ${GOLD}`, borderRadius: 16, fontSize: 56, fontWeight: 900, color: GOLD, boxShadow: '0 0 24px rgba(242,195,91,0.4)', opacity: tag}}>背後的潛台詞</div>
      <Bubble2 left={50} top={135} width={500} fill="#ffffff" text="沒那個意思" size={58} v={b1} tail="l" />
      <div style={{position: 'absolute', left: 560, top: 215, width: 470, padding: '26px 40px', borderRadius: 80, background: 'rgba(255,122,89,0.2)', border: `5px solid ${CORAL}`, fontSize: 48, fontWeight: 900, textAlign: 'center', lineHeight: 1.25, opacity: b2, boxShadow: `0 0 ${34 * b2}px rgba(255,122,89,0.55)`, transform: `translateY(${(1 - b2) * 22}px)`}}>他是不是對我<br />有意見？</div>
      <div style={{position: 'absolute', left: 570, top: 380, width: 36, height: 36, borderRadius: '50%', background: CORAL, opacity: b2}} />
      <div style={{position: 'absolute', left: 520, top: 420, width: 20, height: 20, borderRadius: '50%', background: CORAL, opacity: b2}} />
    </>
  );
};

const Focus5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const orb = ap(f, vis.a1, 16);
  const guard = ap(f, vis.a2, 16);
  const tired = ap(f, vis.a3, 16);
  const targets = [[740, 100], [900, 230], [740, 360]];
  return (
    <>
      <svg width="1080" height="520" style={{position: 'absolute', inset: 0}}>
        {targets.map(([x, y], i) => {
          const dx = x - 60 - 230, dy = y - 230, L = Math.hypot(dx, dy);
          return <line key={i} x1={230 + (dx / L) * 100} y1={230 + (dy / L) * 100} x2={x - 60} y2={y} stroke={GOLD} strokeWidth="7" strokeDasharray="14 10" opacity={orb} />;
        })}
      </svg>
      <div style={{position: 'absolute', left: 130, top: 130, width: 200, height: 200, borderRadius: '50%', border: `6px solid ${GOLD}`, background: 'radial-gradient(circle, rgba(242,195,91,0.25), rgba(242,195,91,0.04) 70%), #0b1030', boxShadow: `0 0 ${46 * orb}px rgba(242,195,91,0.6)`, opacity: orb, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 44, fontWeight: 900, textAlign: 'center', lineHeight: 1.15}}>注意力</div>
      {targets.map(([x, y], i) => (
        <div key={i} style={{position: 'absolute', left: x - 60, top: y - 60, width: 120, height: 120, borderRadius: '50%', border: `${guard > 0.5 ? 6 : 4}px solid ${guard > 0.5 ? CORAL : 'rgba(255,255,255,0.7)'}`, background: guard > 0.5 ? 'rgba(255,122,89,0.2)' : 'rgba(255,255,255,0.08)', opacity: orb, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40, fontWeight: 900}}>別人</div>
      ))}
      <div style={{...label(46, CORAL), left: 960, top: 400, transform: 'translateX(-50%)', opacity: guard, whiteSpace: 'nowrap'}}>防衛</div>
      <div style={{position: 'absolute', left: 60, top: 385, width: 460, height: 80, borderRadius: 40, border: `4px solid ${CORAL}`, background: 'linear-gradient(rgba(255,122,89,0.16), rgba(255,122,89,0.16)), #0b1030', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 44, fontWeight: 800, opacity: tired, transform: `translateY(${(1 - tired) * 16}px)`}}>內在非常辛苦</div>
    </>
  );
};

const Shift5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const p1 = ap(f, vis.a1, 14);
  const arrow = ap(f, vis.a2, 16);
  const p2 = ap(f, vis.a3, 16);
  const diff = ap(f, vis.a4, 14);
  return (
    <>
      <div style={{position: 'absolute', left: 120, top: 50, width: 840, height: 110, borderRadius: 30, border: `5px solid ${CORAL}`, background: 'rgba(255,122,89,0.16)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 52, fontWeight: 900, letterSpacing: 2, opacity: p1 * (1 - 0.4 * arrow), transform: `translateY(${(1 - p1) * -20}px)`}}>別人會不會害我？</div>
      <div style={{...label(70, GOLD), left: 540, top: 170, transform: `translateX(-50%) scaleY(${arrow})`, opacity: arrow, whiteSpace: 'nowrap', textShadow: '0 0 24px rgba(242,195,91,0.7)'}}>▼ 轉化 ▼</div>
      <div style={{position: 'absolute', left: 120, top: 270, width: 840, height: 110, borderRadius: 30, border: `5px solid ${GOLD}`, background: 'rgba(242,195,91,0.16)', boxShadow: `0 0 ${36 * p2}px rgba(242,195,91,0.5)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 50, fontWeight: 900, letterSpacing: 2, opacity: p2, transform: `translateY(${(1 - p2) * 20}px)`}}>我如何創造價值與和諧</div>
      <div style={{...label(46, '#fff'), left: 540, top: 410, transform: 'translateX(-50%)', opacity: diff, whiteSpace: 'nowrap'}}>心態<span style={{color: GOLD}}>完全不一樣</span></div>
    </>
  );
};

const Pair5: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const top = ap(f, vis.a1, 14); // 真心誠意
  const heart = ap(f, vis.a2, 18); // 珍惜
  const q = ap(f, vis.a3, 16); // 還會想害你嗎
  const circle = (cx: number, text: string, color: string) => (
    <div style={{position: 'absolute', left: cx - 85, top: 150, width: 170, height: 170, borderRadius: '50%', border: `6px solid ${color}`, background: 'rgba(255,255,255,0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 62, fontWeight: 900, opacity: Math.max(top, 0.0)}}>{text}</div>
  );
  return (
    <>
      <div style={{position: 'absolute', left: 340, top: 15, width: 400, height: 84, borderRadius: 42, border: `4px solid ${GOLD}`, background: 'rgba(242,195,91,0.14)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 50, fontWeight: 900, color: GOLD, opacity: top, transform: `translateY(${(1 - top) * -16}px)`}}>真心・誠意</div>
      {circle(250, '我', GOLD)}
      {circle(830, '他', '#fff')}
      <div style={{...label(120, '#ff6b8b'), left: 540, top: 235, transform: `translate(-50%,-50%) scale(${0.5 + 0.5 * heart})`, opacity: heart, textShadow: '0 0 30px rgba(255,107,139,0.7)', lineHeight: 1}}>♥</div>
      <div style={{...label(40, '#fff'), left: 540, top: 318, transform: 'translateX(-50%)', opacity: heart, whiteSpace: 'nowrap'}}>彼此珍惜</div>
      <div style={{position: 'absolute', left: 190, top: 395, width: 700, height: 80, borderRadius: 40, border: `4px solid ${CORAL}`, background: 'rgba(255,122,89,0.16)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 46, fontWeight: 900, opacity: q, transform: `translateY(${(1 - q) * 16}px)`}}>他還會想害你嗎？</div>
    </>
  );
};

const ChipsV: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const at = vis.at ?? [];
  const chips = vis.chips ?? [];
  const n = chips.length;
  const head = ap(f, 0.05, 12);
  const tagIn = ap(f, at[n]);
  return (
    <>
      <div style={{...label(62, GOLD), left: 60, top: 26, opacity: head, padding: '4px 30px', border: `4px solid ${GOLD}`, borderRadius: 16, boxShadow: '0 0 24px rgba(242,195,91,0.4)'}}>{vis.title}</div>
      {chips.map((c, i) => {
        const r = ap(f, at[i], 10);
        return (
          <React.Fragment key={i}>
            <div
              style={{
                position: 'absolute',
                left: 60,
                top: 140 + i * 118,
                width: 600,
                height: 90,
                borderRadius: 24,
                border: '3px solid rgba(255,255,255,0.4)',
                background: 'rgba(255,255,255,0.07)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 48,
                fontWeight: 800,
                letterSpacing: 3,
                opacity: r,
                transform: `translateX(${(1 - r) * -50}px)`,
              }}
            >
              {vis.icon === 'check' ? <span style={{color: GOLD, marginRight: 14}}>✓</span> : null}{c}
            </div>
          </React.Fragment>
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 730,
          top: 170,
          width: 280,
          height: 280,
          borderRadius: '50%',
          background: `radial-gradient(circle at 35% 30%, ${CORAL}, rgba(10,12,40,0.92) 80%)`,
          border: `5px solid ${GOLD}`,
          boxShadow: `0 0 ${50 * tagIn}px ${CORAL}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          fontSize: 54,
          fontWeight: 900,
          lineHeight: 1.2,
          whiteSpace: 'pre-line',
          opacity: tagIn,
          transform: `scale(${0.6 + 0.4 * tagIn})`,
          textShadow: '0 4px 14px rgba(0,0,0,0.7)',
        }}
      >
        {vis.tag}
      </div>
    </>
  );
};

const Visual: React.FC<{vis: Vis; f: number}> = ({vis, f}) => (vis.k as string) === 'none' ? null : (
  <div
    style={{
      position: 'absolute',
      left: 0,
      top: 640,
      width: 1080,
      height: 460,
      background: 'linear-gradient(90deg, rgba(36,24,12,0.55), rgba(14,24,56,0.7) 55%, rgba(30,22,10,0.5))',
      borderTop: `2px solid ${GOLD_SOFT}`,
      borderBottom: `2px solid ${GOLD_SOFT}`,
      overflow: 'hidden',
      fontFamily: FONT,
    }}
  >
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 520, transform: 'scale(0.885)', transformOrigin: 'top center'}}>
      <Mountains />
      {vis.k === 'glass' && <Glass5 f={f} vis={vis} />}
      {vis.k === 'meter' && <Meter5 f={f} vis={vis} />}
      {vis.k === 'subtext' && <Subtext5 f={f} vis={vis} />}
      {vis.k === 'focus' && <Focus5 f={f} vis={vis} />}
      {vis.k === 'shift' && <Shift5 f={f} vis={vis} />}
      {vis.k === 'pair' && <Pair5 f={f} vis={vis} />}
      {vis.k === 'chipsv' && <ChipsV f={f} vis={vis} />}
      
    </div>
  </div>
);

export const Clip5: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  const sceneIdx = Math.max(0, SCENES.findIndex((sc) => t >= sc.o - 1e-6 && t < sc.e - 1e-6));
  const scene = SCENES[t >= SCENES[SCENES.length - 1].o ? SCENES.length - 1 : sceneIdx];
  const prevScene = SCENES[SCENES.indexOf(scene) - 1];
  const XF = 14; // 場景切換：8 格快速交叉淡化
  const localFrames = Math.max(0, Math.round((t - scene.o) * FPS));

  const sub = SUBS.find((x) => t >= x.o - 1e-6 && t < x.e - 1e-6);
  const subOp = sub ? interpolate(t - sub.o, [0, 0.12], [0, 1], clamp) : 0;

  const titleIn = interpolate(frame, [0, 16], [0, 1], clamp);
  const titleY = interpolate(frame, [0, 16], [40, 0], clamp);
  const glow = 0.55 + 0.45 * Math.sin(frame / 9);
  const endLocal = frame - MAIN_FRAMES;

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 50% 20%, #101a3e 0%, #080c22 55%, #04061a 100%)',
        fontFamily: FONT,
        color: '#fff',
      }}
    >
      <Stars />

      <div style={{position: 'absolute', left: 90, top: 262, display: 'flex', alignItems: 'center', gap: 18}}>
        <Img src={staticFile('logo_outline.png')} style={{height: 92}} />
        <div
          style={{
            padding: '12px 30px',
            border: `2px solid ${GOLD_SOFT}`,
            borderRadius: 999,
            fontSize: 34,
            fontWeight: 600,
            color: GOLD,
            background: 'rgba(20,24,50,0.6)',
          }}
        >
          拉低能量的五種行為・第 5 種
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 90,
          top: 385,
          opacity: endLocal >= 0 ? 0 : titleIn,
          transform: `translateY(${titleY}px)`,
          fontSize: 90,
          fontWeight: 900,
          lineHeight: 1.22,
          textShadow: '0 6px 24px rgba(0,0,0,0.55)',
        }}
      >
        疑心，
        <br />
        其實是<span style={{color: GOLD, textShadow: `0 0 ${24 * glow}px rgba(242,195,91,0.7)`}}>恐懼</span>？
      </div>

      <Sequence from={0} durationInFrames={MAIN_FRAMES}>
        <div
          style={{
            position: 'absolute',
            right: 90,
            top: 310,
            width: CAMD,
            height: CAMD,
            borderRadius: '50%',
            overflow: 'hidden',
            border: `7px solid ${GOLD}`,
            boxShadow: '0 0 36px rgba(242,195,91,0.5)',
            background: '#000',
          }}
        >
          <OffthreadVideo
            src={staticFile('clip5_src.mp4')}
            style={{
              position: 'absolute',
              width: 1280 * (CAMD / CAM.size),
              height: 720 * (CAMD / CAM.size),
              left: -CAM.x * (CAMD / CAM.size),
              top: -CAM.y * (CAMD / CAM.size),
              maxWidth: 'none',
            }}
          />
        </div>

        {prevScene && localFrames < XF ? (
          <div style={{opacity: 1 - localFrames / XF}}>
            <Visual vis={prevScene.vis} f={Math.round((t - prevScene.o) * FPS)} />
          </div>
        ) : null}
        <div style={{opacity: prevScene ? Math.min(1, (localFrames + 1) / XF) : 1}}>
          <Visual vis={scene.vis} f={localFrames} />
        </div>

        {/* 講者字幕：半透明卡片，與中間圖像分開 */}
        {sub ? (
          <div style={{position: 'absolute', left: 50, width: 980, top: 1140, display: 'flex', justifyContent: 'center', opacity: subOp}}>
            <div
              style={{
                textAlign: 'center',
                fontSize: 54,
                fontWeight: 600,
                lineHeight: 1.45,
                letterSpacing: 0,
                whiteSpace: 'pre-line',
                textShadow: '0 2px 10px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.9)',
              }}
            >
              {sub.text}
            </div>
          </div>
        ) : null}
      </Sequence>

      {endLocal >= 0 ? (
        <div style={{position: 'absolute', left: 90, right: 90, top: 260, bottom: 440, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{opacity: interpolate(endLocal, [0, 14], [0, 1], clamp), textAlign: 'center', textShadow: '0 6px 24px rgba(0,0,0,0.6)'}}>
            <div style={{fontSize: 76, fontWeight: 900, lineHeight: 1.3}}>
              拉低能量的<span style={{color: GOLD}}>五種行為</span>
            </div>
            <div style={{marginTop: 36, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12}}>
              {['說謊', '貪小便宜', '講話損人', '高傲自傲', '疑心'].map((t, i) => {
                const r = interpolate(endLocal, [10 + i * 6, 22 + i * 6], [0, 1], clamp);
                const first = i === 4;
                return (
                  <div
                    key={t}
                    style={{
                      opacity: r,
                      transform: `translateY(${(1 - r) * 24}px)`,
                      minWidth: 480,
                      padding: '14px 40px',
                      borderRadius: 18,
                      fontSize: 48,
                      fontWeight: 800,
                      letterSpacing: 6,
                      color: first ? GOLD : '#fff',
                      border: first ? `4px solid ${GOLD}` : '3px solid rgba(255,255,255,0.3)',
                      background: first ? 'rgba(242,195,91,0.12)' : 'rgba(255,255,255,0.05)',
                      boxShadow: first ? '0 0 28px rgba(242,195,91,0.45)' : undefined,
                    }}
                  >
                    <span style={{filter: undefined}}>{t}</span>
                  </div>
                );
              })}
            </div>
            <div style={{marginTop: 40, fontSize: 72, fontWeight: 900, color: GOLD, opacity: interpolate(endLocal, [50, 64], [0, 1], clamp), textShadow: '0 0 30px rgba(242,195,91,0.6)'}}>
              你中了幾個？
            </div>
            <div
              style={{
                display: 'inline-block',
                marginTop: 44,
                padding: '14px 36px',
                border: `3px solid ${GOLD}`,
                borderRadius: 999,
                fontSize: 36,
                fontWeight: 700,
                color: GOLD,
                background: 'rgba(20,24,50,0.6)',
                opacity: interpolate(endLocal, [64, 78], [0, 1], clamp),
              }}
            >
              完整直播｜YouTube 第七感宇宙智慧學
            </div>
          </div>
        </div>
      ) : null}

      <div
        style={{
          position: 'absolute',
          left: 90,
          width: 900,
          top: 1360,
          opacity: endLocal >= 0 ? 0 : 1,
          textAlign: 'center',
          fontSize: 32,
          fontWeight: 600,
          letterSpacing: 2,
          color: 'rgba(255,255,255,0.55)',
        }}
      >
        完整直播｜YouTube 第七感宇宙智慧學
      </div>
    </AbsoluteFill>
  );
};
