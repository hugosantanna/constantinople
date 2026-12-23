"""Audit the two versions of the arrival register directly from their sources.

python -B -X utf8 arrival_textcheck.py
python -B -X utf8 arrival_textcheck.py --transcript
Pass --compare FILE to verify an approved UTF-8 transcript on a later revision.
The checker never starts Unreal, imports a film package or writes a profile.
"""
import argparse
import ast
import csv
import io
import json
from pathlib import Path
import re
import sys


QUOTE = r'"(?:[^"\\]|\\.)*"'
TEXT = r'TEXT\(\s*(' + QUOTE + r')\s*\)'
PAIR = r'QUAY\(\s*(' + QUOTE + r')\s*,\s*(' + QUOTE + r')\s*\)'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def strings(pattern, source):
    return [tuple(json.loads(x) for x in m.groups()) for m in re.finditer(pattern, source)]


def between(source, start, end):
    before, present, tail = source.partition(start)
    region, closed, _ = tail.partition(end)
    check(present and closed, f'Check the source section starting at {start!r}')
    return region


def compact(text):
    return re.sub(r'\s+', '', text)


def check_inputs(controller, art, files):
    # Wire names and button IDs are part of the keyboard, pad and mouse contract.
    update = compact(between(controller, 'bool FArrival::Update(', 'void FArrival::Aim('))
    for signature in (
        'Accept=Press(EKeys::Gamepad_FaceButton_Bottom)', 'Decline=Press(EKeys::Gamepad_FaceButton_Right)',
        'Current=Press(EKeys::Gamepad_FaceButton_Top)', 'PadNext=Press(EKeys::Gamepad_DPad_Down)',
        'PadPrev=Press(EKeys::Gamepad_DPad_Up)', 'GetInputAnalogKeyState(EKeys::Gamepad_RightX)',
        'Next=Press(EKeys::Enter)||Accept||Button==6', 'ArrivedBySkip=Press(EKeys::SpaceBar)||Accept||Button==8',
        'Press(EKeys::R)||Press(EKeys::BackSpace)||Button==7||Decline', 'Existing&&(Current||Button==11||Press(EKeys::K))',
        'Confirm(Game,Current||Button==11||Press(EKeys::K))', 'Choose(Game,Button)',
        'PadNext||Press(EKeys::Down))Choose(Game,Index+1)', 'PadPrev||Press(EKeys::Up))Choose(Game,Index-1)',
        'IsInputKeyDown(EKeys::Right)', 'IsInputKeyDown(EKeys::Left)', 'Button==9?', 'Button==10?'):
        check(signature in update, f'Review arrival input {signature}')
    # Verify each actual branch. A missing binding in one version must not
    # be hidden by a second copy of the same binding elsewhere.
    enter = ('6', 'A', 'Enter')
    skip = ('8', 'A', 'Space')
    actions = (
        ('Voyage', 'QuayExchange', [skip, skip]),
        ('QuayExchange', 'IronCalling', [enter]),
        ('Registry', 'Testimony', [enter]),
        ('Conversation', 'LeafFrame', [enter, enter]),
        ('Controls', 'Choose', [('7', 'B', 'R'), ('11', 'Y', 'K'), enter]),
    )
    buttons = re.compile(r'Action\((\d+),[^;]+?Pad\?TEXT\("(\w+)"\):(?:TEXT|QUAY)\("(\w+)"')
    for view, following, expected in actions:
        region = between(art, 'void '+view+'(', 'void '+following+'(')
        check(buttons.findall(region) == expected, f'Review keycaps in {view}')
    check(len(buttons.findall(art)) == sum(len(a) for _, _, a in actions), 'Unreviewed arrival action')
    check(re.search(r'if\s*\(Existing\)\s*Action\(11,', art), 'Keep gear must be replay only')
    check('Keep=Existing&&KeepGear' in compact(controller), 'Check replay guard')
    check('Hot(D<0?9:10,' in art and 'Hot(I,' in art, 'Check turn and class hit targets')

    journal = compact(files['YardJournal.cpp'])
    district = compact(files['DistrictMode.cpp'])
    check('Book=Press(EKeys::J)||(LocalCase&&Press(EKeys::Tab));' in journal and
          ('Chord=PC.IsInputKeyDown(EKeys::Gamepad_RightShoulder)&&'
           '(Press(EKeys::Gamepad_LeftThumbstick)||(LocalCase&&Press(EKeys::Gamepad_Special_Left)));') in journal and
          'if(!Available||(!Book&&!Chord))returnfalse;' in journal and
          'if(Back||Book||Chord)' in journal and
          'Journal->Handle(*PC,bPortuguese,FreeHands&&!bPhotograph,bFirstHill)' in district,
          'Review Blue Knot shortcuts after landing')
    check('YardKey=PC->WasInputKeyJustPressed(EKeys::B)' in district and
          'WasInputKeyJustPressed(EKeys::Gamepad_LeftThumbstick)&&!PC->IsInputKeyDown(EKeys::Gamepad_RightShoulder)' in district,
          'Review Bronze Yard shortcuts after landing')


