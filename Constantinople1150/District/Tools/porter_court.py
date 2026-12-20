"""Camera and movement checks through the upper palace gate.

Geometry belongs to upper.py. Keep the short round trips independent of
the long walks so a blocked door can be checked before walking the hall.
"""
from json import loads
from palace import COURT, GATE, inspection, stop
from stonework import TESTS


def court_walks():
    x = GATE[0]
    for name, evening in [('GateCrossing', False), ('GateLamps', True)]:
        path = [
            ('Approach', 114.84, COURT, 13, 90),
            ('Bronze', 127.85, GATE[2], 16, 90),
            ('Dome', 138.23, GATE[2], 58, 90),
            ('Lintel', 146.28, GATE[2], 6, 90),
            ('Threshold', 150.19, GATE[2], 2, 90),
            ('Paving', 153.82, COURT, 6, 90),
            ('Watch', 157.68, COURT, 7, 132),
            ('Court', 169.36, COURT, 5, 180),
            ('Return', 164.28, COURT, 17, -90),
            ('Arcade', 157.23, COURT, 22, -105),
            ('Leaves', 151.89, COURT, 3, -90),
            ('Inside', 145.33, GATE[2], 8, -90),
            ('Square', 114.84, COURT, 6, -90)]
        inspection(name, [stop(label, x, y, z, pitch, yaw, 1.23, i == 0, evening)
                          for i, (label, y, z, pitch, yaw) in enumerate(path)])
    # Copy the actual church-to-throne walk including its return. Preserve
    # every leg, camera and wait so both lighting tests observe the same path.
    journey = loads((TESTS/'Enclosure.json').read_text('utf8'))['stops']
    for row in journey:
        row[8] = True
    inspection('EnclosureDusk', journey)
