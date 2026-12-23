#pragma once

// The district belongs to a crossing. A landmark belongs to the player's
// profile. Keep both clocks independent even on a direct arrival at a site.
struct FVisitorTitles
{
    static constexpr float End=2.96f;
    int District=-1,PendingDistrict=-1;
    int Landmark=-1,PendingLandmark=-1;
    float DistrictAge=End,LandmarkAge=End;
    float DistrictStay=0,LandmarkStay=0;
    bool NewDistrict=false,NewLandmark=false;

    static float Ease(float Value)
    {
        return Value<=0?0.f:Value>=1?1.f:Value*Value*(3.f-2.f*Value);
    }
    static float Opacity(float Seconds)
    {
        return Ease(Seconds/.53f)*Ease((End-Seconds)/.85f);
    }
    void Hide()
    {
        DistrictAge=LandmarkAge=End;
        Landmark=PendingLandmark=-1;
        PendingDistrict=District;
        LandmarkStay=DistrictStay=0;
        NewDistrict=NewLandmark=false;
    }
    void Step(int Region,int Site,bool AlreadySeen,float Seconds)
    {
        const float Dt=Seconds>.125f?.125f:Seconds;
        NewDistrict=NewLandmark=false;
        if(DistrictAge<End)DistrictAge+=Dt;
        if(LandmarkAge<End)LandmarkAge+=Dt;
        if(PendingDistrict!=Region){PendingDistrict=Region;DistrictStay=0;}
        if(PendingLandmark!=Site){PendingLandmark=Site;LandmarkStay=0;}

        // A brief boundary wobble must not introduce the same district again.
        if(District!=Region&&(DistrictStay+=Dt)>=.40f)
        {
            District=Region;
            NewDistrict=Region>=0;
            DistrictAge=NewDistrict?0.f:End;
        }
        // Don't restart a fade or play a second strike over the tail of
        // the previous one. A nearby new landmark is eligible as soon as
        // that fade ends, provided the player is still there.
        if(Site>=0&&!AlreadySeen&&(LandmarkStay+=Dt)>=1.f&&LandmarkAge>=End)
        {
            Landmark=Site;
            LandmarkAge=0;
            NewLandmark=true;
        }
    }
};
