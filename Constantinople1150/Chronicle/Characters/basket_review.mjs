// Review the loaded grip at the same axes and scale as the game. The
// counter's front edge is .35 m forward of the root, its top .72 m high.
import * as T from 'three';

const handoffs = [
  ['carry_pick',.34], ['carry_pick',.65], ['carry_pick',.80],
  ['carry_pick',1.10], ['carry_pick',1.29], ['carry_pick',1.60],
  ['carry_pass',.29], ['carry_pass',.66], ['carry_pass',1.12]
];

export function basketSheets(plate, gear) {
  return {
    carry: plate(3,440,605,['carry','carry_walk','carry_run'].flatMap((clip,i) =>
      [0,.32,.57].map((phase,n) => ({
        id:'player',clip,phase,basket:true,yaw:[-15,-90,-162][n],
        equipment:gear[[0,3,4][i]],center:[-.13,.86,.09],size:1.99
      })))),
    passing_basket: plate(3,521,589,handoffs.map(([clip,time],i) => ({
      id:'player',clip,time,basket:true,counter:clip==='carry_pick',
      yaw:[-81,-77,-38,-73,-63,-27,-60,-90,-25][i],pitch:6,size:1.94,center:[-.12,.87,.32]
    }))),
    basket_view: plate(3,561,325,[
      ['carry_pick',.8], ['carry_pick',1.21], ['carry_pick',1.57],
      ['carry',.53], ['carry_walk',.25], ['carry_run',.21],
      ['carry_pass',.42], ['carry_pass',.77], ['carry_pass',1.12]
    ].map(([clip,time],i) => ({
      id:'player_view',clip,time,first:true,basket:true,equipment:gear[i>=6 ? 4 : 0]
    }))),
    basket_grip: plate(3,513,436,['carry_pick','carry_run','carry_pass'].flatMap((clip,i) =>
      [-55,-135,54].map((yaw,n) => ({
        id:'player',clip,time:[.80,.17,1.10][i],basket:true,equipment:gear[i===2 ? 4 : 0],
        yaw,pitch:[23,8,-32][n],focus:'grip_r',size:.196,distance:.61
      })))),
  };
}

export async function dressBasket(scene, wearer, asset, view, motion, seconds) {
  const { BasketCarry } = await import('../Engine/basket-carry.mjs');
  const bread = (await asset('loaf')).scene;
  let grip = wearer.object.getObjectByName('grip_r');
  if (motion.basket?.takes && seconds < motion.contact && !view.first) {
    grip = new T.Object3D();
    grip.position.fromArray(motion.basket.point);
    const axis = new T.Vector3(...motion.basket.axis).normalize();
    grip.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis);
  }
  const library = {loaded:wearer.library.loaded, copy:() => bread.clone(true)};
  const basket = new BasketCarry(scene,{...wearer,grip,library});
  const giving = view.clip==='carry_pass';
  basket.follow(0,giving ? {loaves:0,seam:0,tucked:true,marked:true}
                          : {loaves:3,seam:2,tucked:false,marked:false},true);
  let counter;
  if (view.counter) {
    counter = new T.Mesh(new T.BoxGeometry(.58,.04,.4),
      new T.MeshStandardMaterial({color:0x845537, roughness:.77}));
    counter.position.set(-.31,.70,.55);
    counter.castShadow = counter.receiveShadow = true;
    scene.add(counter);
  }
  return () => {
    basket.release();
    counter?.removeFromParent();
    counter?.geometry.dispose();
    counter?.material.dispose();
  };
}
