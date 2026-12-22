    void IronRack(uint32 NewWeapons)
    {
        const float Start=L.Margin,EdgeX=Start+L.ListW;
        Label(T(TEXT("MANGANA    /    WORKSHOP"),TEXT("MANGANA    /    OFICINA")),Start,54,17,Smoke,L.ListW-4);
        Label(T(TEXT("Home chest"),TEXT("Baú de casa")),Start,90,45,Ivory,L.ListW);
        Rect(Start,118,L.ListW,1,Folio::Ruling);
        int32 Owned=0;
        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)if(Home.Ranks[I])++Owned;
        Label(FString::Printf(TEXT("%s    %d / %d"),T(TEXT("Weapons"),TEXT("Armas")),Owned,FCryptProfile::WeaponCount),
            Start,143,19,Gold,L.ListW*.48f);
        End(Pad?T(TEXT("D-pad   Select"),TEXT("Direcional   Selecionar")):
            T(TEXT("Arrows   /   Wheel"),TEXT("Setas   /   Roda")),EdgeX,143,17.5f,Mist,L.ListW*.49f);

        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
        {
            const auto& B=L.Boxes[I];
            const int32 Level=Home.Ranks[I];
            const auto Rack=CryptLoot::Weapon(I);
            const bool Active=I==Focus,Worn=Home.Equipped==I,Fresh=Level==1&&(NewWeapons&(1u<<I));
            const bool Hot=Hover==I;
            const float MX=B.X+.5f*B.W,MY=B.Y+42;
            const auto Glow=Rack=="froststaff"?Azure:Rack=="emberblade"?Rose:Gold;
            if(Folio::Polished())
                Folio::Well(*this,B.X,B.Y,B.W,B.H,Worn?Mix(Slate,Up,.035f):Slate,Active,Hot);
            else
            {
                const auto Base=Active?Pigment(0x46211e):Hot?Pigment(0x373330):Level?Folio::Lapis:Pigment(0x171719);
                Gradient(B.X,B.Y,B.W,B.H,Base,Pigment(0x0d0d0f));
                Folio::Border(*this,B.X,B.Y,B.W,B.H,Hot?Light:Active?Pigment(0xca6b54):Fade(Smoke,Level?.50f:.27f),Active||Hot?1.9f:1.f);
                if(Active)Rect(B.X+1,B.Y+B.H-4,B.W-2,3,Folio::Wax);
            }
            if(Active||Worn)Disk(MX,MY,49,Fade(Glow,.15f),Fade(Glow,0),28,.82f);
            const float U=Rack=="sword"?MX-10:MX;
            FMark(*this,U,MY,74).Item(Rack);
            if(Rack=="sword")FMark(*this,MX+12,MY+9,46).Item("kite");
            if(!Level)
            {
                if(!Active&&!Hot)Rect(B.X+2,B.Y+2,B.W-4,80,Fade(Ink,.27f));
                Lock(B.X+B.W-16,B.Y+16,Active?Ivory:Mist);
            }
            else
            {
                if(Worn)
                {
                    Disk(B.X+16,B.Y+17,11,Ink,Ink,12);
                    Line(B.X+10,B.Y+16,B.X+15,B.Y+21,Up,2.2f);
                    Line(B.X+15,B.Y+21,B.X+23,B.Y+12,Up,2.2f);
                }
                if(Fresh)End(T(TEXT("New"),TEXT("Nova")),B.X+B.W-6,B.Y+14,16.5f,Up,B.W*.39f);
                else for(int32 N=0;N<FCryptProfile::MaxRank;++N)
                    Rect(B.X+B.W-10-N*7,B.Y+9,4,10,N<Level?Gold:Edge);
            }
            Folio::TextBlock(*this,CryptLoot::Label(I,PT),B.X+4,B.Y+78,B.W-8,34,18.5f,
                Active||Hot?Light:Level?Ivory:Mist,.5f);
        }
        // The absent twelfth cell is a legend, with no button backing.
        const auto& Last=L.Boxes[FCryptProfile::WeaponCount-1];
        const float Centre=Last.X+Last.W*.5f,Y=Last.Y+Last.H+36;
        Mid(T(TEXT("In hand"),TEXT("Em uso")),Centre,Y,16.5f,Up,Last.W-6);
        Folio::TextBlock(*this,CryptLoot::Label(Home.Equipped,PT),Last.X+4,Y+11,Last.W-8,48,19,Ivory,.5f);
    }
