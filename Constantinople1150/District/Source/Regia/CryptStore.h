#pragma once
#include "CryptLoot.h"

// Only the persistent expedition profile crosses this boundary. Carried
// loot, training equipment and the archived story have no place in the file.
class IFileHandle;
namespace CryptStore
{
    // Hold an exclusive handle until returning to the OS. A second window
    // cannot make the first expedition's satchel permanently stale.
    TSharedPtr<IFileHandle> Lease();
    enum class ELoad { New, Loaded, Recovered, Failed };

    // New supplies the starting profile. Failed leaves Out untouched.
    ELoad Load(FCryptProfile& Out);

    // Pass a proposed copy of the last loaded profile. Save rejects stale
    // revisions and advances the copy's revision only after publication.
    bool Save(FCryptProfile& Profile);
    bool Verify(FString& Report);
}
