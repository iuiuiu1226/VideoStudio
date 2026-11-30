import React from 'react';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {CORAL, FONT, GOLD, GOLD_SOFT, Stars, label, Mountains} from './Clip1';
import {END_CARD_FRAMES, FPS, MAIN_FRAMES, SCENES, SUBS, Vis} from './clip2Data';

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

// 價格標籤
const PriceTag: React.FC<{x: number; y: number; text: string; v: number; sub?: string}> = ({x, y, text, v, sub}) => (
  <div style={{position: 'absolute', left: x - 170, top: y - 90, width: 340, height: 180, opacity: v, transform: `scale(${0.6 + 0.4 * v})`}}>
    <svg width="340" height="180" viewBox="0 0 340 180">
      <defs>
        <linearGradient id="pt" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffe08a" />
          <stop offset="1" stopColor="#d99a1e" />
        </linearGradient>
      </defs>
      <path d="M20 40 Q20 20 40 20 H240 L320 90 L240 160 H40 Q20 160 20 140 Z" fill="rgba(242,195,91,0.16)" stroke="url(#pt)" strokeWidth="10" strokeLinejoin="round" />
      <circle cx="268" cy="90" r="12" fill="#080c22" stroke="url(#pt)" strokeWidth="6" />
    </svg>
    <div style={{position: 'absolute', left: 36, top: sub ? 36 : 56, width: 210, textAlign: 'center', fontSize: 54, fontWeight: 900, color: GOLD, lineHeight: 1.1, textShadow: '0 4px 14px rgba(0,0,0,0.6)'}}>{text}</div>
    {sub ? <div style={{position: 'absolute', left: 36, top: 108, width: 210, textAlign: 'center', fontSize: 30, fontWeight: 700, color: '#fff'}}>{sub}</div> : null}
  </div>
);

const Hook2: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const tag = ap(f, vis.a1);
  const arrow = ap(f, vis.a2);
  const dim = interpolate(f, [(vis.a2 ?? 1) * FPS, (vis.a2 ?? 1) * FPS + 24], [1, 0.3], clamp);
  const lab = ap(f, vis.a3);
  return (
    <>
      <PriceTag x={270} y={240} text="省！" v={tag} sub="貪小便宜" />
      <svg width="1080" height="520" style={{position: 'absolute', inset: 0}}>
        <path d="M450 240 L600 240" stroke={CORAL} strokeWidth="12" strokeDasharray="16 12" opacity={arrow} fill="none" />
        <path d="M640 240 L590 212 L590 268 Z" fill={CORAL} opacity={arrow} />
      </svg>
      <div
        style={{
          position: 'absolute',
          left: 780 - 150,
          top: 240 - 150,
          width: 300,
          height: 300,
          borderRadius: '50%',
          border: `8px solid ${GOLD}`,
          background: 'radial-gradient(circle, rgba(242,195,91,0.25), rgba(242,195,91,0.03) 70%)',
          boxShadow: `0 0 ${60 * dim}px rgba(242,195,91,${0.8 * dim})`,
          opacity: ap(f, 0, 12) * (0.35 + 0.65 * dim),
          transform: `scale(${(0.8 + 0.2 * dim) * pulse(f, 9)})`,
        }}
      />
      <div style={{...label(58, '#fff'), left: 780, top: 240, transform: 'translate(-50%,-50%)', opacity: lab}}>能量場</div>
    </>
  );
};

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
const Dialog: React.FC<{f: number; vis: Vis}> = ({f, vis}) => (
  <>
    <Bubble2 left={80} top={70} width={760} fill="#ffffff" text="老闆，再算便宜一點啦！" size={50} v={ap(f, vis.a1)} tail="l" />
    <Bubble2 left={330} top={290} width={620} fill="#f2c35b" text="好啦好啦～" size={64} v={ap(f, vis.a2)} tail="r" />
  </>
);

