// A reproducible visual test with the same renderer and loader as the game.
// Every panel samples the actual GLB, including the skinned vertices.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { equip, loadout } from './fittings.mjs';
import { basketSheets, dressBasket } from './basket_review.mjs';
import { bowlSheets } from './bowl_review.mjs';
import { packetSheets } from './packet_review.mjs';
import { watcherSheets } from './watch_review.mjs';
import { defenceSheets } from './catch_review.mjs';
import { drillSheets } from './drill_review.mjs';
import { toss } from './dish.mjs';

const IDs = ['player', 'anna', 'irene', 'leon', 'zoe', 'stranger'];
const plate = (columns, width, height, shots) => ({columns, width, height, shots});
const gallery = (time,view) => ({id:'zoe',clip:'lift_letter',prop:'letter',rail:true,time,...view});
const giver = time => ({id:'player',clip:'pass_letter',time,source:true});
const cast = (options) => IDs.map(id => ({id, ...options}));
const portraits = (id, clip, time) => ({id, clip, time, focus:'eyes', dy:-.066, size:.535, pitch:2});
const action = (id, clip, times, options = {}) => times.map(time => ({
  id, clip, time, prop:'staff', center:[0,1.04,.45], size:2.62, yaw:-61, ...options
}));
const presentations = [
  ['anna','show_loaf','loaf'], ['anna','show_tape','selvedge_b'], ['leon','show_tape','selvedge_a'],
  ['irene','show_tablet','tablet'], ['irene','show_board','board'], ['leon','show_tape','selvedge'],
  ['irene','show_tape','selvedge_b'], ['anna','show_tape','selvedge'], ['leon','show_tape','selvedge_b']
].map(([id,clip,prop]) => ({id,clip,prop}));
const handling = [0,1,3,4].map(i => presentations[i]);
const gear = [
  {armor:'linen'}, {armor:'quilted'}, {armor:'linen',accessory:'sash'},
  {armor:'quilted',accessory:'sash'}, {armor:'quilted',accessory:'wraps'}
];
function response(clip, times, angles, distance) {
  return plate(times.length,430,446,angles.flatMap(yaw=>times.map(time=>{
    const pushed = distance*(1-Math.max(0,1-time/.3)**3);
    const parried = clip==='deflect';
    return {id:'petros',clip:parried?'stagger':'shove',time:parried?time:time+.34,
      receiver:{id:'player',clip,time,spacing:.94+pushed},
      center:[0,1.24,.711+.57*pushed],size:clip==='unbraced'?1.88:1.23,yaw,pitch:13};
  })));
}
const plates = {
  ...basketSheets(plate, gear),
  ...bowlSheets(plate),
  ...packetSheets(plate),
  ...watcherSheets(plate),
  ...defenceSheets(plate),
  ...drillSheets(plate),
  debate: plate(4,402,476,['anna','leon','irene'].flatMap(id=>
    [0,.81,1.41,3.23].map((time,index)=>({
      id,clip:'talk',time,focus:'eyes',dy:-.353,size:1.22,pitch:3,yaw:[4,59,-16,24][index]
    })))),
  indicate: plate(3,516,395,['anna','leon','irene'].flatMap(id=>
    [-55,8,109].map(yaw=>({
      id,clip:'point',time:.83,focus:id==='anna'?'middle_01_r':'middle_01_l',
      size:.30,pitch:7,yaw:id==='anna'?yaw:-yaw
    })))),
  remark: plate(3,516,395,['anna','leon','irene'].flatMap(id=>
    [-55,8,109].map(yaw=>({
      id,clip:'talk',time:1.39,focus:id==='anna'?'middle_01_r':'middle_01_l',
      size:.30,pitch:7,yaw:id==='anna'?yaw:-yaw
    })))),
  haul: plate(4,365,653,[1.,1.64,2.74,3.99].map(time=>gallery(time,{
    yaw:68,pitch:1,size:5.35,center:[0,-.78,.53],receiver:giver(Math.min(time,1.87))
  }))),
  haul_transfer: plate(3,479,436,[-57,107].flatMap(yaw=>[1.,1.15,1.33].map(time=>gallery(time,{
    yaw,pitch:12,size:.5,center:[-.118,-2.042,.572],receiver:giver(time)
  })))),
  haul_grip: plate(4,405,450,[-17,55].flatMap(yaw=>[1.52,1.723,1.813,2.316].map(time=>gallery(time,{
    yaw,pitch:6,size:.778,center:[-.066,1.273,.396]
  })))),
  haul_read: plate(4,413,401,[-41,39].flatMap(yaw=>[4.273,4.563,4.834,5.36].map(time=>gallery(time,{
    yaw,pitch:6,size:.565,center:[-.072,1.246,.474]
  })))),
  brace: plate(3,501,550,[-13,64,164].flatMap(yaw=>[{},gear[4]].map(equipment=>({
    id:'player',clip:'brace',phase:.22,yaw,size:1.87,center:[0,.88,0],equipment
  })))),
  sidestep: plate(4,443,535,['sidestep_l','sidestep_r'].flatMap(clip=>
    [0,.25,.5,.75].map(phase=>({id:'player',clip,phase,size:1.98,yaw:-17,pitch:4})))),
  defence: plate(4,447,496,['deflect','absorbed','unbraced'].flatMap(clip=>
    [.0,.15,.26,.45].map(time=>({id:'player',clip,time,size:2.01,yaw:51,pitch:9})))),
  defence_view: plate(3,512,288,['brace','sidestep_l','deflect','absorbed','unbraced'].flatMap(clip=>
    [.031,.197,.341].map(time=>({id:'player_view',clip,time,first:true,equipment:gear[4]})))),
  holding_line: response('absorbed',[0,.046,.119,.213],[-88,18,112],.245),
  parry: response('deflect',[0,.052,.16,.285],[-85,19,122],.085),
  pushed: response('unbraced',[0,.072,.14,.284],[-68,84],.53),
  ...Object.fromEntries(['changer','maria'].flatMap(id=>[
    [id, plate(3,486,675,[-20,71,154].map(yaw=>({id,yaw,phase:.19})))],
    [id+'_face', plate(3,530,540,[-25,3,68].map((yaw,i)=>({
      id,clip:'talk',phase:[.07,.473,.618][i],
      focus:'eyes',size:.383,dy:-.026,pitch:5,yaw,distance:1.4
    })))]
  ])),
  purses: plate(2,552,523,[-6,66,149].flatMap(yaw =>
    ['purse_light','purse_heavy'].map(id => ({
      id,center:[0,0,0],size:.128,pitch:yaw===149 ? 37 : 9,yaw
    })))),
  purse_hands: plate(3,526,445,[
    ['changer','show_purse','purse_light'],
    ['maria','show_purse','purse_heavy'],
    ['maria','return_purse','purse_heavy']
  ].flatMap(([id,clip,prop])=>[0,-83,69].map(yaw=>({
    id,clip,prop,focus:'item',dy:-.017,size:.319,pitch:yaw < 0 ? -3 : 12,yaw
  })))),
  catch_purse: plate(3,434,484,[.027,.136,.229,.32,.37,.418,.487,.57,.72].map(phase=>({
    id:'maria',prop:'purse_heavy',clip:'show_purse',phase,focus:'eyes',
    dy:-.266,size:1.04,pitch:8,yaw:-9,distance:1.6
  }))),
  payback: plate(3,420,461,[-52,9].flatMap(yaw=>[.052,.245,.549].map(phase=>({
    id:'maria',prop:'purse_heavy',clip:'return_purse',phase,focus:'eyes',
    dy:-.302,size:1.203,pitch:7,yaw,distance:1.8
  })))),
  coin_gesture: plate(3,476,427,[-8,-33,31].flatMap(yaw=>[.134,.484,.591].map(phase=>({
    id:'changer',prop:'coin',clip:'rub_coin',phase,
    focus:'item',size:yaw===-8 ? .097 : .335,pitch:8,yaw,distance:.94
  })))),
  petros: plate(3,486,675,[-22,75,159].map(yaw => ({id:'petros',yaw,phase:.19}))),
  guard_face: plate(3,530,540,[-25,3,68].map((yaw,i) => ({
    id:'petros',clip:'talk',phase:[.07,.473,.618][i],
    focus:'eyes',size:.383,dy:-.026,pitch:5,yaw,distance:1.4
  }))),
  guard_detail: plate(3,468,470,[
    {focus:'eyes',dy:.062,size:.259,pitch:28,yaw:-55},
    {focus:'eyes',dy:-.088,size:.162,pitch:-12,yaw:-12},
    {focus:'pelvis',dy:.15,size:.416,pitch:12,yaw:14}
  ].map(view=>({id:'petros',...view}))),
  warning: plate(4,396,507,[0,.126,.255,.4,.52,.71,.89,1.05].map(time => ({
    id:'petros',clip:'warning',time,yaw:-18,pitch:4,size:1.98,center:[0,.89,.14]
  }))),
  rush: plate(4,428,491,[-54,7].flatMap(yaw =>
    [0,.137,.289,.429].map(phase => ({id:'petros',clip:'rush',phase,yaw,size:2.12})))),
  shove: plate(4,414,527,[0,.137,.24,.302,.34,.395,.53,.78].map(time => ({
    id:'petros',clip:'shove',time,yaw:-69,pitch:1,size:2.08,center:[0,.89,.3]
  }))),
  shove_contact: plate(3,539,412,[.255,.34,.414].flatMap(time =>
    [-77,0,41].map(yaw=>({id:'petros',clip:'shove',time,yaw,
      size:1.06,pitch:3,center:[0,1.295,.462],distance:1.305})))),
  shove_pair: plate(3,511,432,[-88,85,20].flatMap(yaw =>
    [['player','idle',.94],['player','ready',.958],['leon','idle',.959]].map(([id,clip,spacing])=>({
      id:'petros',clip:'shove',time:.34,yaw,size:1.05,center:[0,1.274,.635],pitch:15,
      receiver:{id,clip,spacing}
    })))),
  guard_exit: plate(4,398,491,['recover','stagger','distracted','stand_down'].flatMap(clip =>
    [.15,.27,.59,.86].map(phase => ({
      id:'petros',clip,phase,yaw:-23,size:2.06,center:[0,.87,.14]
    })))),
  cast: plate(3,400,760,cast({yaw:-16})),
  heads: plate(3,610,630,IDs.map(id => ({...portraits(id,'idle',.53), yaw:-19}))),
  brows: plate(2,746,389,cast({focus:'eyes',clip:'talk',phase:.09,size:.091,dy:.008,distance:.65})),
  eyelids: plate(3,557,316,IDs.flatMap(id => [.12,.261,.27].map(phase => ({
    id,focus:'eyes',clip:'idle',phase,size:.106,dy:.005,distance:.54,yaw:phase===.261 ? 29 : -4
  })))),
  hairline: plate(3,554,454,IDs.flatMap(id => [-18,34,83].map(yaw => ({
    id,focus:'eyes',clip:'idle',time:.41,size:.195,dy:.041,distance:.68,yaw,pitch:11
  })))),
  whiskers: plate(3,536,511,['player','leon','stranger'].flatMap(id => [-8,39,83].map(yaw => ({
    id,focus:'eyes',clip:'talk',phase:.31,size:.203,dy:-.084,distance:.68,yaw,pitch:-8
  })))),
  midshot: plate(3,436,453,IDs.flatMap(id => ['day','rim','lamp'].map((light,i) => ({
    id,focus:'eyes',clip:'talk',phase:.119,size:.805,dy:-.212,
    distance:1.6,yaw:[-16,51,-24][i],pitch:4,light
  })))),
  vowels: plate(4,425,285,IDs.flatMap(id => [0,13,70,81].map(frame => ({
    id,focus:'eyes',clip:'talk',phase:frame/116,size:.089,dy:-.069,distance:.75,yaw:-3
  })))),
  voice_profile: plate(3,536,332,IDs.flatMap(id => [-53,9,58].map((yaw,i) => ({
    id,focus:'eyes',clip:'talk',phase:81/116,size:.121,dy:-.071,distance:.75,
    yaw,pitch:[7,-21,19][i]
  })))),
  profile: plate(3,430,520,cast({yaw:75, focus:'eyes', dy:-.089, size:.54})),
  back: plate(3,380,710,cast({yaw:156})),
  kit: plate(3,552,414,[
    ...action('player','staff_attack',[0,.32,.55],{center:[0,1.10,.17],size:1.62,yaw:34,pitch:4}),
    ...action('player','staff_attack',[0,.32,.55],{center:[0,1.11,-.04],size:1.4,yaw:-144,pitch:11}),
    ...[0,.32,.55].map(time => ({id:'player_view',clip:'staff_attack',time,prop:'staff',first:true}))
  ]),
  gear: plate(5,360,618,[-18,139].flatMap(yaw => gear.map(equipment => ({
    id:'player',equipment,clip:'idle',time:1.83,yaw
  })))),
  layers: plate(3,530,540,[1,2,3].flatMap(i => [-11,67,151].map(yaw => ({
    id:'player',equipment:gear[i],clip:'idle',time:2.43,center:[0,1.19,0],size:.775,yaw,pitch:6
  })))),
  arms: plate(3,520,440,['idle','ready','staff_guard','point'].flatMap(clip =>
    [-81,9,74].map(yaw => ({
      id:'player',equipment:gear[4],clip,prop:clip.includes('staff')?'staff':clip==='ready'?'sword':null,
      focus:'hand_r',size:.342,yaw,pitch:12
    })))),
  wrapped_view: plate(3,500,320,['ready','attack','heavy','staff_ready','staff_guard','staff_attack',
    'staff_heavy','walk','interact'].map(clip => ({
      id:'player_view',equipment:gear[4],clip,first:true,
      prop:clip.startsWith('staff')?'staff':['walk','interact'].includes(clip)?null:'sword'
    }))),
  travel: plate(4,434,533,[3,4].flatMap(i => ['staff_guard','staff_attack','staff_heavy','run',
    'ready','heavy','dodge','walk'].map((clip,j) => ({
      id:'player',equipment:gear[i],clip,prop:clip.startsWith('staff')?'staff':j===4||j===5?'baton':null,
      center:[0,1.12,.21],size:1.59,yaw:[-45,47,-7,78,20,93,135,-157][j],pitch:7
    })))),
  witnesses: plate(4,429,743,['zoe','stranger'].flatMap(id => [-58,-4,62,167].map(
    yaw => ({id,yaw,clip:'idle',time:.68,pitch:2})))),
  gallery: plate(3,524,550,['idle','talk','cough','inspect','interact','point',
    'show_tablet','show_board','idle'].map((clip,i) => ({
      id:'zoe',clip,prop:clip.startsWith('show_') ? clip.slice(5) : null,rail:true,
      center:[0,1.262,.21],size:1.02,yaw:[4,-17,29,55,-41,-9,2,-3,91][i],
      pitch:[-12,-8,4,6,-5,-22,-5,7,0][i],distance:1.86,time:i===1 ? .92 : undefined
    }))),
  lowering: plate(4,420,541,[.07,.62,1.1,1.48,1.89,2.4,3.1,4.25].map((time,i) => ({
    id:'zoe',time,clip:'lower_tablet',prop:'tablet',rail:true,
    center:[-.062,i<4 ? 1.263 : -.191,.32],size:i<4 ? .92 : 4.34,
    yaw:[-6,37,0,-28,69,31,-29,-4][i],pitch:i<4 ? -3 : 1
  }))),
  feeding: plate(3,506,455,[.28,.95,1.17,1.28,1.52,2.44].map((time,i) => ({
    id:'zoe',time,clip:'lower_tablet',prop:'tablet',rail:true,focus:'rope',dy:-.104,
    size:.438,yaw:[26,69,4,-70,5,-25][i],pitch:[-8,-17,25,31,-24,7][i]
  }))),
  milion: plate(3,539,548,['idle','talk','point','interact','inspect','idle',
    'show_tape','show_tape','show_tape'].map((clip,i) => ({
      id:'stranger',clip,prop:i>5 ? 'selvedge' : null,
      center:[-.057,1.346,.159],size:1.076,yaw:[6,-9,18,61,-59,-96,-17,-8,14][i],
      pitch:[1,4,7,-6,2,11,-4,-3,4][i],distance:1.68,time:i===1 ? 1.43 : undefined,
      phase:i>5 ? [0,.21,.5][i-6] : undefined
    }))),
  shoulders: plate(3,440,430,['player','leon'].flatMap(id =>
    action(id,'heavy',[0,.33,.47,.6,.8,1.03],{focus:'upperarm_r',dy:-.03,size:.69,yaw:-98,pitch:-6}))),
  acting: plate(6,410,580,['talk','inspect','point','interact'].flatMap(clip =>
    cast({clip, time:clip==='talk' ? .61 : undefined, center:[0,1.22,.13], size:1.56, yaw:-24}))),
  faces: plate(4,400,450,IDs.flatMap(id => [.04,.21,.266,.678].map(
    t => ({...portraits(id,'talk',t*4.6), size:.37, dy:-.032})))),
  activity: plate(6,340,470,['walk','run'].flatMap(clip => [0,.26].flatMap(
    phase => cast({clip, phase, yaw:-61, size:2.08})))),
  attack: plate(3,470,460,['player','leon'].flatMap(id =>
    action(id,'attack',[0,.18,.32,.4,.5,.69]))),
  heavy: plate(3,470,460,['player','leon'].flatMap(id =>
    action(id,'heavy',[0,.28,.45,.60,.77,1.1]))),
  impact: plate(3,550,432,['player','leon'].flatMap(id =>
    ['guard','attack','heavy'].map(clip => ({
      id,clip,prop:clip==='heavy'?'baton':'sword',center:[-.093,1.092,.414],size:1.84,yaw:-138,pitch:13
    })))),
  staff: plate(3,465,466,['player','leon'].flatMap(id =>
    ['ready','guard','attack','heavy','dodge','hit'].map(clip => ({
      id,clip:'staff_'+clip,prop:'staff',center:[-.048,1.061,.47],size:2.48,yaw:-62,pitch:6
    })))),
  shawl: plate(3,570,456,[
    ...[0,67,-79,144,180,-141].map((yaw,i) => ({
      id:'irene',clip:'show_tape',prop:'selvedge',time:1.1,yaw,
      pitch:[2,-9,-12,17,3,-8][i],center:[0,1.325,.087],size:.532
    })),
    ...['show_tablet','inspect','point','walk','talk','run'].map((clip,i) => ({
      id:'irene',clip,prop:i===0?'tablet':null,phase:[.48,.73,.4,.2,.37,.74][i],
      yaw:[17,-48,39,99,-123,-97][i],pitch:[7,-9,-4,22,12,2][i],
      center:[0,1.242,.096],size:.862
    }))
  ]),
  apron: plate(3,470,620,[0,29,-46].map(yaw => ({
    id:'anna',prop:'loaf',clip:'show_loaf',center:[0,.628,.21],size:.887,yaw,pitch:4
  }))),
  paired: plate(3,488,460,['player','leon'].flatMap(id =>
    ['ready','guard','attack','heavy','armed_run','yield'].map((clip,i) => ({
      id,clip:'staff_'+clip,prop:'staff',focus:'grip_r',dy:-.076,size:.789,
      yaw:[.5,-164,48,-47,91,15][i],pitch:12
    })))),
  staff_view: plate(4,482,313,['ready','guard','attack','heavy','armed_walk','armed_run','dodge','hit',
    'attack','attack','attack','attack','heavy','heavy','heavy','heavy'].map((clip,i) => ({
      id:'player_view',prop:'staff',first:true,clip:'staff_'+clip,
      phase:i<8 ? undefined : [.18,.344,.558,.79][i%4]
    }))),
  staff_arc: plate(4,427,437,[
    ...action('player','staff_attack',[0,.142,.22,.28,.32,.417,.545,.671],{yaw:69,size:2.65}),
    ...action('leon','staff_heavy',[0,.313,.44,.537,.60,.745,.895,1.053],
      {yaw:-101,size:2.92,center:[0,1.31,.67]})
  ]),
  reactions: plate(4,360,410,['player','leon'].flatMap(id =>
    ['ready','guard','dodge','hit','yield'].map(clip => ({
      id,clip,phase:.54,yaw:-28,size:2.22,prop:clip==='yield'?null:'staff'
    })))),
  grips: plate(3,465,450,['player','leon'].flatMap(id => [-79,4,57].map(yaw =>
    ({id, yaw, pitch:14, clip:'ready', time:.2, focus:'grip_r', size:.26, prop:'sword'})))),
  handles: plate(4,408,378,[
    ...['player','leon'].flatMap(id => ['r','l'].flatMap((side,index) =>
      [76,-61].map((yaw,i) => ({
        id, prop:'staff', clip:'staff_ready', time:.17, focus:'grip_'+side, size:.192,
        yaw:index?-yaw:yaw,pitch:i===0?-16:23,distance:.74
      })))),
    ...['baton','sword','staff','staff'].flatMap((prop,i) =>
      [false,true].map(wrapped => ({
        id:'player',prop,clip:i<2?'attack':'staff_attack',time:.32,
        focus:i===3?'grip_l':'grip_r',size:.202,yaw:[112,-53,68,-73][i],
        pitch:[16,-24,28,-32][i],distance:.59,equipment:wrapped?gear[4]:undefined
      })))
  ]),
  first: plate(3,500,320,['staff','sword','baton'].flatMap(prop =>
    ['ready','guard','attack','heavy','hit','armed_run'].map(clip => ({
      id:'player_view', prop, clip:prop==='staff'?'staff_'+clip:clip, first:true,
      phase:clip==='heavy' ? .38 : undefined
    })))),
  reach: plate(4,410,300,['idle','run','talk','interact','point','inspect','yield','dodge'].map(clip => ({
    id:'player_view', clip, first:true, phase:clip==='yield' ? .8 : clip==='talk' ? .275 : .53
  }))),
  presentation: plate(3,530,575,presentations.map(view => ({
    ...view, focus:'eyes', dy:-.236, distance:1.6, size:1.114, pitch:9, yaw:view.prop==='board' ? 0 : -8
  }))),
  passing: plate(3,460,425,handling.flatMap(view => [0,.25,.5].map(phase => ({
    ...view,phase,center:[0,1.245,.25],size:1.1,yaw:71,pitch:4
  })))),
  pinch: plate(3,525,384,handling.flatMap(view => [0,-76,-134].map(yaw => ({
    ...view,yaw,focus:'hand_r',dy:.035,size:.282,pitch:yaw===-134?38:-8
  })))),
  tape: plate(1,1240,350,['selvedge','selvedge_a','selvedge_b'].map(id => (
    {id, center:[0,0,0], size:.070, pitch:8}))),
  tablet: plate(2,610,660,[{id:'tablet',center:[0,0,0],size:.286,pitch:9,yaw:-7},
                            {id:'tablet',center:[0,0,0],size:.29,pitch:22,yaw:43}]),
  coin: plate(2,580,580,[{id:'coin',center:[0,0,0],size:.019,pitch:6,yaw:-7},
                          {id:'coin',center:[0,0,0],size:.019,pitch:-7,yaw:169,roll:150}]),
  board: plate(1,970,780,[{id:'board',center:[0,0,0],size:.625,pitch:2,yaw:-1}]),
  dice: plate(1,1140,480,[{id:'board',center:[.055,0,.027],size:.15,pitch:-26,yaw:8}]),
  figs: plate(2,550,490,[{id:'figs',center:[0,.03,0],size:.184,pitch:36,yaw:-13},
                          {id:'figs',center:[0,.03,0],size:.184,pitch:68,yaw:160}]),
  tools: plate(3,465,440, ['staff','baton','sword'].flatMap(id => [
    {id,center:[0,.035,0],pitch:7,yaw:38,size:.36},
    {id,center:[0,.31,0],yaw:13,size:id==='staff'?1.82:1.14, roll:34},
    {id,center:[0,0,0],pitch:-28,yaw:133,size:.19}
  ])),
  loaf: plate(2,610,540,[{id:'loaf', center:[0,.057,0], yaw:56,pitch:35,size:.34},
                       {id:'loaf', center:[0,.086,0], yaw:106,pitch:78,size:.34}])
};

