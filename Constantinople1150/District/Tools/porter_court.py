"""A conjectural waiting court on the palace side of the Chalke.

The open doors on the Senate branch expose the back of two adjoining
pavements when combined with the expanded district. Keep this short
terminus in its own stage so the palace continuation can replace it.
The court, rooms and planting are design proposals (evidence E).
"""
from palace import (COURT, GATE, bed, inspection, paired, paved, point_pair,
                    pots, range_house, segment, sitting, stop, tree)


def porter_court():
    x = GATE[0]
    west, east = x-8.45, x+8.45
    p, q = point_pair('GateWaitingCourt', 0, 0, COURT)
    # The existing PalaceAvenue terminates at 154.034. Join its top face
    # exactly and carry the side returns back into the two gate piers.
    paved(p, q, west-.27, east+.27, 154.034, 168.84, inline=False)
    segment(p, q, (west, 168.34), (west, 150.18), h=4.72, finish='OldBrick', doors=(1,))
    segment(p, q, (east, 150.18), (east, 168.34), h=4.13, finish='PaleBrick', doors=(1,))
    segment(p, q, (east, 168.32), (west, 168.32), h=4.31, finish='RedBrick')
    # A shaded arcade faces the gate. The porter door sits one half-bay
    # east of the centre pier. Leave the paving in front of that bay free.
    range_house(p, q, x, 166.68, 180., 15.95, 8.07, 4, 1, 'OldBrick', True,
                z=.006, posts=('Brick1', 'Post1', 'Drum0', 'Post1', 'Brick1'))
    bed(p, q, west+2.07, 157.48, 2.44, 4.12, .006)
    tree(p, 'Orchard', west+2.11, 157.17, .146, 154, 1.062)
    sitting(p, q, west+3.85, 157.88, .008, -90.)
    sitting(p, q, east-1.32, 159.74, .008, 90.)
    pots(p, east-1.46, 157.69, .011, 1, 'Fern', 1.13, 374)
    pots(p, east-1.14, 161.47, .011, 2, 'Bloom', .87, 311)
    paired(p, q)
    court_walks()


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
            ('Tree', 157.68, COURT, 7, 157),
            ('Court', 161.12, COURT, 10, 90),
            ('Return', 160.18, COURT, 17, -90),
            ('Arcade', 157.23, COURT, 22, -105),
            ('Leaves', 151.89, COURT, 3, -90),
            ('Inside', 145.33, GATE[2], 8, -90),
            ('Square', 114.84, COURT, 6, -90)]
        bay = {'Tree', 'Court', 'Return', 'Arcade'}
        inspection(name, [stop(label, x+1.99 if label in bay else x, y, z, pitch,
                               yaw, 1.23, i == 0, evening)
                          for i, (label, y, z, pitch, yaw) in enumerate(path)])