const Lack: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  // 三個連續動作：1. 往下鑽（行為→內在→很深層） 2. 兩顆球合併成「匱乏」 3. 匱乏變成無底洞
  const A = (x?: number, d = 10) => ap(f, x, d);
  const intro = A(vis.b1, 14);
  const dive = A(vis.b2, 28);
  const arrow = A(vis.b3, 18);
  const gone = A(vis.a1, 14);
  const o1 = A(vis.a1);
  const o2 = A(vis.a2);
  const m = A(vis.a3, 24);
  const h = A(vis.a4, 28);
  const wave = Array.from({length: 28}, (_, i) => `${i === 0 ? 'M' : 'L'} ${i * 40} ${300 + Math.sin((i + f / 6) * 0.9) * 5}`).join(' ');
  const pillW = 500 * (1 - h) + 270 * h;
  const pillH = 140 * (1 - h) + 270 * h;
  const coins = [0, 1, 2, 3];
  return (
    <>
      {/* 水面與深處：同一片背景，往下鑽時整個變深 */}
      <div style={{position: 'absolute', left: 0, top: 300, width: 1080, height: 220, background: 'linear-gradient(180deg, rgba(60,120,200,0.32), rgba(10,14,40,0) 90%)', opacity: intro * (1 - dive)}} />
      <svg width="1080" height="520" style={{position: 'absolute', inset: 0, opacity: intro * (1 - dive)}}>
        <path d={wave} stroke="rgba(150,200,255,0.85)" strokeWidth="4" fill="none" />
      </svg>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(60,120,200,0.30), rgba(10,14,40,0.12))', opacity: dive}} />

      {/* 行為：標籤隨著往下鑽往上移走 */}
      <div style={{position: 'absolute', inset: 0, opacity: intro * (1 - dive), transform: `translateY(${-dive * 260}px)`}}>
        <div style={{position: 'absolute', left: 540 - 170, top: 50, transform: 'scale(0.95)', transformOrigin: 'center top'}}>
          <PriceTag x={170} y={90} text="省！" sub="貪小便宜" v={1} />
        </div>
        <div style={{...label(42, 'rgba(255,255,255,0.85)'), left: 540, top: 245, transform: 'translateX(-50%)'}}>看得到的行為</div>
      </div>

      {/* 內在・很深層 */}
      <div style={{position: 'absolute', inset: 0, opacity: (1 - gone), transform: `translateY(${(1 - dive) * 160}px)`}}>
        <div style={{...label(92, '#bfe0ff'), left: 540, top: 70, transform: 'translateX(-50%)', opacity: dive}}>內在</div>
        <svg width="1080" height="520" style={{position: 'absolute', inset: 0}}>
          <g opacity={arrow}>
            <path d="M540 190 L540 330" stroke={GOLD} strokeWidth="9" strokeDasharray="16 12" fill="none" />
            <path d="M540 372 L504 322 L576 322 Z" fill={GOLD} />
          </g>
        </svg>
        <div style={{...label(92, GOLD), left: 540, top: 385, transform: 'translateX(-50%)', opacity: arrow}}>很深層</div>
      </div>

      {/* 渴望、索取別人 → 往中間靠攏，合併成「匱乏」 */}
      <Orb2 cx={290 + 250 * m} cy={250} text="渴望" color="#c0792b" v={o1 * (1 - m)} f={f} size={260 - 60 * m} />
      <Orb2 cx={790 - 250 * m} cy={250} text="索取別人" color="#8a3a6a" v={o2 * (1 - m)} f={f} size={260 - 60 * m} />

      {/* 匱乏 → 無底洞 */}
      <div
        style={{
          position: 'absolute',
          left: 540 - pillW / 2,
          top: 250 - pillH / 2,
          width: pillW,
          height: pillH,
          borderRadius: pillH / 2,
          border: `6px solid ${h > 0.5 ? GOLD : CORAL}`,
          background: h > 0.3 ? `radial-gradient(circle, rgba(0,0,0,${0.55 + 0.4 * h}) 35%, rgba(20,24,60,0.9) 100%)` : 'rgba(255,122,89,0.18)',
          boxShadow: h > 0.3 ? `inset 0 0 60px #000, 0 0 40px rgba(242,195,91,0.45)` : '0 0 50px rgba(255,122,89,0.55)',
          opacity: m,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          overflow: 'hidden',
        }}
      >
        <div style={{fontSize: 84, fontWeight: 900, letterSpacing: 8, opacity: 1 - h, whiteSpace: 'nowrap'}}>匱乏</div>
        <svg width="270" height="270" style={{position: 'absolute', opacity: h}}>
          {[110, 80, 50, 22].map((r, i) => (
            <ellipse key={i} cx="135" cy="135" rx={r} ry={r * 0.82} fill="none" stroke={`rgba(242,195,91,${0.12 + 0.12 * i})`} strokeWidth="3" />
          ))}
        </svg>
      </div>
      {coins.map((i) => {
        const ph = ((f / 34 + i / coins.length) % 1);
        const y = -40 + ph * 290;
        const sc = ph < 0.62 ? 1 : Math.max(0.15, 1 - (ph - 0.62) * 2.4);
        const op = h * (ph < 0.8 ? 1 : Math.max(0, 1 - (ph - 0.8) * 5));
        return <div key={i} style={{position: 'absolute', left: 540 - 24 + (i % 2 ? 14 : -14), top: y - 24, width: 48, height: 48, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #ffe08a, #d99a1e)', boxShadow: '0 0 16px rgba(242,195,91,0.7)', opacity: op, transform: `scale(${sc})`}} />;
      })}
      <div style={{...label(64, '#fff'), left: 540, top: 408, transform: 'translateX(-50%)', opacity: h}}>什麼都不夠</div>
    </>
  );
};

