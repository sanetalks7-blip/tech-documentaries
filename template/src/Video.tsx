import React from "react";
import {AbsoluteFill, Sequence, interpolate, useCurrentFrame} from "remotion";
import {Clip, Data, FeatureCard, Hero, Still} from "./shots";
import {Strike, T12, T13, T2, T3a, T5, Texture} from "./overlays";
export type Shot = {id: string; start: number; end: number; kind: string; f?: string; tr?: number; zoom?: number; grade?: string; data?: Data; footage?: boolean};
export type Plan = {slug: string; fps: number; duration: number; fadeStart?: number; shots: Shot[]; overlays: {el: string; start: number; end: number; text: string}[]};
const FadeIn: React.FC<{n?: number; children: React.ReactNode}> = ({n, children}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: n ? interpolate(f, [0, n], [0, 1], {extrapolateRight: "clamp"}) : 1}}>{children}</AbsoluteFill>;
};
const OV: Record<string, React.FC<{text: string}>> = {T12, T3a, STRIKE: Strike, T2, T5, T13};
export const Video: React.FC<Plan> = ({slug, fps, duration, fadeStart, shots, overlays}) => {
  const f = useCurrentFrame(), fr = (s: number) => Math.round(s * fps);
  const out = interpolate(f, [fr(fadeStart ?? duration - 1.1), fr(duration) - 2], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return <AbsoluteFill style={{background: "black"}}>
    {shots.map((s, i) => {
      const tail = shots[i + 1]?.tr ?? 0;
      return <Sequence key={s.id} from={fr(s.start)} durationInFrames={fr(s.end) - fr(s.start) + tail}>
        <FadeIn n={s.tr}>
          {s.kind === "v" ? <Clip src={`${slug}/${s.f ?? s.id}.mp4`} zoom={s.zoom} grade={s.grade} seed={slug + s.id} /> : null}
          {s.kind === "still" ? <Still src={`${slug}/${s.f}`} grade={s.grade} seed={slug + s.id} /> : null}
          {s.kind === "card" ? <FeatureCard slug={slug} data={s.data!} /> : null}
          {s.kind === "hero" ? <Hero slug={slug} data={s.data!} /> : null}
        </FadeIn>
      </Sequence>;
    })}
    {overlays.map((o, i) => {
      const E = OV[o.el];
      return <Sequence key={i} from={fr(o.start)} durationInFrames={fr(o.end) - fr(o.start)}><E text={o.text} /></Sequence>;
    })}
    <Texture />
    <AbsoluteFill style={{background: "black", opacity: out}} />
  </AbsoluteFill>;
};
