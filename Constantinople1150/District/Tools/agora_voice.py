"""Two fictional encounters in the Augustaion. Original dialogue in translation.

For the controversy on bread see D'Amelia (2025), pp. 17-19. The public
1136 conversation in Anselm's account is a comparison, not this event.
The second argument draws on John Chrysostom's Homily 50 on Matthew.
Neither exchange nor the personal names are taken from a historical text.
"""
from pathlib import Path

# Speaker, English, Brazilian Portuguese. A short breath separates replies.
BREAD = (
    (0, "Look at that loaf. What lifted it?", "Olhe esse pão. O que o fez crescer?"),
    (1, "Leaven, Thomas. Ask the baker behind you.", "Fermento, Tomás. Pergunte ao padeiro atrás de você."),
    (0, "And what does a rising loaf proclaim?", "E o que anuncia o pão que cresce?"),
    (1, "The Resurrection. We agree on that.", "A Ressurreição. Nisso estamos de acordo."),
    (0, "Then why do the Latins bring flat bread to the altar?", "Então por que os latinos levam pão sem fermento ao altar?"),
    (1, "They remember the haste of the flight from Egypt.", "Eles lembram a pressa da fuga do Egito."),
    (0, "I asked about the altar, not the road out of Egypt.", "Perguntei pelo altar, não pelo caminho do Egito."),
    (1, "And at the Supper, what feast did the disciples prepare?", "E na Ceia, que festa os discípulos prepararam?"),
    (0, "Passover. But the Gospel says he took bread.", "A Páscoa. Mas o Evangelho diz que ele tomou o pão."),
    (1, "Does a loaf cease to be bread for want of leaven?", "O pão deixa de ser pão por falta de fermento?"),
    (0, "A word can carry more than flour, Leon.", "Uma palavra pode conter mais que farinha, Leão."),
    (1, "Then lend me the loaf. I have one more question.", "Então me empreste o pão. Tenho mais uma pergunta."),
    (0, "Go on.", "Pois diga."),
    (1, "Which half will you give that hungry man?", "Que metade vai dar àquele homem com fome?"),
)
CUP = (
    (1, "A widow has left a gold cup to the church.", "Uma viúva deixou um cálice de ouro à igreja."),
    (0, "God rest her soul. I knew her husband.", "Que Deus a tenha. Conheci o marido dela."),
    (1, "Her neighbour sleeps in a doorway. Shall we sell it?", "O vizinho dela dorme numa soleira. Vendemos o cálice?"),
    (0, "Did she leave you the cup, Leon?", "Foi a você que ela deixou o cálice, Leão?"),
    (1, "She left it to Christ. Where shall I find him?", "Ela o deixou a Cristo. Onde vou encontrá-lo?"),
    (0, "I know the sermon you are about to preach.", "Já sei que sermão vai pregar."),
    (1, "Chrysostom saw gold on the altar and bare feet outside.", "Crisóstomo viu ouro no altar e pés descalços lá fora."),
    (0, "He also told us to honour a gift already made.", "Também nos ensinou a respeitar a oferta já feita."),
    (1, "And what am I to tell her neighbour tonight?", "E o que vou dizer ao vizinho dela esta noite?"),
    (0, "Tell him he has a bed in my room.", "Diga a ele que há uma cama no meu quarto."),
    (1, "And where will you sleep?", "E onde o senhor vai dormir?"),
    (0, "You have a spare mat, surely.", "Você tem uma esteira sobrando, não tem?"),
)
LINES = BREAD + CUP
SOUND = Path(__file__).resolve().parents[1] / 'Art' / 'Sound'
INCLUDE = Path(__file__).resolve().parents[1] / 'Source' / 'Regia' / 'AgoraLines.inl'
LANGS = ('En','Pt')


def wave_name(i, lang):
    return 'Agora%s%02d' % (lang,i)


