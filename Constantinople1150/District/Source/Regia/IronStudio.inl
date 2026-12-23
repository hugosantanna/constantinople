// Included only from YardStudioDraw.cpp. The stage remains the real combat
// rehearsal. Changes to the selected take immediately replay that same instant.
namespace IronStudio
{
using namespace RegiaYardUI;

struct FDesk
{
    using R=FYardReview;
    const R& Study;
    const FYard& Game;
    const FLayout L;
    const bool PT,Pad;
    FPaint P;
    FDesk(const R& In,AHUD& HUD,UCanvas& C):
        Study(In),Game(In.Test),L(C.SizeX,C.SizeY),PT(Game.Portuguese),Pad(Game.UsingPad),P(HUD,C,L.K,0,0)
    {
        P.UseGuideType(Folio::Polished());
        P.FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    FTint Take(bool Other=false)const{return Study.Second!=Other?Azure:Gold;}
    FTint Face(int32 Id,bool Enabled=true,bool Primary=false)
    {
        const FBox B=L.Box(Id);
        return Folio::Button(P,B.X,B.Y,B.W,B.H,Study.Hover==Id,Enabled,Primary);
    }
    void Key(int32 Id,const TCHAR* Shortcut,const TCHAR* Caption,bool Enabled=true,bool Primary=false)
    {
        const FBox B=L.Box(Id);
        const FTint Dye=Face(Id,Enabled,Primary);
        P.Mid(FString(Shortcut)+TEXT("   ")+Caption,B.CX(),B.CY(),19,Dye,B.W-8);
    }

    FString Help()const
    {
        const auto& A=Game.Fighters[0];
        const auto& B=Game.Fighters[1];
        const auto& S=A.Stats;
        const auto& Weapon=Game.Items.FindChecked(A.Weapon());
        switch(Study.Selected)
        {
        case R::Move:
            if(Study.Values[R::Move]==4)
                return T(TEXT("Hold guard from frame 36 to 174. Set a heavy response to test the block."),
                         TEXT("Guarda do quadro 36 ao 174. Selecione a resposta pesada para testar o bloqueio."));
            if(Study.Values[R::Move]>=5)
            {
                const auto& Spell=Game.Spells.FindChecked(Study.Base.Spells[int32(Study.Values[R::Move])-5]);
                if(Spell.Heal>0.f)
                    return PT?FString::Printf(TEXT("Custa %.0f de mana. O ensaio começa com vida cheia. A cura exige vida perdida."),Spell.Cost):
                        FString::Printf(TEXT("Costs %.0f mana. The study starts at full health. Healing needs missing health."),Spell.Cost);
                return PT?FString::Printf(TEXT("Conjure em 0,10 s. Custa %.0f de mana. O feitiço exige um alvo válido e mana suficiente."),Spell.Cost):
                    FString::Printf(TEXT("Cast at 0.10 s. Cost %.0f mana. The spell needs an available target and enough mana."),Spell.Cost);
            }
            return T(TEXT("Rehearse one action at 0.10 s. Switch A/B to compare another move at the same frame."),
                     TEXT("Teste uma ação em 0,10 s. Alterne A/B para comparar outro golpe no mesmo quadro."));
        case R::Reply:
            if(Study.Values[R::Reply]==4)
                return T(TEXT("The opponent chooses each move. Rewind to replay the same decisions."),
                         TEXT("O oponente escolhe cada ação. Volte ao início para repetir as decisões."));
            if(Game.Hunting())
                return T(TEXT("Choose the creature’s opening move. The spell rehearsal supplies its initial mana."),
                         TEXT("Escolha a ação inicial da criatura. O ensaio de magia fornece a mana inicial."));
            return T(TEXT("Test a still target, an early or late guard, a heavy attack or the live trainer."),
                     TEXT("Teste um alvo parado, guarda cedo ou tarde, ataque pesado ou treino contra a IA."));
        case R::Distance:
        {
            const float Gap=Game.Hunting()?FMath::Max(Study.Values[R::Distance],YardHunt::Spacing(B.Creature)):Study.Values[R::Distance];
            return PT?FString::Printf(TEXT("Início a %.0f cm. Distância atual %.0f cm. Criaturas maiores exigem mais espaço."),Gap,FVector::Dist2D(A.Feet,B.Feet)):
                FString::Printf(TEXT("Opens at %.0f cm. Current gap %.0f cm. Larger creatures require more space."),Gap,FVector::Dist2D(A.Feet,B.Feet));
        }
        case R::Damage:
            return PT?FString::Printf(TEXT("Dano base %.1f antes da armadura, da guarda e dos bônus. Feitiços usam poder mágico."),S.Damage):
                FString::Printf(TEXT("Base weapon damage %.1f before armour, guard and attack bonuses. Spells use power."),S.Damage);
        case R::Pierce:
            return PT?FString::Printf(TEXT("Ignora %.0f%% da armadura. Cada passo soma 5 pontos percentuais, até 100%%."),100.f*S.Pierce):
                FString::Printf(TEXT("Ignores %.0f%% of armour. Each step adds 5 percentage points, up to 100%%."),100.f*S.Pierce);
        case R::Rate:
            if(Weapon.Family=="bow")
                return T(TEXT("Bows have fixed release times. Equip a melee weapon to compare swing speed."),
                         TEXT("Arcos têm tempo de disparo fixo. Experimente uma arma corpo a corpo para comparar."));
            return PT?FString::Printf(TEXT("Golpe rápido %.2f s. Golpe pesado %.2f s. A reprodução tem velocidade própria."),1.f/S.Speed,1.46f/S.Speed):
                FString::Printf(TEXT("Light swing %.2f s. Heavy swing %.2f s. Playback speed stays separate."),1.f/S.Speed,1.46f/S.Speed);
        case R::Armor:
            return PT?FString::Printf(TEXT("Armadura do alvo %.0f. Reduz golpes físicos. Feitiços usam a resistência mágica."),B.Stats.Armor):
                FString::Printf(TEXT("Target armour %.0f. Reduces physical hits. Spells check resistance instead."),B.Stats.Armor);
        case R::Effort:
            return PT?FString::Printf(TEXT("Ataque rápido %.1f de vigor. Pesado %.1f. Esquiva e empurrão têm custos próprios."),S.Cost,S.Cost*1.62f):
                FString::Printf(TEXT("Light attack %.1f stamina. Heavy %.1f. Dodge and bash keep their own costs."),S.Cost,S.Cost*1.62f);
        case R::Power:
            return PT?FString::Printf(TEXT("Multiplicador %.2fx. Em Ação, escolha um feitiço de dano ou cura para testar."),S.SpellPower):
                FString::Printf(TEXT("Spell multiplier %.2fx. Select a damage or healing spell under Action to test it."),S.SpellPower);
        case R::Tempo:
            return T(TEXT("Slow down or speed up this replay. One frame always advances 1/120 of a second."),
                     TEXT("Acelere ou desacelere o ensaio. Um quadro sempre equivale a 1/120 de segundo."));
        case R::Angle:
            return T(TEXT("Orbit the fighters. Try a side view at 90° to check the blade’s reach and the guard."),
                     TEXT("Gire ao redor da dupla. Use 90° para ver de lado o alcance da lâmina e a guarda."));
        case R::Height:
            return T(TEXT("Raise the camera to inspect foot placement. Lower it to check grip and contact."),
                     TEXT("Eleve a câmera para ver os pés. Abaixe para conferir a empunhadura e o contato."));
        case R::Lens:
            return T(TEXT("Widen the lens to show depth. The camera moves to keep both fighters in view."),
                     TEXT("Abra a lente para realçar a profundidade. A câmera acompanha os dois lutadores."));
        case R::Fill:
            return T(TEXT("Soft light on the two fighters. The street and the city lights stay unchanged."),
                     TEXT("Luz suave nos dois lutadores. A rua e as luzes da cidade permanecem iguais."));
        default:
            return T(TEXT("Use Contact to freeze a hit. Adjust the flash on blades and spells at that frame."),
                     TEXT("Use Contato para congelar o golpe. Ajuste o brilho das armas e da magia nesse quadro."));
        }
    }

    void Adjust()
    {
        const int32 Id=Study.Selected;
        const auto& S=R::Options[Id];
        const float Y=L.EndRows();
        P.Rect(28,Y+4,354,1,Folio::Ruling);
        for(int32 I=0;I<2;++I)
        {
            const bool Alternate=bool(I)!=Study.Second;
            const float X=31+181*I;
            P.Label(I?TEXT("B"):TEXT("A"),X,Y+24,18,Take(Alternate),21);
            P.Label(Study.Describe(Id,Alternate),X+22,Y+24,19,Alternate?Mist:Ivory,145);
        }
        const bool Wrap=Id<=R::Reply;
        const auto Minus=Face(Less,Wrap||Study.Values[Id]>S.Low);
        const auto Plus=Face(More,Wrap||Study.Values[Id]<S.High);
        for(int32 Side:{Less,More})
        {
            const FBox B=L.Box(Side);
            P.Rect(B.CX()-7,B.CY()-1,14,2,Side==Less?Minus:Plus);
            if(Side==More)P.Rect(B.CX()-1,B.CY()-7,2,14,Plus);
        }
        const FBox B=L.Box(Value);
        const bool Hot=Study.Hover==Value||Study.Drag==Value;
        const auto At=[&](float V){return L.Position(Value,(V-S.Low)/(S.High-S.Low));};
        const float A=At(S.Low),Stop=At(S.High),Pos=At(Study.Values[Id]),Other=At(Study.Compare[Id]);
        P.Rect(B.X,B.Y,B.W,B.H,Hot?Folio::Lapis:Folio::Indigo);
        P.Rect(A,B.CY()-1.5f,Stop-A,3,Fade(Smoke,.48f));
        P.Rect(A,B.CY()-1.5f,Pos-A,3,Take());
        if(Wrap)for(float V=S.Low;V<=S.High;V+=S.Step)P.Rect(At(V)-1,B.CY()-4,2,8,Mist);
        P.Rect(Other-1,B.CY()-13,2,8,Take(true));
        P.Rect(Pos-3,B.CY()-8,6,16,Hot?Light:Take());
        Folio::TextBlock(P,Help(),30,Y+86,350,68,18.5f,Mist);
    }

    void Rail()
    {
        const FBox B=L.Rail();
        Folio::Stone(P,B.X,B.Y,B.W,B.H,.98f);
        P.Rect(B.X,B.Y,B.W,1,Folio::Ruling);
        P.Label(T(TEXT("Combat study"),TEXT("Estudo de combate")),30,46,Folio::Polished()?31.f:34.f,Ivory,241);
        P.Label(Game.Items.FindChecked(Game.Fighters[0].Weapon()).Name(PT),31,87,21,Folio::Foil,351);
        for(int32 Id:{BankA,BankB})
        {
            const auto Cell=L.Box(Id);
            const bool Active=(Id==BankB)==Study.Second;
            const FTint C=Face(Id);
            P.Mid(Id==BankB?TEXT("B"):TEXT("A"),Cell.CX(),Cell.CY(),22,Active?Take():C,36);
            if(Active)P.Rect(Cell.X,Cell.Y+Cell.H-3,Cell.W,3,Take());
        }
        for(int32 Id=0;Id<R::Count;++Id)
        {
            const auto Cell=L.Box(Id);
            if(Id==R::Move||Id==R::Damage||Id==R::Tempo)
            {
                const auto* Section=Id==R::Move?T(TEXT("ENCOUNTER"),TEXT("ENCONTRO")):
                    Id==R::Damage?T(TEXT("COMBAT"),TEXT("COMBATE")):T(TEXT("REPLAY & CAMERA"),TEXT("VÍDEO E CÂMERA"));
                P.Label(Section,33,Cell.Y-13,17.5f,Folio::Foil,311);
            }
            const auto& S=R::Options[Id];
            const bool Active=Id==Study.Selected,Hot=Id==Study.Hover;
            const auto C=Folio::Row(P,Cell.X,Cell.Y,Cell.W,Cell.H,Active,Hot);
            const float Split=Id<=R::Reply?140.f:240.f;
            P.Label(PT?S.PT:S.EN,35,Cell.CY(),19.5f,Active||Hot?C:Mist,Split-42);
            P.End(Study.Describe(Id),369,Cell.CY(),19.5f,Active?Light:C,369-Split);
            if(Study.Values[Id]!=Study.Compare[Id])P.Rect(376,Cell.CY()-4,3,8,Take(true));
        }
        Adjust();
        const bool Disk=!Study.StudyFile.IsEmpty();
        Key(Reset,Pad?TEXT("Y"):TEXT("R"),T(TEXT("Defaults"),TEXT("Padrão")));
        Key(Save,Pad?TEXT("View"):TEXT("S"),T(TEXT("Save"),TEXT("Salvar")),Disk);
        Key(Load,Pad?TEXT("Menu"):TEXT("L"),T(TEXT("Load"),TEXT("Carregar")),Disk);
        P.Mid(Pad?T(TEXT("D-pad   Adjust        X   Switch A/B"),TEXT("Direcional   Ajustar       X   Trocar A/B")):
            T(TEXT("Arrows   Adjust        Tab   Switch A/B"),TEXT("Setas   Ajustar        Tab   Trocar A/B")),
            B.CX(),L.H-38,18,Mist,352);
    }

    void Header()
    {
        const FBox B=L.Header();
        Folio::Stone(P,B.X,B.Y,B.W,B.H,.965f);
        P.Rect(B.X,B.Y+B.H-1,B.W,1,Folio::Ruling);
        const auto& Other=Game.Fighters[1];
        const auto& Player=Game.Fighters[0];
        const auto* Q=YardHunt::Find(Other.Creature);
        const auto* Build=Game.Builds.Find(Other.Build);
        const FString Opponent=Q?Q->Name(PT):Build?Build->Name(PT):FString(T(TEXT("Trainer"),TEXT("Treinador")));
        const float Span=B.W-148;
        const float Name=Span*.37f,Part=(Span-Name)/3;
        const float X=B.X+17;
        P.Label(Opponent,X,B.Y+20,19.5f,Ivory,Name-10);
        P.Label(FString::Printf(TEXT("%.0f / %.0f %s"),Other.HP,Other.Stats.HP,T(TEXT("HP"),TEXT("PV"))),
            X,B.Y+46,19,Mist,Name-10);
        const TCHAR* Labels[]={T(TEXT("Dealt"),TEXT("Dano")),T(TEXT("Stamina"),TEXT("Vigor")),TEXT("Mana")};
        const float Readout[]={Game.Record[0].Damage,Player.Stamina,Player.Mana};
        for(int32 I=0;I<3;++I)
        {
            const float U=X+Name+I*Part;
            P.Rect(U,B.Y+13,1,40,Folio::Ruling);
            P.Mid(Labels[I],U+.5f*Part,B.Y+19,18,Mist,Part-8);
            P.Mid(FString::Printf(TEXT("%.1f"),Readout[I]),U+.5f*Part,B.Y+45,22,Ivory,Part-8);
        }
        Key(Back,Pad?TEXT("B"):TEXT("Esc"),T(TEXT("Back"),TEXT("Voltar")));
    }

    FString LastEvent()const
    {
        if(Study.FlashTime>0)return Study.Message;
        if(Study.Contacts.IsEmpty())return T(TEXT("Simulation   ·   No rewards"),TEXT("Simulação   ·   Sem prêmios"));
        const auto& E=Study.Contacts.Last();
        const auto* Result=E.Kind=="miss"?T(TEXT("Miss"),TEXT("Errou")):
            E.Kind=="block"?T(TEXT("Block"),TEXT("Bloqueio")):
            E.Kind=="parry"?T(TEXT("Parry"),TEXT("Aparo")):
            E.Kind=="break"?T(TEXT("Guard break"),TEXT("Guarda rompida")):
            T(TEXT("Hit"),TEXT("Acerto"));
        FString Caption=FString::Printf(TEXT("F%03d   %s   ·   %s"),E.Frame,
            E.Actor?T(TEXT("Foe"),TEXT("Alvo")):T(TEXT("You"),TEXT("Você")),Result);
        if(E.Damage>0)Caption+=FString::Printf(TEXT("   %.1f"),E.Damage);
        return Caption;
    }

    void Transport()
    {
        const FBox B=L.Transport();
        Folio::Stone(P,B.X,B.Y,B.W,B.H,.985f);
        P.Rect(B.X,B.Y,B.W,1,Folio::Ruling);
        const auto Status=Study.Playing?T(TEXT("Playing"),TEXT("Em curso")):T(TEXT("Paused"),TEXT("Pausado"));
        P.Label(FString(Status)+TEXT("   ")+Study.Describe(R::Tempo),B.X+18,B.Y+23,19,Take(),128);
        P.Label(FString::Printf(TEXT("F%03d  /  %03d      %.3f s"),Study.Frame,R::LastFrame,double(Study.Frame)/120.),
            B.X+162,B.Y+23,20,Ivory,195);
        P.End(LastEvent(),B.X+B.W-18,B.Y+23,19,Study.FlashTime>0?(Study.FileError?Down:Up):Mist,B.W-388);

        const FBox Track=L.Box(Timeline);
        const auto At=[&](int32 Frame){return L.Position(Timeline,float(Frame)/R::LastFrame);};
        const bool Hot=Study.Hover==Timeline||Study.Drag==Timeline;
        const float Y=Track.CY();
        P.Rect(Track.X,Track.Y,Track.W,Track.H,Hot?Folio::Lapis:Folio::Indigo);
        P.Rect(At(0),Y-1,At(R::LastFrame)-At(0),2,Fade(Smoke,.5f));
        P.Rect(At(0),Y-1,At(Study.Frame)-At(0),2,Take());
        for(int32 I=0;I<=R::LastFrame;I+=12)
            P.Rect(At(I)-.5f,Y+2,1,I%60?4:9,Fade(Mist,.75f));
        for(const auto& E:Study.Contacts)
            P.Diamond(At(E.Frame),Y-8,4,E.Kind=="impact"?Rose:Azure);
        P.Rect(At(Study.Frame)-2,Y-5,4,17,Hot?Light:Ivory);

        Key(Beginning,Pad?TEXT("L3"):TEXT("Home"),T(TEXT("Start"),TEXT("Início")));
        Key(Previous,Pad?TEXT("LB"):TEXT(","),TEXT("-1"));
        Key(Play,Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),
            Study.Playing?T(TEXT("Pause"),TEXT("Pausa")):T(TEXT("Resume"),TEXT("Retomar")),true,true);
        Key(Next,Pad?TEXT("RB"):TEXT("."),TEXT("+1"));
        Key(Contact,Pad?TEXT("R3"):TEXT("J"),T(TEXT("Next contact"),TEXT("Próximo contato")));
        const auto* Hint=Pad?T(TEXT("RT   12 frames or 5 steps"),TEXT("RT   12 quadros ou 5 passos")):
            T(TEXT("Shift   12 frames or 5 steps"),TEXT("Shift   12 quadros ou 5 passos"));
        P.Label(Hint,B.X+18,B.Y+142,17.5f,Mist,B.W*.46f);
        P.End(T(TEXT("Save and reset affect only the active take"),TEXT("Salvar e restaurar afetam só o ensaio ativo")),
            B.X+B.W-18,B.Y+142,17.5f,Mist,B.W*.54f-45);
    }
};

static void Draw(const FYardReview& Review,AHUD& HUD,UCanvas& C)
{
    FDesk Desk(Review,HUD,C);
    Desk.Rail();
    Desk.Header();
    Desk.Transport();
    Desk.P.Flush();
}
}
