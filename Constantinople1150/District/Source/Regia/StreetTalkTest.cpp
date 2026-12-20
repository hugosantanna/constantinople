#include "StreetTalk.h"
#include "YardJournal.h"
#include "Passers.h"
#include "StreetLife.h"

// Explore actual reachable topics from each journal stage. Every edge is
// taken on a copy of the records so a writing test cannot touch a real save.
bool FStreetTalk::Verify(FString& Report)
{
    int32 Exchanges=0,Edges=0,Lines=0;
    auto Fail=[&](const TCHAR* Reason)
    {
        Report+=FString::Printf(TEXT("FAILED street talk %s at exchange %d reply %d\n"),Reason,Exchanges,Edges);
        return false;
    };
    for(FName Speaker:{FName("Anna"),FName("Leontios"),FName("seller"),FName("Kosmas"),FName("Thekla")})
    for(int32 Start=0;Start<=6;++Start)
    for(int32 Variant=0;Variant<(Start==6?18:3);++Variant)
    {
        if(!Knows(Speaker))return Fail(TEXT("missing speaker"));
        FStreetTalk Root;
        Root.Who=Speaker;
        Root.Coins=Variant%3==1?0:2;
        Root.Carrying=Variant%3==2;
        Root.Ending=Start==6?(Variant/3)%3:0;
        FYardJournal Book;
        Book.Stage=Start;
        Book.Path=Start==6?1+Variant/9:0;
        if(Start>1)Book.Witness="Anna";
        if(Start>3)Book.Method="duel";
        if(Start>4)Book.Meeting="Leontios";
        TArray<TPair<FStreetTalk,FYardJournal>> Pending;
        Pending.Emplace(Root,Book);
        TSet<int32> Reached;
        while(!Pending.IsEmpty())
        {
            auto Pair=Pending.Pop(EAllowShrinking::No);
            auto& T=Pair.Key;
            auto& J=Pair.Value;
            const int32 Key=J.Stage*256+int32(T.Topic);
            if(Reached.Contains(Key))continue;
            Reached.Add(Key);
            ++Exchanges;
            T.Compose(J,false);
            const auto Order=T.Replies;
            const FString Line=T.View.Line;
            if(Order.IsEmpty()||Order.Num()>4||!Order.Contains(EReply::Leave))return Fail(TEXT("no safe exit"));
            for(bool PT:{true,false})
            {
                T.Compose(J,PT);
                const auto& V=T.View;
                if(Order!=T.Replies||V.Choices.Num()!=Order.Num()||V.PT!=PT||
                    V.Speaker.IsEmpty()||V.Line.IsEmpty()||V.Line.Len()>190||
                    (PT&&V.Line==Line)||V.ChoiceAt(0.f,0.f,1280,720)!=INDEX_NONE||
                    V.ChoiceAt(2,2,0,0)!=INDEX_NONE)return Fail(TEXT("untranslated or oversized exchange"));
                for(int32 I=0;I<Order.Num();++I)
                {
                    ++Edges;
                    if(Order.Find(Order[I])!=I||V.Choices[I].IsEmpty()||V.Choices[I].Len()>68||
                        V.Choices.Find(V.Choices[I])!=I)return Fail(TEXT("ambiguous choice"));
                    auto Next=T;
                    auto Record=J;
                    const auto Result=Next.Choose(Record,I);
                    const EReply Reply=Order[I];
                    const auto Expected=Reply==EReply::Journal?EResult::Journal:
                        Reply==EReply::Leave?EResult::Leave:Reply==EReply::Bread?EResult::Bread:EResult::Listening;
                    if(Expected!=Result||Record.Path!=J.Path||Record.Confirm||
                        (Reply==EReply::Bread&&(Speaker!="seller"||(!T.Carrying&&T.Coins<1))))
                        return Fail(TEXT("wrong action"));
                    const bool Accept=Reply==EReply::TakeNote,First=Reply==EReply::Thread,Return=Reply==EReply::Seal;
                    const bool Advances=Accept||First||Return;
                    if(Record.Stage!=J.Stage+int32(Advances)||
                       (Advances&&Speaker!="Anna"&&Speaker!="Leontios")||
                       (Accept&&J.Stage!=0)||(First&&(J.Stage!=1||Record.Witness!=Speaker))||
                       (Return&&(J.Stage!=4||Record.Meeting!=Speaker)))return Fail(TEXT("unearned evidence"));
                    if(!PT&&Result==EResult::Listening)Pending.Emplace(MoveTemp(Next),MoveTemp(Record));
                }
            }
        }
        if(Speaker=="Anna"||Speaker=="Leontios")
        {
            if(Start<=1&&!Reached.Contains(2*256+int32(EReply::Thread)))return Fail(TEXT("missing first account"));
            if(Start==4&&!Reached.Contains(5*256+int32(EReply::Seal)))return Fail(TEXT("missing second account"));
        }
    }

    // Exercise both branches of the hit transform without a render device.
    FStreetTalk Sample;
    Sample.Who="Anna";
    FYardJournal FirstVisit;
    for(bool PT:{true,false})
    for(FIntPoint Size:{FIntPoint(1280,720),FIntPoint(900,1050),FIntPoint(2560,1080)})
    {
        Sample.Compose(FirstVisit,PT);
        int32 Mask=0;
        // A single wide and a single narrow column contain all responses.
        for(int32 Y=0;Y<Size.Y;Y+=11)
        {
            const int32 Hit=Sample.View.ChoiceAt(Size.X*.66f,Y,Size.X,Size.Y);
            if(Sample.Replies.IsValidIndex(Hit))Mask|=1<<Hit;
        }
        if(Mask!=(1<<Sample.Replies.Num())-1)return Fail(TEXT("missing clickable response"));
    }

    FRegiaRig Rig;
    for(int32 Job=0;Job<43;++Job)
    {
        FNeighbour N;
        N.Costume=Job;
        Rig.Occupation=EQuayTrade::None;
        if(Job>=20&&Job<29){N.Home.Name=TEXT("Irene");N.Home.Duty=Job-20;N.Home.Seed=Job;}
        if(Job>=29&&Job<33)N.WorkStation=uint8(Job-28);
        if(Job>=33&&Job<36)N.Expression=Job-30;
        if(Job>=36&&Job<40)Rig.Occupation=EQuayTrade(Job-35);
        if(Job==40)N.bTorchBearer=true;
        if(Job==41)N.bSeated=true;
        for(bool PT:{true,false})
        for(bool Night:{false,true})
        for(int32 Stage=0;Stage<=6;++Stage)
        for(int32 Outcome=0;Outcome<(Stage==6?6:1);++Outcome)
        {
            if(StreetLife::Name(N,Rig,PT).IsEmpty())return Fail(TEXT("unnamed neighbour"));
            TSet<FString> Heard;
            for(int32 Turn=0;Turn<4;++Turn)
            {
                const auto Text=StreetLife::Reply(N,Rig,Job,Turn,PT,Night,Stage,Stage==6?1+Outcome/3:0,Outcome%3);
                if(Stage<6&&StreetLife::Reply(N,Rig,Job,Turn,PT,Night,Stage,2,1)!=Text)
                    return Fail(TEXT("premature reference to an ending"));
                if(Text.IsEmpty()||Heard.Contains(Text))return Fail(TEXT("repeated quick reply"));
                Heard.Add(Text);
                ++Lines;
            }
        }
    }
    Report+=FString::Printf(TEXT("PASS street talk exchanges=%d reply checks=%d quick replies=%d\n"),Exchanges,Edges,Lines);
    return true;
}
