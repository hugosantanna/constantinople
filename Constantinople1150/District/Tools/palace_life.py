"""Incidental work around the Tribunal and Onopous. The appointments are grade E inventions.

Append only to the First Hill visitor roster. Use the established daylight
cutoff, the existing torch holders and the campaign's resident motion clips.
No missions, custom speech channels or changes to the household schedule.
"""
from math import cos, dist, pi, sin
from random import Random

from city_cast import WORK, role
from ensemble import Roster


COURT = 'Tribunal'
PORCH = 'Tribunal portico'
GARDEN = 'Onopous'
PAVING = {COURT: -.34, PORCH: .20, GARDEN: .20}


def add(world, extra, watch):
    """Call just before campaign_people.residents. Return the inspection plan."""
    models = {row['key']: i for i, row in enumerate(world['people'])}
    rng = Random(173156)
    visits, records, lamps = Roster(), [], []

    def post(ward, task, rig, stops, heading=None, *, talk=False, pace=1.,
             day=True, torch=False, margin=.32, delay=0., scale=1.):
        # The visit flags are distinct from the torch index. Keep all rows
        # local until the complete list has been authored successfully.
        if torch:
            assert not day and not talk and len(stops)>1 and rig in ('Clerk','Wayfarer')
            lamps.append(len(extra) + len(records))
        floor = PAVING[ward]
        points = [(x,y,floor,wait) for x,y,wait in stops]
        visits.add(models[rig], points, heading, talk, day, pace, rng.random(),
                   rng.random(), scale, delay, margin)
        if rig=='YardSweep':
            role(visits, WORK)
        records.append(dict(ward=ward, task=task, model=models[rig], rig=rig,
                            points=points, day=day, torch=torch, clearance=margin))

    def stand(ward, task, rig, x, y, yaw, **options):
        post(ward, task, rig, [(x,y,0.)], yaw, **options)

    def delivery(ward, task, rig, path, waits, *, yaw=None, **options):
        # Each stop faces its destination throughout the pause. Retrace the
        # same bends so the final leg never cuts across a fountain or stall.
        a,b = waits
        stops = [(x,y,a if not i else b if i==len(path)-1 else 0.)
                 for i,(x,y) in enumerate(path)]
        assert len(path)>1 and min(dist(p,q) for p,q in zip(path,path[1:]))>.1
        post(ward, task, rig, stops+stops[-2:0:-1], yaw, delay=a, **options)

    # Four staffed desks face the open arcades. The fifth is inside the
    # return from the service door. Customers occupy only one side of a bay.
    stand(COURT,'weigh wool','Steward',-62.5,209.09,90.,pace=.93)
    stand(COURT,'receive accounts','CouncilWriter',-42.5,209.09,90.,talk=True,pace=.91)
    stand(COURT,'check the seals','SealKeeper',-22.5,209.09,90.,pace=.88)
    stand(COURT,'enter a petition','Clerk',-85.18,227.,0.,pace=.96)
    stand(COURT,'dispatch letters','Reader',16.63,230.17,180.,talk=True,pace=.94)
    stand(COURT,'present a claim','SilkPetitioner',-83.20,227.,178.,talk=True,pace=1.04)

    # A paired delivery from the east desk to the ledger. Keep the same
    # travel times but offset the escort well clear of the messenger's
    # shoulder. Separate paths let either give way to the player. Calibrate
    # pace to stride (cm) and clip duration (s) from the resident rigs.
    # Narrow the formation at the tied curtains. Mirroring this stretch
    # keeps the two travel distances equal on the return trip as well.
    gate = [(14.42,230.17),(-2.51,230.88),(-10.38,230.88),(-17.,230.17)]
    letters = gate + [(-24.20,229.42),(-30.77,227.15),(-34.51,222.74),
                      (-37.22,218.36),(-39.47,215.98),(-41.34,215.70),
                      (-42.50,214.60),(-42.50,211.00)]
    escort = [(x-1.14,2.*231.24-y) for x,y in gate]
    escort.extend((x-1.14,y+2.14) for x,y in letters[len(gate):])
    delivery(COURT,'carry the sealed account','CourierClerk',letters,(4.52,8.86),
             pace=114.*1.047/116.76176, yaw=0.)
    delivery(COURT,'escort the courier','PalaceGuard',escort,(4.52,8.86),
             pace=114.*1.15/121.02363, yaw=-30.)

    # Short errands terminate at specific counters or the basin. The
    # pauses keep the desk visitor out of the arcade's main through lane.
    delivery(COURT,'bring wool for weighing','BalePorter',
             [(-83.20,237.),(-76.77,237.),(-69.73,234.85),(-64.80,226.59),
              (-62.50,219.86),(-62.50,211.)],(2.71,10.56),pace=.92,yaw=180.)
    delivery(COURT,'request the seal','Attendant',
             [(-18.62,223.25),(-20.94,221.79),(-22.50,218.07),(-22.50,211.)],
             (8.42,5.58),pace=.975,yaw=5.)
    delivery(COURT,'fill a pitcher','WaterCarrier',
             [(-46.65,227.51),(-46.79,230.41),(-48.25,234.50),
              (-50.63,237.92),(-52.46,244.42),(-52.46,246.13)],
             (3.76,10.11),pace=.876,yaw=-83.)
    stand(COURT,'sweep the west flags','YardSweep',-74.16,243.85,-22.)
    stand(COURT,'compare the cloth','Cloth',-54.21,219.52,153.,talk=True,pace=.86)
    stand(COURT,'hear the price','SilkBuyer',-55.65,220.07,-19.,pace=1.09)

    # The watch stays on after dark. The clerk carries a torch, so there
    # is no second prop in the hand of a guard already holding a spear.
    stand(COURT,'watch the entrance','WatchCaptain',-18.82,234.61,-22.,day=False)
    # Stagger its stops with the water run. Their paths cross in the open.
    delivery(COURT,'light the office steps','Clerk',
             [(-70.64,246.26),(-66.31,242.46),(-57.20,240.12),(-47.73,239.58),
              (-28.26,239.91),(-21.46,238.76),(-19.19,236.38)],
             (4.58,2.32),pace=.849,margin=.54,day=False,torch=True)
    delivery(COURT,'inspect the weighing arcade','GardenGuard',
             [(-73.16,217.62),(-73.52,222.43),(-75.48,229.38),(-75.64,234.77)],
             (6.74,4.36),pace=.889,margin=.53,day=False)

    # Keep the middle of the portico clear at the stair and hall approach.
    delivery(PORCH,'check the lamps','Wayfarer',
             [(-82.26,255.80),(-74.67,255.80),(-46.72,255.80),(-18.90,255.80)],
             (5.34,4.36),pace=.83,margin=.41,day=False,torch=True)
    delivery(PORCH,'bring word to the hall','Courier',
             [(-31.99,270.42),(-31.99,262.51),(-32.47,259.44),(-34.67,258.25),
              (-70.81,258.25)],(2.13,9.78),pace=1.09,margin=.40)
    stand(PORCH,'keep the banquet doors','PalaceGuard',-75.56,258.26,-62.,day=False)
    stand(PORCH,'wait for news','Guest',-72.14,258.37,4.,pace=.89)

    # Separate garden jobs. The watch follows the curved arcade rather
    # than taking a chord through the beds. Six-degree samples keep its
    # centreline within 28 mm of the nominal twenty-metre radius.
    ring = [(-31.-20.*cos(i*pi/30),292.+20.*sin(i*pi/30)) for i in range(31)]
    delivery(GARDEN,'patrol the curved arcade','GardenGuard',
             [(-51.,266.73),*ring,(-11.,267.95)],(3.13,6.92),
             day=False,pace=.926,margin=.53,scale=.973)
    delivery(GARDEN,'water the eastern bed','WaterCarrier',
             [(-36.55,283.65),(-32.63,283.65),(-31.50,284.72),(-31.45,295.97),
              (-30.41,298.29),(-28.91,299.),(-27.65,299.)],
             (7.82,10.38),pace=.94,margin=.38,yaw=180.)
    stand(GARDEN,'tend the west border','Gardener',-34.52,299.,176.,pace=.96)
    stand(GARDEN,'receive a guest','GardenMatron',-25.45,283.4,158.,talk=True,pace=.923)
    stand(GARDEN,'pause beneath the fig','Widow',-26.82,283.92,-22.,pace=1.05)
    delivery(GARDEN,'cross to the west passage','Traveller',
             [(-14.46,273.18),(-28.81,273.06),(-36.42,273.19),(-47.77,273.42)],
             (1.28,7.04),pace=.89,margin=.44)

    assert len(records)==len(visits.visits)==len({r['task'] for r in records})
    extra.extend(visits.visits)
    watch.extend(lamps)
    return dict(day=len(records),night=sum(not r['day'] for r in records),
                walking=sum(len(r['points'])>1 for r in records),torches=len(lamps),
                residents=records)
