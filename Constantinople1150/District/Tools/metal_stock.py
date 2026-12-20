"""Explicit campaign-only material inventory for historic metalwork."""
import stonework as sw
import chasing
import vestibule_dies
import civic_dies
from district_surfaces import material

PREFIX='FH_Chased'


def register(world):
    labels=[]
    for key in chasing.ALLOYS:
        labels.append(material(chasing,key,PREFIX+key,1024))
    for key,n in (('Inlay',2048),('Orders',1024)):
        labels.append(material(vestibule_dies,(key,vestibule_dies.stamp()),PREFIX+key,n))
    for key in civic_dies.SIZES:
        name=('FH_' if key in ('Tread','Cypress','WaterOak','GraveWood') else PREFIX)+key
        labels.append(material(civic_dies,(key,civic_dies.stamp()),name,
                               2048 if key=='Tread' else 1024))
    world['materials'].update({label:sw.surfaces[label] for label in labels})
    return labels
