import React from "react";
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame} from "remotion";
import {loadFont} from "@remotion/google-fonts/SpecialElite";
import {C, INTER, PLAYFAIR, SERIF} from "./theme";
import {useDur} from "./dur";
const TYPE = loadFont("normal", {weights: ["400"], subsets: ["latin"]}).fontFamily;
const cl = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
type Any = {slug: string; data: any};
const on = (f: number, t = 0, n = 12) => interpolate(f, [t * 30, t * 30 + n], [0, 1], cl);
const DARK = "radial-gradient(circle at 35% 45%, #2b2d37 0%, #16171d 55%, #0b0c11 100%)";
const AMBER = "#D27D02", BLUE = "#4aa3d8", RED = "#C8102E", GREEN = "#58b368";
const COL: Record<string, string> = {music: AMBER, data: BLUE, bad: RED, good: GREEN, grey: "#777b85", ink: "#08080a"};

// Disc from above with radial zones. rings: {r0,r1,c,at,off?,dash?}; ink: {r,t0,t1}; spiral: [t0,t1,r]; beam: "in" | "out"; lines: {text,at,off?,c?}
export const Sess: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  const S = 470, cx = 500, cy = 500, ink = data.ink ? interpolate(f, [data.ink.t0 * 30, data.ink.t1 * 30], [0, 1], cl) : 0;
  const path = (() => { if (!data.spiral) return ""; let p = ""; const R = data.spiral[2] ?? 450; for (let a = 0; a <= 360 * 15; a += 6) { const r = 155 + (R - 155) * a / 5400, t = a * Math.PI / 180; p += `${a ? "L" : "M"}${(cx + r * Math.cos(t)).toFixed(1)} ${(cy + r * Math.sin(t)).toFixed(1)}`; } return p; })();
  const sp = data.spiral ? interpolate(f, [data.spiral[0] * 30, data.spiral[1] * 30], [0, 1], cl) : 0;
  const bt = data.beam ? interpolate(f, [(data.beamAt ?? 0.6) * 30, d * 0.85], [0, 1], cl) : 0;
  const br = data.beam === "in" ? 455 - 290 * bt : 165 + (data.beamEnd ? data.beamEnd - 165 : 290) * bt;
  const z = data.still ? 1 : interpolate(f, [0, d], [1, 1.035]);
  return <AbsoluteFill style={{background: DARK}}>
    <div style={{position: "absolute", left: 90, top: 80, width: 920, height: 920, transform: `scale(${z})`}}>
      <div style={{position: "absolute", inset: "3%", borderRadius: "50%", background: "conic-gradient(from 30deg,#9aa0a9,#d9dde2 8%,#a6acb5 20%,#c9ced5 32%,#8f959e 48%,#d4d8dd 60%,#a0a6af 72%,#cdd2d8 86%,#9aa0a9)", boxShadow: "0 30px 80px rgba(0,0,0,.6)"}} />
      <svg viewBox="0 0 1000 1000" style={{position: "absolute", inset: 0}}>
        {(data.rings ?? []).map((r: any, i: number) => {
          const o = on(f, r.at ?? 0) * (1 - (r.off !== undefined ? on(f, r.off, 24) : 0)), w = r.r1 - r.r0, m = (r.r0 + r.r1) / 2, L = 2 * Math.PI * m;
          return <circle key={i} cx={cx} cy={cy} r={m} fill="none" stroke={COL[r.c]} strokeWidth={w} opacity={o * (r.o ?? 0.72)} strokeDasharray={r.dash ? "26 18" : `${L * on(f, r.at ?? 0, 26)} ${L}`} transform="rotate(-90 500 500)" />;
        })}
        {data.spiral ? <path d={path} fill="none" stroke="#1d1e25" strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - sp} /> : null}
        {data.edge !== undefined ? <circle cx={cx} cy={cy} r={456} fill="none" stroke="#FDCB01" strokeWidth={26} opacity={on(f, data.edge) * (0.6 + 0.4 * Math.sin(f / 7))} /> : null}
        {data.ink ? <circle cx={cx} cy={cy} r={(data.ink.r + 470) / 2} fill="none" stroke={COL.ink} strokeWidth={472 - data.ink.r} opacity={0.95} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - ink} transform="rotate(-90 500 500)" /> : null}
        {data.ink ? <circle cx={cx} cy={cy} r={471} fill="none" stroke="rgba(235,227,210,.45)" strokeWidth={2.5} /> : null}<circle cx={cx} cy={cy} r={145} fill="#b4b9c1" /><circle cx={cx} cy={cy} r={128} fill="#dfe3e7" /><circle cx={cx} cy={cy} r={58} fill="#101117" />
        {data.beam ? <g><circle cx={cx} cy={cy} r={br} fill="none" stroke="#ff3b4e" strokeWidth={3} opacity={0.35} /><circle cx={cx + br * Math.cos(-0.5)} cy={cy + br * Math.sin(-0.5)} r={15} fill="#ff3b4e" /><circle cx={cx + br * Math.cos(-0.5)} cy={cy + br * Math.sin(-0.5)} r={32} fill="#ff3b4e" opacity={0.3 + 0.2 * Math.sin(f / 4)} /></g> : null}
      </svg>
    </div>
    <div style={{position: "absolute", left: 1110, width: 720, top: 0, height: 1080, display: "flex", flexDirection: "column", justifyContent: "center"}}>
      {data.title ? <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 68, lineHeight: 1.12, color: C.WHITE, marginBottom: 38, opacity: data.still ? 1 : on(f, 0.1), fontVariantNumeric: "lining-nums"}}>{data.title}</div> : null}
      {(data.lines ?? []).map((l: any, i: number) => {
        const a = on(f, l.at ?? 0), off = l.off !== undefined ? on(f, l.off, 20) : 0;
        return <div key={i} style={{display: "flex", alignItems: "center", gap: 24, margin: "13px 0", opacity: a * (1 - 0.8 * off), transform: `translateX(${(1 - a) * 24}px)`}}>
          <div style={{width: 26, height: 26, borderRadius: 13, flexShrink: 0, background: COL[l.c ?? "music"]}} />
          <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 42, lineHeight: 1.22, color: C.WHITE, textDecoration: off > 0.5 ? "line-through" : "none"}}>{l.text}</div>
        </div>;
      })}
    </div>
  </AbsoluteFill>;
};

