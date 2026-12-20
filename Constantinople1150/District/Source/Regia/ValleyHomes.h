#pragma once

#include "CoreMinimal.h"

class APassers;
struct FValleyStreet;

// The inhabitants of this small fictional lane have their own routes and
// hinged leaves. Never append to the district timetable or replace a walker.
struct FValleyHomes
{
    bool Begin(APassers& Cast,const FVector& Centre);
    void Tick(float Dt,float Dusk);
    void Release();
    bool Ready()const;
    bool Shut()const;
    int32 Outside()const;
    int32 Doors()const;
    float DoorAngle(int32 Index)const; // Absolute degrees from closed, -1 if absent.
    // Pass the final token choice as Ending. Only speaking advances a reply.
    bool Neighbour(const FVector& Feet,const FVector& Heading,bool PT,bool Speak,int32 Ending,
                   FString& Label,FString& Reply);
    static bool Verify(FString& Report);

private:
    TSharedPtr<FValleyStreet> Street;
};
