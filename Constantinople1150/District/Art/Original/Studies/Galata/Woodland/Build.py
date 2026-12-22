"""Regenerate the five measured vector drawings and the corresponding design schedules."""
import sys
sys.dont_write_bytecode=True
from Tables import tables
from Route import plate1,plate2
from Sections import plate3,plate4
from Village import plate5
from Render import render
from Verify import verify
if __name__=="__main__":
    tables()
    for fn in (plate1,plate2,plate3,plate4,plate5):fn()
    render()
    verify()
