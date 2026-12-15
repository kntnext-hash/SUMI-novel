import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence,
  cancelRender, continueRender, delayRender, staticFile, useCurrentFrame,
} from 'remotion';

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

const Cut: React.FC<React.PropsWithChildren<{start:number; end:number; name:string}>> =
  ({start, end, name, children}) => (
    <Sequence name={name} from={start} durationInFrames={end-start} premountFor={20}>
      {children}
    </Sequence>
  );

const Still: React.FC<{name:string; alpha?:number}> = ({name, alpha=1}) =>
  <Img style={{...full,opacity:alpha}} src={url(name + '.webp')}/>;

const Motion: React.FC<{clip:string; trim?:number; rate?:number}> = ({clip,trim=0,rate=1}) =>
  <OffthreadVideo src={url(clip+'.mp4')} muted trimBefore={trim} playbackRate={rate} style={full}/>;

const Lens: React.FC<React.PropsWithChildren<{
  frames:number; from:number; to:number; origin?:string; blend?:number;
}>> = ({frames,from,to,origin='50% 50%',blend=0,children}) => {
  const f=useCurrentFrame();
  const s=from+(to-from)*ramp(f,0,frames);
  return <AbsoluteFill style={{transformOrigin:origin, transform:'scale('+s+')', opacity:blend?ease(f,0,blend):1}}>
    {children}
  </AbsoluteFill>;
};

const Shade: React.FC<{css:string;alpha?:number}> = ({css,alpha=1}) =>
  <AbsoluteFill style={{background:css,opacity:alpha}}/>;

const Line: React.FC<{
  words:string; at:number; end:number; x:number; y:number; size?:number;
  track?:number; center?:boolean; dark?:boolean; blue?:boolean;
}> = ({words,at,end,x,y,size=68,track=0.08,center=false,dark=false,blue=false}) => {
  const f=useCurrentFrame();
  return <div style={{position:'absolute',left:x,top:y,fontSize:size,lineHeight:1.45,
    transform:center?'translateX(-50%)':undefined,whiteSpace:'nowrap',letterSpacing:track+'em',
    color:dark?ink:paper,opacity:1-ease(f,end-10,end),
    textShadow:dark?'0 0 16px rgba(255,255,255,0.66)':'0 2px 10px #10161a,0 0 24px #171f28'}}>
    {Array.from(words).map((c,i)=>{
      const t=ease(f,at+i*1.34,at+15+i*1.34);
      return <span key={i} style={{display:'inline-block',opacity:t,
        color:blue && c==='青'?'#165782':undefined,transform:'translateY('+((1-t)*11)+'px)'}}>{c}</span>;
    })}
  </div>;
};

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

const Sky = () => {
  const f=useCurrentFrame();
  return <>
    <Lens frames={142} from={1.1} to={1.41} origin="40% 28%">
      <Still name="wire__0"/>
      <Still name="wire__1A" alpha={ease(f,24,76)}/>
    </Lens>
    <Shade css="linear-gradient(0deg,rgba(255,252,246,.65),rgba(255,252,246,.4) 41%,transparent 65%)"/>
    <Line words="二本の電線のあいだだけ、" at={3} end={141} x={960} y={551} size={61} center dark/>
    <Line words="空が青かった。" at={42} end={141} x={960} y={676} size={78} track={.14} center dark blue/>
  </>;
};

const Tint = ({shot}:{shot:'hair'|'hands'}) => {
  const f=useCurrentFrame();
  const hair=shot==='hair';
  // Only the hand touching Sumi gains colour in this cut. Let it recede before the wrist.
  const reach=5+6*ease(f,12,99);
  const wash='radial-gradient(ellipse '+reach+'% '+(reach*2.1)+'% at 51.5% 61%,#000 44%,rgba(0,0,0,.48) 67%,transparent 91%)';
  return <>
    <Lens frames={156} from={hair?1.035:1.09} to={hair?1.17:1.31} origin={hair?'56% 41%':'55% 58%'}>
      <Still name={shot+'0'}/>
      <AbsoluteFill style={{maskImage:hair?undefined:wash}}>
        <Still name={shot+'1'} alpha={ease(f,7,33)}/>
        <Still name={shot+'2'} alpha={ease(f,27,95)}/>
      </AbsoluteFill>
    </Lens>
    <Shade css="linear-gradient(transparent 61%,rgba(7,17,26,.32) 73%,rgba(8,15,23,.82) 100%)" alpha={ease(f,14,43)}/>
    <Line words={hair?'わたしは、この子が好きだ。':'透花の指に色があった。'}
      at={35} end={154} x={960} y={816} size={hair?76:69} center/>
    <Shade css={paper} alpha={(hair?.94:.43)*(1-ease(f,0,hair?13:10))}/>
  </>;
};

