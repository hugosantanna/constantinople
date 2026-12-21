"""Surface walk south from Daphne to the imperial harbour."""
import boukoleon_quay
import boukoleon_ships
import boukoleon_front
import boukoleon_supplies
import boukoleon_stair
import east_seabirds
import east_lion
import east_seawall
import east_ropeyard
from marmara_site import station


def build(world):
    with station('ImperialStair') as (p,q):
        boukoleon_stair.stairs(p,q)
        boukoleon_stair.portal(p,q)
    with station('ServiceGate') as (p,q):
        boukoleon_stair.service(p,q)
    return dict(harbour=boukoleon_quay.build(),fleet=boukoleon_ships.build(world),
                supplies=boukoleon_supplies.build(world),front=boukoleon_front.build(),
                gulls=east_seabirds.build(world),lion=east_lion.build(world),
                wall=east_seawall.build(world),repairs=east_ropeyard.build(world))
