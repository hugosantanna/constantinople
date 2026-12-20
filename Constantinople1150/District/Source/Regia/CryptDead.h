#pragma once
#include "YardCreature.h"

// Original fictional burial attendants. The same rig dresses a bystander
// and a fighter. Variant is part of the creature's cache key (0, 1 or 2).
enum class ECryptPart : uint8
{
    Face,Jaw,Body,Belt,Keys,ShroudL,ShroudR,
    HandL,HandR,SleeveL,SleeveR,ForearmL,ForearmR,
    ThighL,ThighR,ShinL,ShinR,ShoeL,ShoeR
};

struct FCryptDead
{
    // CryptMotion.cpp supplies transforms and combat attachment points.
    static void Pose(FYardCreature& C,const FCritterPose& P,int32 Variant);

    // Centimetres, X forward, Y right. Belt, body and split shroud pivot
    // at the pelvis. The belt carries the keys at (10,-13,3). Hip sockets
    // (0,+/-9,0), shoulders (0,+/-19,54), face centre (5,0,72).
    // The jaw hinges about the face origin. Eye midpoint (8.5,0,.75).
    // Limb pieces point down the bone along +Z, X anterior. A 32/28 cm
    // arm ends in a wrist pivot with X dorsal, Z distal and the right
    // thumb toward +Y. Fingertip (-3.3,0,17). Legs 43/42, ankles 8 high.
    static void Build(YardForge::FBench& B,ECryptPart Part,int32 Variant);
};
