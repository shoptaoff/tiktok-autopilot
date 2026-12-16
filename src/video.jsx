import React from "react";
import {AbsoluteFill, Audio, Sequence, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {scenes, beats} from "./generated-content";

const Scene=({scene,index})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig();
 const enter=spring({frame:frame-4,fps,config:{damping:18,stiffness:90}});
 const zoom=interpolate(frame,[0,150],[1.015,1.075],{extrapolateRight:"clamp"});
 const fade=interpolate(frame,[0,10,140,150],[0,1,1,0],{extrapolateRight:"clamp"});
 const beat=beats.find(b=>b.f>=index*150 && b.f<index*150+150);
 const localBeat=beat?beat.f-index*150:-999;
 const pop=frame>=localBeat && frame<localBeat+18;
 const popScale=pop?1+Math.sin((frame-localBeat)/18*Math.PI)*0.07:1;
 return <AbsoluteFill style={{background:"linear-gradient(160deg,#080d19 0%,#111b2b 55%,#080b14 100%)",opacity:fade,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:0,background:`radial-gradient(ellipse at 50% 42%,${scene.accent}24,transparent 65%)`}}/>
  <div style={{position:"absolute",top:105,left:58,right:58,fontFamily:"Arial,sans-serif",fontSize:25,fontWeight:700,letterSpacing:3,color:scene.accent,opacity:interpolate(enter,[0,1],[0,1])}}>{scene.eyebrow}</div>
  <div style={{position:"absolute",top:230,left:0,right:0,height:850,transform:`scale(${zoom*interpolate(enter,[0,1],[.96,1])}) scale(${popScale})`,opacity:interpolate(enter,[0,1],[0,1])}}>
   <Img src={staticFile(scene.asset)} style={{width:"100%",height:"100%",objectFit:"contain"}}/>
  </div>
  <div style={{position:"absolute",left:66,right:66,top:1110,transform:`translateY(${interpolate(enter,[0,1],[36,0])}px)`}}>
   <div style={{fontFamily:"Arial Black,Arial,sans-serif",fontSize:77,lineHeight:1.02,fontWeight:900,letterSpacing:-2,color:"#fff",whiteSpace:"pre-line",textShadow:"0 7px 22px #000"}}>{scene.title}</div>
   <div style={{marginTop:22,width:150,height:7,background:scene.accent,borderRadius:8}}/>
   <div style={{marginTop:24,fontFamily:"Arial,sans-serif",fontSize:34,lineHeight:1.25,fontWeight:600,color:"#e5edf8"}}>{scene.sub}</div>
  </div>
  <div style={{position:"absolute",bottom:78,left:65,right:65,height:5,background:"#ffffff20",borderRadius:8}}>
   <div style={{height:"100%",width:`${(index*150+frame)/900*100}%`,background:scene.accent,borderRadius:8}}/>
  </div>
 </AbsoluteFill>;
};
const Callout=()=>{
 const frame=useCurrentFrame(),beat=beats.filter(b=>b.f<=frame).slice(-1)[0];
 if(!beat || frame-beat.f>24)return null;
 const local=frame-beat.f;
 const opacity=interpolate(local,[0,4,19,24],[0,1,1,0],{extrapolateRight:"clamp"});
 const scale=spring({frame:local,fps:30,config:{damping:15,stiffness:180}});
 return <div style={{position:"absolute",top:870,left:70,right:70,textAlign:"center",opacity,transform:`scale(${interpolate(scale,[0,1],[.88,1])})`,fontFamily:"Arial Black,Arial,sans-serif",fontSize:56,fontWeight:900,color:"#fff",textShadow:"0 4px 20px #000",background:"#101827dd",border:`2px solid ${beat.c}`,borderRadius:22,padding:"20px 14px"}}>{beat.t}</div>;
};
export const TikTokVideo=()=> <AbsoluteFill style={{background:"#080d19"}}>
 {scenes.map((scene,index)=><Sequence key={index} from={index*150} durationInFrames={150}><Scene scene={scene} index={index}/></Sequence>)}
 <Callout/>
 <Audio src={staticFile("voice.mp3")} volume={1}/>
 <Audio src={staticFile("music.wav")} volume={0.17}/>
 <Audio src={staticFile("sfx.wav")} volume={0.55}/>
</AbsoluteFill>;