const Save: React.FC<{f: number; vis: Vis}> = ({f, vis}) => (
  <>
    <div style={{...label(50, 'rgba(255,255,255,0.8)'), left: 540, top: 40, transform: 'translateX(-50%)', opacity: ap(f, 0.1)}}>眼睛只看著…</div>
    <PriceTag x={290} y={270} text="省40" sub="元" v={ap(f, vis.a1)} />
    <PriceTag x={790} y={270} text="省50" sub="元" v={ap(f, vis.a2)} />
  </>
);

const Gauge: React.FC<{cx: number; name: string; v: number; down: number}> = ({cx, name, v, down}) => {
  const level = 1 - 0.7 * down;
  return (
    <div style={{position: 'absolute', left: cx - 90, top: 40, width: 180, height: 440, opacity: v}}>
      <div style={{position: 'absolute', left: 30, top: 0, width: 120, height: 340, borderRadius: 30, border: `6px solid ${GOLD}`, overflow: 'hidden', background: 'rgba(255,255,255,0.05)'}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: `${level * 100}%`,
            background: down > 0.5 ? 'linear-gradient(180deg,#ff9a6b,#b8322a)' : 'linear-gradient(180deg,#ffe08a,#d99a1e)',
          }}
        />
      </div>
      <div style={{...label(46, '#fff'), left: 90, top: 360, transform: 'translateX(-50%)'}}>{name}</div>
    </div>
  );
};
const Drop: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const down = ap(f, vis.a3, 24);
  const hl1 = ap(f, vis.a1, 10);
  const hl2 = ap(f, vis.a2, 10);
  return (
    <>
      <div style={{transform: `scale(${1 + 0.06 * hl1 * (1 - down)})`, transformOrigin: '340px 250px'}}>
        <Gauge cx={340} name="自尊感" v={ap(f, 0.1)} down={down} />
      </div>
      <div style={{transform: `scale(${1 + 0.06 * hl2 * (1 - down)})`, transformOrigin: '740px 250px'}}>
        <Gauge cx={740} name="個人自信" v={ap(f, 0.1)} down={down} />
      </div>
      <div style={{...label(120, CORAL), left: 540, top: 170, transform: 'translate(-50%,0)', opacity: down}}>↓</div>
    </>
  );
};

