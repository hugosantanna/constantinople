// Both sides sample the same instant relative to the .42 second catch.
// All distances are absolute. The motion itself keeps both roots still.
export function defenceSheets(plate) {
  const actions = ['catch_deflect','catch_absorbed','catch_unbraced'];
  const roles = ['watch_gate','watch_lane','watch_port'];
  function pair(clip, time, id, view) {
    const turned = clip === 'catch_deflect';
    const receiver = {id, spacing:.82, clip:turned?'stagger':'reach',
      time:turned ? time : Math.min(.89999,time+.42)};
    return {id:view.first?'player_view':'player',clip,time,receiver,...view};
  }
  const row = (clip, times, view) => roles.flatMap((id,i) => times.map(time =>
    pair(clip,time,id,{...view,yaw:[78,41,111][i]})));
  const full = {center:[0,.95,.365],size:2.,pitch:5};
  return {
    catch_turn: plate(4,379,453,row(actions[0],[.033,.146,.298,.45],full)),
    catch_block: plate(4,379,453,row(actions[1],[.043,.163,.311,.45],full)),
    catch_drop: plate(4,379,453,row(actions[2],[.05,.217,.41,.705],full)),
    catch_contact: plate(4,409,366,actions.flatMap((clip,i)=>
      [0,.033,.067,.101].map(time=>pair(clip,time,roles[i],{
        yaw:98,pitch:19,size:.61,center:[.126,1.211,.16]
      })))),
    catch_camera: plate(3,562,316,actions.flatMap((clip,i)=>
      [.0167,.142,.37].map(time=>pair(clip,time,roles[i],{
        first:true,size:1.2
      })))),
    catch_wraps: plate(3,457,431,actions.flatMap((clip,i)=>
      [.01,.085,.267].map(time=>pair(clip,time,roles[i],{
        yaw:52,pitch:16,size:1.152,center:[.034,1.203,.274],
        equipment:{armor:'quilted',accessory:'wraps'}
      }))))
  };
}
