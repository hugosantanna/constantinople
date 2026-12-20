#include "StreetKit.h"
#include "Passers.h"
#include "Components/PoseableMeshComponent.h"
#include "ProceduralMeshComponent.h"

void FStreetKit::Fit(APassers& Cast,UPoseableMeshComponent& Body,const TMap<FName,FName>& Gear,float Arm)
{
    // Reuse the same mesh IDs, bone frames and materials as the fitting room.
    // There is no second animated body and no access to the purse or save.
    if(Figure.Body.Get()!=&Body)
    {
        if(auto* Old=Figure.Body.Get())Figure.Mantle.Restore(*Old);
        Figure.Mantle=FYardMantle{};
        Figure.Body=&Body;
    }
    if(!Outfit.Gear.OrderIndependentCompareEqual(Gear))Outfit.Gear=Gear;
    // A close wall can push the lens through a bow tip. Keep the rest of
    // the clothing visible and leave a little room before showing the pack again.
    Figure.TightCamera=Arm<(Figure.TightCamera?113.f:98.f);
    FYardArms::Dress(Cast,Figure,Outfit,true);
    Fitted=true;
}

void FStreetKit::Hide()
{
    if(!Fitted)return;
    for(auto& Pair:Figure.Pieces)if(auto* Mesh=Pair.Value.Mesh.Get())Mesh->SetVisibility(false);
    Fitted=false;
}

void FStreetKit::Release()
{
    if(auto* Body=Figure.Body.Get())Figure.Mantle.Restore(*Body);
    for(auto& Pair:Figure.Pieces)if(auto* Mesh=Pair.Value.Mesh.Get())Mesh->DestroyComponent();
    Figure.Pieces.Reset();
    Figure.Body.Reset();
    Fitted=false;
}

int32 FStreetKit::Visible()const
{
    int32 Count=0;
    for(const auto& Pair:Figure.Pieces)
        if(const auto* Mesh=Pair.Value.Mesh.Get();Mesh&&Mesh->IsVisible())++Count;
    return Count;
}

int32 APassers::StreetPieces()const
{
    return StreetKit?StreetKit->Visible():0;
}