// Boxes with arrows. steps: {text, at, c?, x?(cross at)}
export const Flow: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), n = data.steps.length, w = Math.min(500, (1720 - (n - 1) * 80) / n);
  return <AbsoluteFill style={{background: DARK, alignItems: "center", justifyContent: "center"}}>
    {data.title ? <div style={{position: "absolute", top: 190, fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 70, color: C.WHITE, opacity: on(f, 0.1)}}>{data.title}</div> : null}
    <div style={{display: "flex", alignItems: "center"}}>
      {data.steps.map((s: any, i: number) => {
        const a = on(f, s.at ?? 0), x = s.x !== undefined ? on(f, s.x, 9) : 0;
        return <React.Fragment key={i}>
          {i ? <svg width={80} height={60} style={{opacity: data.plain ? 0 : a}}><path d="M8 30 H62 M46 14 L64 30 L46 46" stroke={C.PAPER} strokeWidth={6} fill="none" /></svg> : null}
          <div style={{position: "relative", width: w, minHeight: 270, borderRadius: 10, background: "#22242d", borderTop: `10px solid ${COL[s.c ?? "music"]}`, display: "flex", alignItems: "center", justifyContent: "center", padding: 30, boxSizing: "border-box", opacity: a * (1 - 0.35 * x), transform: `translateY(${(1 - a) * 26}px)`, boxShadow: "0 18px 50px rgba(0,0,0,.45)"}}>
            <div style={{fontFamily: INTER, fontWeight: 600, fontSize: n > 3 ? 36 : 42, lineHeight: 1.25, color: C.WHITE, textAlign: "center"}}>{s.text}</div>
            {x ? <svg viewBox="0 0 100 100" width={200} style={{position: "absolute", opacity: x, transform: `scale(${1.4 - 0.4 * x})`}}><path d="M20 20 L80 80 M80 20 L20 80" stroke={RED} strokeWidth={10} strokeLinecap="round" /></svg> : null}
          </div>
        </React.Fragment>;
      })}
    </div>
  </AbsoluteFill>;
};