function studio(width, height) {
  const renderer = new T.WebGLRenderer({antialias:true, alpha:true, preserveDrawingBuffer:true});
  renderer.setSize(width,height);
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.07;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  const scene = new T.Scene();
  const environment = new RoomEnvironment();
  const pmrem = new T.PMREMGenerator(renderer);
  const lightBox = pmrem.fromScene(environment,.04);
  scene.environment = lightBox.texture;
  scene.environmentIntensity = .34;
  pmrem.dispose();
  environment.dispose();
  const sky = new T.HemisphereLight(0xfff0df,0x918c98,.85);
  const key = new T.DirectionalLight(0xffefd7,2.15);
  key.position.set(-3,5,4.5);
  key.castShadow = true;
  key.shadow.mapSize.set(1536,1536);
  key.shadow.bias = -.00016;
  key.shadow.normalBias = .0013;
  key.shadow.radius = 3;
  Object.assign(key.shadow.camera,{near:.2,far:15,left:-1.45,right:1.45,bottom:-1.45,top:1.45});
  const rim = new T.DirectionalLight(0xbdd9ff,2.93);
  rim.position.set(2,2,-3.5);
  const floor = new T.Mesh(new T.PlaneGeometry(12,12), new T.ShadowMaterial({opacity:.42}));
  floor.rotation.x = -Math.PI/2;
  floor.receiveShadow = true;
  scene.add(sky,key,key.target,rim,floor);
  return {scene,renderer,key,floor,sky,rim};
}

