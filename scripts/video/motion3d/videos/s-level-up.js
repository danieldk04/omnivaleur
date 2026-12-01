import { makeStory } from './story.js';
export const style = 'toon';
export const build = makeStory({ theme:{wall:'#3a2c78',floor:'#241a52',shirt:'#10b981',desk:'#8a6bd6'}, bigs:[['1','LEVEL 1','#09b1ba'],['2','LEVEL 2','#2f6fe0'],['3','LEVEL 3','#e53238'],['b','BOSS: 4 APPS','#e53935']], beats:[['^Level','big','1'],['^two','big','2'],['^three','big','3'],['^boss','big','b'],['^cheat','labels','ok'],['^seven','react','cheer']] });
