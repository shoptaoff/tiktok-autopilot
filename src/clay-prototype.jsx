import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

const ClayCharacter=({x,color,light,side,frame,turn=0})=>{
 const {fps}=useVideoConfig();
 const walk=Math.sin(frame/7+(side==="left"?0:1.4));
 const bob=Math.sin(frame/8+(side==="left"?0:1.2))*5;
 const talking=frame%72<42;
 const arm= Math.sin(frame/9+(side==="left"?0:2))*13+(talking?Math.sin(frame/3)*8:0);
 const blink=(frame+ (side==="left"?12:43))%97<5;
 const entrance=spring({frame:frame-(side==="left"?0:18),fps,config:{damping:14,stiffness:75}});
 const mouthOpen=talking && frame%12<6;
 return <div style={{position:"absolute",left:x,bottom:260,width:340,height:650,transform:`translateY(${(1-entrance)*500+bob}px) scale(${entrance}) rotate(${turn}deg)`,transformOrigin:"50% 100%",filter:"drop-shadow(0 28px 18px #24170d55)"}}>
  <svg width="340" height="650" viewBox="0 0 340 650">
   <defs>
    <linearGradient id={side+"body"} x1="0" y1="0" x2="1" y2="1"><stop stopColor={light}/><stop offset="1" stopColor={color}/></linearGradient>
    <radialGradient id={side+"shine"} cx="30%" cy="20%" r="80%"><stop stopColor="#ffffff" stopOpacity=".45"/><stop offset=".55" stopColor="#fff" stopOpacity="0"/><stop offset="1" stopColor="#24170d" stopOpacity=".18"/></radialGradient>
    <filter id={side+"rough"}><feTurbulence type="fractalNoise" baseFrequency=".055" numOctaves="2" seed="8" result="noise"/><feDisplacementMap in="SourceGraphic" in2="noise" scale="2.8"/></filter>
   </defs>
   <g filter={`url(#${side}rough)`}>
    <ellipse cx="145" cy="585" rx="56" ry="25" fill="#30231c" opacity=".18"/>
    <path d={`M112 478 Q95 540 ${102+walk*8} 584 Q104 608 139 604 Q159 601 151 579 L166 500Z`} fill={color}/>
    <path d={`M190 480 Q207 535 ${205-walk*8} 584 Q205 608 239 604 Q260 600 246 578 L232 490Z`} fill={light}/>
    <ellipse cx="119" cy="600" rx="37" ry="17" fill={color}/><ellipse cx="225" cy="600" rx="37" ry="17" fill={light}/>
    <path d="M75 282 Q65 300 67 390 Q68 492 99 515 Q153 550 226 512 Q264 485 262 390 L250 290 Q165 250 75 282Z" fill={`url(#${side}body)`}/>
    <path d="M75 282 Q65 300 67 390 Q68 492 99 515 Q153 550 226 512 Q264 485 262 390 L250 290 Q165 250 75 282Z" fill={`url(#${side}shine)`}/>
    <path d={`M79 318 Q${35+arm} 348 ${50+arm} 414 Q57 436 78 426 L110 360Z`} fill={color} stroke={color} strokeWidth="18" strokeLinecap="round"/>
    <path d={`M242 315 Q${295-arm} 340 ${286-arm} 403 Q281 429 260 421 L230 360Z`} fill={light} stroke={light} strokeWidth="18" strokeLinecap="round"/>
    <ellipse cx={50+arm} cy="416" rx="21" ry="22" fill={light}/><ellipse cx={286-arm} cy="405" rx="21" ry="22" fill={color}/>
    <path d="M83 100 Q85 28 165 32 Q256 32 262 115 L253 250 Q238 306 164 307 Q87 300 77 236Z" fill={`url(#${side}body)`}/>
    <path d="M83 100 Q85 28 165 32 Q256 32 262 115 L253 250 Q238 306 164 307 Q87 300 77 236Z" fill={`url(#${side}shine)`}/>
    <ellipse cx="70" cy="178" rx="24" ry="31" fill={color}/><ellipse cx="267" cy="178" rx="24" ry="31" fill={light}/>
    <ellipse cx="128" cy="172" rx="10" ry={blink?2:15} fill="#33241e"/><ellipse cx="202" cy="172" rx="10" ry={blink?2:15} fill="#33241e"/>
    <circle cx="125" cy="166" r="3.5" fill="#fff"/><circle cx="199" cy="166" r="3.5" fill="#fff"/>
    <ellipse cx="107" cy="208" rx="17" ry="9" fill="#e78b78" opacity=".55"/><ellipse cx="221" cy="208" rx="17" ry="9" fill="#e78b78" opacity=".55"/>
    <path d={mouthOpen?"M145 226 Q164 251 185 226 Q165 270 145 226Z":"M145 229 Q165 244 185 229"} fill="#5a2926" stroke="#5a2926" strokeWidth="5" strokeLinecap="round"/>
    <path d="M100 78 Q120 47 146 55" stroke="#fff" strokeWidth="7" opacity=".15" fill="none" strokeLinecap="round"/>
    <circle cx="96" cy="265" r="5" fill="#ffffff" opacity=".22"/><circle cx="231" cy="270" r="4" fill="#ffffff" opacity=".2"/>
   </g>
  </svg>
 </div>;
};

