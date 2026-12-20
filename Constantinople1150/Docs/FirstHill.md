# Primeira Colina · coordenação do mapa com o Capítulo I

**20 de dezembro de 2026 · Proposta de divisão para o Mota**

O jogo usa um recorte da cidade em escala real. A visita à cidade inteira continua disponível em outro mapa do mesmo projeto. As duas versões partem da mesma geometria. O recorte inclui o cais de Mangana, o bairro da cripta, a praça, Santa Sofia, o palácio e o Hipódromo inteiro. O limite de 94 hectares inclui água e telhados.

| Frente | Responsável proposto | Trabalho |
| --- | --- | --- |
| Cidade | Hugo | Manter o terreno, as ruas, as fachadas, a circulação, os moradores, o ciclo do dia e os dois mapas. Abrir as bordas do jardim da cripta para as ruas vizinhas. |
| Capítulo I | Mota | Conduzir a chegada de barco, o roteiro, as missões, o combate, os menus, os controles e os salvamentos. Definir se e quando a história usa a cripta de Mangana. |
| Integração | Em conjunto | Testar o desembarque, o poço, a padaria, os treinos, a ida à cripta e a volta ao cais. Combinar em um commit os pontos e os atores que cada missão precisa reservar. |

### Pontos de encontro

* A cidade mantém a origem no eixo da cúpula de Santa Sofia. Os dados estão em metros. O Unreal usa centímetros. O recorte preserva a escala, a orientação e a posição dos pontos de interação.
* O primeiro controle do jogador em terra pode usar `FArrivalVoyage::Landing()`. No código do Capítulo I em `130fae8`, o ponto é `Shore(19.84, 41.54, ArrivalWater::Deck)`. O [passeio de Mangana](ManganaGrove.md) testa o mesmo cais e projeta os pés sobre o piso.
* A entrada da cripta fica em `(224, -123, -12.42)`. Duas escadas descem 6,48 m. O bairro continua acessível de dia e de noite. Os moradores e as figuras noturnas são ambientação. Antes de iniciar um encontro ali, combinar como suspender e restaurar a patrulha para evitar personagens duplicados.
* O capítulo existente no Alto Lico, as cenas e os salvamentos permanecem sob controle do capítulo. A equipe da cidade não migrou essas missões. Para preparar o próximo teste, seria útil o Mota indicar quais objetivos do capítulo precisam continuar acessíveis fora do recorte e quais podem usar pontos novos em Mangana.

### Combinação dos trabalhos

A referência de campanha consultada foi `codex/chapter-one-guidance` em `130fae8`. O último ancestral comum com a cidade era `e31f383`. Há trabalho dos dois lados em `DistrictMode.cpp`, `DistrictMode.h`, `Flight.cpp`, `Guide.cpp`, `Preferences.cpp`, `Run.ps1` e `Package.ps1`. Ao integrar, conferir cada mudança nessas áreas com os testes dos dois projetos. Preservar o bloqueio de viagem durante cenas, as teclas do capítulo, o foco dos menus, os dois perfis de jogo e a verificação dos arquivos de compilação.

Este primeiro registro alinha a divisão antes da entrega técnica. O passeio de Mangana em `734ec7c` ainda roda na cidade completa. O novo mapa de desenvolvimento será entregue nesta mesma linha de trabalho como `/Game/OldCity/FirstHill`. A campanha do Mota continua em sua linha de desenvolvimento até o teste conjunto.
