import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {loadFont} from "@remotion/google-fonts/BebasNeue";
import {loadFont as archivo} from "@remotion/google-fonts/ArchivoBlack";
const ARCHIVO = archivo("normal", {weights: ["400"], subsets: ["latin"]}).fontFamily;
import {loadFont as anton} from "@remotion/google-fonts/Anton";
const ANTON = anton("normal", {weights: ["400"], subsets: ["latin"]}).fontFamily;
import {Disc} from "./graphics";
const BEBAS = loadFont("normal", {weights: ["400"], subsets: ["latin"]}).fontFamily;
const RED = "#C8191E", CREAM = "#EFE4CF";
// Tech Meter-style thumbnail: grid background, one huge hero object, 3-7 words with one red phrase.
// props: lines [{t, c: "cream"|"red"|"ink", s}], paper, ring, pen {src, x, y, w, r}, lock, tag, layout
export const Thumb: React.FC<any> = (p) => {
  const ink = p.paper ? "#111" : CREAM;
  const grid = p.paper
    ? "linear-gradient(rgba(0,0,0,.09) 2px, transparent 2px) 0 0/48px 48px, linear-gradient(90deg, rgba(0,0,0,.09) 2px, transparent 2px) 0 0/48px 48px, #efece6"
    : "linear-gradient(rgba(255,255,255,.07) 2px, transparent 2px) 0 0/52px 52px, linear-gradient(90deg, rgba(255,255,255,.07) 2px, transparent 2px) 0 0/52px 52px, #232326";
  return <AbsoluteFill style={{background: grid, overflow: "hidden"}}>
    <AbsoluteFill style={{background: p.paper ? "radial-gradient(ellipse at 60% 50%, transparent 50%, rgba(80,70,50,.35))" : "radial-gradient(ellipse at 62% 50%, rgba(255,255,255,.07), transparent 45%, rgba(0,0,0,.55) 100%)"}} />
    {p.big ? <div style={{position: "absolute", right: -40, top: -150, fontFamily: BEBAS, fontSize: 760, color: p.paper ? "rgba(0,0,0,.06)" : "rgba(255,255,255,.05)", lineHeight: 1}}>{p.big}</div> : null}
    {p.discs ? p.discs.map((d: any, i: number) => <div key={i} style={{position: "absolute", left: d.x, top: d.y}}>
        <div style={{transform: `rotate(${d.rot ?? 0}deg)`}}><Disc size={d.size} turn={d.turn ?? 30} ring={d.ring ?? 0} /></div>
        {d.mark ? <div style={{position: "absolute", left: -100, width: d.size + 200, top: d.size + 6, display: "flex", justifyContent: "center", alignItems: "center", gap: 18, fontFamily: BEBAS, fontSize: 92, color: d.mark === "x" ? RED : CREAM}}><span>{d.label}</span><svg viewBox="0 0 40 40" width={64} height={64}>{d.mark === "x" ? <path d="M8 8 L32 32 M32 8 L8 32" stroke={RED} strokeWidth={7} strokeLinecap="round" /> : <path d="M6 21 L16 31 L35 9" stroke={CREAM} strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />}</svg></div> : null}
      </div>) : null}
    {p.lock ? <svg viewBox="0 0 100 120" width={p.lock.w} style={{position: "absolute", left: p.lock.x, top: p.lock.y, filter: "drop-shadow(0 10px 18px rgba(0,0,0,.6))"}}>
        <path d="M25 52 V36 a25 25 0 0 1 50 0 V52" fill="none" stroke="#cfd3d8" strokeWidth={10} transform={p.lock.open ? "translate(0 -18)" : ""} />
        <rect x={12} y={50} width={76} height={62} rx={9} fill={RED} /><circle cx={50} cy={76} r={8} fill="#5a0b0f" /><rect x={46} y={78} width={8} height={18} rx={3} fill="#5a0b0f" />
      </svg> : null}
    {p.pen ? <Img src={staticFile(p.pen.src)} style={{position: "absolute", left: p.pen.x, top: p.pen.y, width: p.pen.w, transform: `rotate(${p.pen.r ?? 0}deg)`, filter: "drop-shadow(0 18px 22px rgba(0,0,0,.55))"}} /> : null}
    <svg width={0} height={0} style={{position: "absolute"}}><filter id="worn"><feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves={2} seed={7} result="n" /><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 30 -23" result="specks" /><feComposite in="SourceGraphic" in2="specks" operator="out" /></filter></svg>
    <div style={{position: "absolute", left: p.tx ?? 46, top: p.ty ?? 40, width: p.tw ?? 640, lineHeight: p.lh ?? 0.92}}>
      {p.lines.map((l: any, i: number) => <div key={i} style={{fontFamily: p.font === "bebas" ? BEBAS : ANTON, fontSize: l.s ?? 120, color: l.c === "red" ? RED : ink, letterSpacing: "-0.012em", whiteSpace: "nowrap", textTransform: "uppercase", transform: l.i ? "skewX(-9deg)" : undefined, transformOrigin: "left bottom", filter: `url(#worn) drop-shadow(0 5px 8px rgba(0,0,0,${p.paper ? 0.18 : 0.55}))`, marginBottom: l.gap ?? 0}}>
        {(l.parts ?? [[l.t, l.c]]).map((q: any, k: number) => <span key={k} style={{color: q[1] === "red" ? RED : ink}}>{q[0]}</span>)}
      </div>)}
    </div>
    {p.tag ? <div style={{position: "absolute", left: p.tx ?? 46, top: p.tagY, bottom: p.tagY === undefined ? 40 : undefined, fontFamily: ARCHIVO, fontSize: p.tagS ?? 34, letterSpacing: "0.01em", color: p.paper ? "#111" : CREAM, filter: "drop-shadow(0 3px 6px rgba(0,0,0,.5))"}}>{p.tag}</div> : null}
  </AbsoluteFill>;
};

