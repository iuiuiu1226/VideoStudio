import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {CORAL, FONT, GOLD, GOLD_SOFT, Stars, label, Mountains} from './Clip1';
import {END_CARD_FRAMES, FPS, MAIN_FRAMES, SCENES, SUBS, Vis} from './clip3Data';

void END_CARD_FRAMES;
const CAM = {x: 1105, y: 0, size: 120};
const CAMD = 220;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ap = (f: number, at: number | undefined, d = 12) => (at === undefined ? 0 : interpolate(f, [at * FPS, at * FPS + d], [0, 1], clamp));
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
const Quote: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const v = ap(f, vis.a1 ?? 0, 10);
  return (
    <Bubble2 left={100} top={150} width={860} fill="#ffffff" text="你怎麼穿成這樣啊？" size={72} v={Math.max(v, ap(f, 0.05, 10))} tail="l" />
  );
};

const OrbsPill: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const vp = ap(f, vis.a1);
  const v1 = ap(f, vis.a2);
  const v2 = ap(f, vis.a3);
  return (
    <>
      <svg width="1080" height="520" style={{position: 'absolute', inset: 0}}>
        <path d="M300 320 C300 360 440 350 470 385" stroke={GOLD} strokeWidth="7" fill="none" strokeDasharray="14 12" opacity={v1} />
        <path d="M780 320 C780 360 640 350 610 385" stroke={GOLD} strokeWidth="7" fill="none" strokeDasharray="14 12" opacity={v2} />
      </svg>
      <div style={{...label(230, GOLD), left: 540, top: 190, transform: 'translate(-50%,-50%)', opacity: ap(f, 0, 12) * (1 - Math.max(v1, v2)), textShadow: '0 0 40px rgba(242,195,91,0.7)', lineHeight: 1}}>？</div>
      <Orb2 cx={300} cy={190} text={vis.l1 ?? ''} color="#6a5acd" v={v1} f={f} size={270} />
      <Orb2 cx={780} cy={190} text={vis.l2 ?? ''} color="#c0392b" v={v2} f={f} size={270} />
      <div
        style={{
          position: 'absolute',
          left: 540 - 250,
          top: 385,
          width: 500,
          height: 100,
          borderRadius: 50,
          border: `5px solid ${CORAL}`,
          background: 'linear-gradient(rgba(255,122,89,0.18), rgba(255,122,89,0.18)), #0b1030',
          boxShadow: `0 0 ${32 * vp}px rgba(255,122,89,0.5)`,
          opacity: vp,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: 54,
          fontWeight: 900,
          letterSpacing: 3,
        }}
      >
        {vis.tag}
      </div>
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
              {c}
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

const Virtue3: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const appear = ap(f, 0, 14);
  const r1 = ap(f, vis.q1, 16);
  const r2 = ap(f, vis.q2, 16);
  const q = appear * (1 - r1);
  const c1 = ap(f, vis.a1);
  const c2 = ap(f, vis.a2);
  const ring = (cx: number, r: number): React.CSSProperties => ({
    position: 'absolute',
    left: cx - 150,
    top: 40,
    width: 300,
    height: 300,
    borderRadius: '50%',
    border: `6px solid ${GOLD}`,
    background: 'radial-gradient(circle, rgba(242,195,91,0.22), rgba(242,195,91,0.04) 70%)',
    boxShadow: '0 0 40px rgba(242,195,91,0.45)',
    opacity: r,
    transform: `scale(${0.7 + 0.3 * r})`,
  });
  const cap = (left: number, v: number, text: string): React.ReactNode => (
    <div style={{position: 'absolute', left, top: 372, width: 480, height: 80, borderRadius: 40, border: `4px solid ${GOLD}`, background: 'rgba(242,195,91,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40, fontWeight: 800, color: GOLD, opacity: v, transform: `translateY(${(1 - v) * 20}px)`}}>{text}</div>
  );
  return (
    <>
      <div style={{...label(230, GOLD), left: 540, top: 190, transform: 'translate(-50%,-50%)', opacity: q, textShadow: '0 0 40px rgba(242,195,91,0.7)', lineHeight: 1}}>？</div>
      <div style={ring(330, r1)} />
      <div style={ring(750, r2)} />
      <div style={{...label(70, '#fff'), left: 330, top: 190, transform: 'translate(-50%,-50%)', opacity: r1}}>{vis.l1}</div>
      <div style={{...label(50, '#fff'), left: 750, top: 190, transform: 'translate(-50%,-50%)', opacity: r2, textAlign: 'center', whiteSpace: 'pre-line', lineHeight: 1.2}}>{vis.l2}</div>
      {cap(50, c1, vis.l3 ?? '')}
      {cap(550, c2, vis.tag ?? '')}
      <div style={{opacity: r2}}>
        <Sparkle2 x={540} y={190} f={f} ph={0} />
        <Sparkle2 x={540} y={90} f={f} ph={2} />
      </div>
    </>
  );
};

const Love: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  // 與第一集相同的能量表：0–400，200 為臨界線，以下低頻、以上高頻・正向
  const X0 = 90;
  const W = 900;
  const px = (v: number) => X0 + (v / 400) * W;
  const base = interpolate(f, [0, 14], [0, 1], clamp);
  const big = ap(f, vis.a1, 16); // 350 接納
  const small = ap(f, vis.a2, 16); // 125 自私的愛
  const heart = ap(f, vis.a3, 14); // 慈悲的愛
  const bump = (v: number) => (v < 1 ? 0 : Math.sin(f / 5) * 3);
  const dot = (cx: number, color: string, v: number, glow: number) => (
    <div
      style={{
        position: 'absolute',
        left: cx - 24,
        top: 320 - 24 + (1 - v) * -60 + bump(v),
        width: 48,
        height: 48,
        borderRadius: '50%',
        background: color,
        boxShadow: `0 0 ${glow}px ${color}`,
        border: '4px solid #fff',
        opacity: v,
      }}
    />
  );
  return (
    <>
      <div style={{position: 'absolute', left: X0, top: 300, width: W, height: 40, borderRadius: 20, background: 'linear-gradient(90deg,#b8322a,#e0822b 30%,#f2c35b 52%,#bfe3ff 100%)', opacity: base}} />
      <div style={{position: 'absolute', left: X0, top: 300, width: px(200) - X0, height: 40, borderRadius: '20px 0 0 20px', background: 'rgba(80,0,0,0.35)', border: `3px solid rgba(255,122,89,${base})`, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200), top: 300, width: X0 + W - px(200), height: 40, borderRadius: '0 20px 20px 0', border: `3px solid rgba(242,195,91,${base})`, boxShadow: `0 0 ${34 * base}px rgba(242,195,91,0.8)`, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: px(200) - 2, top: 100, width: 4, height: 270, background: GOLD, boxShadow: '0 0 16px rgba(242,195,91,0.8)', opacity: base}} />
      <div style={{...label(46, GOLD), left: px(200), top: 30, transform: 'translateX(-50%)', opacity: base}}>200 臨界線</div>
      <div style={{...label(44, CORAL), left: (X0 + px(200)) / 2, top: 120, transform: 'translateX(-50%)', opacity: base * 0.9}}>低頻</div>
      <div style={{...label(44, GOLD), left: (px(200) + X0 + W) / 2, top: 120, transform: 'translateX(-50%)', opacity: base}}>高頻・正向</div>
      {dot(px(350), GOLD, big, 36 * big)}
      <div style={{...label(48, '#fff'), left: px(350), top: 205, transform: 'translateX(-50%)', opacity: big}}>接納 <span style={{color: GOLD}}>350</span></div>
      {dot(px(125), CORAL, small, 36 * small)}
      <div style={{...label(44, '#fff'), left: px(125) - 30, top: 205, transform: 'translateX(-50%)', opacity: small}}>自私的愛 <span style={{color: CORAL}}>125</span></div>
      <div style={{...label(64, GOLD), left: (px(200) + X0 + W) / 2, top: 372, transform: `translateX(-50%) scale(${0.85 + 0.15 * heart})`, opacity: heart, textShadow: '0 0 24px rgba(242,195,91,0.7)', whiteSpace: 'nowrap'}}>
        <span style={{color: '#ff6b8b'}}>♥</span> 慈悲的愛
      </div>
    </>
  );
};

