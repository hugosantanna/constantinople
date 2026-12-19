#pragma once

#include "CoreMinimal.h"

class APassers;
struct FArrivalClerk;

// A guest of the crowd renderer. No entry is inserted in the city's
// timetable, so a second passage on the same day can start identically.
struct FArrivalScribe
{
    bool Begin(APassers& Cast);
    void Tick(float Dt,const FVector& Eye,bool Speaking,bool Visible);
    void Release();
    bool Ready() const;
    bool Inspect(const FVector& Eye,bool Visible,FString& Notes) const;

private:
    TSharedPtr<FArrivalClerk> Clerk;
};
