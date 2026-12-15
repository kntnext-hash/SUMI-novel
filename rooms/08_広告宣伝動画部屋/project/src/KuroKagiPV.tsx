import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence,
  cancelRender, continueRender, delayRender, staticFile, useCurrentFrame,
} from 'remotion';

import {SpringPV} from './SpringPV';

const url = (file: string) => staticFile('rc3/' + file);
const clamp = (v: number) => Math.min(1, Math.max(0, v));
const ramp = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
const ease = (f: number, a: number, b: number) => {
  const t = ramp(f, a, b);
  return t * t * (3 - 2 * t);
};
const paper = '#fffcf6';
const ink = '#202c36';
const full: React.CSSProperties = {position: 'absolute', width:'100%', height:'100%', inset: 0, objectFit:'cover'};

const FontReady: React.FC = () => {
  const [ticket] = useState(() => delayRender('Noto Serif JP'));
  useEffect(() => {
    const face = new FontFace('SpringJP', 'url(' + staticFile('NotoSerifJP-Regular.otf') + ')');
    face.load().then(() => {
      document.fonts.add(face);
      continueRender(ticket);
    }).catch(cancelRender);
  }, [ticket]);
  return null;
};

const Motion: React.FC<{clip:string; trim?:number; rate?:number}> = ({clip,trim=0,rate=1}) =>
  <OffthreadVideo src={url(clip+'.mp4')} muted trimBefore={trim} playbackRate={rate} style={full}/>;

const Shade: React.FC<{css:string;alpha?:number}> = ({css,alpha=1}) =>
  <AbsoluteFill style={{background:css,opacity:alpha}}/>;

// Sparse windblown petals carry the motion across the two spring bookends.
const Wind: React.FC<{color?:boolean}> = ({color=false}) => {
  const f=useCurrentFrame();
  return <svg viewBox="0 0 1920 1080" style={full}>
    {Array.from({length:color?40:17},(_,i)=>{
      const z=(i*13%29)/29;
      const t=i*2.21+f*(0.017+0.008*z);
      const x=(i*373+2290-f*(1.06+2.4*z)+54*Math.sin(t))%2140-80;
      const y=(i*193+f*(1.6+z*1.7)+28*Math.cos(t))%1290-100;
      const s=0.4+z*0.97;
      return <path key={i} d="M-11 0 Q-6 -9 9 -5 L7 -1 12 -1 Q7 9 -11 0"
        transform={'translate('+x+' '+y+') rotate('+(i*73+f*(1+z))+') scale('+s+' '+(s*Math.cos(t))+')'}
        fill={color?(i%3?'#f393aa':'#ffd2dd'):'#fffdf8'} opacity={0.35+z*0.55}/>;
    })}
  </svg>;
};

const Ending = () => {
  const f=useCurrentFrame();
  const veil=ease(f,5,56);
  return <>
    <Motion clip="bridge" rate={.78}/>
    <Shade css="linear-gradient(90deg,#fffdf7 2%,rgba(255,253,248,.96) 19%,rgba(255,253,248,.9) 38%,rgba(255,253,248,.74) 50%,rgba(255,253,248,.08) 68%,transparent 74%)" alpha={veil}/>
    <Wind color/>
    <div style={{position:'absolute',width:1190,top:178,textAlign:'center',color:ink}}>
      <div style={{fontSize:34,letterSpacing:'.37em',opacity:ease(f,45,76)}}>幻想百合ビジュアルノベル</div>
      <div style={{marginTop:53,fontSize:163,letterSpacing:'.09em',lineHeight:1.35}}>
        {Array.from('顔のない春').map((c,i)=>{
          const reveal=ease(f,14+6*i,45+6*i);
          return <span key={i} style={{display:'inline-block',fontSize:i===0 || i===4?'1.12em':'.88em',
            color:i===4?'#a44058':ink,opacity:reveal,transform:'translateY('+((1-reveal)*18)+'px)'}}>{c}</span>;
        })}
      </div>
      <svg width="850" height="25" viewBox="0 0 850 25" style={{display:'block',margin:'7px auto 25px'}}>
        <defs><linearGradient id="brush">
          <stop stopColor="#237298"/><stop offset=".35" stopColor="#629bb2"/>
          <stop offset=".7" stopColor="#c87f54"/><stop offset="1" stopColor="#a44058"/>
        </linearGradient></defs>
        <g style={{transformOrigin:'0 50%',transform:'scaleX('+ease(f,31,77)+')'}}>
          <path d="M5 14 Q150 9 306 12 T595 11 Q680 7 844 13 Q715 12 613 15 Q430 20 310 16 Q160 12 5 14Z" fill="url(#brush)"/>
          <path d="M116 9 Q390 13 789 7" fill="none" stroke="url(#brush)" opacity=".55"/>
        </g>
      </svg>
      <div style={{fontSize:53,letterSpacing:'.22em',paddingLeft:40,opacity:ease(f,55,88)}}>きみの色が見えるまで。</div>
      <div style={{fontSize:33,letterSpacing:'.14em',marginTop:78,opacity:ease(f,82,110)}}>{'Windows 64bit\u3000｜\u3000全12章\u3000・\u30004つの結末'}</div>
      <Img src={staticFile('kuro_kagi_games.png')} alt="KURO KAGI games."
        style={{position:'absolute',left:411,top:626,width:368,height:'auto',opacity:ease(f,90,118)}}/>
    </div>
    <Shade css={paper} alpha={1-ease(f,0,17)}/>
  </>;
};


export const KuroKagiPV: React.FC = () => (
  <AbsoluteFill style={{background:paper,overflow:'hidden',fontFamily:'SpringJP,serif'}}>
    <Sequence name="Original story" durationInFrames={1125}>
      <SpringPV/>
    </Sequence>
    <Sequence name="KURO KAGI games." from={1125} durationInFrames={225}>
      <FontReady/>
      <Audio src={url('mix.wav')} trimBefore={1125}/>
      <Ending/>
    </Sequence>
  </AbsoluteFill>
);
