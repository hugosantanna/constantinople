// Fictional conversations on the lane behind the well. The first four
// IDs are seated. The following eight are paired in Tools/square.py.
// A second greeting continues the exchange, even after a language change.
namespace
{
struct FSaying
{
    const TCHAR *Name,*First,*Primeira,*Again,*Outra;
};
constexpr FSaying SquareVoices[]={
    {TEXT("Niketas"),TEXT("She says I carved this bench crooked."),TEXT("Diz ela que fiz este banco torto."),TEXT("The street slopes. My bench is straight."),TEXT("A rua é que desce. Meu banco está reto.")},
    {TEXT("Irene"),TEXT("He’s been fixing that same bench since spring."),TEXT("Ele conserta esse banco desde a primavera."),TEXT("Sit on my end. His still wobbles."),TEXT("Sente deste lado. O dele ainda balança.")},
    {TEXT("Loukas"),TEXT("Watch the one in red at the turn."),TEXT("Olhe a criança de vermelho na curva."),TEXT("That trick worked on me, too, once."),TEXT("Esse truque já me pegou uma vez.")},
    {TEXT("Damianos"),TEXT("See the blue tunic? I dyed it twice."),TEXT("Viu a túnica azul? Tingi duas vezes."),TEXT("By sunset the hem will be brown again."),TEXT("Até o anoitecer a barra vai estar marrom.")},
    {TEXT("Anna"),TEXT("Blue cloth is dear this week."),TEXT("O tecido azul está caro esta semana."),TEXT("He counts the coins. I count the knots."),TEXT("Ele conta as moedas. Eu conto os nós.")},
    {TEXT("Leontios"),TEXT("I moved here from Alexandria in Egypt. My mother still sends me linen."),TEXT("Vim de Alexandria, no Egito. Minha mãe ainda me manda linho."),TEXT("The blue is for my daughter. I sing her the same Coptic hymns my mother sang to me."),TEXT("O azul é para minha filha. Canto para ela os mesmos hinos em copta que minha mãe cantava para mim.")},
    {TEXT("Kosmas"),TEXT("I read her a letter from her son."),TEXT("Li para ela uma carta do filho."),TEXT("He says the wind has turned at last."),TEXT("Diz que o vento afinal mudou.")},
    {TEXT("Thekla"),TEXT("My boy’s ship is coming home."),TEXT("O navio do meu filho está voltando."),TEXT("Will you look for his sail if you go down?"),TEXT("Se for ao cais, procure a vela dele.")},
    {TEXT("Andreas"),TEXT("Mind the runners. They turn here."),TEXT("Cuidado, a criançada faz a curva aqui."),TEXT("I lost a whole tray of cups yesterday."),TEXT("Ontem perdi uma bandeja de copos.")},
    {TEXT("Kassia"),TEXT("He lost two cups. Two."),TEXT("Ele perdeu dois copos. Dois."),TEXT("The tray survived, and so did he."),TEXT("A bandeja está inteira. E ele também.")},
    {TEXT("Stephanos"),TEXT("A new handle for his pruning knife."),TEXT("Um cabo novo para a faca de poda dele."),TEXT("He wants olive wood. Hard on my tools."),TEXT("Ele quer oliveira. Acaba com minhas ferramentas.")},
    {TEXT("Petros"),TEXT("He owes me that handle and a basket of figs."),TEXT("Ele me deve o cabo e um cesto de figos."),TEXT("Take the shade while you can."),TEXT("Aproveite a sombra enquanto pode.")}
};
}
