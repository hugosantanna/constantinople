// Build with a host compiler. The binary consumes a batch in centimetres.
// Test the same source used by APassers without launching another game.
#include "../Source/Regia/Wool.h"
#include <cstdio>
#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#endif
int main()
{
    using namespace RegiaCloth;
#if defined(_WIN32)
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    static_assert(sizeof(Point)==12);
    Point targets[Count],body[Anchors],move{},wind{};
    float yaw=0,dt=0,run=0;
    Mantle cloth{};
    while(std::fread(targets,sizeof(targets),1,stdin))
    {
        if(std::fread(body,sizeof(body),1,stdin)!=1||
           std::fread(&move,sizeof(move),1,stdin)!=1||
           std::fread(&yaw,4,1,stdin)!=1||
           std::fread(&dt,4,1,stdin)!=1||
           std::fread(&run,4,1,stdin)!=1||
           std::fread(&wind,sizeof(wind),1,stdin)!=1)return 2;
        cloth.Step(targets,body,move,yaw,dt,run,wind);
        if(std::fwrite(cloth.pos,sizeof(cloth.pos),1,stdout)!=1)return 3;
    }
    return 0;
}
