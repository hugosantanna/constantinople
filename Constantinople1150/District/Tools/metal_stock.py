"""Explicit campaign-only material inventory for historic metalwork."""
import stonework as sw
import chasing
import vestibule_dies
from district_surfaces import material

PREFIX='FH_Chased'


def register(world):
    labels=[]
    for key in ('Plate','Fillet','Niello'):
        labels.append(material(chasing,key,PREFIX+key,1024))
    for key,n in (('Inlay',2048),('Orders',1024)):
        labels.append(material(vestibule_dies,(key,vestibule_dies.stamp()),PREFIX+key,n))
    world['materials'].update({label:sw.surfaces[label] for label in labels})
    return labels
