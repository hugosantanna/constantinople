#pragma once

// Coordinates from the visitor atlas are already north up, in metres east
// and south of Hagia Sophia. Keep the two land cuts independent. A bookmark,
// a map cursor and a destination have no influence on the visitor's region.
namespace RegiaAtlas
{
struct FRegion
{
    const char* Id;
    const TCHAR* English;
    const TCHAR* Portuguese;
    unsigned int Colour;
    const TCHAR* Name(bool PT) const {return PT?Portuguese:English;}
};
struct FContour
{
    bool Hill;
    int Region,Start,Count,FirstIndex,IndexCount;
};
struct FMetres {double East,South;};

#include "VisitorDistricts.inl"

inline bool Contains(const FContour& Ring,FMetres P)
{
    bool Inside=false;
    FMetres A=Vertices[Ring.Start+Ring.Count-1];
    for(int I=0;I<Ring.Count;++I)
    {
        const FMetres B=Vertices[Ring.Start+I];
        if((A.South>P.South)!=(B.South>P.South) &&
            P.East<A.East+(P.South-A.South)*(B.East-A.East)/(B.South-A.South))
            Inside=!Inside;
        A=B;
    }
    return Inside;
}

inline const FRegion* Locate(FMetres P,bool Hill)
{
    for(const FContour& Ring:Outlines)
        if(Ring.Hill==Hill&&Contains(Ring,P))return &Labels[Ring.Region];

    // The land cut stops short of the timber landing. The outermost stop
    // on the Mangana walk is about 61.4 m offshore. Only extend to nearby decks
    // and water, leaving distant free-flight views without a land label.
    double Best=70.*70.;
    const FRegion* Shore=nullptr;
    for(const FContour& Ring:Outlines)
    {
        if(Ring.Hill!=Hill)continue;
        FMetres A=Vertices[Ring.Start+Ring.Count-1];
        for(int I=0;I<Ring.Count;++I)
        {
            const FMetres B=Vertices[Ring.Start+I];
            const double X=B.East-A.East,Y=B.South-A.South;
            const double U=P.East-A.East,V=P.South-A.South;
            const double Dot=U*X+V*Y,Length=X*X+Y*Y;
            const double T=Dot<=0.?0.:(Dot>=Length?1.:Dot/Length);
            const double DX=U-X*T,DY=V-Y*T;
            const double Gap=DX*DX+DY*DY;
            if(Gap<Best){Best=Gap;Shore=&Labels[Ring.Region];}
            A=B;
        }
    }
    return Shore;
}
}