// bars: {text, label, v(0..1), at, c?}
export const Bars: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: "linear-gradient(#14151c,#0c0d12)", color: C.WHITE}}>
    {new Array(7).fill(0).map((_, i) => <div key={i} style={{position: "absolute", left: 260, right: 260, top: 250 + i * 100, height: 1, background: "rgba(235,227,210,.1)"}} />)}
    <div style={{position: "absolute", top: 96, width: "100%", textAlign: "center", fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 60, opacity: on(f, 0.1)}}>{data.title}</div>
    <div style={{position: "absolute", left: 260, right: 260, bottom: 120, height: 730, display: "flex", justifyContent: "space-around", alignItems: "flex-end"}}>
      {data.bars.map((b: any, i: number) => { const g = interpolate(f, [b.at * 30, b.at * 30 + 40], [0, 1], {...cl, easing: (x) => 1 - Math.pow(1 - x, 3)}); return <div key={i} style={{width: 360, textAlign: "center"}}>
        <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 74, opacity: on(f, b.at + 0.5), fontVariantNumeric: "lining-nums", whiteSpace: "nowrap"}}>{b.text}</div>
        <div style={{height: 500 * b.v * g, background: `linear-gradient(${COL[b.c ?? "music"]}, rgba(210,125,2,.25))`, borderRadius: "6px 6px 0 0", marginTop: 14}} />
        <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 38, marginTop: 18, opacity: on(f, b.at)}}>{b.label}</div>
      </div>; })}
    </div>
  </AbsoluteFill>;
};

export const Quote: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur(), n = (data.title as string).length;
  const shown = data.still ? n : Math.floor(interpolate(f, [8, Math.min(d * 0.6, 8 + n * 1.5)], [0, n], cl));
  return <AbsoluteFill style={{background: "radial-gradient(circle at 50% 45%, #5a4a35, #1b150e 85%)", alignItems: "center", justifyContent: "center"}}>
    <div style={{width: 1340, padding: "90px 110px", boxSizing: "border-box", background: "linear-gradient(170deg,#efe3c9,#dccaa5)", boxShadow: "0 30px 80px rgba(0,0,0,.55)", transform: `rotate(-1.2deg) scale(${interpolate(f, [0, d], [1, 1.05])})`}}>
      <div style={{fontFamily: TYPE, fontSize: n > 90 ? 58 : 76, lineHeight: 1.3, color: C.BLACK, position: "relative"}}><span>{data.title.slice(0, shown)}</span><span style={{opacity: 0}}>{data.title.slice(shown)}</span></div>
      <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 32, letterSpacing: "0.14em", color: "#6b572f", marginTop: 46, textTransform: "uppercase"}}>{data.sub}</div>
    </div>
  </AbsoluteFill>;
};