// Layout of Tech Meter's "pencil" thumbnail: white sketch-grid paper, two full-width headline lines on top,
// a huge tilted hero object cut off by the bottom edge, a tool touching it from the right, faded giant letters behind.
export const Thumb2: React.FC<any> = (p) => {
  const lines: React.ReactNode[] = [];
  for (let i = 0; i < 16; i++) lines.push(<path key={"v" + i} d={`M${i * 92 - 20} -20 Q${i * 92 - 14 + (i % 3) * 4} 360 ${i * 92 - 22 + (i % 2) * 6} 760`} />);
  for (let i = 0; i < 9; i++) lines.push(<path key={"h" + i} d={`M-20 ${i * 92 + 18} Q640 ${i * 92 + 12 + (i % 3) * 5} 1300 ${i * 92 + 22}`} />);
  return <AbsoluteFill style={{background: "#fbfbf9", overflow: "hidden"}}>
    <svg width={1280} height={720} style={{position: "absolute"}}><filter id="sk"><feTurbulence baseFrequency="0.02" numOctaves={2} seed={3} /><feDisplacementMap in="SourceGraphic" scale={3} /></filter>
      <g stroke="#2a2a2a" strokeWidth={2.2} fill="none" opacity={0.62} filter="url(#sk)">{lines}</g></svg>
    <AbsoluteFill style={{background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(60,55,45,.22))"}} />
    {p.ghost ? <div style={{position: "absolute", left: 0, right: 0, top: p.ghostY ?? 250, display: "flex", justifyContent: "space-between", padding: "0 40px", fontFamily: ARCHIVO, fontSize: p.ghostS ?? 330, lineHeight: 1}}>
      <span style={{color: "rgba(40,40,40,.16)"}}>{p.ghost[0]}</span><span style={{color: "rgba(200,25,30,.16)"}}>{p.ghost[1]}</span></div> : null}
    <div style={{position: "absolute", left: p.dx ?? 260, top: p.dy ?? 220, perspective: 1400}}>
      <div style={{transform: `rotateX(${p.tilt ?? 28}deg) rotateZ(${p.rot ?? -8}deg)`, filter: "drop-shadow(0 30px 30px rgba(0,0,0,.35))"}}><Disc size={p.size ?? 760} turn={20} ring={p.ring ?? 0.7} /></div>
    </div>
    {p.pen ? <Img src={staticFile(p.pen.src)} style={{position: "absolute", left: p.pen.x, top: p.pen.y, width: p.pen.w, transform: `rotate(${p.pen.r ?? 0}deg)`, filter: "drop-shadow(0 16px 18px rgba(0,0,0,.35))"}} /> : null}
    <div style={{position: "absolute", left: p.tx ?? 40, top: p.ty ?? 26, textAlign: "left", fontFamily: ARCHIVO, fontSize: p.ts ?? 66, lineHeight: 1.0, letterSpacing: "-0.02em", color: "#0e0e0e", transform: `scaleX(${p.sx ?? 0.8})`, transformOrigin: "left top",
      textShadow: "0 0 10px #fff, 0 0 4px #fff, 3px 3px 0 #fff, -3px -3px 0 #fff, 3px -3px 0 #fff, -3px 3px 0 #fff"}}>
      {p.lines.map((l: any, i: number) => <div key={i} style={{whiteSpace: "nowrap"}}>{(l.parts ?? [[l.t]]).map((q: any, k: number) => <span key={k} style={{color: q[1] === "red" ? "#D0141C" : undefined}}>{q[0]}</span>)}</div>)}
    </div>
  </AbsoluteFill>;
};
