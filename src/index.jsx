import React from "react";
import {registerRoot, Composition} from "remotion";
import {TikTokVideo} from "./video";

const Root = () => (
  <Composition
    id="TikTokDemo"
    component={TikTokVideo}
    durationInFrames={900}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{}}
  />
);

registerRoot(Root);