const Visual: React.FC<{vis: Vis; f: number}> = ({vis, f}) => (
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
      {vis.k === 'quote' && <Quote f={f} vis={vis} />}
      {vis.k === 'orbs' && <OrbsPill f={f} vis={vis} />}
      {vis.k === 'chipsv' && <ChipsV f={f} vis={vis} />}
      {vis.k === 'virtue3' && <Virtue3 f={f} vis={vis} />}
      {vis.k === 'love' && <Love f={f} vis={vis} />}
    </div>
  </div>
);

export const Clip3: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  const sceneIdx = Math.max(0, SCENES.findIndex((sc) => t >= sc.o - 1e-6 && t < sc.e - 1e-6));
  const scene = SCENES[t >= SCENES[SCENES.length - 1].o ? SCENES.length - 1 : sceneIdx];
  const prevScene = SCENES[SCENES.indexOf(scene) - 1];
  const XF = 8; // 場景切換：8 格快速交叉淡化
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
          拉低能量的五種行為・第 3 種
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
        愛損人，
        <br />
        其實是<span style={{color: GOLD, textShadow: `0 0 ${24 * glow}px rgba(242,195,91,0.7)`}}>不安全感</span>？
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
            src={staticFile('clip3_src.mp4')}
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
                const first = i === 2;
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
                    <span style={{filter: i >= 3 ? 'blur(9px)' : undefined}}>{t}</span>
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
