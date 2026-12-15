import {Composition, registerRoot} from 'remotion';
import {SpringPV} from './SpringPV';

const SpringPVRoot = () => (
  <Composition id="SpringPV" component={SpringPV} width={1920} height={1080} fps={30} durationInFrames={1350}/>
);
registerRoot(SpringPVRoot);