const Sparkle2: React.FC<{x: number; y: number; f: number; ph: number}> = ({x, y, f, ph}) => {
  const s = 0.5 + 0.5 * Math.sin(f / 6 + ph);
  return <div style={{position: 'absolute', left: x, top: y, width: 26, height: 26, transform: `translate(-50%,-50%) scale(${0.4 + s}) rotate(45deg)`, background: '#fff7d6', boxShadow: '0 0 18px #ffe28a', opacity: 0.4 + 0.6 * s, borderRadius: 4}} />;
};
const Virtue2: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const appear = ap(f, 0, 14);
  const r1 = ap(f, vis.q1, 16);
  const r2 = ap(f, vis.q2, 16);
  const q = appear * (1 - r1);
  const jar = ap(f, vis.a1);
  const go = interpolate(f, [(vis.a2 ?? 99) * FPS, (vis.a2 ?? 99) * FPS + 45], [0, 1], clamp);
  const heart = ap(f, vis.a3);
  const ring = (cx: number, r: number): React.CSSProperties => ({
    position: 'absolute',
    left: cx - 170,
    top: 270 - 170,
    width: 340,
    height: 340,
    borderRadius: '50%',
    border: `6px solid ${GOLD}`,
    background: 'radial-gradient(circle, rgba(242,195,91,0.22), rgba(242,195,91,0.04) 70%)',
    boxShadow: '0 0 40px rgba(242,195,91,0.45)',
    opacity: r,
    transform: `scale(${0.7 + 0.3 * r})`,
  });
  return (
    <>
      <div style={{...label(230, GOLD), left: 540, top: 260, transform: 'translate(-50%,-50%)', opacity: q, textShadow: '0 0 40px rgba(242,195,91,0.7)', lineHeight: 1}}>？</div>
      <div style={ring(540 - 215, r1)} />
      <div style={ring(540 + 215, r2)} />
      <div style={{...label(76, '#fff'), left: 325, top: 270, transform: 'translate(-50%,-50%)', opacity: r1}}>{vis.l1}</div>
      <div style={{...label(60, '#fff'), left: 755, top: 270, transform: 'translate(-50%,-50%)', opacity: r2}}>{vis.l2}</div>
      {[0, 1, 2].map((i) => {
        const p = Math.min(1, Math.max(0, go * 1.4 - i * 0.2));
        const x = 325 + (755 - 325) * p;
        const y = 270 - 40 - Math.sin(p * Math.PI) * 120;
        return <div key={i} style={{position: 'absolute', left: x - 24 + (i - 1) * 26, top: y - 24, width: 48, height: 48, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #ffe08a, #d99a1e)', opacity: jar * (p < 1 ? 1 : 0), boxShadow: '0 0 18px rgba(242,195,91,0.7)'}} />;
      })}
      <div style={{...label(120, '#ff6b8b'), left: 540, top: 20, transform: `translateX(-50%) scale(${0.6 + 0.4 * heart})`, opacity: heart, textShadow: '0 0 30px rgba(255,107,139,0.7)'}}>♥</div>
      <div style={{opacity: r2}}>
        <Sparkle2 x={540} y={270} f={f} ph={0} />
        <Sparkle2 x={540} y={150} f={f} ph={2} />
        <Sparkle2 x={540} y={400} f={f} ph={4} />
      </div>
    </>
  );
};

const Share: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const jar = ap(f, vis.a1);
  const go = interpolate(f, [(vis.a2 ?? 1) * FPS, (vis.a2 ?? 1) * FPS + 45], [0, 1], clamp);
  const heart = ap(f, vis.a3);
  return (
    <>
      <Orb2 cx={210} cy={270} text="我" color="#b8862a" v={ap(f, 0, 12)} f={f} size={190} />
      <Orb2 cx={870} cy={270} text="親朋好友" color="#2a5cb8" v={ap(f, 0, 12)} f={f} size={230} />
      {[0, 1, 2].map((i) => {
        const p = Math.min(1, Math.max(0, go * 1.4 - i * 0.2));
        const x = 330 + (650 - 330) * p;
        return <div key={i} style={{position: 'absolute', left: x - 28, top: 250 + (i - 1) * 46 - 28, width: 56, height: 56, borderRadius: '50%', background: 'radial-gradient(circle at 35% 30%, #ffe08a, #d99a1e)', opacity: jar * (p < 1 ? 1 : 0), boxShadow: '0 0 20px rgba(242,195,91,0.7)'}} />;
      })}
      <div style={{...label(44, GOLD), left: 540, top: 80, transform: 'translateX(-50%)', opacity: jar}}>🍪 餅乾零食</div>
      <div style={{...label(120, '#ff6b8b'), left: 540, top: 330, transform: `translateX(-50%) scale(${0.6 + 0.4 * heart})`, opacity: heart, textShadow: '0 0 30px rgba(255,107,139,0.7)'}}>♥</div>
    </>
  );
};