// Cross-section: plastic, metal, light returning to the sensor; ink covers the surface at data.ink seconds.
export const Laser: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), k = data.ink !== undefined ? on(f, data.ink, 24) : 0, up = data.still ? 1 : on(f, 0.4, 26), back = (data.still ? 1 : on(f, data.back ?? 2.4, 26)) * (1 - 0.94 * k);
  const L: React.CSSProperties = {position: "absolute", fontFamily: INTER, fontWeight: 600, fontSize: 38, color: C.WHITE};
  return <AbsoluteFill style={{background: DARK}}>
    <svg viewBox="0 0 1920 1080" style={{position: "absolute", inset: 0}}>
      <rect x={330} y={300} width={1260} height={250} fill="#9fc7dd" opacity={0.28} /><rect x={330} y={300} width={1260} height={250} fill="none" stroke="#cfe6f2" strokeWidth={2} opacity={0.5} />
      <path d={"M330 300 " + new Array(21).fill(0).map((_, i) => `h30 v${i % 2 ? 26 : -26} h30`).join(" ") + " V250 H330 Z"} fill="#c9ced5" />
      <rect x={330} y={225} width={1260} height={28} fill="#8d929b" />
      <rect x={330} y={550} width={1260 * k} height={26} fill="#050506" />
      <rect x={835} y={880} width={110} height={70} rx={8} fill="#3a3d48" /><rect x={1035} y={880} width={110} height={70} rx={8} fill="#3a3d48" />
      <path d={`M890 880 L${890 + (k > 0.5 ? 51.5 : 100 * up)} ${880 - (k > 0.5 ? 304 : 590 * up)}`} stroke="#ff3b4e" strokeWidth={14} />
      <path d={`M990 290 L${990 + 100 * back} ${290 + 590 * back}`} stroke="#ff3b4e" strokeWidth={10} opacity={back} />
      <circle cx={1090} cy={915} r={20} fill={back > 0.9 ? "#58b368" : "#5b5e68"} /><circle cx={890} cy={915} r={20} fill="#ff3b4e" />
    </svg>
    <div style={{...L, left: 1620, top: 210}}>metal layer</div><div style={{...L, left: 1620, top: 400}}>clear plastic</div>
    {k > 0 ? <div style={{...L, left: 1620, top: 535, color: "#FDCB01", opacity: k}}>marker</div> : null}
    <div style={{...L, left: 700, top: 890, width: 120, textAlign: "right"}}>laser</div><div style={{...L, left: 1170, top: 890}}>sensor</div>
  </AbsoluteFill>;
};

// Samples as bars; bad ones red. mode: "damage" | "fill" | "fail"
export const Wave: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), N = 64, bad = (i: number) => random(`b${i}`) < 0.16, h = (i: number) => 70 + 330 * Math.abs(Math.sin(i * 0.31) * Math.cos(i * 0.083 + 0.4));
  const t = on(f, data.at ?? 1, 30);
  return <AbsoluteFill style={{background: DARK}}>
    <div style={{position: "absolute", top: 130, width: "100%", textAlign: "center", fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 70, color: C.WHITE}}>{data.title}</div>
    <div style={{position: "absolute", left: 160, right: 160, top: 300, height: 520, display: "flex", alignItems: "center", justifyContent: "space-between"}}>
      {new Array(N).fill(0).map((_, i) => { const b = bad(i), hit = i / N < t * 1.02;
        const fixed = data.mode === "fill" && b && hit, dmg = b && (data.mode !== "damage" || hit);
        const H = dmg && !fixed ? 480 * random(`d${i}${data.mode === "fail" ? Math.floor(f / 5) : 0}`) : fixed ? (h(i - 1) + h(i + 1)) / 2 : h(i);
        const stop = data.mode === "fail" && i / N > 0.32 + 0.0 * t && t > 0.4;
        return <div key={i} style={{width: 15, borderRadius: 7, height: H, background: fixed ? GREEN : dmg ? RED : AMBER, opacity: stop ? 0.14 : 1}} />; })}
    </div>
    <div style={{position: "absolute", bottom: 110, width: "100%", textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 46, color: C.WHITE, opacity: on(f, data.subAt ?? 2)}}>{data.sub}</div>
  </AbsoluteFill>;
};

