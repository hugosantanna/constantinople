#include "Yard.h"

void FYard::FillTrees()
{
    auto Study=[this](FName Id,FName Path,int32 Tier,FName Parent,const TCHAR* English,const TCHAR* Local,const TCHAR* EN,const TCHAR* PT)
    {
        auto& T=Talents.Add(Id);
        T.Id=Id;T.School=Path;T.Tier=Tier;T.Parent=Parent;T.Cost=1;
        T.EN=English;T.PT=Local;T.DetailEN=EN;T.DetailPT=PT;
    };
    Study("iron","steel",1,NAME_None,TEXT("Firm grip"),TEXT("Pulso firme"),
          TEXT("+10% melee damage."),TEXT("+10% de dano corpo a corpo."));
    Study("wall","steel",2,"iron",TEXT("Shield wall"),TEXT("Muralha"),
          TEXT("Blocking costs 25% less stamina."),TEXT("Defender custa 25% menos vigor."));
    Study("wedge","steel",2,"iron",TEXT("Wedge"),TEXT("Cunha"),
          TEXT("+15 points of physical penetration."),TEXT("+15 pontos de perfuração física."));
    Study("riposte","steel",3,"wall",TEXT("Riposte"),TEXT("Resposta"),
          TEXT("A parry gives 45% more damage on your next hit for 2 s."),TEXT("Após aparar, seu próximo acerto em 2 s causa +45% de dano."));
    Study("sunder","steel",3,"wedge",TEXT("Split rings"),TEXT("Romper elos"),
          TEXT("Heavy melee hits cut enemy armour by a third for 5 s."),TEXT("Golpes fortes corpo a corpo reduzem a armadura em um terço por 5 s."));
    Study("step","wind",1,NAME_None,TEXT("Light step"),TEXT("Passo leve"),
          TEXT("+9% movement speed and 12 stamina."),TEXT("+9% de velocidade e 12 de vigor."));
    Study("fletch","wind",2,"step",TEXT("True flight"),TEXT("Voo certeiro"),
          TEXT("+16% bow and crossbow damage."),TEXT("+16% de dano de arcos e bestas."));
    Study("breath","wind",2,"step",TEXT("Second wind"),TEXT("Novo fôlego"),
          TEXT("+6 stamina each second while recovering."),TEXT("+6 de vigor por segundo durante a recuperação."));
    Study("needle","wind",3,"fletch",TEXT("Needle eye"),TEXT("Fundo da agulha"),
          TEXT("Charged shots beyond 5 m deal 30% more damage."),TEXT("Tiros carregados a mais de 5 m causam +30% de dano."));
    Study("slip","wind",3,"breath",TEXT("Silk turn"),TEXT("Giro de seda"),
          TEXT("Dodges cost 8 less stamina and evade for 0.08 s longer."),TEXT("Esquivas custam 8 a menos e protegem por mais 0,08 s."));
    Study("ink","veil",1,NAME_None,TEXT("Ink and salt"),TEXT("Tinta e sal"),
          TEXT("+22 maximum mana and +2 mana per second."),TEXT("+22 de mana máxima e +2 de mana por segundo."));
    Study("focus","veil",2,"ink",TEXT("Focus"),TEXT("Foco"),
          TEXT("+18% spell damage and healing."),TEXT("+18% de dano mágico e cura."));
    Study("shell","veil",2,"ink",TEXT("Mirror shell"),TEXT("Concha espelhada"),
          TEXT("+18% elemental resistance and +10 health."),TEXT("+18% de resistência elemental e +10 de vida."));
    Study("echo","veil",3,"focus",TEXT("Afterglow"),TEXT("Resplendor"),
          TEXT("Fire and frost last 2 s longer. Shock consumes more stamina."),TEXT("Fogo e gelo duram mais 2 s. Choques consomem mais vigor."));
    Study("refuge","veil",3,"shell",TEXT("Sanctuary"),TEXT("Refúgio"),
          TEXT("Ward lasts 2 s longer. Mend restores 12 extra health."),TEXT("Égide dura mais 2 s. Cura restaura mais 12 de vida."));

    auto Build=[this](FName Key,const TCHAR* English,const TCHAR* Local,const TCHAR* EN,const TCHAR* PT,
                      const TArray<FName>& Clothes,const TArray<FName>& Arts,const TArray<FName>& StudyPlan)
    {
        auto& B=Builds.Add(Key);
        B.Id=Key;B.EN=English;B.PT=Local;B.DetailEN=EN;B.DetailPT=PT;
        for(const auto& Slot:Slots)B.Gear.Add(Slot.Key,NAME_None);
        for(FName Id:Clothes)B.Gear[Items[Id].Slot]=Id;
        B.Spells=Arts;B.Talents=StudyPlan;
    };
    Build("warden",TEXT("Warden"),TEXT("Guardião"),
          TEXT("Mind the first cut. Punish the second from behind a kite shield."),TEXT("Apare o primeiro corte e responda de trás do escudo."),
          {"sword","kite","helm","mail","wraps","chausses","boots","sun"},
          {"ward","spark","mend"},{"iron","wall","riposte"});
    Build("breaker",TEXT("Breaker"),TEXT("Demolidor"),
          TEXT("Trade speed for reach. Break the guard with both hands."),TEXT("Troque velocidade por alcance. Rompa a guarda com as duas mãos."),
          {"longsword","helm","mail","wraps","hose","boots","wave"},
          {"flame","mend","spark"},{"iron","wedge","sunder"});
    Build("scout",TEXT("Scout"),TEXT("Batedor"),
          TEXT("Open a gap with frost. Draw on the retreat."),TEXT("Abra distância com gelo. Arme o arco ao recuar."),
          {"bow","hood","leather","bracers","hose","boots","wave"},
          {"frost","spark","mend"},{"step","fletch","needle"});
    Build("lancer",TEXT("Lancer"),TEXT("Lanceiro"),
          TEXT("Stay at the end of the spear. Dodge to regain your measure."),TEXT("Use a ponta da lança. Esquive para recuperar distância."),
          {"spear","helm","leather","wraps","chausses","boots","wave"},
          {"spark","ward","frost"},{"step","breath","slip"});
    Build("sage",TEXT("Sage"),TEXT("Sábio"),
          TEXT("Freeze a pursuit, then call thunder. Guard as mana returns."),TEXT("Congele quem o persegue e lance o trovão. Defenda até recuperar mana."),
          {"froststaff","hood","robe","wraps","hose","sandals","owl"},
          {"frost","storm","ward"},{"ink","focus","echo"});
    Build("duelist",TEXT("Duelist"),TEXT("Duelista"),
          TEXT("Parry with the buckler. Leave a brand and step away."),TEXT("Apare com o broquel. Deixe a marca e recue."),
          {"emberblade","hood","linen","wraps","hose","boots","owl","buckler"},
          {"flame","ward","mend"},{"ink","shell","refuge"});

    auto Level=[this](FName Id,const TCHAR* English,const TCHAR* Local,const TCHAR* EN,const TCHAR* PT)
    {
        auto& D=Difficulties.Add(Id);D.Id=Id;D.EN=English;D.PT=Local;D.DetailEN=EN;D.DetailPT=PT;
    };
    Level("easy",TEXT("Apprentice"),TEXT("Aprendiz"),
        TEXT("Longer openings. Leon pulls his blows."),TEXT("Mais aberturas. Leão reduz a força dos golpes."));
    Level("regular",TEXT("Veteran"),TEXT("Veterano"),
        TEXT("Even damage. Watch the trainer’s shoulders."),TEXT("Danos iguais. Observe os ombros do instrutor."));
    Level("expert",TEXT("Master"),TEXT("Mestre"),
        TEXT("Short reactions and precise counters. No extra health."),TEXT("Reflexos rápidos e respostas precisas. Sem vida extra."));
}