def audit(files):
    art, controller = files['ArrivalDraw.cpp'], files['Arrival.cpp']
    check_inputs(controller, art, files)
    names = strings(r'\bBuild\(\s*(' + QUOTE + ')' + (r'\s*,\s*'+TEXT)*4, files['YardTrees.cpp'])
    manifest = between(art, 'Manifest[]=', 'static_assert')
    entries = strings(r'\{\s*' + r'\s*,\s*'.join([TEXT]*7) + r'\s*\}', manifest)
    notes = strings(r'Calling\s*==\s*(' + QUOTE + r')\)\s*return\s+PT\s*\?\s*' + TEXT + r'\s*:\s*' + TEXT,
                    files['YardJournalText.cpp'])
    ids = [record[0] for record in names]
    check(len(set(ids)) == len(ids) == 6, 'Expected the six distinct Yard builds')
    check([record[0] for record in entries] == ids, 'Selection order differs from YardTrees.cpp')
    check(sorted(row[0] for row in notes) == sorted(ids), 'Missing or duplicate Blue Knot identity')
    check('Stage!=0||Calling.IsNone()' in files['YardJournalText.cpp'], 'Check legacy and later journal pages')
    for origin in ('Saved.Origin', 'Yard->Origin'):
        check('Journal->Calling='+origin in controller, f'Journal needs {origin}')
    for field in ('Trade', 'Reply', 'Clerk'):
        check(f'PT?Person.{field}PT:Person.{field}' in art, f'Check the language switch for {field}')

    # Literal data only. Do not import or execute the video tools.
    tree = ast.parse(files['yard_landfall_film.py'])
    constants = {st.targets[0].id: st.value for st in ast.walk(tree)
                 if isinstance(st, ast.Assign) and isinstance(st.targets[0], ast.Name)}
    check(list(ast.literal_eval(constants['CALLINGS'])) == ids, 'Film and game manifests differ')
    chapters = constants['labels']
    en, pt = (ast.literal_eval(n) for n in (chapters.orelse, chapters.body))
    talk = between(art, 'void Conversation(', 'void LeafFrame(')
    captions = strings(PAIR, talk)
    check(len(captions)==10, 'Review the clerk, fresh arrival and replay dialogue paths')
    speaker, replay, fresh, question, answer, reminder, note, pad, keyboard, welcome = captions
    check(question == (en[1], pt[1]) == ('Who are you?', 'Quem é você?'), 'Wrong question chapter')
    check(replay != fresh and reminder != note, 'A replay must have its own dialogue')
    check('Mid(Existing?' in talk and 'if(!Existing)' in talk and 'ClerkLine=Existing?' in talk,
          'Check replay greeting and note delivery')
    controls = strings(PAIR, between(art, 'void Controls(', 'void Choose('))
    check(len(controls)==8, 'Review fresh and replay control captions')
    back, keep, choose_pad, choose_keys, turn_pad, turn_keys, change, select = controls
    check('Existing?QUAY(' in art and change!=select, 'Review the replay confirmation')
    title, = strings(PAIR, between(art,'void Choose(', '#undef QUAY'))
    check(title == (en[2], pt[2]), 'Wrong selection chapter')
    calling, updown = strings(PAIR, between(art,'void List(', 'void Choice('))
    details = strings(PAIR, between(art,'void Choice(', 'void LineMarker('))
    check(updown == ('Up / Down','Cima / Baixo'), 'Check selection keys')
    sailing = strings(PAIR, between(art, 'void Voyage(', 'void QuayExchange('))
    voyage = sailing[4:]
    check(len(voyage) == 4 and sailing[:4] == voyage, 'Check both crossing titles and skip prompts')
    iron = strings(PAIR, between(art, 'void QuayExchange(', 'void IronCalling('))
    folio = strings(PAIR, between(art, 'void Registry(', 'void Testimony('))
    check(len(iron) == len(folio) == 10 and iron[1:] == folio[1:], 'Check the alternative clerk dialogues')
    check(iron[1:3] == [reminder, note] and iron[5:] == [replay, fresh, question, welcome, answer],
          'Check the alternative arrival greeting, question and response')
    check(all(t.upper() == s and f.endswith(s) for t, s, f in zip(iron[0], speaker, folio[0])),
          'Check the clerk’s name on the quay')
    check(all('RB + L3' in line and line.count('L3') == 2 for line in iron[3]) and
          all(line.startswith('J ') and ' B ' in line for line in iron[4]), 'Check alternative post-landing shortcuts')
    choices = strings(PAIR, between(art, 'void IronCalling(', 'void Registry('))
    paper = strings(PAIR, between(art, 'void Testimony(', 'void Conversation('))
    check(len(choices) == 8 and len(paper) == 6 and choices[1] == updown and
          choices[2:6] == paper[1:5] == details[1:5] and choices[7] == paper[5],
          'Check both alternative class cards and the replay warning')
    check(tuple(t.upper() for t in paper[0]) == choices[6] and paper[0] == details[0],
          'Check the selected reply')
    check(voyage[-2] == ('Space','Espaço'), 'Review the skip key in both languages')
    check(all(k in line for pair,k in [(pad,'RB + L3'),(keyboard,' J '),(keyboard,' B ')] for line in pair),
          'Check the post-landing shortcuts')
    check('Game.Origin.IsNone()?Original.Build:Game.Origin' in controller, 'Check replay identity fallback')
    check('if(!Keep||Game.Origin.IsNone())Game.Origin=Game.Profile.Build' in controller,
          'Check replay identity preservation')

    # One deterministic row per pair. An approved copy lets reviewers catch a
    # swapped but otherwise well-formed translation on subsequent revisions.
    output = io.StringIO()
    writer = csv.writer(output,delimiter='\t',lineterminator='\n')
    writer.writerow(('section','id','en','pt'))

    def add(section, key, pair):
        check(all(s.strip() for s in pair) and pair[0]!=pair[1], f'Review both languages of {section}.{key}')
        writer.writerow((section,key,*pair))

    for key,pair in zip(('city','quay','skip-key','skip'),voyage,strict=True):
        add('voyage',key,pair)
    for key,pair in zip(('speaker','replay','fresh','question','answer','replay-close','fresh-note',
                         'post-pad','post-keys','land'),captions,strict=True):
        add('clerk',key,pair)
    add('choose','title',title)
    add('choose','calling',calling)
    add('choose','navigate',updown)
    for key,pair in zip(('back','keep','pad','keys','turn-pad','turn-keys','change','select'),controls,strict=True):
        add('choose',key,pair)
    for key,pair in zip(('reply','hp','stamina','armour','spells','replay-warning'),details,strict=True):
        add('choose',key,pair)
    for key, pair in (('clerk', iron[0]), ('post-pad', iron[3]), ('post-keys', iron[4]),
                      ('title', choices[0]), ('answer', choices[6])):
        add('iron', key, pair)
    add('folio', 'clerk', folio[0])
    add('iron-folio', 'replay-warning', paper[5])
    thoughts = {key:(english,portuguese) for key,portuguese,english in notes}
    seen = set()
    for name, entry in zip(names, entries, strict=True):
        key = name[0]
        for label, pair in [('name',name[1:3]),('fresh-tip',name[3:5]),('trade',entry[1:3]),
                            ('answer',entry[3:5]),
                            ('fresh-close',entry[5:7]),('first-thought',thoughts[key])]:
            for lang,line in zip(('en','pt'),pair,strict=True):
                token = (label,lang,line.strip())
                check(token not in seen, f'Repeated {lang} {label} for {key}')
                seen.add(token)
            add(key,label,pair)
    return output.getvalue()


