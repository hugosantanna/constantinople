#pragma once

#include "CoreMinimal.h"

class AActor;
struct FMinimalViewInfo;
struct FYardCollectionStage;

// An isolated turntable for the actual game meshes. Scene components live on
// Owner. Release them when switching back to a fitted or combat view.
struct FYardCollection
{
    static const TArray<FName>& Items();
    static FName Exhibit(FName Id);
    static FQuat Facing(FName Id);

    // Angles are in degrees. Zero yaw shows the decorated side of each
    // piece. Zoom 1 fits the orbit inside the title and footer margins.
    bool Show(AActor& Owner,FName Id,float Yaw=0.f,float Zoom=1.f,
              float Aspect=16.f/9.f,float Tilt=0.f);
    bool Camera(FMinimalViewInfo& Out) const;
    int32 Triangles() const;
    // Local half-dimensions in centimetres, before presentation scaling.
    FVector Extent() const;
    void Release();

private:
    TSharedPtr<FYardCollectionStage> Stage;
};
