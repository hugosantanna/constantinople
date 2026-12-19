// Rehearse the object at tabletop and street scale. Move Leon back by
// the same amount as the live exchange so the shove reaches his chest.
export function bowlSheets(plate) {
  const prop = 'coin_bowl';
  const item = {id:'leon',prop,focus:'item'};
  const actor = {id:'leon',prop,size:1.44,center:[0,1.20,.16]};
  return {
    bowl: plate(3,518,477,[
      {pitch:28,yaw:-21}, {pitch:73,yaw:17}, {pitch:14,yaw:112},
      {pitch:24,yaw:31,roll:180,center:[0,-.041,0]},
      {pitch:25,yaw:-45,center:[-.046,.078,.079],size:.116},
      {pitch:78,yaw:14,center:[.0,.008,0],size:.114},
    ].map(view=>({id:prop,size:.275,center:[0,.041,0],...view}))),
    bowl_toss: plate(4,401,417,[.08,.114,.166,.197,.254,.286,.332,.49].map(time=>({
      ...item,clip:'save_bowl',time,size:.264,pitch:69,yaw:16,dy:.038
    }))),
    bowl_hands: plate(3,515,459,[-29,43,128].flatMap(yaw=>[
      {...item,clip:'hold_bowl',size:.43,pitch:21,yaw},
      {...item,clip:'point_bowl',size:.451,pitch:-22,yaw},
      {...item,clip:'save_bowl',time:.152,size:.58,pitch:17,yaw}
    ])),
    bowl_point: plate(3,496,494,[-32,23,138].flatMap(yaw=>[
      {...actor,clip:'hold_bowl',yaw},
      {...actor,clip:'point_bowl',time:.476,yaw},
      {...actor,clip:'point_bowl',yaw,size:1.59,center:[-.112,1.22,.166]}
    ])),
    save_bowl: plate(4,430,451,[12,-57,103].flatMap(yaw=>
      [.0,.08,.18,.44].map(time=>({...actor,clip:'save_bowl',time,yaw,size:1.83,center:[0,.92,.14]})))),
    bowl_contact: plate(4,441,486,[-111,-42,67].flatMap(yaw=>
      [.0,.056,.133,.32].map(time=>{
        const distance = .53*(1-Math.max(0,1-time/.3)**3);
        return {id:'petros',clip:'shove',time:.34+time,yaw,size:1.72,pitch:9,
          center:[0,1.205,.745+distance*.64],
          receiver:{id:'leon',clip:'save_bowl',prop,time,spacing:.959+distance}};
      })))
  };
}