const Ending = () => {
  const f=useCurrentFrame();
  const veil=ease(f,5,56);
  return <>
    <Motion clip="bridge" rate={.78}/>
    <Shade css="linear-gradient(90deg,#fffdf7 2%,rgba(255,253,248,.96) 19%,rgba(255,253,248,.9) 38%,rgba(255,253,248,.74) 50%,rgba(255,253,248,.08) 68%,transparent 74%)" alpha={veil}/>
    <Wind color/>
    <div style={{position:'absolute',width:1190,top:234,textAlign:'center',color:ink}}>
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
      <div style={{fontSize:33,letterSpacing:'.14em',marginTop:103,opacity:ease(f,82,110)}}>{'Windows 64bit\u3000｜\u3000全12章\u3000・\u30004つの結末'}</div>
      <div style={{fontSize:27,letterSpacing:'.55em',marginTop:35,opacity:ease(f,95,123)}}>SUMI</div>
    </div>
    <Shade css={paper} alpha={1-ease(f,0,17)}/>
  </>;
};

export const SpringPV:React.FC = () => {
  const f=useCurrentFrame();
  return <AbsoluteFill style={{background:paper,overflow:'hidden',fontFamily:'SpringJP,serif'}}>
    <FontReady/>
    <Audio src={url('mix.wav')}/>
    <Cut name="橋のたもと" start={0} end={64}>
      <Motion clip="bridge_ink"/>
      <Wind/>
      <Shade css={paper} alpha={1-ease(f,0,13)}/>
    </Cut>
    <Cut name="おはよう" start={54} end={164}>
      <Lens frames={110} from={1} to={1.115} origin="70% 34%" blend={10}>
        <Still name="bridge_hello__0"/>
      </Lens>
      <Wind/>
      <Shade css="radial-gradient(ellipse 19% 63% at 28% 49%,rgba(253,251,245,.94) 7%,rgba(253,251,245,.65) 45%,transparent 94%)" alpha={ease(f,54,73)}/>
      <div style={{position:'absolute',writingMode:'vertical-rl',fontSize:87,letterSpacing:'.16em',color:ink,
        textShadow:'0 0 15px white',left:465,top:213,opacity:ease(f,64,85)*(1-ease(f,143,157)),
        transform:'translateY('+((1-ease(f,60,89))*18)+'px)'}}>「おはよう」</div>
    </Cut>
    <Cut name="誰の顔も" start={152} end={300}>
      <Lens frames={148} from={1.16} to={1.035} origin="80% 36%" blend={12}><Still name="seat_intro__0"/></Lens>
      <Shade css="linear-gradient(90deg,rgba(8,15,22,.81),rgba(12,22,28,.62) 35%,transparent 68%)" alpha={ease(f,152,176)}/>
      <Line words="わたしには、" at={13} end={147} x={161} y={366} size={67}/>
      <Line words="誰の顔も見えない。" at={43} end={147} x={161} y={502} size={79}/>
    </Cut>
    <Cut name="電線のあいだ" start={300} end={441}><Sky/></Cut>
    <Cut name="お昼" start={441} end={495}>
      <Lens frames={54} from={1.19} to={1.075} origin="54% 62%"><Still name="rabbit__1A"/></Lens>
    </Cut>
    <Cut name="川にも" start={495} end={546}>
      <Lens frames={51} from={1.025} to={1.14} origin="76% 50%"><Still name="river_view__1B"/></Lens>
    </Cut>
    <Cut name="雨宿り" start={546} end={645}>
      <Motion clip="umbrella" trim={19}/>
    </Cut>
    <Cut name="小鳥の飴" start={645} end={696}>
      <Lens frames={51} from={1.4} to={1.21} origin="37% 85%"><Still name="bird_candy__1C"/></Lens>
    </Cut>
    <Cut name="もう一駅" start={696} end={813}>
      <Motion clip="train" trim={22}/>
      <Shade css="linear-gradient(transparent 58%,rgba(8,16,24,.2) 66%,rgba(8,16,24,.82))"/>
      <Line words="「じゃ、もう一駅だけ」" at={7} end={117} x={960} y={805} size={74} center/>
    </Cut>
    <Cut name="花火と指先" start={813} end={969}><Tint shot="hands"/></Cut>
    <Cut name="ファインダー" start={969} end={1125}>
      <Tint shot="hair"/>
      <Shade css={paper} alpha={ease(f,1109,1125)}/>
    </Cut>
    <Cut name="顔のない春" start={1125} end={1350}><Ending/></Cut>
  </AbsoluteFill>;
};
