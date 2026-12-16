import React from "react";
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {eyebrow:"IMAGINA ESTO", title:"¿Y SI EL SOL\nDESAPARECE?", sub:"Pero no lo notaríamos enseguida.", accent:"#58e8ff", kind:"earth"},
  {eyebrow:"PRIMER GIRO", title:"SEGUIRÍA TODO\nNORMAL", sub:"La luz del Sol tarda en llegar.", accent:"#ffbd55", kind:"sun"},
  {eyebrow:"EL DETALLE CLAVE", title:"LA LUZ TARDA\nEN LLEGAR", sub:"Tarda unos 8 minutos y 20 segundos.", accent:"#a78bfa", kind:"light"},
  {eyebrow:"Y ESO NO ES TODO", title:"LA GRAVEDAD\nSEGUIRÍA", sub:"El cambio gravitatorio también viaja a la velocidad de la luz.", accent:"#68f0bd", kind:"moon"},
  {eyebrow:"PIÉNSALO", title:"LA LUZ Y LA\nGRAVEDAD VIAJAN", sub:"La información no llega instantáneamente.", accent:"#ff648f", kind:"portal"},
  {eyebrow:"AHORA YA LO SABES", title:"NO SERÍA\nINSTANTÁNEO", sub:"¡El universo tiene un límite de velocidad!", accent:"#58e8ff", kind:"end"},
];
const beats = [
  {f:0,t:"IMAGINA ESTO",c:"#58e8ff"},{f:9,t:"DE REPENTE…",c:"#ffffff"},{f:18,t:"¡PUM!",c:"#ff648f"},{f:27,t:"¿QUÉ PASARÍA?",c:"#58e8ff"},{f:36,t:"EL SOL DESAPARECE",c:"#ffffff"},{f:45,t:"LA LUZ SIGUE LLEGANDO",c:"#ffbd55"},{f:54,t:"PERO…",c:"#ff648f"},{f:63,t:"HAY UN DETALLE",c:"#a78bfa"},{f:72,t:"LA LUZ VIAJA",c:"#ffffff"},{f:81,t:"NO ES INSTANTÁNEA",c:"#a78bfa"},{f:90,t:"LA GRAVEDAD",c:"#68f0bd"},{f:99,t:"TAMBIÉN VIAJA",c:"#ffffff"},{f:108,t:"OCHO MINUTOS",c:"#ff648f"},{f:117,t:"ANTES DE NOTARLO",c:"#ffffff"},{f:126,t:"LA LUZ TARDA",c:"#58e8ff"},{f:135,t:"¿LO SABÍAS?",c:"#ffbd55"},{f:144,t:"COMENTA",c:"#ffffff"}
];
const ParticleField=({accent,frame})=><svg width="100%" height="100%" viewBox="0 0 1080 1920" style={{position:"absolute",inset:0}}>{Array.from({length:95},(_,i)=><circle key={i} cx={(i*197+83+frame*(i%4+1)*1.8)%1080} cy={(i*317+frame*(i%5+1)*1.3)%1920} r={1.5+(i%5)*1.3} fill={accent} opacity={.18+(i%5)*.13}/>)}</svg>;
const Orb=({kind,accent,frame})=>{
 const pulse=1+Math.sin(frame*.22)*.07,spin=frame*1.3,base={position:"absolute",top:420,left:250,width:580,height:580,borderRadius:"50%",transform:`scale(${pulse}) rotate(${spin}deg)`};
 if(kind==="sun")return <div style={{...base,background:"radial-gradient(circle at 35% 30%,#fff8d8,#ffbd62 27%,#f05b45 64%,#31152f 76%)",boxShadow:"0 0 220px #ff9a4dcc"}}/>;
 if(kind==="moon")return <div style={{...base,background:"radial-gradient(circle at 32% 28%,#eeeaff,#9b91bd 45%,#272746 75%)",boxShadow:"0 0 150px #a78bfa99"}}/>;
 if(kind==="light")return <div style={{...base,border:"20px solid "+accent,boxShadow:`0 0 90px ${accent},inset 0 0 100px ${accent}66`,background:"repeating-conic-gradient(from 0deg,#a78bfa22 0deg 8deg,transparent 8deg 18deg)"}}/>;
 if(kind==="portal")return <div style={{...base,border:"34px solid "+accent,boxShadow:`0 0 40px ${accent},0 0 150px ${accent}88,inset 0 0 120px ${accent}88`,transform:`scale(${pulse}) rotate(${spin*2}deg)`,background:"repeating-radial-gradient(circle,transparent 0 24px,#ff648f22 26px 30px)"}}/>;
 if(kind==="end")return <div style={{...base,background:"radial-gradient(circle at 35% 30%,#a9f4ff,#2663a6 45%,#080d27 75%)",boxShadow:"0 0 220px #37cfff99"}}/>;
 return <div style={{...base,background:"radial-gradient(circle at 32% 28%,#a7f4ff,#2872a6 35%,#101a42 70%)",boxShadow:"0 0 190px #42cfff88"}}><div style={{position:"absolute",inset:-45,border:"5px solid "+accent,borderRadius:"50%",transform:`rotateX(68deg) rotate(${spin}deg)`}}/></div>;
};
const Impact=({color,frame})=>{
 const p=(frame%9)/9,scale=interpolate(p,[0,.2,1],[.25,1.8,2.4]),opacity=interpolate(p,[0,.12,.55,1],[0,.8,.2,0]);
 return <div style={{position:"absolute",inset:0,pointerEvents:"none",opacity,background:`radial-gradient(circle at 50% 49%,transparent 0 12%,${color} 12.5% 13.5%,transparent 14% 25%,${color} 25.5% 26%,transparent 27%)`,transform:`scale(${scale})`,mixBlendMode:"screen"}}/>;
};
const BeatCaption=({frame})=>{
 const beat=beats.filter(b=>b.f<=frame).slice(-1)[0]||beats[0],local=frame-beat.f;
 const pop=spring({frame:local,fps:30,config:{damping:9,stiffness:220}});
 const opacity=interpolate(local,[0,3,8,9],[0,1,1,0],{extrapolateRight:"clamp"});
 return <div style={{position:"absolute",top:790,left:55,right:55,textAlign:"center",opacity,transform:`scale(${interpolate(pop,[0,1],[.55,1])}) rotate(${Math.sin(local)*2}deg)`,fontFamily:"Arial Black,Arial,sans-serif",fontWeight:1000,fontSize:beat.t.length>20?53:76,lineHeight:1.04,color:beat.c,textShadow:"0 7px 0 #11172c,0 12px 35px #000",WebkitTextStroke:"2px #10172d"}}>{beat.t}</div>;
};
const Scene=({scene,index})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),enter=spring({frame:frame-2,fps,config:{damping:12,stiffness:150}});
 const zoom=interpolate(frame,[0,150],[1.24,1.0],{extrapolateRight:"clamp"}),flash=frame%9<2?interpolate(frame%9,[0,2],[.24,0]):0,shake=frame%9<3?Math.sin(frame*8)*13:0;
 const fade=interpolate(frame,[0,3,147,150],[0,1,1,0],{extrapolateRight:"clamp"});
 return <AbsoluteFill style={{background:"linear-gradient(155deg,#050817 0%,#111936 52%,#080b19 100%)",opacity:fade,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:0,background:`radial-gradient(ellipse at 50% 43%,${scene.accent}44,transparent 62%)`}}/>
  <ParticleField accent={scene.accent} frame={frame}/>
  <div style={{position:"absolute",inset:0,transform:`translateX(${shake}px) scale(${zoom})`}}><Orb kind={scene.kind} accent={scene.accent} frame={frame}/></div>
  <div style={{position:"absolute",top:140,left:65,right:65,display:"flex",alignItems:"center",gap:18,transform:`translateY(${interpolate(enter,[0,1],[40,0])}px)`}}>
   <div style={{width:18,height:18,borderRadius:20,background:scene.accent,boxShadow:`0 0 28px ${scene.accent}`}}/><div style={{fontFamily:"Arial Black,Arial,sans-serif",fontSize:29,fontWeight:900,letterSpacing:4,color:scene.accent}}>{scene.eyebrow}</div>
  </div>
  <BeatCaption frame={frame}/>
  <div style={{position:"absolute",left:70,right:70,top:1110,transform:`translateY(${interpolate(enter,[0,1],[120,0])}px) scale(${1+Math.sin(frame*.35)*.012})`}}>
   <div style={{fontFamily:"Arial Black,Arial,sans-serif",fontSize:79,lineHeight:1.02,fontWeight:1000,letterSpacing:-3,color:"#fff",whiteSpace:"pre-line",textShadow:"0 8px 0 #121a35,0 16px 35px #000"}}>{scene.title}</div>
   <div style={{marginTop:25,width:220,height:11,background:scene.accent,borderRadius:10,boxShadow:`0 0 35px ${scene.accent}`,transform:`scaleX(${.55+.45*Math.abs(Math.sin(frame*.19))})`,transformOrigin:"left"}}/>
   <div style={{marginTop:25,fontFamily:"Arial,sans-serif",fontSize:35,lineHeight:1.2,fontWeight:700,color:"#eaf2ff",maxWidth:900}}>{scene.sub}</div>
  </div>
  <div style={{position:"absolute",bottom:80,left:65,right:65,height:9,background:"#ffffff22",borderRadius:9,overflow:"hidden"}}><div style={{height:"100%",width:`${(index*150+frame)/900*100}%`,background:scene.accent,boxShadow:`0 0 20px ${scene.accent}`}}/></div>
  <Impact color={scene.accent} frame={frame}/>
  {flash>0&&<div style={{position:"absolute",inset:0,background:scene.accent,opacity:flash,mixBlendMode:"screen"}}/>}
 </AbsoluteFill>;
};
export const TikTokVideo=()=> <AbsoluteFill style={{background:"#070b1c"}}>
 {scenes.map((scene,index)=><Sequence key={scene.kind} from={index*150} durationInFrames={150}><Scene scene={scene} index={index}/></Sequence>)}
 <Audio src={staticFile("voice.mp3")} volume={1}/><Audio src={staticFile("music.wav")} volume={0.32}/>
</AbsoluteFill>;