export async function review(parent,name,scale) {
  if (!Object.hasOwn(plates,name)) throw new Error('Known review sheets\n'+Object.keys(plates).join(', '));
  if (!(scale>=.25 && scale<=2)) throw new Error('Use scale=0.25 through 2');
  const sheet = plates[name];
  const width = Math.round(sheet.width*scale), height = Math.round(sheet.height*scale);
  parent.style.gridTemplateColumns = 'repeat('+sheet.columns+', '+width+'px)';
  const {scene,renderer,key,floor,sky,rim} = studio(width,height);
  // A neutral contact gauge for the cedar rail at the Well House.
  const rail = new T.Mesh(new T.BoxGeometry(1.8,.133,.163),
    new T.MeshStandardMaterial({ color:0x745136, roughness:.77 }));
  rail.position.set(0,.999-.133/2,.35);
  rail.castShadow = rail.receiveShadow = true;
  scene.add(rail);
  const cord = new T.Mesh(new T.CylinderGeometry(1,1,1,12),
    new T.MeshStandardMaterial({ color:0xbb8a5e, roughness:.88 }));
  cord.castShadow = true;
  scene.add(cord);
  const loader = new GLTFLoader(), cache = new Map();
  const meta = (await (await fetch('/assets/characters/manifest.json')).json()).assets;
  async function asset(id) {
    if (!cache.has(id)) {
      const model = await loader.loadAsync('/assets/characters/'+meta[id].file);
      model.descriptor = meta[id];
      model.scene.traverse(obj => {
        if (!obj.isMesh) return;
        obj.frustumCulled = false;
        obj.castShadow = true;
        obj.receiveShadow = true;
      });
      cache.set(id,model);
    }
    return cache.get(id);
  }
  for (const view of sheet.shots) {
    const {id,prop,yaw=0,pitch=0,roll=0,dy=0,focus,first} = view;
    const {scene:actor,animations} = await asset(id);
    const wearer = {id, actor:meta[id], object:actor, library:{loaded:cache}};
    const character = meta[id].kind==='actor';
    const heightM = meta[id].height ?? 1.;
    const clip = view.clip ?? (character?'idle':null);
    const mixer = new T.AnimationMixer(actor);
    const motion = meta[id].clips?.[clip];
    const seconds = view.time ?? (view.phase!==undefined ? view.phase*motion.seconds :
      motion?.hold ?? motion?.contact ?? motion?.release ?? .13);
    if (clip) {
      const track = T.AnimationClip.findByName(animations,clip);
      const act = mixer.clipAction(track).setLoop(T.LoopOnce,1);
      act.clampWhenFinished = true;
      act.play();
      mixer.setTime(seconds);
    }
    if (view.equipment) {
      const expected = loadout(id,view.equipment);
      for (const part of expected) await asset(part);
      const attached = equip(wearer,view.equipment);
      if (attached.join()!==expected.join()) throw Error('Missing equipment for '+id);
    }
    actor.traverse(obj => {
      if (obj.isMesh) obj.visible = !first || obj.userData.view==='arms';
    });
    const item = prop ? (await asset(prop)).scene : null;
    if (item) actor.getObjectByName(motion?.socket ?? 'grip_r').add(item);
    if (prop==='coin_bowl') toss(item,motion,seconds);
    scene.add(actor);
    let receiver;
    if (view.receiver) {
      const {id,clip,spacing,time=0} = view.receiver;
      const target = await asset(id);
      const stock = view.receiver.prop ? (await asset(view.receiver.prop)).scene : null;
      const prop = stock && stock===item ? stock.clone(true) : stock;
      if (prop) target.scene.getObjectByName(meta[id].clips[clip].socket ?? 'grip_r').add(prop);
      if (view.receiver.prop==='coin_bowl') toss(prop,meta[id].clips[clip],time);
      if (view.receiver.source) {
        target.scene.position.fromArray(motion.source.position);
        target.scene.quaternion.fromArray(motion.source.rotation);
      } else {
        target.scene.position.z = spacing;
        target.scene.rotation.y = Math.PI;
        if (first && motion.eye) {
          const eye = motion.eye;
          const turn = new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),eye.pitch);
          target.scene.position.sub(new T.Vector3(eye.lateral,eye.height,-eye.back));
          target.scene.position.applyQuaternion(turn);
          target.scene.quaternion.premultiply(turn);
        }
      }
      const animator = new T.AnimationMixer(target.scene);
      animator.clipAction(T.AnimationClip.findByName(target.animations,clip)).play();
      animator.setTime(time);
      scene.add(target.scene);
      receiver = () => {
        if (view.receiver.prop==='coin_bowl') toss(prop,null,0);
        prop?.removeFromParent();
        animator.stopAllAction();
        animator.uncacheRoot(target.scene);
        target.scene.removeFromParent();
        target.scene.position.set(0,0,0);
        target.scene.quaternion.identity();
      };
    }
    rail.visible = Boolean(view.rail);
    actor.rotation.z = T.MathUtils.degToRad(roll);
    actor.updateMatrixWorld(true);
    if (prop==='decoy' && seconds>motion.release) {
      if (first) item.removeFromParent();
      else {
        const dt = seconds-motion.release;
        const {position,rotation,velocity} = motion.launch;
        scene.add(item);
        item.position.fromArray(position).addScaledVector(new T.Vector3(...velocity),dt);
        item.position.y -= .5*9.81*dt*dt;
        item.quaternion.fromArray(rotation);
      }
    }
    const removeBasket = view.basket ? await dressBasket(scene,wearer,asset,view,motion,seconds) : null;
    cord.visible = !!(motion?.line && item && seconds<=(motion.release ?? Infinity));
    if (cord.visible) {
      const {start,end,radius} = motion.line;
      const a = actor.getObjectByName(start).getWorldPosition(new T.Vector3());
      const b = item.getObjectByName(end).getWorldPosition(new T.Vector3());
      cord.position.lerpVectors(a,b,.5);
      cord.scale.set(radius,a.distanceTo(b),radius);
      cord.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),b.sub(a).normalize());
    }
    const size = view.size ?? heightM*1.127;
    const center = focus ? actor.getObjectByName(focus).getWorldPosition(new T.Vector3())
                         : new T.Vector3(...(view.center ?? (first ? [0,0,.5] : [0,heightM*.514,0])));
    center.y += dy;
    const fov = view.distance ? T.MathUtils.radToDeg(2*Math.atan(.5*size/view.distance)) : 26;
    const camera = new T.PerspectiveCamera(first ? 67 : fov, width/height, first ? .022 : .005, 20);
    const dist = .5*size / Math.tan(camera.fov * Math.PI/360);
    if (first) {
      camera.position.set(0,0,0);
      camera.lookAt(camera.position.clone().add(new T.Vector3(0,0,1)));
    } else {
      camera.position.setFromSphericalCoords(dist,T.MathUtils.degToRad(90-pitch),T.MathUtils.degToRad(yaw));
      camera.position.add(center);
      camera.lookAt(center);
    }
    floor.visible = (character && size>1.68 && !motion?.line) ||
      ['loaf','figs'].includes(id) || (id==='coin_bowl' && !roll);
    const coverage = Math.max(.15,Math.min(2.25,size*.86));
    if (view.light) {
      const lamp = view.light==='lamp', back = view.light==='rim';
      key.position.copy(center).add(lamp ? new T.Vector3(-2.5,-.9,3.4) : new T.Vector3(-3,5,4.5));
      key.color.setHex(lamp ? 0xff994b : 0xffefd7);
      key.intensity = lamp ? .92 : back ? .37 : 2.15;
      sky.intensity = lamp ? .079 : .85;
      rim.intensity = lamp ? .23 : back ? 4.72 : 2.93;
      scene.environmentIntensity = lamp ? .033 : .34;
    }
    key.target.position.copy(center);
    Object.assign(key.shadow.camera,{left:-coverage,right:coverage,bottom:-coverage,top:coverage});
    key.shadow.camera.updateProjectionMatrix();
    key.shadow.normalBias = Math.min(.0015,size*.001);
    // A full-body bias offsets a die's contact shadow by several millimetres.
    key.shadow.bias = -Math.min(.00016,size*.000065);
    renderer.render(scene,camera);
    if (!renderer.info.render.triangles) throw new Error('No geometry rendered for '+id);
    const panel = document.createElement('figure');
    const image = document.createElement('canvas');
    image.width = width;
    image.height = height;
    image.getContext('2d').drawImage(renderer.domElement,0,0);
    const label = document.createElement('figcaption');
    label.textContent = [id,view.light,view.equipment?.armor,view.equipment?.accessory,...(meta[id].fitted ?? []),prop,
      clip,clip ? seconds.toFixed(3)+'s' : null].filter(Boolean).join('   ·   ');
    panel.append(image,label);
    parent.append(panel);
    removeBasket?.();
    receiver?.();
    if (prop==='coin_bowl') toss(item,null,0);
    if (item) {
      item.removeFromParent();
      if (prop==='decoy') {
        item.position.set(0,0,0);
        item.quaternion.identity();
      }
    }
    if (view.equipment) equip(wearer,{});
    actor.removeFromParent();
    mixer.stopAllAction();
    mixer.uncacheRoot(actor);
  }
  rail.geometry.dispose();
  rail.material.dispose();
  cord.geometry.dispose();
  cord.material.dispose();
  renderer.dispose();
}
