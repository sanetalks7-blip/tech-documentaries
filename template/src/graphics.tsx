import React from "react";
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from "remotion";
import {C, INTER, PLAYFAIR, SERIF} from "./theme";
import {useDur} from "./dur";
import type {Data} from "./shots";
const cl = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const MUSEUM = "#E1D0B0";
type G = React.FC<{slug: string; data: Data}>;

// A compact disc seen from the shiny side. ring 0..1 = how much of the rim the pen has covered.
export const Disc: React.FC<{size: number; turn?: number; ring?: number; pen?: boolean; tape?: number; note?: number; tape3?: number}> = ({size, turn = 0, ring = 0, pen, tape = 0, note = 0, tape3 = 0}) => {
  const R = 480, a = ring * Math.PI * 2 - Math.PI / 2, px = 500 + R * 0.945 * Math.cos(a), py = 500 + R * 0.945 * Math.sin(a), len = 2 * Math.PI * R * 0.945;
  return <div style={{position: "relative", width: size, height: size}}>
    <div style={{position: "absolute", inset: "2%", borderRadius: "50%", boxShadow: "0 40px 90px rgba(0,0,0,.65)", overflow: "hidden", background: "#b9bec6"}}>
      <div style={{position: "absolute", inset: 0, transform: `rotate(${turn}deg)`, background: "conic-gradient(from 20deg,#cfd4da,#f5f7f9 6%,#c9b3e6 10%,#8fd0f0 14%,#a8ecc0 18%,#f3ef9c 22%,#f0b093 26%,#cfd4da 32%,#9da3ac 44%,#e9ecef 52%,#d6b6ea 58%,#8ccdf0 62%,#a9eec5 66%,#f4ee9a 70%,#eeaa96 74%,#cfd4da 80%,#a3a9b2 92%,#cfd4da)"}} />
      <div style={{position: "absolute", inset: 0, background: "repeating-radial-gradient(circle at 50% 50%, rgba(255,255,255,.07) 0 1.5px, rgba(0,0,0,.06) 1.5px 4px)"}} />
    </div>
    <svg viewBox="0 0 1000 1000" style={{position: "absolute", inset: 0, overflow: "visible"}}>
      <circle cx={500} cy={500} r={R * 0.885} fill="none" stroke="rgba(60,64,72,.45)" strokeWidth={2} />
      <circle cx={500} cy={500} r={R * 0.945} fill="none" stroke="#0b0b0d" strokeWidth={R * 0.1} strokeDasharray={len} strokeDashoffset={len * (1 - ring)} transform="rotate(-90 500 500)" opacity={0.93} />
      <circle cx={500} cy={500} r={150} fill="#8d939c" opacity={0.55} /><circle cx={500} cy={500} r={128} fill="#e8ebee" opacity={0.75} />
      <circle cx={500} cy={500} r={62} fill="#15161c" />
      {tape > 0 ? <g opacity={tape} transform={`rotate(38 500 500) translate(0 ${(1 - tape) * -60})`}><rect x={420} y={4} width={160} height={74} fill="#1c1c1f" /><rect x={420} y={4} width={160} height={10} fill="#3b3b40" /></g> : null}
      {tape3 > 0 ? [10, 130, 250].map((a, i) => { const o = Math.max(0, Math.min(1, tape3 * 3 - i)); return <g key={a} opacity={o} transform={`rotate(${a} 500 500) translate(0 ${(1 - o) * -50})`}><rect x={455} y={8} width={90} height={62} fill="#1c1c1f" /></g>; }) : null}
      {note > 0 ? <g opacity={note} transform={`rotate(-30 500 500) translate(0 ${(1 - note) * -60})`}><path d="M395 -70 h210 v165 l-30 25 h-180 z" fill="#f6dd57" /><path d="M605 95 l-30 25 v-25 z" fill="#c9ae2d" /></g> : null}
      {pen ? <g transform={`translate(${px} ${py}) rotate(38)`}>
        <path d="M-7 0 L7 0 L15 -34 L-15 -34 Z" fill="#0b0b0d" /><path d="M-15 -34 H15 L26 -90 H-26 Z" fill="#26262b" />
        <rect x={-30} y={-338} width={60} height={250} rx={10} fill="#d9d7d0" /><rect x={-30} y={-338} width={18} height={250} rx={8} fill="#f6f5f1" /><rect x={-31} y={-470} width={62} height={150} rx={14} fill="#141417" />
      </g> : null}
    </svg>
  </div>;
};

