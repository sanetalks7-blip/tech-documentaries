import React from "react";
import {Composition, registerRoot} from "remotion";
import {Plan, Video} from "./Video";
import {Thumb, Thumb2} from "./thumb";
const empty: Plan = {slug: "empty", fps: 30, duration: 2, shots: [], overlays: []};
registerRoot(() => <><Composition id="Thumb2" component={Thumb2 as React.FC<any>} width={1280} height={720} fps={30} durationInFrames={1} defaultProps={{lines: []}} /><Composition id="Thumb" component={Thumb as React.FC<any>} width={1280} height={720} fps={30} durationInFrames={1} defaultProps={{lines: []}} /><Composition id="Doc" component={Video as React.FC<any>} width={1920} height={1080} fps={30} durationInFrames={60}
  defaultProps={empty} calculateMetadata={({props}: any) => ({durationInFrames: Math.round(props.duration * props.fps)})} /></>);