// Windows-style folder. files: {text, off?(vanish at), at?, c?}
export const Folder: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur();
  return <AbsoluteFill style={{background: "linear-gradient(#2d5aa8,#5b8fd6 60%,#3f7a36)", alignItems: "center", justifyContent: "center"}}>
    <div style={{width: 1240, height: 780, background: "#fff", borderRadius: "10px 10px 4px 4px", overflow: "hidden", border: "4px solid #0a47c9", boxShadow: "0 30px 80px rgba(0,0,0,.5)", transform: `scale(${interpolate(f, [0, d], [1, 1.04])})`}}>
      <div style={{height: 62, background: "linear-gradient(#3b8cff,#0a51da)", color: "#fff", fontFamily: INTER, fontWeight: 600, fontSize: 32, display: "flex", alignItems: "center", paddingLeft: 24}}>{data.title}</div>
      <div style={{padding: "34px 50px"}}>
        {data.files.map((x: any, i: number) => { const o = (x.at !== undefined ? on(f, x.at) : 1) * (1 - (x.off !== undefined ? on(f, x.off, 22) : 0));
          return <div key={i} style={{display: "flex", alignItems: "center", gap: 26, height: 92, opacity: o}}>
            <div style={{width: 50, height: 60, background: x.c === "bad" ? RED : x.dir ? "#f3cf63" : "#e8eef8", border: "2px solid #8aa0c0", borderRadius: 5}} />
            <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 42, color: x.c === "bad" ? RED : "#1b1b1b", background: x.mark !== undefined ? `rgba(253,203,1,${0.75 * on(f, x.mark)})` : "none", padding: "0 8px"}}>{x.text}</div>
          </div>; })}
        {data.empty !== undefined ? <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 44, color: "#8a8f98", textAlign: "center", marginTop: 190, opacity: on(f, data.empty)}}>{data.sub}</div> : null}
      </div>
    </div>
  </AbsoluteFill>;
};

export const Margin: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur(), v = interpolate(f, [(data.at ?? 1) * 30, (data.at2 ?? d / 30 - 1) * 30], [data.v0 ?? 1, data.v1 ?? 0.45], cl);
  return <AbsoluteFill style={{background: DARK, alignItems: "center", justifyContent: "center"}}>
    <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 74, color: C.WHITE, marginBottom: 70}}>{data.title}</div>
    <div style={{width: 1300, height: 130, borderRadius: 14, border: "3px solid rgba(235,227,210,.5)", padding: 10, boxSizing: "border-box"}}><div style={{width: `${v * 100}%`, height: "100%", borderRadius: 8, background: v > 0.5 ? GREEN : v > 0.25 ? AMBER : RED}} /></div>
    <div style={{fontFamily: INTER, fontWeight: 600, fontSize: 46, color: C.WHITE, marginTop: 50, opacity: on(f, data.subAt ?? 2)}}>{data.sub}</div>
  </AbsoluteFill>;
};

// One clean copy spreading.
export const Net: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame(), P = new Array(70).fill(0).map((_, i) => { const g = i * 2.39996, r = 18 + 62 * Math.sqrt(i); return [960 + r * 1.65 * Math.cos(g), 540 + r * 0.92 * Math.sin(g)]; });
  const base = (data.t0 ?? 0) * 30;
  return <AbsoluteFill style={{background: DARK}}><svg viewBox="0 0 1920 1080">
    {P.map(([x, y], i) => { if (!i) return null; const q = P[Math.floor((i - 1) / 3)], o = interpolate(f + base, [24 + i * 3, 36 + i * 3], [0, 1], cl); return <g key={i} opacity={o}><path d={`M${q[0]} ${q[1]}L${q[0] + (x - q[0]) * o} ${q[1] + (y - q[1]) * o}`} stroke="rgba(210,125,2,.5)" strokeWidth={2} /><circle cx={x} cy={y} r={11} fill={AMBER} /></g>; })}
    <circle cx={P[0][0]} cy={P[0][1]} r={30} fill="#fff" /><circle cx={P[0][0]} cy={P[0][1]} r={9} fill="#16171d" />
  </svg></AbsoluteFill>;
};

