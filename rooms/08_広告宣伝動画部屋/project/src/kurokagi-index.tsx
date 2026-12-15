import {Composition, registerRoot} from 'remotion';
import {KuroKagiPV} from './KuroKagiPV';

const KuroKagiPVRoot = () => (
  <Composition id="KuroKagiPV" component={KuroKagiPV} width={1920} height={1080} fps={30} durationInFrames={1350}/>
);
registerRoot(KuroKagiPVRoot);
