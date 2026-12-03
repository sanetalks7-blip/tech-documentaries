import React from "react";
// Frames the current shot or overlay is on screen (useVideoConfig gave the whole film's length here).
export const Dur = React.createContext(60);
export const useDur = () => ({durationInFrames: React.useContext(Dur)});
