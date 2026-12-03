import React from "react";
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame} from "remotion";
import {C, PLAYFAIR, SERIF} from "./theme";
import {useDur} from "./dur";
const cl = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const useFade = (i = 10, o = 8) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  return Math.min(interpolate(f, [0, i], [0, 1], cl), interpolate(f, [d - o, d], [1, 0], cl));
};
export const T12: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame();
  const n = Math.max(0, Math.min(text.length, Math.floor((f / 30 - 0.45) / 0.17) + 1));
  const on = f % 16 < 10;
  return <AbsoluteFill style={{background: C.INK, alignItems: "center", justifyContent: "center"}}>
    <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 220, fontVariantNumeric: "lining-nums", color: C.WHITE, letterSpacing: "0.06em", display: "flex"}}>
      {f / 30 < 0.45 ? "" : text.slice(0, n)}<span style={{opacity: on ? 1 : 0, color: C.MARKER, marginLeft: 10}}>|</span>
    </div>
  </AbsoluteFill>;
};
export const T3a: React.FC<{text: string}> = ({text}) => {
  const o = useFade();
  return <div style={{position: "absolute", left: 96, bottom: 80, fontFamily: PLAYFAIR, fontStyle: "italic", fontWeight: 700, fontSize: 58, color: "white", opacity: o, textShadow: "0 4px 20px rgba(0,0,0,.8)"}}>{text}</div>;
};
export const Strike: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), o = useFade(6, 5), w = interpolate(f, [12, 21], [0, 108], cl);
  return <AbsoluteFill style={{alignItems: "center", justifyContent: "center", background: `rgba(0,0,0,${0.35 * o})`}}>
    <div style={{position: "relative", fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 150, color: C.WHITE, opacity: o, textShadow: "0 4px 24px rgba(0,0,0,.9)"}}>{text}
      <div style={{position: "absolute", left: "-4%", top: "54%", width: `${w}%`, height: 12, background: C.MARKER, transform: "rotate(-2deg)"}} /></div>
  </AbsoluteFill>;
};
export const T2: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), o = useFade(8, 6);
  return <div style={{position: "absolute", left: 150, bottom: 190, padding: "14px 38px", background: C.PAPER, color: C.BLACK, fontFamily: SERIF, fontWeight: 600, fontSize: 44, opacity: o, boxShadow: "0 6px 16px rgba(0,0,0,.45)", transform: `rotate(-2deg) translateX(${interpolate(f, [0, 8], [-20, 0], cl)}px)`, clipPath: "polygon(0 8%,2% 30%,0 52%,2% 78%,0 100%,98% 100%,100% 74%,98% 50%,100% 24%,98% 0)"}}>{text}</div>;
};
export const T5: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), o = useFade(1, 16);
  return <AbsoluteFill style={{alignItems: "center", justifyContent: "center", opacity: o, background: "rgba(0,0,0,.28)"}}>
    <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 84, letterSpacing: "0.2em", color: C.WHITE, textShadow: "0 4px 30px rgba(0,0,0,.8)", whiteSpace: "pre", textAlign: "center", lineHeight: 1.35}}>
      {text.split(" ").map((w, k) => <div key={k}>{w.split("").map((c, i) => <span key={i} style={{opacity: interpolate(f, [k * 10 + i * 1.3, k * 10 + i * 1.3 + 10], [0, 1], cl)}}>{c}</span>)}</div>)}
    </div>
  </AbsoluteFill>;
};
export const T13: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{overflow: "hidden"}}>
    {new Array(9).fill(0).map((_, i) => {
      const y = random(`y${f}${i}`) * 1080, h = 8 + random(`h${f}${i}`) * 90;
      return <div key={i} style={{position: "absolute", top: y, left: (random(`x${f}${i}`) - 0.5) * 300, width: 2000, height: h, background: ["rgba(255,30,60,.4)", "rgba(40,255,220,.32)", "rgba(255,255,255,.28)"][i % 3], mixBlendMode: "screen"}} />;
    })}
    <AbsoluteFill style={{background: "repeating-linear-gradient(0deg, rgba(0,0,0,.35) 0 2px, transparent 2px 6px)"}} />
  </AbsoluteFill>;
};
export const Texture: React.FC = () => {
  const f = useCurrentFrame();
  const g = Math.floor(random(`g${f}`) * 6);
  const scratch = f % 700 > 400 && f % 700 < 405;
  return <AbsoluteFill style={{pointerEvents: "none"}}>
    <AbsoluteFill style={{background: "radial-gradient(ellipse at center, transparent 48%, rgba(0,0,0,.5) 115%)"}} />
    <Img src={staticFile(`grain${g}.png`)} style={{position: "absolute", width: 1960, height: 1120, left: -random(`a${f}`) * 40, top: -random(`b${f}`) * 40, opacity: 0.09, mixBlendMode: "overlay"}} />
    {random(`d${f}`) < 0.18 ? <div style={{position: "absolute", left: random(`dx${f}`) * 1920, top: random(`dy${f}`) * 1080, width: 5, height: 4, borderRadius: 4, background: "rgba(255,250,235,.6)"}} /> : null}
    {scratch ? <div style={{position: "absolute", left: 1240, top: 0, width: 1.5, height: 1080, background: "rgba(255,255,255,.35)"}} /> : null}
  </AbsoluteFill>;
};
