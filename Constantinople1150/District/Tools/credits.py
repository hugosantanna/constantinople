"""Build the bilingual guide from the exact colour plates used by the scene."""
from pathlib import Path
import json,html,sys,hashlib

ART=Path(__file__).resolve().parents[1]/'Art'
# Source stem, scene material slots sharing the image, EN and PT-BR captions.
PLATES=[
 ('Vestibule','Vestibule','Constantine, Justinian and the Virgin','Constantino, Justiniano e a Virgem'),
 ('RoyalLunette','RoyalLunette','Above the Imperial Door','Sobre a Porta Imperial'),
 ('Theotokos','Apse','The Virgin and Child in the apse','A Virgem e o Menino na abside'),
 ('Gabriel','Gabriel','Gabriel at the sanctuary','Gabriel no santuário'),
 ('SilverVine','SilverVine','Silver vine and blue glass','Videira de prata e vidro azul'),
 ('ArchangelMichael','Michael','Michael opposite Gabriel','Miguel em frente a Gabriel'),
 ('NorthWitnesses','Younger Chrysostom Theophorus','The three surviving portraits','Os três retratos preservados'),
 ('Patriarchs','Methodios Thaumaturge Unidentified','Methodios, Gregory and an unknown bishop','Metódio, Gregório e um bispo desconhecido'),
 ('Alexandrians','Cyril Athanasius','Cyril and Athanasios','Cirilo e Atanásio'),
 ('SouthWitnesses','Basil Theologian Dionysios','Basil, Gregory and Dionysios','Basílio, Gregório e Dionísio'),
 ('SouthernBishops','Nicholas Armenia Anthimos','Nicholas, Gregory of Armenia and Anthimos','Nicolau, Gregório da Armênia e Ântimo'),
 ('Hexapterygon','Hexapterygon','The six-winged figures','As figuras de seis asas'),
 ('Pantokrator','Pantokrator','Christ in the dome','Cristo na cúpula'),
 ('Chalkites','Chalkites','Christ at the Chalke gate','Cristo na porta de Chalke'),
 ('Triumph','Triumph','Justinian and Theodora in the Chalke','Justiniano e Teodora na Chalke'),
 ('Emperors','Emperors','Justinian and Constantine, portrait details','Justiniano e Constantino, detalhes dos retratos')]
DOCUMENTS={
 'Buildings':('Procopius · Buildings I.10.6–19','https://penelope.uchicago.edu/Thayer/E/Roman/texts/Procopius/buildings/1C%2A.html'),
 'Porch':('The southwest vestibule · Pallasweb','https://www.pallasweb.com/deesis/constantine-justinian-hagia-sophia.html'),
 'Titles':('Katie Townsend · Athanor','https://journals.flvc.org/athanor/article/download/126744/126298/207667'),
 'Doorway':('Myrabella · CC0','https://commons.wikimedia.org/wiki/File:Hagia_Sophia_Southwestern_entrance_mosaics.jpg'),
 'Apse':('Mango & Hawkins · The Apse Mosaics','https://www.pallasweb.com/p/apsemosaics_HS.pdf#page=12'),
 'Verse':('Hostetler · An Inscription at Hagia Sophia','https://www.bradhostetler.com/blog/an-inscription-at-hagia-sophia'),
 'Bishops':('Mango & Hawkins · The Tympanum Mosaics','https://www.jstor.org/stable/1291315'),
 'North':('Fossati · N','https://commons.wikimedia.org/wiki/File:Fossati_004.JPG'),
 'South':('Fossati · S','https://commons.wikimedia.org/wiki/File:Fossati_003.JPG'),
 'Ornament':('Salzenberg · XXIX','https://www.e-rara.ch/download/webcache/1000/15232901'),
 'Wings':('Recker · 86–87','https://edoc.ub.uni-muenchen.de/29763/1/Recker_Catharina.pdf#page=90'),
 'Mosaics':('Smarthistory · Hagia Sophia','https://smarthistory.org/middle-byzantine-mosaics-hagia-sophia/')}
