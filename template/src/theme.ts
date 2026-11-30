import {loadFont as pf} from "@remotion/google-fonts/PlayfairDisplay";
import {loadFont as it} from "@remotion/google-fonts/Inter";
import {loadFont as ss} from "@remotion/google-fonts/SourceSerif4";
export const PLAYFAIR = pf("normal", {weights: ["700"], subsets: ["latin"]}).fontFamily;
pf("italic", {weights: ["700"], subsets: ["latin"]});
export const INTER = it("normal", {weights: ["600"], subsets: ["latin"]}).fontFamily;
export const SERIF = ss("normal", {weights: ["600"], subsets: ["latin"]}).fontFamily;
export const C = {INK: "#0E0F16", PAPER: "#E8DABE", WHITE: "#EBE3D2", MARKER: "#D27D02", BLACK: "#0A0A0A"};
