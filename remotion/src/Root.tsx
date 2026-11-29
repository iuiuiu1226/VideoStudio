import {Composition} from 'remotion';
import {Clip1} from './Clip1';
import {CoverD, CoverE, CoverF} from './Cover';
import {FPS, TOTAL_FRAMES} from './clip1Data';

export const Root: React.FC = () => (
  <>
  <Composition
    id="Clip1"
    component={Clip1}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    width={1080}
    height={1920}
  />
  <Composition id="CoverD" component={CoverD} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CoverE" component={CoverE} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CoverF" component={CoverF} durationInFrames={1} fps={30} width={1080} height={1920} />
  </>
);
