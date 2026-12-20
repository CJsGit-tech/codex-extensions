import {AbsoluteFill, Composition, Sequence, staticFile} from 'remotion';
import {Audio, Video} from '@remotion/media';
import plan from './timeline.json';

// One full-length mix permits sound bridges across cuts. Clips start at local frame 0.
type Media = {picture: string; mix?: string};
export const Storyboard = ({picture, mix}: Media) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    {plan.shots.map(shot => (
      <Sequence key={shot.id} name={shot.name} from={shot.from}
        durationInFrames={shot.durationInFrames}>
        <Video muted src={staticFile(picture + '/' + shot.id + '.mp4')}
          style={{width: '100%', height: '100%', objectFit: 'contain'}}/>
      </Sequence>
    ))}
    {mix && <Audio src={staticFile(mix)}/>}
  </AbsoluteFill>
);

export const StoryboardRoot = () => (
  <Composition id="Storyboard" component={Storyboard}
    width={1280} height={720} fps={plan.fps} durationInFrames={plan.durationInFrames}
    defaultProps={{picture: 'shots', mix: 'mix.wav'}}/>
);