export const DiscShot: G = ({data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const ring = data.mode === "done" ? 1 : data.mode === "ring" ? interpolate(f, [12, d * 0.86], [0, 1], cl) : 0;
  const T = (s?: number) => interpolate(f, [(s ?? 0) * 30, (s ?? 0) * 30 + 12], [0, 1], cl);
  const z = interpolate(f, [0, d], [1, 1.07]);
  return <AbsoluteFill style={{background: "radial-gradient(circle at 50% 45%, #3a3d48 0%, #1a1b22 50%, #0b0c11 100%)", perspective: 1800, alignItems: "center", justifyContent: "center"}}>
    <div style={{transform: `rotateX(22deg) scale(${z})`, marginTop: 60}}>
      <Disc size={830} turn={f * 0.12} ring={ring} pen={data.mode === "ring" && ring < 1} tape={data.mode === "tape" ? T(data.at) : 0} tape3={data.mode === "tape3" ? interpolate(f, [(data.at ?? 0.5) * 30, (data.at ?? 0.5) * 30 + 60], [0, 1], cl) : 0} note={data.mode === "tape" ? T(data.at2) : 0} />
    </div>
  </AbsoluteFill>;
};

export const Museum: G = ({slug, data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const z = interpolate(f, [0, d], [1, 1.045]), o = (k: number) => interpolate(f, [k, k + 14], [0, 1], cl);
  const mat: React.CSSProperties = {width: 560, height: 560, background: "#fbf8f1", boxShadow: "inset 0 0 0 2px #D9C5A4, 0 14px 34px rgba(60,40,10,.28)", display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden"};
  return <AbsoluteFill style={{background: `radial-gradient(circle at 50% 40%, #efe2c8, ${MUSEUM} 70%, #cbb78f)`, alignItems: "center", justifyContent: "center"}}>
    <div style={{transform: `scale(${z})`, textAlign: "center"}}>
      <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 64, color: C.BLACK, marginBottom: 44, opacity: o(4), fontVariantNumeric: "lining-nums"}}>{data.title}</div>
      <div style={{display: "flex", gap: 110, justifyContent: "center"}}>
        {[0, 1].map((k) => <div key={k} style={{opacity: o(8 + k * 10)}}>
          <div style={mat}>{k === 0 ? <Disc size={490} turn={f * 0.5} /> : <Img src={staticFile(`${slug}/${data.image}`)} style={{width: 520, mixBlendMode: "multiply"}} />}</div>
          <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 30, letterSpacing: "0.16em", color: "#5b4a2c", marginTop: 24}}>{k === 0 ? data.label : data.sub}</div>
        </div>)}
      </div>
    </div>
  </AbsoluteFill>;
};