def sources(district):
    if district is None:
        district = next((p for parent in Path(__file__).resolve().parents
                         for p in [parent, parent/'Constantinople1150'/'District']
                         if (p/'Regia.uproject').is_file()), None)
    check(district is not None, 'Pass --district PATH to the folder containing Regia.uproject')
    names = ['Arrival.cpp','ArrivalDraw.cpp','YardTrees.cpp','YardJournalText.cpp','YardJournal.cpp','DistrictMode.cpp']
    paths = [district/'Source'/'Regia'/name for name in names] + [district/'Tools'/'yard_landfall_film.py']
    return {p.name:p.read_text(encoding='utf-8-sig') for p in paths}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--district', type=Path)
    cli.add_argument('--transcript', action='store_true', help='Print the bilingual register as UTF-8 TSV')
    cli.add_argument('--compare', type=Path, help='Require exact agreement with a reviewed transcript')
    args = cli.parse_args()
    try:
        transcript = audit(sources(args.district))
        if args.compare:
            raw = args.compare.read_bytes()
            approved = raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig').splitlines()
            current = transcript.splitlines()
            for i,(wanted,found) in enumerate(zip(approved,current),1):
                check(wanted==found, f'Line {i} changed\n- {wanted}\n+ {found}')
            check(len(approved)==len(current), 'Transcript row count changed')
    except (AttributeError,KeyError,IndexError,OSError,SyntaxError,ValueError) as error:
        cli.error(str(error))
    if args.transcript:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stdout.write(transcript)
    else:
        print('PASS — six callings in EN and PT, fresh and replay, input hints, journal and film headings.')


if __name__ == '__main__':
    main()