const Bubble=({children,left,frame,delay=0})=>{
 const {fps}=useVideoConfig();
 const f=frame-delay;
 const s=spring({frame:f,fps,config:{damping:13,stiffness:120}});
 const opacity=interpolate(f,[0,8],[0,1],{extrapolateRight:"clamp"});
 return <div style={{position:"absolute",top:190,left,width:390,padding:"23px 27px",borderRadius:28,background:"#fff5df",color:"#49352b",fontFamily:"Arial",fontWeight:800,fontSize:29,lineHeight:1.15,boxShadow:"0 12px 0 #9d725455,0 20px 35px #25170d35",transform:`scale(${s}) rotate(${left===70?-2:2}deg)`,opacity}}>
  {children}<div style={{position:"absolute",bottom:-17,left:left===70?45:"auto",right:left===70?"auto":45,width:32,height:32,background:"#fff5df",transform:"rotate(45deg)"}}/>
 </div>;
};

export const ClayPrototype=()=>{
 const frame=useCurrentFrame();
 const {fps}=useVideoConfig();
 const camera=interpolate(frame,[0,450],[1,1.08]);
 const title=spring({frame:0,fps});
 const lines=[
  {from:20,to:105,text:"¿Sabías que los pulpos tienen tres corazones?",who:"a"},
  {from:125,to:215,text:"¡¿Tres?! ¿Y los tres laten a la vez?",who:"b"},
  {from:235,to:325,text:"Dos bombean sangre a las branquias...",who:"a"},
  {from:345,to:430,text:"¡Y el tercero al resto del cuerpo!",who:"b"}
 ];
 const active=lines.find(l=>frame>=l.from&&frame<l.to);
 return <AbsoluteFill style={{background:"#d9b88c",overflow:"hidden"}}>
  <AbsoluteFill style={{transform:`scale(${camera})`,transformOrigin:"50% 55%"}}>
   <div style={{position:"absolute",inset:0,background:"radial-gradient(ellipse at 50% 38%,#f8e6c6 0%,#d7b58d 70%,#b58d68 100%)"}}/>
   <div style={{position:"absolute",left:-80,right:-80,bottom:0,height:430,background:"#8caa86",borderRadius:"50% 50% 0 0",boxShadow:"inset 0 22px 35px #ffffff35"}}/>
   <div style={{position:"absolute",left:70,top:720,width:940,height:330,height:330,background:"#789276",borderRadius:"50%",filter:"blur(2px)",opacity:.4}}/>
   <div style={{position:"absolute",left:90,top:520,width:180,height:270,background:"#c28f65",borderRadius:"48% 48% 12% 12%",transform:"rotate(-8deg)",boxShadow:"inset 15px 0 20px #ffffff33,12px 18px 20px #45301d33"}}/>
   <div style={{position:"absolute",right:80,top:450,width:250,height:350,background:"#e8c99a",borderRadius:"48% 48% 12% 12%",transform:"rotate(7deg)",boxShadow:"inset -18px 0 20px #9a6f4a33,12px 18px 20px #45301d33"}}/>
   <div style={{position:"absolute",top:65,left:0,right:0,textAlign:"center",fontFamily:"Arial Black,Arial",fontSize:31,letterSpacing:5,color:"#624b37",opacity:interpolate(title,[0,1],[0,1])}}>PEQUEÑAS GRANDES CURIOSIDADES</div>
   <ClayCharacter x={145} color="#d97855" light="#f0a17b" side="left" frame={frame}/>
   <ClayCharacter x={600} color="#598f91" light="#8fc2b6" side="right" frame={frame} turn={-2}/>
   {active&&<Bubble left={active.who==="a"?70:610} frame={frame} delay={active.from}>{active.text}</Bubble>}
   <div style={{position:"absolute",bottom:90,left:80,right:80,textAlign:"center",fontFamily:"Arial Black,Arial",fontSize:35,color:"#fff5df",textShadow:"0 3px 8px #3c382b99"}}>DOS AMIGOS · UN DATO INCREÍBLE</div>
  </AbsoluteFill>
  <div style={{position:"absolute",bottom:0,left:0,right:0,height:8,background:"#6b5541"}}><div style={{height:"100%",width:`${frame/450*100}%`,background:"#fff0d2"}}/></div>
 </AbsoluteFill>;
};
