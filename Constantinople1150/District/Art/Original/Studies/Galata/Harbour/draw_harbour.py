"""Run in this directory with: python -B -X utf8 draw_harbour.py"""
from plans import one,two
from market import three
from elevations import elevations
from levels import five
from oblique import six
from details import seven
from register import eight
import sys
steps=[one,two,three,elevations,five,six,seven,eight]
for n in map(int,sys.argv[1:]) if len(sys.argv)>1 else range(1,9):
 steps[n-1]()
