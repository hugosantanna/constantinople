// Hold the two tied packets under the same light. Show the empty line
// after the fifth stitch, the closure on the back and the rolled edges.
export function packetSheets(plate) {
  const readers = ['irene','zoe','stranger'];
  const gestures = ['check_letter','pass_letter','drop_decoy'];
  const move = (clip,time) => ({clip,time,prop:clip==='drop_decoy'?'decoy':'letter'});
  return {
    packets: plate(3,585,428,['letter','decoy'].flatMap(id => [
      {}, {pitch:14,yaw:-37}, {pitch:15,yaw:167},
      {size:.041,center:[.009,.008,.003],yaw:-15,pitch:17},
      {size:.074,center:[.002,0,0],pitch:32,yaw:76},
      {size:.077,light:'lamp',yaw:-11,pitch:-4},
    ].map(view=>({id,size:.089,center:[0,0,0],light:'day',...view})))),
    readers: plate(3,536,512,readers.flatMap(id => [
      {distance:1.6,size:.925,center:[0,1.381,.122],yaw:6},
      {size:.249,pitch:14,focus:'item',yaw:-16},
      {size:.329,pitch:19,focus:'item',distance:.323,yaw:149},
    ].map(view=>({id,prop:'letter',clip:'show_letter',rail:id==='zoe',...view})))),
    packet_hands: plate(3,467,435,gestures.flatMap(clip => [
      {yaw:-34,pitch:-5},{yaw:168,pitch:27,distance:.294},{yaw:71,pitch:26},
    ].map(view=>({id:'player',...move(clip),size:.296,focus:'item',...view})))),
    packet_pass: plate(3,522,465,gestures.flatMap(clip => [
      {yaw:-2},{yaw:84},{yaw:153,pitch:13}
    ].map(view=>({id:'player',...move(clip),size:1.28,center:[0,1.217,.191],...view})))),
    packet_view: plate(3,582,328,gestures.flatMap(clip => [
      .19,undefined,.66
    ].map(time=>({id:'player_view',first:true,equipment:{armor:'quilted',accessory:'wraps'},
      ...move(clip,time)})))),
    packet_drop: plate(4,421,399,[.145,.311,.42,.48,.57,.72,.931,1.078].map(time=>({
      id:'player',...move('drop_decoy',time),size:time>.61?3.55:2.11,
      center:[0,1.,time>.61?1.35:.38],yaw:66,pitch:13
    }))),
    packet_pair: plate(3,483,399,['irene','stranger'].flatMap(id=>[
      {yaw:86,size:1.16},{yaw:56,pitch:23,size:.327},{yaw:-126,pitch:18,size:.327}
    ].map(view=>({id:'player',...move('pass_letter'),focus:'item',...view,
      receiver:{id,clip:'show_letter',time:.2,spacing:1.1}}))))
  };
}
