import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame} from "remotion";
import {C, INTER, PLAYFAIR} from "./theme";
import {useDur} from "./dur";
export type Data = {image?: string; mode?: string; at?: number; at2?: number; x?: number; y?: number; w2?: number; label?: string; title?: string; sub?: string; grade?: string; w?: number; h?: number};
const cl = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

export const Clip: React.FC<{src: string; zoom?: number; grade?: string; seed: string}> = ({src, zoom = 1.02, grade, seed}) => {
  const f = useCurrentFrame();
  const dir = random(seed) < 0.6 ? 1 : -1;
  const s = zoom + (dir > 0 ? 0 : 0.03) + dir * 0.0003 * f;
  return <AbsoluteFill style={{overflow: "hidden", background: "black"}}>
    <OffthreadVideo muted src={staticFile(src)} style={{width: "100%", height: "100%", objectFit: "cover", transform: `scale(${s})`, filter: grade ?? "contrast(1.06)"}} />
  </AbsoluteFill>;
};

export const FeatureCard: React.FC<{slug: string; data: Data}> = ({slug, data}) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [4, 22], [60, 0], cl), o = interpolate(f, [4, 18], [0, 1], cl);
  const t = interpolate(f, [8, 24], [0, 1], cl);
  return <AbsoluteFill style={{background: `radial-gradient(circle at 70% 45%, #262433 0%, ${C.INK} 65%)`}}>
    <div style={{position: "absolute", left: 130, top: 380, width: 800, opacity: t, transform: `translateY(${(1 - t) * 14}px)`, color: C.WHITE}}>
      <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 44, letterSpacing: "0.12em", color: C.MARKER}}>{data.label}</div>
      <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: (data.title ?? "").length > 7 ? 110 : 190, fontVariantNumeric: "lining-nums", lineHeight: 1.1}}>{data.title}</div>
      <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 40, marginTop: 12}}>{data.sub}</div>
    </div>
    <div style={{position: "absolute", right: 120, top: 250, width: 800, height: 580, borderRadius: 8, overflow: "hidden", opacity: o, transform: `translateX(${x}px)`, boxShadow: "0 20px 60px rgba(0,0,0,.6)"}}>
      <Img src={staticFile(`${slug}/${data.image}`)} style={{width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.03 + f * 0.0005})`}} />
    </div>
  </AbsoluteFill>;
};

export const Hero: React.FC<{slug: string; data: Data}> = ({slug, data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const r = interpolate(f, [0, d], [-8, 6]), s = interpolate(f, [0, d], [1.02, 1.18]);
  const sweep = interpolate(f, [20, 95], [-60, 160], cl);
  return <AbsoluteFill style={{background: "radial-gradient(circle at 50% 45%, #6a5540 0%, #2a221b 55%, #120e0b 100%)", perspective: 1600, alignItems: "center", justifyContent: "center"}}>
    <div style={{width: data.w ?? 800, height: data.h ?? 800, position: "relative", overflow: "hidden", borderRadius: 4, transform: `rotateX(10deg) rotateY(${r}deg) rotateZ(-3deg) scale(${s})`, boxShadow: "0 40px 90px rgba(0,0,0,.7)"}}>
      <Img src={staticFile(`${slug}/${data.image}`)} style={{width: "100%", height: "100%", objectFit: "cover", filter: data.grade ?? "contrast(1.08)"}} />
      <div style={{position: "absolute", inset: 0, background: `linear-gradient(105deg, transparent ${sweep - 18}%, rgba(255,236,190,.38) ${sweep}%, transparent ${sweep + 18}%)`}} />
    </div>
  </AbsoluteFill>;
};

export const Still: React.FC<{src: string; grade?: string; seed: string}> = ({src, grade, seed}) => {
  const f = useCurrentFrame();
  const dx = (random(seed) < 0.5 ? -1 : 1) * 0.45 * f;
  return <AbsoluteFill style={{overflow: "hidden", background: "black"}}>
    <Img src={staticFile(src)} style={{width: "100%", height: "100%", objectFit: "cover", filter: grade, transform: `translateX(${dx}px) scale(${1.08 + 0.0006 * f})`}} />
  </AbsoluteFill>;
};