SECTIONS=[
 ('At the bronze doors','Às portas de bronze',0,1,
  'Stand in the southwest vestibule and face the bronze doors into the inner narthex. On your left Justinian offers a model of Hagia Sophia. On your right Constantine offers the walled city. Read their names downwards in the gold beside them. The green ground and red border continue across the damaged lower edge in this interpretation.',
  'No vestíbulo sudoeste, olhe para as portas de bronze que dão para o nártex interno. À esquerda, Justiniano oferece uma miniatura de Santa Sofia. À direita, Constantino oferece a cidade murada. Os nomes se leem de cima para baixo no fundo dourado. Nesta interpretação, o chão verde e a moldura vermelha se estendem pela borda inferior danificada.',
  'Porch Titles Doorway'),
 ('From the threshold','Da entrada à abside',1,5,
  'At the Imperial Door, look up at the emperor kneeling before Christ. Walk east to see Mary holding the Child. The distance from the top of her halo to the footstool is 4.89 metres in the model. The image follows the curved vault. Dark blue letters spell out the restored Greek verse on gold.',
  'Na Porta Imperial, procure o imperador ajoelhado diante de Cristo. Siga para leste até ver Maria com o Menino. No modelo, são 4,89 metros do alto da auréola ao apoio dos pés. A imagem acompanha a curva da abóbada. Letras azul-escuras sobre ouro formam os versos gregos reconstituídos.',
  'Apse Verse Mosaics'),
 ('Below the high windows','Sob as janelas altas',6,11,
  'Face the north wall and count from the left. Substantial parts of the first, fourth and fifth portraits survive. The other figures draw on fragments and nineteenth-century records. The first bishop on the south wall, at the eastern end, has no secure name. We left his inscription blank.',
  'De frente para a parede norte, conte a partir da esquerda. Boa parte dos retratos 1, 4 e 5 sobreviveu. Fragmentos e registros do século XIX orientaram as demais figuras. O primeiro bispo da parede sul, na extremidade leste, não tem nome confirmado. Deixamos seu nicho sem inscrição.',
  'Bishops North South Ornament'),
 ('The missing images','As imagens perdidas',5,6,
  'Only a small part of the angel opposite Gabriel survives. The complete Michael, Christ overhead and the six-winged figures are interpretations for 1150.',
  'Só uma parte do anjo em frente a Gabriel sobreviveu. A figura completa de Miguel, o Cristo na cúpula e as figuras de seis asas são interpretações para 1150.',
  'Apse Wings'),
 ('Under the gate','Sob a cúpula da Chalke',13,15,
  'Look up before entering the palace. The figure of Christ over the entrance is conjectural. Inside, Procopius describes a ceiling mosaic celebrating the victories of Justinian. The emperor and Theodora receive the spoils. We imagined how those figures might have fitted the dome. Their survival in 1150 is uncertain.',
  'Olhe para cima antes de entrar no palácio. A figura de Cristo sobre a entrada é uma hipótese. No interior, Procópio descreve um mosaico no teto em celebração às vitórias de Justiniano. O imperador e Teodora recebem os despojos. Imaginamos como essas figuras ocupariam a cúpula. Não sabemos se ainda existiam em 1150.',
  'Buildings')]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def register(art=ART):
    """Reject a stray or obsolete image even if an older file still exists on disk."""
    materials=json.loads((art/'Scene/world.json').read_text('utf8'))['materials']
    live={k:v['mosaic'] for k,v in materials.items() if v.get('mosaic')}
    entries={}
    for name,group,en,pt in PLATES:
        checksum=sha(art/'Original'/(name+'.png'))
        paths=set()
        for slot in group.split():
            paths.add(live.pop('Panel_'+slot))
        for key in paths:
            if sha(art/'Textures'/(key+'.png'))!=checksum:
                raise ValueError(f'Wrong colour plate for {key}, expected {name}')
        entries[name]={'en':en,'pt-BR':pt,'sha256':checksum,'textures':sorted(paths),'slots':group.split()}
    if live:raise ValueError(f'Uncredited image slots {list(live)}')
    return entries
def export(out,art=ART):
    out=Path(out)
    entries=register(art)
    register_data={'method':'Original project paintings made with OpenAI image generation',
                   'plates':entries,'studies':DOCUMENTS}
    sections=[]
    for en,pt,start,end,notes,notas,refs in SECTIONS:
        group=PLATES[start:end]+(PLATES[11:13] if start==5 else [])
        if start==0:group+=PLATES[15:16]
        links=' · '.join(f'<a href="{html.escape(DOCUMENTS[q][1])}">{html.escape(DOCUMENTS[q][0])}</a>' for q in refs.split())
        rows=''.join(f'<li>{a}<span lang="pt-BR">{b}</span></li>' for _,_,a,b in group)
        sections.append(f'<section><h2>{en}<span lang="pt-BR">{pt}</span></h2>'
                        f'<div><p>{notes}</p><p lang="pt-BR">{notas}</p>'
                        f'<ul>{rows}</ul><p class="refs">{links}</p></div></section>')
    older=json.loads((art/'Inlays'/'sources.json').read_text('utf-8-sig'))['Theophorus']
    register_data['earlierEdition']={'lastVersion':88,'Theophorus':older}
    out.mkdir(exist_ok=True,parents=True)
    (out/'Sources.json').write_text(json.dumps(register_data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    page=Path(__file__).with_name('credits.html').read_text('utf8')
    page=page.replace('<!-- sections -->','\n'.join(sections)).replace('[5960]',html.escape(older['source'],quote=True))
    (out/'Credits.html').write_text(page,encoding='utf8')
    print(len(entries),'original colour plates,',sum(len(e['slots']) for e in entries.values()),'material slots checked',out)
if __name__=='__main__':export(Path(sys.argv[1]))
