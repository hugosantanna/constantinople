#include "ChapterStory.h"

namespace ChapterStory
{
namespace
{
struct FWords
{
    const TCHAR* EN;
    const TCHAR* BR;
    FString Read(bool PT)const { return FString(PT?BR:EN); }
};

struct FBeat
{
    FWords Title,Goal,Speaker,Action;
};

constexpr FWords Boy={TEXT("The baker’s boy"),TEXT("O ajudante do padeiro")};
constexpr FBeat Beats[]={
    {
        {TEXT("The Blue Knot"),TEXT("O nó azul")},
        {TEXT("Follow the blue thread and settle the baker’s case."),TEXT("Siga o fio azul e resolva o caso do padeiro.")},
        {TEXT("Quay clerk"),TEXT("Escrivão do cais")},
        {TEXT("Read the note"),TEXT("Ler o bilhete")}
    },{
        {TEXT("The missing cart"),TEXT("A carroça sumida")},
        {TEXT("Cross the city to Saint Thekla’s in the Upper Lykos Valley."),TEXT("Atravesse a cidade até Santa Tecla, no alto vale do Lico.")},
        Boy,
        {TEXT("Hear the boy"),TEXT("Ouvir o ajudante")}
    },{
        {TEXT("Under the floor"),TEXT("Sob o piso")},
        {TEXT("Drive the risen dead out of the nave."),TEXT("Expulse os mortos-vivos da nave da igreja.")},
        Boy,
        {TEXT("Defend the nave"),TEXT("Defender a nave")}
    },{
        {TEXT("The broken seal"),TEXT("O selo partido")},
        {TEXT("Descend into the crypt and examine the broken seal."),TEXT("Desça à cripta e examine o selo partido.")},
        Boy,
        {TEXT("Read the seal"),TEXT("Examinar o selo")}
    },{
        {TEXT("Three cut cords"),TEXT("Três cordões cortados")},
        {TEXT("Clear the aisle between the graves."),TEXT("Derrote os mortos-vivos entre os túmulos.")},
        {TEXT("At the seal"),TEXT("Junto ao selo")},
        {TEXT("Clear the aisle"),TEXT("Abrir caminho")}
    },{
        {TEXT("Wheat among the dead"),TEXT("Trigo entre os mortos")},
        {TEXT("Inspect the stolen vespers bell beside the grain sacks."),TEXT("Examine o sino das vésperas junto aos sacos de trigo.")},
        {TEXT("The torn sack"),TEXT("O saco rasgado")},
        {TEXT("Inspect the bell"),TEXT("Examinar o sino")}
    },{
        {TEXT("The bell keeper"),TEXT("O sineiro")},
        {TEXT("Defeat the bell keeper to end the nightly call in the valley."),TEXT("Derrote o sineiro para pôr fim ao chamado noturno no vale.")},
        {TEXT("The bell keeper"),TEXT("O sineiro")},
        {TEXT("Face the keeper"),TEXT("Enfrentar o sineiro")}
    },{
        {TEXT("A token for wheat"),TEXT("Uma ficha de trigo")},
        {TEXT("Decide what to do with the baker’s token."),TEXT("Decida o que fazer com a ficha do padeiro.")},
        {TEXT("In the keeper’s hand"),TEXT("Na mão do sineiro")},
        {TEXT("Choose"),TEXT("Escolher")}
    },{
        {TEXT("Yesterday’s fare"),TEXT("A passagem de ontem")},
        {TEXT("Chapter complete. Return to the city."),TEXT("Capítulo concluído. Volte à cidade.")},
        Boy,
        {TEXT("Return to the city"),TEXT("Voltar à cidade")}
    }
};
static_assert(UE_ARRAY_COUNT(Beats)==9);

const FBeat& Beat(int32 Step)
{
    return Beats[Step>=0&&Step<int32(UE_ARRAY_COUNT(Beats))?Step:0];
}
}

FString Heading(bool PT)
{
    return PT?TEXT("I · O sino sob a igreja"):TEXT("I · The Bell Below");
}

FString Title(int32 Step,bool PT)     { return Beat(Step).Title.Read(PT); }
FString Objective(int32 Step,bool PT) { return Beat(Step).Goal.Read(PT); }
FString Voice(int32 Step,bool PT)     { return Beat(Step).Speaker.Read(PT); }
FString Action(int32 Step,bool PT)    { return Beat(Step).Action.Read(PT); }

FString Line(int32 Step,int32 Path,int32 Choice,bool PT)
{
    switch(Step)
    {
    case 1:
        // Leon's missing sack of bread has been accounted for in either path.
        // The baker's stolen wheat is a separate consignment.
        if(Path==1)return PT?
            TEXT("Leão voltou por conta própria para contar as carroças de trigo. Segui uma até Santa Tecla, no alto vale do Lico. Meu pai descarregava os sacos. A gente enterrou meu pai no inverno passado."):
            TEXT("After they docked his pay, Leon came back on his own to count the grain carts. I followed one to Saint Thekla’s in the Upper Lykos Valley. Father was unloading it. We buried him last winter.");
        return PT?
            TEXT("Anna contou as moedas da coleta. Eu contei as carroças de trigo. Faltava uma. Achei a carroça em Santa Tecla, no alto vale do Lico. Meu pai descarregava os sacos. A gente enterrou meu pai no inverno passado."):
            TEXT("Anna counted the collection. I counted our grain carts. One was missing. I found it at Saint Thekla’s in the Upper Lykos Valley. Father was unloading it. We buried him last winter.");
    case 2:
        return PT?
            TEXT("Roubaram o sino das vésperas. Ao anoitecer, ele toca sob nossos pés. Os mortos saem da cripta e tomam o alto vale. Aqui todo mundo corre para casa e tranca a porta."):
            TEXT("They stole the vespers bell. At dusk it rings under our feet. The dead pour out of the crypt and fill the upper valley. Everyone here runs home and bolts the door.");
    case 3:
        return PT?
            TEXT("Ao amanhecer, os mortos descem e os vizinhos voltam à rua. Já vi meu pai descer três manhãs seguidas. Viu a romã de cera vermelha? Era o selo da cripta."):
            TEXT("At dawn the dead go back down and the neighbours come out again. I’ve watched Father go down three mornings running. See the pomegranate in red wax? That was the seal on the crypt.");
    case 4:
        return PT?
            TEXT("Um grão de trigo preso na cera. Três mortalhas com os cordões cortados. Quem roubou o sino também queria os nomes dos mortos."):
            TEXT("A grain of wheat caught in the wax. Three shroud cords cut clean through. Whoever stole the bell wanted the names of the dead too.");
    case 5:
        return PT?
            TEXT("A costura azul da padaria. Foi aqui que esconderam o trigo do padeiro. E lá está a romã do selo, gravada no bronze do sino."):
            TEXT("The bakery’s blue stitching. Here’s where they hid the baker’s wheat. And there on the bronze of the bell is the pomegranate from the seal.");
    case 6:
        // The steward used copies. Restoring the original tags is optional.
        return PT?
            TEXT("O feitor do cais copiou nossos nomes na corda do sino. Toda noite um toque nos levanta para carregar o trigo que ele roubou. Morto não cobra. Meu braço está subindo de novo. Acabe com isso!"):
            TEXT("The quay steward copied our names onto the bell rope. One toll each dusk and we rise to carry his stolen wheat. Dead men work for nothing. My arm’s lifting again. Stop me!");
    case 7:
        return PT?
            TEXT("O sineiro cai. O cordão azul se rompe. O sino nunca mais vai chamar os mortos. Na mão dele há uma ficha do padeiro para retirar trigo no cais. O feitor assinou em nome de um morto."):
            TEXT("The keeper falls. The blue cord snaps. The bell will never call the dead again. In his fist is a baker’s token for fresh wheat at the quay. The steward signed it in a dead man’s name.");
    case 8:
        if(Choice==1)return PT?
            TEXT("Já era noite quando dividimos o pão de Anna nos degraus da igreja. Sem pensar, guardei um pedaço para meu pai. O escrivão de Mangana me mostrou quem pagou sua passagem. Foi meu pai. Ontem."):
            TEXT("We shared Anna’s bread on the church steps after dark. I caught myself saving a piece for Father. The clerk at Mangana showed me who paid your fare. It was Father. Yesterday.");
        if(Choice==2)return PT?
            TEXT("A guarda levou o feitor. Ficamos sem pão. Pela primeira vez em dias, anoiteceu com as portas abertas. O escrivão de Mangana me mostrou quem pagou sua passagem. Foi meu pai. Ontem."):
            TEXT("The watch took the steward away. We had no bread. For the first time in days we left our doors open at dusk. The clerk at Mangana showed me who paid your fare. It was Father. Yesterday.");
        return {};
    default:
        return PT?
            TEXT("Alguém pagou sua passagem e deixou o nome em branco. Este bilhete é seu. Cuidado com o nó."):
            TEXT("Someone paid your passage and left the name blank. This note’s for you. Mind the knot.");
    }
}

FString Ending(int32 Choice,bool PT)
{
    if(Choice==1)return PT?TEXT("Trocar a ficha por trigo"):TEXT("Redeem the token for wheat");
    if(Choice==2)return PT?TEXT("Entregar a ficha à guarda"):TEXT("Give the token to the watch");
    return {};
}

FString Consequence(int32 Choice,bool PT)
{
    if(Choice==1)return PT?TEXT("A fila ganha pão. O feitor fica com a prova."):
        TEXT("The queue gets bread. The steward gets the evidence.");
    if(Choice==2)return PT?TEXT("A guarda pode provar o roubo. Hoje a fila fica sem pão."):
        TEXT("The watch can prove the theft. No bread for the queue tonight.");
    return {};
}

FString SideTitle(bool PT)
{
    return PT?TEXT("Três nomes roubados"):TEXT("Three stolen names");
}

FString SideGoal(int32 Mask,bool PT)
{
    const int32 Count=(Mask&1)+((Mask>>1)&1)+((Mask>>2)&1);
    if(Count==3)return PT?
        TEXT("Zoe, Petros e Myron podem descansar. Cada mortalha tem seu nome de volta."):
        TEXT("Zoe, Petros and Myron can rest. Their names are back on their shrouds.");
    return PT?FString::Printf(TEXT("Devolva as placas com os nomes às mortalhas na cripta.  %d/3"),Count):
        FString::Printf(TEXT("Return the name tags to the shrouds in the crypt.  %d/3"),Count);
}

FString NameTag(int32 Id,bool /*PT*/)
{
    // Match the three inscriptions on the shrouds in both languages.
    if(Id==0)return TEXT("Zoe");
    if(Id==1)return TEXT("Petros");
    if(Id==2)return TEXT("Myron");
    return {};
}
}