const Hands: React.FC<{f: number; vis: Vis}> = ({f, vis}) => {
  const down = ap(f, vis.a1);
  const up = ap(f, vis.a2);
  const win = ap(f, vis.a3);
  const card = (cx: number, v: number, arrow: string, title: string, sub: string, hl: boolean): React.ReactNode => (
    <div
      style={{
        position: 'absolute',
        left: cx - 210,
        top: 92,
        width: 420,
        height: 262,
        borderRadius: 36,
        border: `6px solid ${hl ? GOLD : 'rgba(255,255,255,0.3)'}`,
        background: hl ? 'rgba(242,195,91,0.12)' : 'rgba(255,255,255,0.05)',
        boxShadow: hl ? `0 0 ${50 * win}px rgba(242,195,91,${0.8 * win})` : undefined,
        opacity: v * (hl ? 1 : 0.7),
        transform: `translateY(${(1 - v) * 24}px) scale(${hl ? 1 + 0.04 * win : 1})`,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 4,
      }}
    >
      <div style={{fontSize: 84, fontWeight: 900, color: hl ? GOLD : '#fff', lineHeight: 1}}>{arrow}</div>
      <div style={{fontSize: 48, fontWeight: 900, color: hl ? GOLD : '#fff', marginTop: 8}}>{title}</div>
      <div style={{fontSize: 38, fontWeight: 700, color: 'rgba(255,255,255,0.85)', marginTop: 4}}>{sub}</div>
    </div>
  );
  return (
    <>
      <div style={{...label(52, GOLD), left: 540, top: 4, transform: 'translateX(-50%)', opacity: ap(f, 0.1)}}>施比受更有福</div>
      {card(300, up, '↑', '手心向上', '索取', false)}
      {card(780, down, '↓', '手心向下', '付出', true)}
      <div style={{...label(50, GOLD), left: 780, top: 372, transform: 'translateX(-50%)', opacity: win, textShadow: '0 0 24px rgba(242,195,91,0.7)'}}>豐盛與自主</div>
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
      {vis.k === 'hook2' && <Hook2 f={f} vis={vis} />}
      {vis.k === 'dialog' && <Dialog f={f} vis={vis} />}
      {vis.k === 'lack' && <Lack f={f} vis={vis} />}
      {vis.k === 'save' && <Save f={f} vis={vis} />}
      {vis.k === 'drop' && <Drop f={f} vis={vis} />}
      {vis.k === 'virtue2' && <Virtue2 f={f} vis={vis} />}
      {vis.k === 'share' && <Share f={f} vis={vis} />}
      {vis.k === 'hands' && <Hands f={f} vis={vis} />}
    </div>
  </div>
);

export const Clip2: React.FC = () => {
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
          拉低能量的五種行為・第 2 種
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
        貪小便宜，
        <br />
        其實是<span style={{color: GOLD, textShadow: `0 0 ${24 * glow}px rgba(242,195,91,0.7)`}}>匱乏</span>？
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
            src={staticFile('clip2_src.mp4')}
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
          <div style={{position: 'absolute', left: 90, width: 900, top: 1140, display: 'flex', justifyContent: 'center', opacity: subOp}}>
            <div
              style={{
                textAlign: 'center',
                fontSize: 44,
                fontWeight: 600,
                lineHeight: 1.5,
                letterSpacing: 1,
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
                const first = i === 1;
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
                    <span style={{filter: i >= 2 ? 'blur(9px)' : undefined}}>{t}</span>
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