def generate(directory, trial=False):
    """Make local development takes. Never upload text, speech or training data."""
    import os, wave, hashlib, json
    import numpy as np
    import onnxruntime as rt
    from kokoro_onnx import Kokoro
    model = directory/'kokoro-v1.0.onnx'
    speakers = directory/'voices-v1.0.bin'
    for path,expected in ((model,'7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5'),
                          (speakers,'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d')):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(path)
    opts = rt.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    rt.set_seed(1150)
    voice = Kokoro.from_session(rt.InferenceSession(str(model),sess_options=opts,
                                providers=['CPUExecutionProvider']),str(speakers))
    for lang,code,actors,column in (('En','en-gb',('bm_george','bm_fable'),1),
                                    ('Pt','pt-br',('pm_santa','pm_alex'),2)):
        for i,line in enumerate(LINES):
            if trial and i not in (0,1,6,7):continue
            actor = line[0]
            phrase = line[column]
            speed = ((.941,.988,.976,1.021,.959,.982)[i%6] + actor*.046)
            if lang=='Pt':speed-=.066
            take = directory/(wave_name(i,lang)+'.wav')
            signature = take.with_suffix('.json')
            key = [code,actors[actor],speed,phrase]
            if take.is_file() and signature.exists() and json.loads(signature.read_text('utf8'))==key:continue
            data,sr = voice.create(phrase, actors[actor], speed=speed, lang=code,
                                   sentence_pause=.165, clause_pause=.065)
            if not len(data) or not np.isfinite(data).all():raise ValueError(phrase)
            with wave.open(str(take),'wb') as f:
                f.setparams((1,2,sr,0,'NONE','NONE'))
                f.writeframes((data*np.minimum(32760.,31900./max(.001,abs(data).max()))).astype('<i2').tobytes())
            signature.write_text(json.dumps(key,ensure_ascii=False),encoding='utf8')
            print(take.name,round(len(data)/sr,3),phrase,flush=True)


def mix(directory):
    import json, math
    import numpy as np
    from scipy.signal import butter, sosfilt, resample_poly
    import soundfile as sf
    out=['// Generated by agora_voice.py. Do not time speech from text length.',
         'static constexpr int32 FirstCup = %d;' % len(BREAD),
         'static constexpr FAgoraLine AgoraLines[] = {']
    for i,(actor,en,pt) in enumerate(LINES):
        assert len(en)<70 and len(pt)<70
        takes=[]
        for lang in LANGS:
            key=wave_name(i,lang)
            audio,sr=sf.read(directory/(key+'.wav'))
            assert sr==24000 and audio.ndim==1 and np.isfinite(audio).all()
            data=sosfilt(butter(2,76 if actor==0 else 88,btype='highpass',fs=sr,output='sos'),audio)
            active=np.where(abs(data)>max(abs(data))*.012)[0]
            data=data[max(0,active[0]-1800):active[-1]+2700]
            # Measure a 25 Hz mouth motion curve before the early reflections.
            block=sr//25
            env=np.sqrt(np.mean(np.pad(data,(0,(-len(data))%block)).reshape(-1,block)**2,axis=1))
            env=np.clip((env/(np.percentile(env,91)+1.e-6))**.67-.095,0,1)
            drive=''.join(chr(65+int(round(v*25))) for v in env)
            assert .46<len(data)/sr<7.3 and len(drive)>9
            length=len(data)/sr
            data=data*(.096/np.clip(np.sqrt(np.mean(data**2)),.02,.18))
            data=np.tanh(data*1.14)*.795
            fade=np.linspace(0,1,160)
            data[:160]*=fade
            data[-160:]*=fade[::-1]
            sound=np.pad(data,(0,4800))
            for delay,level in ((284,.052),(1153,.083),(1512,-.042),(2630,.027),(2822,.016)):
                sound[delay:delay+len(data)]+=level*data
            assert abs(sound).max()<1.
            sf.write(SOUND/(key+'.wav'),resample_poly(sound,2,1),48000,subtype='PCM_16')
            takes.extend(['TEXT("'+key+'")','%.5ff'%length,'"'+drive+'"'])
        out.append('    {'+str(actor)+', TEXT('+json.dumps(en,ensure_ascii=False)+'), TEXT('+
                   json.dumps(pt,ensure_ascii=False)+'), {'+', '.join(takes[:3])+'}, {'+', '.join(takes[3:])+'}},')
    out.append('};')
    INCLUDE.write_text('\n'.join(out)+'\n',encoding='utf8')
    print(len(LINES),'bilingual lines prepared')


if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser()
    args.add_argument('kit',type=Path)
    args.add_argument('step',choices=('trial','speak','mix'))
    cfg=args.parse_args()
    if cfg.step=='mix':mix(cfg.kit)
    else:generate(cfg.kit,cfg.step=='trial')
