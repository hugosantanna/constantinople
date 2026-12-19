// Inspect silhouettes before the wardrobe merges into a busy street.
export function watcherSheets(plate) {
  const roles = ['watch_gate','watch_lane','watch_port'];
  const study = (views,width=445,height=502) =>
    plate(views.length,width,height,roles.flatMap(id=>views.map(view=>({id,...view}))));
  const contact = (yaw,time,stagger=false) => ({
    clip:stagger?'stagger':'reach',time,yaw,pitch:7,distance:1.3,
    size:.697,center:[-.135,1.234,.673],
    receiver:{id:'player',clip:'brace',spacing:.82}
  });
  return {
    watch: study([{yaw:-23},{yaw:63},{yaw:165}],482,583),
    watch_face: study([-31,0,68].map(yaw=>({
      yaw,time:1.22,focus:'eyes',size:.405,dy:-.023,pitch:6,distance:1.5
    })),478,456),
    watch_gait: study([.05,.25,.57,.81].map(phase=>({clip:'brisk',phase,yaw:-69})),379,459),
    watch_signal: study([.13,.33,.55,.85].map(time=>({clip:'signal',time,yaw:-27,size:2.117,
      center:[0,.986,0]})),384,467),
    watch_cloth: study([
      {clip:'signal',time:.55,yaw:-62,size:.525,center:[-.19,1.31,.078],pitch:-14},
      {clip:'stagger',time:.19,yaw:-22,size:.69,center:[-.12,1.33,.08]},
      {clip:'search',time:.41,yaw:28,size:.59,center:[0,1.026,0]}
    ],462,414),
    watch_search: study([.13,.58,1.36,2.04].map(time=>({clip:'search',time,yaw:-9,size:1.03,
      center:[0,1.307,0]})),412,430),
    watch_reach: study([.183,.316,.42,.644].map(time=>({
      clip:'reach',time,yaw:78,size:1.87,center:[0,.942,.15]
    })),415,457),
    watch_pair: study([-92,-28,97].map(yaw=>({clip:'reach',time:.42,yaw,pitch:10,
      center:[0,1.089,.441],size:1.791,receiver:{id:'player',clip:'brace',spacing:.82}}))),
    watch_contact: study([contact(-74,.36),contact(-97,.42),
                           contact(92,.42),contact(-109,.49)],421,390),
    watch_stagger: study([.0,.157,.363,.691].map(time=>({
      clip:'stagger',time,yaw:-38,size:2.,center:[0,.974,.16]
    })),405,462)
  };
}
