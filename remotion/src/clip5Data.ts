import plan from './clip5.json';

// clip1.json 由 work/ 的逐句腳本產生：剪點、字幕卡、動畫場景（時間皆為成片秒數）
export type Vis = {
  k: 'glass' | 'meter' | 'subtext' | 'focus' | 'shift' | 'pair' | 'chipsv';
  focus?: 'both' | 'fear' | 'guilt';
  title?: string;
  chips?: string[];
  tag?: string;
  at?: number[];
  arrow?: number;
  hi?: number;
  gap?: number;
  mk?: number;
  lo?: number;
  a1?: number;
  a2?: number;
  apart?: number;
  anx?: number;
  q1?: number;
  q2?: number;
  a3?: number;
  a4?: number;
  icon?: string;
  t1?: string;
  a5?: number;
  l1?: string;
  l2?: string;
  l3?: string;
  t1?: string;
  mv?: number;
  hv?: number;
  lift?: [number, number];
};
export type Scene = {o: number; e: number; vis: Vis};
export type Sub = {o: number; e: number; text: string};

export const FPS = 30;
export const SCENES = plan.scenes as Scene[];
export const SUBS = plan.subs as Sub[];
export const END_CARD_FRAMES = 150;
export const MAIN_FRAMES = Math.round(plan.total * FPS);
export const TOTAL_FRAMES = MAIN_FRAMES + END_CARD_FRAMES;