// A white-background product photo on warm paper, slow push.
export const ObjectShot: G = ({slug, data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  return <AbsoluteFill style={{background: "radial-gradient(circle at 50% 45%, #f1e6cf 0%, #d8c49c 60%, #8f7a52 125%)", alignItems: "center", justifyContent: "center"}}>
    <Img src={staticFile(`${slug}/${data.image}`)} style={{height: data.h ?? 1000, mixBlendMode: "multiply", filter: (data as any).glow ? `brightness(${(data as any).glow})` : undefined, transform: `rotate(${interpolate(f, [0, d], [-2, 2])}deg) scale(${interpolate(f, [0, d], [1, 1.12])})`}} />
  </AbsoluteFill>;
};

// Same disc, two machines: the stereo plays, the computer refuses at data.at seconds.
export const Machines: G = ({data}) => {
  const f = useCurrentFrame(), no = interpolate(f, [(data.at ?? 4) * 30, (data.at ?? 4) * 30 + 10], [0, 1], cl), L = interpolate(f, [4, 20], [0, 1], cl), Rr = interpolate(f, [(data.at2 ?? 3) * 30, (data.at2 ?? 3) * 30 + 16], [0, 1], cl);
  const label: React.CSSProperties = {fontFamily: INTER, fontWeight: 600, fontSize: 34, letterSpacing: "0.16em", color: C.WHITE, marginTop: 26, textAlign: "center"};
  return <AbsoluteFill style={{background: "#16171A"}}>
    <div style={{position: "absolute", left: 959, top: 120, width: 2, height: 840, background: "rgba(235,227,210,.18)"}} />
    <div style={{position: "absolute", left: 0, width: 960, top: 165, opacity: L, display: "flex", flexDirection: "column", alignItems: "center"}}>
      <Disc size={420} turn={f * 7} />
      <div style={{display: "flex", gap: 10, height: 170, alignItems: "center", marginTop: 40}}>
        {new Array(34).fill(0).map((_, i) => <div key={i} style={{width: 11, borderRadius: 6, background: C.MARKER, height: 22 + 140 * Math.abs(Math.sin(i * 0.9 + f * 0.17) * Math.sin(i * 0.37 + f * 0.09))}} />)}
      </div>
      <div style={label}>{data.label}</div>
    </div>
    <div style={{position: "absolute", left: 960, width: 960, top: 165, opacity: Rr, display: "flex", flexDirection: "column", alignItems: "center"}}>
      <div style={{filter: `grayscale(${no}) brightness(${1 - 0.45 * no})`}}><Disc size={420} turn={Math.min(f, (data.at ?? 4) * 30) * 7} /></div>
      <div style={{position: "relative", width: 470, height: 170, marginTop: 40, display: "flex", gap: 10, alignItems: "center", justifyContent: "center"}}>
        {new Array(34).fill(0).map((_, i) => <div key={i} style={{width: 11, borderRadius: 6, background: (data as any).both ? C.MARKER : "#6b6d75", height: (data as any).both ? 22 + 140 * Math.abs(Math.sin(i * 0.9 + f * 0.17) * Math.sin(i * 0.37 + f * 0.09)) : 8}} />)}
      </div>
      <div style={label}>{data.sub}</div>
      <svg width={300} height={300} viewBox="0 0 100 100" style={{position: "absolute", top: 60, opacity: no, transform: `scale(${1.5 - 0.5 * no})`}}><path d="M18 18 L82 82 M82 18 L18 82" stroke="#C8102E" strokeWidth={11} strokeLinecap="round" /></svg>
    </div>
  </AbsoluteFill>;
};

// B4 tilted page. data.at/at2 = highlight top/height in % of the page image, data.x/w2 in %.
export const DocShot: G = ({slug, data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const hl = interpolate(f, [26, 54], [0, 1], cl), s = interpolate(f, [0, d], [1, 1.09]);
  return <AbsoluteFill style={{background: "linear-gradient(160deg,#ffffff,#d9d9d7)", perspective: 1700, alignItems: "center"}}>
    <div style={{position: "absolute", top: data.y ?? -60, width: data.w ?? 1480, transform: `rotateY(-5deg) rotateX(4deg) rotateZ(-2deg) scale(${s})`, boxShadow: "0 24px 60px rgba(0,0,0,.35)", transformOrigin: "50% 40%"}}>
      <Img src={staticFile(`${slug}/${data.image}`)} style={{width: "100%", display: "block"}} />
      {data.at !== undefined ? <div style={{position: "absolute", left: `${data.x ?? 5}%`, top: `${data.at}%`, height: `${data.at2 ?? 4}%`, width: `${(data.w2 ?? 60) * hl}%`, background: "#FDCB01", opacity: 0.55, mixBlendMode: "multiply"}} /> : null}
    </div>
  </AbsoluteFill>;
};

export const T1: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const o = Math.min(interpolate(f, [0, 10], [0, 1], cl), interpolate(f, [d - 8, d], [1, 0], cl)), y = interpolate(f, [0, 10], [12, 0], cl);
  const [a, b] = text.split("|");
  return <AbsoluteFill style={{alignItems: "center", justifyContent: "center", background: `rgba(0,0,0,${0.42 * o})`, opacity: o}}>
    <div style={{transform: `translateY(${y}px)`, textAlign: "center", color: C.WHITE, textShadow: "0 4px 20px rgba(0,0,0,.7)"}}>
      <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 170, lineHeight: 1.05, fontVariantNumeric: "lining-nums"}}>{a}</div>
      {b ? <div style={{fontFamily: SERIF, fontWeight: 600, fontSize: 48, marginTop: 14}}>{b}</div> : null}
    </div>
  </AbsoluteFill>;
};
export const T3b: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const o = Math.min(interpolate(f, [0, 10], [0, 1], cl), interpolate(f, [d - 8, d], [1, 0], cl));
  return <div style={{position: "absolute", left: 110, bottom: 110, fontFamily: PLAYFAIR, fontStyle: "italic", fontWeight: 700, fontSize: 64, color: "#FDCB01", opacity: o, WebkitTextStroke: "0px", textShadow: "0 0 6px #000, 2px 2px 0 #1a1300, -2px -2px 0 #1a1300, 2px -2px 0 #1a1300, -2px 2px 0 #1a1300"}}>{text}</div>;
};
