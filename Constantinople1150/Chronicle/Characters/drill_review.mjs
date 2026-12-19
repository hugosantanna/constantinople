// Timed pair shots. Both actors and both props come from the library under test.
const trials = ['check','press','touch','drive'];
const gear = {armor:'quilted',accessory:'wraps'};

function pair(take, dt=0, options={}) {
  const {leads='player',first=false,spacing=1.54,late=false,...camera} = options;
  const cover = take==='check' || take==='press';
  const beat = take==='check' || take==='touch' ? .32 : .60;
  const echo = leads==='player'?'leon':'player';
  const strike = {id:leads,clip:'staff_'+take,time:beat+dt,prop:'staff'};
  let response = [cover?'cover':'open',0];
  if (dt>0 && spacing===1.54) response = [cover?'answer':'tagged',dt];
  if (late && cover && dt<0) response = dt<-.12 ? ['open',0] : ['raise',dt+.12];
  const receiver = {id:echo,clip:'staff_'+response[0],time:response[1],prop:'staff'};
  const [primary,other] = first && echo==='player' ? [receiver,strike] : [strike,receiver];
  return {...primary,first,
    ...(primary.id==='player'?{equipment:gear}:{}),
    ...(first?{id:'player_view'}:{}),
    receiver:{...other,spacing},yaw:-70,pitch:12,size:2.44,center:[0,1.02,.78],...camera};
}

export function drillSheets(plate) {
  return {
    drill:plate(3,488,448,trials.flatMap(take =>
      [-.10,0,.105].map(dt => pair(take,dt,{late:true})))),
    drill_contact:plate(3,482,418,trials.flatMap(take =>
      [-105,-47,-154].map(yaw => {
        const sleeve = take==='touch' || take==='drive';
        return pair(take,0,{yaw,pitch:16,size:.383,distance:.75,
          center:sleeve?[-.297,1.35,1.334]:[-.288,1.439,1.089]});
      }))),
    drill_reverse:plate(3,486,418,trials.flatMap(take =>
      [-.03,0,.06].map(dt => pair(take,dt,{leads:'leon',size:.871,late:true,
        center:[-.207,1.255,1.14],pitch:22,yaw:-55})))),
    drill_step:plate(4,443,382,['player','leon'].flatMap(id => [0,.11,.22,.33].map(time => {
      const u = time/.44;
      return {id,clip:'staff_close',time,prop:'staff',center:[0,.792,.238],
        receiver:{id:id==='player'?'leon':'player',clip:'staff_open',prop:'staff',
          spacing:1.94-.4*u*u*(3-2*u)},yaw:-91,pitch:5,size:1.89};
    }))),
    drill_view:plate(3,568,320,trials.flatMap(take =>
      [-.11,0,.118].map(dt => pair(take,dt,{first:true,late:true})))),
    drill_guard:plate(3,568,320,trials.flatMap(take =>
      [-.11,0,.118].map(dt => pair(take,dt,{first:true,leads:'leon',late:true})))),
    drill_miss:plate(3,480,366,['check','press'].flatMap(take =>
      [1.54,1.72,1.93].map(spacing => pair(take,0,{spacing,yaw:80,pitch:15,
        size:1.12,center:[-.23,1.266,1.18]})))),
  };
}
