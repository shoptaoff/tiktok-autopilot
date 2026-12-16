import React from "react";
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {eyebrow:"EL UNIVERSO NO ES COMO IMAGINAS", title:"¿Y SI LA TIERRA\nDESAPARECIERA?", sub:"Los primeros segundos serían aterradores.", accent:"#72e5ff", kind:"orbit"},
  {eyebrow:"SEGUNDO 1", title:"LA LUZ\nSEGUIRÍA AQUÍ", sub:"Durante unos minutos, el cielo parecería normal.", accent:"#ffc46b", kind:"sun"},
  {eyebrow:"SEGUNDO 8", title:"LA GRAVEDAD\nCAMBIARÍA", sub:"La órbita de la Luna dejaría de ser la misma.", accent:"#a78bfa", kind:"moon"},
  {eyebrow:"MINUTOS DESPUÉS", title:"EL SILENCIO\nSERÍA TOTAL", sub:"No habría una Tierra que reflejara nuestra señal.", accent:"#6ee7b7", kind:"signal"},
  {eyebrow:"PERO HAY UN DETALLE", title:"NO LO NOTARÍAMOS\nAL INSTANTE", sub:"La información también necesita tiempo para viajar.", accent:"#fb7185", kind:"clock"},
  {eyebrow:"PIÉNSALO", title:"EL ESPACIO\nTIENE RETRASO", sub:"Síguenos para descubrir más misterios del universo.", accent:"#72e5ff", kind:"end"}
];

const ParticleField = ({accent, frame}) => (
  <svg width="100%" height="100%" viewBox="0 0 1080 1920" style={{position:"absolute",inset:0,opacity:.75}}>
    {Array.from({length:44},(_,i)=>{
      const x=(i*197+83)%1080, y=(i*317+frame*(i%3+1)*.35)%1920;
      const r=1.5+(i%4);
      return <circle key={i} cx={x} cy={y} r={r} fill={accent} opacity={.2+(i%5)*.12}/>;
    })}
  </svg>
);

const Orb = ({kind,accent,frame}) => {
  const pulse=1+Math.sin(frame/18)*.035;
  if(kind==="sun") return <div style={{position:"absolute",top:440,left:300,width:480,height:480,borderRadius:"50%",background:"radial-gradient(circle at 35% 30%, #fff8d8, #ffbd62 30%, #f05b45 66%, transparent 72%)",boxShadow:"0 0 150px #ff9a4d88",transform:`scale(${pulse})`}}/>;
  if(kind==="moon") return <div style={{position:"absolute",top:440,left:300,width:480,height:480,borderRadius:"50%",background:"radial-gradient(circle at 32% 28%, #eeeaff, #9b91bd 45%, #272746 75%)",boxShadow:"0 0 120px #a78bfa66",transform:`rotate(${frame*.25}deg) scale(${pulse})`}}/>;
  if(kind==="signal") return <div style={{position:"absolute",top:550,left:190,width:700,height:700,border:"3px solid "+accent,borderRadius:"50%",boxShadow:`0 0 60px ${accent}66, inset 0 0 60px ${accent}33`,transform:`scale(${pulse})`}}/>;
  if(kind==="clock") return <div style={{position:"absolute",top:480,left:260,width:560,height:560,border:"16px solid "+accent,borderRadius:"50%",boxShadow:`0 0 90px ${accent}55`}}><div style={{position:"absolute",left:"49%",top:"15%",height:"37%",width:12,background:"#fff",transformOrigin:"bottom",transform:`rotate(${frame*2}deg)`}}/><div style={{position:"absolute",left:"49%",top:"49%",height:"32%",width:10,background:accent,transformOrigin:"top",transform:`rotate(35deg)`}}/></div>;
  if(kind==="end") return <div style={{position:"absolute",top:520,left:270,width:540,height:540,borderRadius:"50%",background:"radial-gradient(circle at 35% 30%, #a9f4ff, #2663a6 45%, #080d27 75%)",boxShadow:"0 0 180px #37cfff66"}}/>;
  return <div style={{position:"absolute",top:500,left:250,width:580,height:580,borderRadius:"50%",background:"radial-gradient(circle at 32% 28%, #a7f4ff, #2872a6 35%, #101a42 70%)",boxShadow:"0 0 160px #42cfff55",transform:`rotate(${frame*.12}deg) scale(${pulse})`}}/>;
};

const Scene = ({scene,index}) => {
  const frame=useCurrentFrame();
  const {fps}=useVideoConfig();
  const enter=spring({frame:frame-4,fps,config:{damping:18,stiffness:90}});
  const titleY=interpolate(enter,[0,1],[90,0]);
  const zoom=interpolate(frame,[0,150],[1.08,1.0],{extrapolateRight:"clamp"});
  const fade=interpolate(frame,[0,12,138,150],[0,1,1,0],{extrapolateRight:"clamp"});
  return <AbsoluteFill style={{background:"linear-gradient(155deg,#070b1c 0%,#111936 52%,#080b19 100%)",opacity:fade,overflow:"hidden"}}>
    <div style={{position:"absolute",inset:0,background:`radial-gradient(ellipse at 50% 43%, ${scene.accent}22, transparent 56%)`}}/>
    <ParticleField accent={scene.accent} frame={frame}/>
    <div style={{position:"absolute",inset:0,transform:`scale(${zoom})`}}>
      <Orb kind={scene.kind} accent={scene.accent} frame={frame}/>
    </div>
    <div style={{position:"absolute",top:150,left:76,right:76,display:"flex",alignItems:"center",gap:18}}>
      <div style={{width:16,height:16,borderRadius:20,background:scene.accent,boxShadow:`0 0 24px ${scene.accent}`}}/>
      <div style={{fontFamily:"Arial,sans-serif",fontSize:27,fontWeight:700,letterSpacing:5,color:scene.accent}}>{scene.eyebrow}</div>
    </div>
    <div style={{position:"absolute",left:76,right:76,top:1120,transform:`translateY(${titleY}px)`}}>
      <div style={{fontFamily:"Arial,sans-serif",fontSize:82,lineHeight:1.04,fontWeight:900,letterSpacing:-2,color:"#fff",whiteSpace:"pre-line",textShadow:"0 8px 35px #0009"}}>{scene.title}</div>
      <div style={{marginTop:34,width:150,height:8,background:scene.accent,borderRadius:10,boxShadow:`0 0 25px ${scene.accent}`}}/>
      <div style={{marginTop:30,fontFamily:"Arial,sans-serif",fontSize:37,lineHeight:1.3,color:"#dce5f8",maxWidth:850}}>{scene.sub}</div>
    </div>
    <div style={{position:"absolute",bottom:90,left:76,right:76,display:"flex",justifyContent:"space-between",fontFamily:"Arial,sans-serif",fontSize:22,color:"#8e9bb8",letterSpacing:3}}>
      <span>UNIVERSO EN 30 SEGUNDOS</span><span>0{index+1} / 06</span>
    </div>
  </AbsoluteFill>;
};

export const TikTokVideo = () => (
  <AbsoluteFill style={{background:"#070b1c"}}>
    {scenes.map((scene,index)=><Sequence key={scene.kind} from={index*150} durationInFrames={150}>
      <Scene scene={scene} index={index}/>
    </Sequence>)}
    <Audio src={staticFile("voice.mp3")} volume={1}/>
    <Audio src={staticFile("music.wav")} volume={0.28}/>
  </AbsoluteFill>
);
