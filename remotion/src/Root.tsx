import {Composition} from 'remotion';
import {Clip1} from './Clip1';
import {Clip1Final, COVER_FRAMES} from './Final';
import {Clip2Final, COVER_FRAMES2} from './Final2';
import {Clip3Final, COVER_FRAMES3} from './Final3';
import {Clip4Final, COVER_FRAMES4} from './Final4';
import {Clip5Final, COVER_FRAMES5} from './Final5';
import {TOTAL_FRAMES as TOTAL_FRAMES5} from './clip5Data';
import {TOTAL_FRAMES as TOTAL_FRAMES4} from './clip4Data';
import {TOTAL_FRAMES as TOTAL_FRAMES3} from './clip3Data';
import {TOTAL_FRAMES as TOTAL_FRAMES2} from './clip2Data';
import {CoverD, CoverE, CoverF, SeriesS1, SeriesS2, SeriesS3, SeriesS4, SeriesS5} from './Cover';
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
  <Composition id="Clip1Final" component={Clip1Final} durationInFrames={TOTAL_FRAMES + COVER_FRAMES} fps={FPS} width={1080} height={1920} />
  <Composition id="Clip2Final" component={Clip2Final} durationInFrames={TOTAL_FRAMES2 + COVER_FRAMES2} fps={FPS} width={1080} height={1920} />
  <Composition id="Clip3Final" component={Clip3Final} durationInFrames={TOTAL_FRAMES3 + COVER_FRAMES3} fps={FPS} width={1080} height={1920} />
  <Composition id="Clip4Final" component={Clip4Final} durationInFrames={TOTAL_FRAMES4 + COVER_FRAMES4} fps={FPS} width={1080} height={1920} />
  <Composition id="SeriesS4" component={SeriesS4} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="Clip5Final" component={Clip5Final} durationInFrames={TOTAL_FRAMES5 + COVER_FRAMES5} fps={FPS} width={1080} height={1920} />
  <Composition id="SeriesS5" component={SeriesS5} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CoverD" component={CoverD} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CoverE" component={CoverE} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="SeriesS1" component={SeriesS1} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="SeriesS2" component={SeriesS2} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="SeriesS3" component={SeriesS3} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CoverF" component={CoverF} durationInFrames={1} fps={30} width={1080} height={1920} />
  </>
);
