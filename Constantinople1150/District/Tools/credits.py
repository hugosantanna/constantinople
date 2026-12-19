"""Assemble the reference page and loose licensed inlay for a local build."""
from pathlib import Path
import json,html,shutil,sys,hashlib

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'Art'

def export(out):
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    src=ART/'Inlays'
    meta=json.loads((src/'sources.json').read_text('utf8'))
    world=json.loads((ART/'Scene/world.json').read_text('utf8'))
    for key in ('RoyalLunette','Apse','Vestibule'):
        meta[key]=json.loads((ART/'PublicDomain'/key/'source.json').read_text('utf-8-sig'))
    data=[
        ('Theophorus','Ignatius of Antioch','Inácio de Antioquia'),
        ('Younger','Ignatius the Younger','Inácio, o Jovem'),
        ('Chrysostom','John Chrysostom','João Crisóstomo'),
        ('Basil','Basil the Great','Basílio Magno'),
        ('Theologian','Gregory the Theologian','Gregório, o Teólogo'),
        ('Dionysios','Dionysius','Dionísio'),
        ('Nicholas','Nicholas','Nicolau'),
        ('Armenia','Gregory of Armenia','Gregório da Armênia'),
        ('Gabriel','Gabriel on the sanctuary arch','Gabriel no arco do santuário'),
        ('Apse','Virgin and Child in the apse','Virgem e Menino na abside'),
        ('Vestibule','Southwest vestibule','Vestíbulo sudoeste'),
        ('RoyalLunette','Imperial Door and dome study','Porta Imperial e estudo da cúpula'),
        ('Alexander','Emperor Alexander','Imperador Alexandre'),
        ('Zoe','Empress Zoë and Constantine IX','Imperatriz Zoé e Constantino IX'),
        ('Komnenos','John II and Irene','João II e Irene')]
    credits=[];entries={}
    def txt(x):return html.escape(x,quote=True)
    for key,en,br in data:
        if 'Panel_'+key not in world['materials']:continue
        q=meta[key]
        entries[key]=q
        license=txt(q['license'])
        if key=='Theophorus':
            license='<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>'
        elif 'CC0' in license:
            license='<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>'
        elif 'Public Domain Mark' in license:
            license='<a href="https://creativecommons.org/publicdomain/mark/1.0/">Public Domain Mark</a>'
        a=txt(q['author'])
        if key=='Theophorus':a+=' (Dick Osseman)'
        credits.append(f'<article><h2>{en}</h2><p lang="pt-BR">{br}</p><p>{a} &nbsp; · &nbsp; {license}</p><a class="ref" href="{txt(q["source"])}">{txt(q["title"].replace("_"," "))}</a></article>')
    assert len(credits)>=12
    raw=src/'Theophorus'/'source.jpg'
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==meta['Theophorus']['sha256']
    shutil.copyfile(raw,out/'5960.jpg')
    # Supply the projected, resized and compressed-for-import source texture
    # in its accessible lossless interchange form alongside the executable.
    shutil.copyfile(ART/'Textures'/'Panel_Theophorus_C.png',out/'Ignatius.png')
    (out/'Sources.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (out/'Credits.html').write_text('''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Constantinople 1150 · Mosaic sources</title>
<style>
:root{font:17px/1.5 system-ui;color:#ecdfc6;background:#132423}
body{max-width:1100px;margin:0 auto;padding:clamp(1.4rem,5vw,4rem)}
header{max-width:860px}h1,h2{font:normal 2rem/1.1 Georgia,serif;margin:.2em 0}
h1{font-size:clamp(2.6rem,6vw,4.75rem)}h2{font-size:1.48rem}
small{letter-spacing:.22em;text-transform:uppercase;color:#dbb07e}
p{margin:.42rem 0 .84rem}p:lang(pt-BR){color:#bfc9be}
a{color:#efbd74;text-decoration-thickness:1px;text-underline-offset:.17em;overflow-wrap:anywhere}
a:hover{color:#fff}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(21rem,100%),1fr));gap:2rem;margin:2.2rem 0}
article,footer{padding:1.25rem 0;border-top:1px solid #867054}
article p,.ref{font-size:.92rem}
</style>
<header><small>Constantinople 1150 &nbsp; / &nbsp; Hagia Sophia</small>
<h1>The mosaics</h1>
<p>Follow the Imperial Door into the nave. Look for the bishops below the two rows of high windows and Gabriel on the south side of the arch before the apse. The five southern figures follow nineteenth-century records. The dome image is a conjecture based on the Imperial Door.</p>
<p lang="pt-BR">Entre na nave pela Porta Imperial. Os bispos ficam abaixo das duas fileiras de janelas altas. Gabriel está no lado sul do arco diante da abside. As cinco figuras do sul seguem desenhos do século XIX. A imagem da cúpula é uma hipótese baseada na Porta Imperial.</p>
<p>Each title links to its record on Wikimedia Commons. The photographs are projected onto the game geometry, with local adjustments to the framing, scale, colour and transparency at the edges.</p></header>
<main>'''+'\n'.join(credits)+'''</main>
<footer><h2>Ignatius of Antioch · Inácio de Antioquia</h2>
<p>Hagia Sophia Northern tympanon mosaic in 2012 5960.jpg by Dosseman (Dick Osseman). The photograph and the adapted mosaic image are distributed under <a href="https://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0 International</a>. The image was resized, mapped to an arched niche, masked around the edges and lit on a tessellated ground. Preserve the attribution, identify your changes and share any adaptations under the same or a compatible licence.</p>
<p lang="pt-BR">A fotografia de Dosseman (Dick Osseman) e o mosaico adaptado estão sob CC BY-SA 4.0. A imagem foi redimensionada, projetada em um nicho e iluminada sobre tesselas, com uma máscara nas bordas. Mantenha os créditos, indique as suas alterações e compartilhe as adaptações sob a mesma licença ou uma compatível.</p>
<p><a href="5960.jpg">Source photograph</a> &nbsp; · &nbsp; <a href="Ignatius.png">Texture</a> &nbsp; · &nbsp; <a href="Sources.json">Source register</a></p>
<p>The six-winged figures below the dome are new art created with OpenAI image generation. The surviving mosaics are later. An earlier version is possible but unconfirmed. See <a href="https://edoc.ub.uni-muenchen.de/29763/1/Recker_Catharina.pdf#page=90">Catharina Recker, pp. 86–87</a>.</p>
<p lang="pt-BR">As figuras de seis asas sob a cúpula são interpretações criadas com o gerador de imagens da OpenAI. Os mosaicos preservados são posteriores. A existência de uma versão anterior é incerta.</p>
<p>At the Chalke gate, the original Chalkites image was made with OpenAI image generation. The figure, its location and the reconstructed gate are interpretive.</p>
<p lang="pt-BR">A imagem de Cristo na porta de Chalke foi criada com o gerador de imagens da OpenAI. A figura, sua posição e a porta foram interpretadas para esta reconstrução.</p></footer>
</html>''',encoding='utf8')
    print(len(credits),'image records',out)
if __name__=='__main__':export(Path(sys.argv[1]))
