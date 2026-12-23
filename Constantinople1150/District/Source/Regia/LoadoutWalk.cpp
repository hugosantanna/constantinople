#include "LoadoutWalk.h"
#include "DistrictMode.h"
#include "Yard.h"
#include "YardMenu.h"
#include "InterfaceStyle.h"
#include "YardStudio.h"
#include "IronStudio.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"

// Read the real selection and the previous paint's enabled controls. The walk
// drives the player controller only, including purchases, previews and refunds.
struct FLoadoutProbe
{
    static void Visit(ADistrictMode& Mode,APlayerController& PC)
    {
        const int32 F=Mode.FilmFrame;
        if(F<0)return;
        auto& Notes=Mode.FilmNotes;
        const auto* G=Mode.Yard.Get();
        auto* M=G?G->Menu.Get():nullptr;
        const bool Iron=RegiaInterface::IronPolishActive();
        const int32 ExitFrame=Iron?742:738;
        if(!Mode.bFilm||Mode.FilmLength!=LoadoutWalk::Frames||(F<ExitFrame&&Mode.SessionOutfit)||
            (G&&(G->SaveEnabled||G->Playback)))
        {
            if(!Notes.Contains(TEXT("FAILED loadout setup")))
                Notes+=TEXT("FAILED loadout setup requires fresh unsaved interactive training\n");
            return;
        }

        auto Key=[&](int32 At,const FKey& Which,int32 Hold=1)
        {
            if(F==At||F==At+Hold)
                PC.InputKey(FInputKeyEventArgs::CreateSimulated(Which,F==At?IE_Pressed:IE_Released,F==At?1.f:0.f));
        };
        auto Taps=[&](int32 At,const FKey& Which,int32 Count)
        {
            for(int32 I=0;I<Count;++I)Key(At+I*3,Which);
        };
        auto Merchant=[&](int32 At)
        {
            // From the first item go to All, across to Seals, then up.
            // Right from Owned can land in the filters on a wide screen.
            Key(At,EKeys::Left);Taps(At+3,EKeys::Right,4);
            Key(At+15,EKeys::Up);Key(At+18,EKeys::Enter);
        };
        auto Flight=[&](int32 At)
        {
            Key(At,EKeys::Down);
            // The two children of Light step are equidistant. On some
            // aspect ratios rounding selects Second wind, one node right.
            if((F==At+4&&M&&M->Selected=="breath")||(F==At+5&&PC.IsInputKeyDown(EKeys::Left)))
                Key(At+4,EKeys::Left);
        };

        const bool Grid=RegiaInterface::IronActive();
        const auto Point=[&](int32 At,FName Op,FName Id=NAME_None,float Across=.5f)
        {
            if(!M||F!=At)return;
            const auto* H=M->Hits.FindByPredicate([&](const FYardMenu::FHit& Hit)
            {
                return Hit.Target.Op==Op&&Hit.Target.Id==Id;
            });
            if(!H){Notes+=FString::Printf(TEXT("FAILED loadout missing %s at %d\n"),*Op.ToString(),F);return;}
            M->WalkPointer=FVector2D(M->OffsetX+(H->X+H->W*Across)*M->Scale,
                M->OffsetY+(H->Y+H->H*.5f)*M->Scale);
        };
        const bool Fitting=RegiaInterface::WardrobeActive();
        Key(8,EKeys::B);Key(16,EKeys::One);
        if(Fitting)
        {
            Key(26,EKeys::Q);Key(48,EKeys::Right);Key(66,EKeys::E);
            // Double-click Sell at a fixed point. Confirmation has a
            // different hit area, so this must cancel, even on a small screen.
            if(F==87&&M)
            {
                const auto* H=M->Hits.FindByPredicate([](const FYardMenu::FHit& Hit){return Hit.Target.Op=="sell";});
                if(H)M->WalkPointer={M->OffsetX+(H->X+H->W*.5f)*M->Scale,M->OffsetY+(H->Y+H->H*.5f)*M->Scale};
            }
            Key(88,EKeys::LeftMouseButton);Key(92,EKeys::LeftMouseButton);
            if(F==90)Notes+=M&&M->Confirm.Op=="sell"&&M->Confirm.Id=="lamellar"?
                TEXT("PASS pointer sale prompt\n"):TEXT("FAILED pointer sale prompt\n");
            if(F==95&&M)M->WalkPointer={-1.,-1.};
            Key(100,EKeys::Delete);Key(124,EKeys::Escape);
            Key(135,EKeys::One);Key(139,EKeys::Q);Key(172,EKeys::Q);
            Key(196,EKeys::One);Taps(200,EKeys::Down,3);Taps(235,EKeys::Down,3);
            Key(268,EKeys::One);Taps(272,EKeys::Down,2);
        }
        else
        {
            if(Iron)Key(44,EKeys::Q);
            else Merchant(26);
            Key(48,Grid?EKeys::Right:EKeys::Down);
            if(Iron)
            {
                Key(52,EKeys::SpaceBar);Key(57,EKeys::SpaceBar);
                // Right half of Buy becomes Sell. A repeated click there must
                // leave the purchase alone. Hover another cell without selecting.
                Point(65,"action",NAME_None,.75f);
                Key(66,EKeys::LeftMouseButton);Key(70,EKeys::LeftMouseButton);
                Point(76,"compare","preview");Key(76,EKeys::LeftMouseButton);
                Point(80,"compare","worn");Key(80,EKeys::LeftMouseButton);
                if(F==82&&M&&M->Entries.IsValidIndex(M->First))Point(82,"pick",M->Entries[M->First]);
                if(F==86&&M)M->WalkPointer=FVector2D(-1.,-1.);
                Key(107,EKeys::Gamepad_FaceButton_Left);
                Key(112,EKeys::E);
                Key(122,EKeys::Gamepad_DPad_Left);
                Key(193,EKeys::Gamepad_LeftTrigger);
            }
            else Key(66,EKeys::E);
            if(Grid){Key(88,EKeys::V);Taps(91,EKeys::Right,3);}
            else Taps(88,EKeys::Right,4);
            Key(100,EKeys::Enter);Key(124,EKeys::Escape);
            Key(135,EKeys::One);Merchant(139);
            Key(172,EKeys::Left);Key(175,EKeys::Right);Key(178,EKeys::Enter);

            Key(196,EKeys::One);Key(200,EKeys::Left);Taps(203,EKeys::Right,3);
            Key(212,EKeys::Enter);
            if(Grid){Taps(216,EKeys::Down,3);Key(231,EKeys::End);}
            else Taps(216,EKeys::Down,12);
            Key(268,EKeys::One);Key(272,Grid?EKeys::V:EKeys::Right);Taps(275,EKeys::Up,2);
            Key(281,EKeys::Enter);
        }
        Key(286,EKeys::E);Key(304,EKeys::E);
        Key(308,EKeys::One);
        if(Fitting)Taps(312,EKeys::PageDown,2);
        else if(Grid){Key(312,EKeys::Down);Taps(315,EKeys::Right,2);}
        else Taps(312,EKeys::Down,6);
        Key(331,EKeys::R);
        Key(335,EKeys::D,6);Key(364,EKeys::Escape);Key(368,EKeys::A,6);
        Key(377,Grid?EKeys::Left:EKeys::Up);Key(381,EKeys::E);
        if(Fitting){Key(385,EKeys::Down);Key(420,EKeys::V);}
        else {Key(385,Grid?EKeys::V:EKeys::Right);Key(388,EKeys::Right);Key(392,EKeys::Enter);}
        Key(410,EKeys::E);
        if(Iron)
        {
            Key(416,EKeys::Gamepad_FaceButton_Bottom);
            Key(423,EKeys::Gamepad_FaceButton_Left);
            Key(430,EKeys::E);
            Key(438,EKeys::Four);Key(444,EKeys::E);
        }
        else {Key(416,EKeys::Four);Key(424,EKeys::E);}

        Key(460,EKeys::Two);Key(464,EKeys::Up);
        Key(484,EKeys::Three);Key(488,EKeys::Right);Flight(492);
        // The live rectangles from the previous paint include both lines
        // of a long label. Click on that second line without moving the
        // workstation pointer. Inspect, then leave fletch selected as before.
        if(RegiaInterface::FolioActive()&&M&&F>=500&&F<=519)
        {
            const auto PointAt=[&](int32 At,FName Id)
            {
                if(F==At-1)
                {
                    const auto* R=M->Hits.FindByPredicate([&](const FYardMenu::FHit& Hit)
                    {
                        return Hit.Target.Op=="pick"&&Hit.Target.Id==Id;
                    });
                    if(R)M->WalkPointer=FVector2D(M->OffsetX+(R->X+R->W*.5f)*M->Scale,
                        M->OffsetY+(R->Y+R->H-8.f)*M->Scale);
                }
                Key(At,EKeys::LeftMouseButton);
                if(F==At+2)
                {
                    const auto Over=M->Hover();
                    const bool Good=!M->Keyboard&&Over.Op=="pick"&&Over.Id==Id&&M->Selected==Id&&
                        G->Profile.Points==2&&M->Focus.Id==Id;
                    Notes+=FString::Printf(TEXT("%s talent label frame=%d id=%s\n"),
                        Good?TEXT("PASS"):TEXT("FAILED"),F,*Id.ToString());
                }
            };
            PointAt(501,"needle");PointAt(506,"shell");PointAt(511,"fletch");
            if(F==519)M->WalkPointer=FVector2D(-1.,-1.);
        }
        Key(520,EKeys::Three);Key(524,EKeys::Right);Key(528,EKeys::E);
        Flight(532);Key(540,EKeys::E);Key(544,EKeys::Right);
        Key(568,EKeys::Down);Taps(572,EKeys::Right,3);
        // The primary link visits a prerequisite. Refund is below it.
        if(Fitting)Key(581,EKeys::Down);
        Key(584,EKeys::Enter);Key(604,EKeys::Escape);
        if(Fitting&&M)
        {
            // First exercise the shortcut twice, then click twice at the
            // original link. Neither should activate the separate refund.
            // Input is consumed after this callback. Observe the prompt
            // on the following rendered tick before sending the second tap.
            Key(552,EKeys::Delete);Key(556,EKeys::Delete);
            if(F==554)Notes+=M->Confirm.Op=="reset"?
                TEXT("PASS talent refund shortcut\n"):TEXT("FAILED talent refund shortcut\n");
            if(F==560)Notes+=M->Confirm.Op.IsNone()?
                TEXT("PASS repeated refund shortcut cancels\n"):TEXT("FAILED repeated refund shortcut cancels\n");
            if(F==605)
            {
                const auto* R=M->Hits.FindByPredicate([](const FYardMenu::FHit& Hit){return Hit.Target.Op=="reset";});
                if(R)M->WalkPointer={M->OffsetX+(R->X+R->W*.5f)*M->Scale,M->OffsetY+(R->Y+R->H*.5f)*M->Scale};
            }
            Key(606,EKeys::LeftMouseButton);Key(610,EKeys::LeftMouseButton);
            if(F==608)Notes+=M->Confirm.Op=="reset"?
                TEXT("PASS pointer refund prompt\n"):TEXT("FAILED pointer refund prompt\n");
            if(F==613)M->WalkPointer={-1.,-1.};
        }

        Key(616,EKeys::Four);Key(624,EKeys::F7);Key(652,EKeys::SpaceBar);
        Key(658,EKeys::Down);Key(662,EKeys::Right);
        if(Grid)
        {
            if(F>=685&&F<=699&&G&&G->Review)
            {
                int32 SX=0,SY=0;
                PC.GetViewportSize(SX,SY);
                const IronStudio::FLayout UI(SX,SY);
                auto& Stage=*G->Review;
                const auto StudioPoint=[&](int32 At,int32 Id)
                {
                    if(F==At)
                    {
                        const auto B=UI.Box(Id);
                        const float X=Id==IronStudio::Timeline?UI.Position(Id,96.f/FYardReview::LastFrame):B.CX();
                        Stage.WalkPointer=FVector2D(X*UI.K,B.CY()*UI.K);
                    }
                    Key(At,EKeys::LeftMouseButton);
                };
                StudioPoint(685,IronStudio::Timeline);StudioPoint(690,IronStudio::Next);StudioPoint(697,IronStudio::Back);
                if(F==694)
                {
                    const bool Good=!Stage.Playing&&Stage.Frame==97&&Stage.Values[FYardReview::Reply]==1;
                    Notes+=Good?TEXT("PASS studio scrub and single step\n"):TEXT("FAILED studio scrub and single step\n");
                }
            }
            // Reopen from Training on a pad and return with B.
            Key(704,EKeys::Gamepad_Special_Right);
            if(F==708)Notes+=G&&G->Review&&G->Review->Test.UsingPad?
                TEXT("PASS studio controller entry\n"):TEXT("FAILED studio controller entry\n");
            Key(712,EKeys::Gamepad_FaceButton_Right);
        }
        else Key(700,EKeys::F7);
        if(Iron)
        {
            Key(721,EKeys::One);
            Point(723,"socket","torso");Key(723,EKeys::LeftMouseButton);
            Point(726,"pick","lamellar");Key(726,EKeys::LeftMouseButton);
            Point(728,"sell","lamellar");Key(728,EKeys::LeftMouseButton);
            // Same screen position. A second click must cancel the sale.
            Key(730,EKeys::LeftMouseButton);
            Point(732,"sell","lamellar");Key(732,EKeys::LeftMouseButton);
            Point(735,"sell","lamellar");Key(735,EKeys::LeftMouseButton);
            // Confirm becomes Unequip mail. Repeat the click in place.
            Key(737,EKeys::LeftMouseButton);
            if(F==741&&M)M->WalkPointer=FVector2D(-1.,-1.);
        }
        Key(ExitFrame,EKeys::B);

        const bool PT=FParse::Param(FCommandLine::Get(),TEXT("YardPT"))||FParse::Param(FCommandLine::Get(),TEXT("PT"));
        if(F==756)
        {
            const bool Street=!G&&!PC.bShowMouseCursor&&!PC.IsInputKeyDown(EKeys::B)&&Mode.bPortuguese==PT;
            Notes+=Street?TEXT("PASS loadout frame=756 return on foot\n"):TEXT("FAILED loadout frame=756 return on foot\n");
        }
        if(F==LoadoutWalk::Frames-2&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS loadout controls\n");
        const bool Extra=Iron&&(F==55||F==78||F==124||F==195||F==428||F==435||F==730||F==734||F==735||F==737||F==740);
        if(F<24||F>=ExitFrame||(F%12&&F!=414&&!Extra))return;
        if(!M||G->Page!="menu"||G->Portuguese!=PT||M->Hits.IsEmpty())
        {
            if(!Notes.Contains(TEXT("FAILED loadout menu")))
                Notes+=FString::Printf(TEXT("FAILED loadout menu frame=%d expected live menu and rendered controls\n"),F);
            return;
        }

        const auto& P=G->Profile;
        const auto& Model=G->Fighters[0];
        const auto* Desk=G->Review.Get();
        const auto* Item=G->Items.Find(M->Selected);
        auto Check=[&](int32 At,bool Good,const TCHAR* Label)
        {
            if(F!=At)return;
            const bool Pass=Good&&!P.Locked&&P.Build=="warden"&&M->Tab==G->Tab;
            Notes+=FString::Printf(TEXT("%s loadout frame=%d %s\n"),Pass?TEXT("PASS"):TEXT("FAILED"),F,Label);
            if(!Pass)Notes+=FString::Printf(TEXT("tab=%s pick=%s focus=%s/%s/%d confirm=%s filter=%s socket=%s ")
                TEXT("market=%d first=%d entries=%d coins=%d points=%d study=%d\n"),
                *M->Tab.ToString(),*M->Selected.ToString(),*M->Focus.Op.ToString(),*M->Focus.Id.ToString(),M->Focus.Index,
                *M->Confirm.Op.ToString(),*M->Filter.ToString(),*M->Socket.ToString(),int32(M->Market),M->First,
                M->Entries.Num(),P.Coins,P.Points,int32(Desk!=nullptr));
        };
        auto Enabled=[&](FName Op,FName Id=NAME_None)
        {
            return M->Hits.ContainsByPredicate([&](const FYardMenu::FHit& H){return H.Target.Op==Op&&H.Target.Id==Id;});
        };
        auto Chosen=[&](FName Tab,FName Id)
        {
            return !Desk&&G->Cursor&&M->Tab==Tab&&M->Selected==Id&&Enabled("pick",Id);
        };
        const bool Warden=P.Gear.FindRef("weapon")=="sword"&&P.Gear.FindRef("shield")=="kite"&&
            P.Gear.FindRef("torso")=="mail"&&P.Gear.FindRef("head")=="helm";
        const bool Bought=P.Coins==52&&P.Owned.Contains("lamellar")&&P.Gear.FindRef("torso")=="mail";
        const bool Prompt=M->Confirm.Op=="sell"&&M->Confirm.Id=="lamellar"&&(Iron?M->ConfirmTime==0:Fitting||M->ConfirmTime>0);
        Check(24,Chosen("gear","sword")&&Warden&&P.Coins==160&&P.Points==2&&!P.Owned.Contains("lamellar"),
            TEXT("fresh Warden with sword and shield"));
        Check(60,Chosen("gear","lamellar")&&M->Market&&Item&&Item->Price==108&&Enabled("action")&&
            Warden&&P.Coins==160&&!P.Owned.Contains("lamellar")&&Model.Gear.FindRef("torso")=="lamellar",
            TEXT("merchant preview before purchase"));
        Check(84,Chosen("gear","lamellar")&&!M->Market&&Bought&&Item&&Item->Price*3/5==64&&
            Enabled("sell","lamellar")&&M->Confirm.Op.IsNone(),TEXT("coat owned with sale available"));
        if(Iron)
        {
            Check(55,Chosen("gear","lamellar")&&M->Market&&M->Restored&&M->Focus.Id=="lamellar"&&
                Warden&&Model.Gear.FindRef("torso")=="mail"&&P.Coins==160,TEXT("space compares equipped mail without buying"));
            Check(78,M->Purchase=="lamellar"&&Bought&&!M->Restored&&M->Selected=="lamellar"&&
                Model.Gear.FindRef("torso")=="lamellar",TEXT("pointer previews coat without losing receipt"));
            Check(84,M->Purchase=="lamellar"&&M->Hover().Op=="pick"&&M->Hover().Id!="lamellar"&&
                M->Restored&&Model.Gear.FindRef("torso")=="mail",TEXT("duplicate buy and hover keep mail and receipt"));
            FYardProfile Shown;
            const bool WornOnly=Prompt&&M->Restored&&!M->Project(*G,Shown)&&!Enabled("compare")&&
                Shown.Gear.FindRef("torso")=="mail"&&Model.Gear.FindRef("torso")=="mail";
            Check(120,!Enabled("action")&&Enabled("cancel")&&M->Focus.Op=="cancel"&&Bought&&WornOnly,
                TEXT("pending sale defaults to cancel and excludes quick equip"));
            // This walk runs before the controller tick. Check after the
            // press and its release have both reached the menu.
            Check(124,Prompt&&Bought&&M->Focus==M->Confirm,TEXT("left explicitly selects sale"));
            Check(195,!M->Market&&M->Filter=="weapon"&&M->Selected=="sword",TEXT("pad leaves empty stock without losing filter"));
            Check(420,M->ReturnShield=="buckler"&&M->Selected=="sword"&&
                !M->Entries.Contains("spear")&&P.Gear.FindRef("weapon")=="spear",TEXT("show compatible weapons only"));
            Check(428,Chosen("gear","buckler")&&M->ReturnShield.IsNone()&&P.Gear.FindRef("weapon")=="sword"&&
                P.Gear.FindRef("shield").IsNone()&&Model.Shield()=="buckler",TEXT("return to shield without auto equip"));
            Check(435,P.Gear.FindRef("shield")=="buckler"&&Model.Shield()=="buckler",TEXT("explicit shield choice"));
            Check(730,WornOnly&&Bought&&M->Hover().Op=="cancel",TEXT("pointer sale waits for confirmation"));
            Check(732,Bought&&M->Confirm.Op.IsNone()&&M->Focus.Op=="pick"&&M->Focus.Id=="lamellar",
                TEXT("second click on sale cancels without refund"));
            Check(734,Prompt&&Bought&&Enabled("sell","lamellar"),TEXT("pointer can request sale again"));
            Check(735,WornOnly&&Bought&&M->Focus.Op=="cancel",TEXT("sale stays on cancel until the explicit click"));
            Check(737,!P.Owned.Contains("lamellar")&&P.Coins==116&&Warden&&M->Confirm.Op.IsNone()&&
                M->Selected=="mail"&&Model.Gear.FindRef("torso")=="mail",
                TEXT("single refund of 64 keeps mail and purse 116"));
            Check(740,Chosen("gear","mail")&&M->Hover().Op=="action"&&P.Coins==116&&Warden&&
                !P.Owned.Contains("lamellar")&&Model.Gear.FindRef("torso")=="mail",
                TEXT("duplicate sale confirmation cannot unequip the mail"));
        }
        if(Fitting)Check(96,Bought&&M->Confirm.Op.IsNone(),TEXT("second click in same place cancels sale"));
        Check(120,Chosen("gear","lamellar")&&Prompt&&Bought,TEXT("first sale press keeps coat"));
        Check(132,Chosen("gear","lamellar")&&M->Confirm.Op.IsNone()&&Bought,TEXT("cancel sale without refund"));
        Check(168,Chosen("gear","ridge")&&M->Market&&Bought&&Item&&Item->Price==62&&!Enabled("action")&&
            !P.Owned.Contains("ridge"),TEXT("unaffordable ridge helm"));
        if(Fitting)
        {
            Check(192,Chosen("gear","sword")&&!M->Market&&M->Socket=="weapon"&&Bought,TEXT("merchant restores last shelf"));
            Check(228,Chosen("gear","mail")&&M->Socket=="torso"&&M->Entries.Contains("lamellar"),TEXT("coat in chest slot"));
            Check(264,Chosen("gear","boots")&&!M->Market&&M->Socket=="feet"&&M->First==0,TEXT("boots in feet slot"));
        }
        else
        {
            Check(192,M->Tab=="gear"&&M->Market&&M->Filter=="weapon"&&M->Entries.IsEmpty()&&
                M->Selected.IsNone()&&M->Focus.Index==1&&M->Focus.Op=="filter"&&Bought,TEXT("empty arms market"));
            Check(264,Chosen("gear","boots")&&!M->Market&&M->Filter=="armor"&&
                M->First==M->LastStart()&&M->Entries.Last()=="boots"&&M->Entries.Contains("lamellar"),TEXT("last owned armour page"));
        }
        Check(300,Chosen("gear","helm")&&M->Socket=="head"&&M->Restored&&P.Gear.FindRef("head").IsNone()&&
            Model.Gear.FindRef("head").IsNone()&&P.Owned.Contains("helm"),TEXT("iron cap off on both model and profile"));
        Check(360,Chosen("gear","bow")&&M->FocusedPiece()&&Model.Weapon()=="bow"&&Model.Shield().IsNone()&&
            Warden&&G->PreviewYaw>0,TEXT("recurve bow close fitting without committing"));
        const bool Blocked=Chosen("gear","buckler")&&M->Socket=="shield"&&Enabled("action")==Fitting&&
            P.Gear.FindRef("weapon")=="spear"&&P.Gear.FindRef("shield").IsNone()&&Model.Shield().IsNone();
        Check(408,Blocked,TEXT("spear blocks the off hand"));
        if(Fitting)
        {
            Check(414,Chosen("gear","sword")&&M->ReturnShield=="buckler"&&!M->Entries.Contains("spear")&&
                P.Gear.FindRef("weapon")=="spear"&&P.Gear.FindRef("shield").IsNone()&&Bought,TEXT("pick a one-handed weapon before shield"));
        }
        else Check(414,Blocked&&Bought&&G->Feedback>0,TEXT("equip shortcut respects blocked hand"));
        const bool Training=Fitting?M->Tab=="train"&&!M->ShowClasses&&M->Selected=="warden"&&Enabled("mode","duel"):
            Chosen("train","warden");
        Check(456,Training&&Warden&&Bought&&P.Points==2,TEXT("restore Warden without losing purchase"));

        const auto* Heal=G->Spells.Find("mend");
        Check(480,Chosen("spells","mend")&&Heal&&Heal->Heal==36&&M->SpellSlot==0&&Enabled("action")&&
            P.Spells.Num()==3&&P.Spells[0]=="ward"&&P.Spells[2]=="mend",TEXT("Mend swap preview"));
        Check(516,Chosen("talents","fletch")&&!Enabled("action")&&Enabled("pick","step")&&P.Points==2&&
            !P.Talents.Contains("step")&&!P.Talents.Contains("fletch"),TEXT("True flight needs Light step"));
        const bool Spent=P.Points==0&&P.Talents.Contains("step")&&P.Talents.Contains("fletch")&&!P.Talents.Contains("breath");
        Check(564,Chosen("talents","breath")&&Spent&&!Enabled("action"),TEXT("no points left for Second wind"));
        const bool SafeReset=Iron?M->ConfirmTime==0&&Enabled("cancel")&&M->Focus.Op=="cancel"&&!Enabled("action"):M->ConfirmTime>0;
        Check(600,Spent&&M->Tab=="talents"&&M->Confirm.Op=="reset"&&SafeReset&&Enabled("reset"),
            TEXT("first reset press keeps both skills"));
        Check(612,Spent&&M->Confirm.Op.IsNone()&&M->Tab=="talents",TEXT("cancel reset keeps both skills"));

        const bool Isolated=Desk&&Desk->Test.TestOnly&&!Desk->Test.SaveEnabled&&Desk->Test.Portuguese==PT&&
            Desk->Frame>0&&M->Tab=="train"&&G->Cursor==Grid&&Warden&&Bought&&Spent;
        Check(648,Isolated&&Desk->Playing&&Desk->Selected==FYardReview::Move&&Desk->Values[FYardReview::Reply]==0,
            TEXT("open study from training"));
        Check(684,Isolated&&!Desk->Playing&&Desk->Selected==FYardReview::Reply&&Desk->Values[FYardReview::Reply]==1,
            TEXT("pause and change response to Block"));
        Check(720,Training&&Warden&&Bought&&Spent,TEXT("return from study with loadout intact"));
    }
};

void LoadoutWalk::Rehearse(ADistrictMode& Mode,AVisitor&,APlayerController& PC)
{
    FLoadoutProbe::Visit(Mode,PC);
}