export const Numbers: React.FC<Any> = ({data}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: "#0b0c11", overflow: "hidden"}}>
    <div style={{position: "absolute", inset: -40, fontFamily: TYPE, fontSize: 40, lineHeight: 1.5, color: AMBER, opacity: 0.42, transform: `translateY(${-f * 1.3}px)`, wordBreak: "break-all", letterSpacing: "0.12em"}}>
      {new Array(900).fill(0).map((_, i) => `${random(`n${i}`) < 0.5 ? "-" : ""}${Math.floor(random(`m${i}`) * 32768)} `).join("")}
    </div>
    <AbsoluteFill style={{background: "radial-gradient(circle,rgba(11,12,17,.85) 10%,rgba(11,12,17,.15) 70%)"}} />
    <AbsoluteFill style={{alignItems: "center", justifyContent: "center", textAlign: "center", opacity: on(f, data.at ?? 0.5)}}>
      <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 190, color: C.WHITE, fontVariantNumeric: "lining-nums"}}>{data.title}</div>
      <div style={{fontFamily: SERIF, fontWeight: 600, fontSize: 50, color: C.WHITE}}>{data.sub}</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

// T7 two figures. cols: {text, label, at}
export const Two: React.FC<Any> = ({slug, data}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: "#16171A"}}>
    {data.image ? <Img src={staticFile(`${slug}/${data.image}`)} style={{position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(14px) brightness(.35)"}} /> : null}
    {data.title ? <div style={{position: "absolute", top: 170, width: "100%", textAlign: "center", fontFamily: INTER, fontWeight: 600, letterSpacing: "0.18em", fontSize: 44, color: AMBER}}>{data.title}</div> : null}
    <AbsoluteFill style={{flexDirection: "row", alignItems: "center", justifyContent: "center"}}>
      {data.cols.map((c: any, i: number) => <div key={i} style={{width: 840, textAlign: "center", opacity: on(f, c.at), transform: `translateY(${(1 - on(f, c.at)) * 18}px)`, borderLeft: i ? "2px solid rgba(235,227,210,.25)" : "none"}}>
        <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 150, color: C.WHITE, fontVariantNumeric: "lining-nums", lineHeight: 1.1}}>{c.text}</div>
        <div style={{fontFamily: SERIF, fontWeight: 600, fontSize: 48, color: C.PAPER, marginTop: 16}}>{c.label}</div>
      </div>)}
    </AbsoluteFill>
  </AbsoluteFill>;
};

export const T4: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur(), o = Math.min(on(f, 0, 12), interpolate(f, [d - 8, d], [1, 0], cl)), [a, b] = text.split("|");
  return <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(0,0,0,${0.72 * o}), rgba(0,0,0,0) 62%)`}}>
    <div style={{position: "absolute", left: 120, bottom: 150, opacity: o, color: C.WHITE, textShadow: "0 4px 20px rgba(0,0,0,.7)"}}>
      <div style={{fontFamily: PLAYFAIR, fontWeight: 700, fontSize: 78, letterSpacing: "0.1em", textTransform: "uppercase"}}>{a}</div>
      <div style={{fontFamily: PLAYFAIR, fontStyle: "italic", fontWeight: 700, fontSize: 42, color: C.PAPER, marginTop: 8}}>{b}</div>
    </div></AbsoluteFill>;
};
export const Sub: React.FC<{text: string}> = () => {
  const f = useCurrentFrame(), {durationInFrames: d} = useDur(), o = Math.min(on(f, 0, 12), interpolate(f, [d - 12, d], [1, 0], cl));
  return <div style={{position: "absolute", bottom: 70, width: "100%", display: "flex", justifyContent: "center", opacity: o}}><div style={{background: RED, color: "#fff", fontFamily: INTER, fontWeight: 600, fontSize: 34, letterSpacing: "0.1em", padding: "16px 46px", borderRadius: 50, boxShadow: "0 10px 30px rgba(0,0,0,.5)"}}>SUBSCRIBE</div></div>;
};
