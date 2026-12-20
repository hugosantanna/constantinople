#pragma once

#include "CoreMinimal.h"
#include "SkyOrbit.h"

class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class UMaterialInstanceDynamic;
class USkyLightComponent;
class UStaticMeshComponent;

// No per-frame searches or manual scene captures. The imported dome owns
// its material and lunar light. Unreal retains the sky and cloud capture.
struct FLivingSky
{
    TWeakObjectPtr<UStaticMeshComponent> Dome;
    TWeakObjectPtr<UMaterialInstanceDynamic> Material;
    TWeakObjectPtr<UDirectionalLightComponent> Solar,Lunar;
    TWeakObjectPtr<USkyLightComponent> Fill;
    TWeakObjectPtr<UExponentialHeightFogComponent> Mist;
    RegiaSky::FFrame Frame;
    double Pending=0.,LastWickUpdate=-1.;
    int32 SpeedIndex=0,Checks=0,Shots=0;
    bool bActive=false;
    FString Log;

    int32 Speed()const{return RegiaSky::Rates[SpeedIndex];}
    bool Ready()const;
    bool Open(UWorld* World);
    void Show(bool Visible);
    FString Caption(bool Portuguese,bool Hold)const;
};
