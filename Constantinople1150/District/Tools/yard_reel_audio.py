"""Mix the district's own stereo takes at 48 kHz. No device or system input.

Yard.wav is an exact render of the combat events. Room.wav is the Unreal
mixer when available. A fixed-clock render can run much faster or slower
than the desktop audio device. In that case use the project's original
sound beds and sync contact Foley against the recorded interaction log.
"""
import csv
from functools import lru_cache
from math import gcd
from pathlib import Path
import re
import wave

import numpy as np
from scipy.signal import correlate, resample_poly

RATE, SPF = 48000, 1600
ROOT = Path(__file__).resolve().parents[1] / 'Art' / 'Sound'
LOOPS = {
    'Arrival': [('LoopBreeze', .010), ('LoopBosphorus', .004), ('LoopVoices1', .002)],
    'Nave': [('LoopStill', .012), ('LoopCourt', .003)],
    'Gold': [('LoopStill', .010), ('LoopBreeze', .002)],
    'Senate': [('LoopBreeze', .010), ('LoopVoices1', .007)],
    'Reading': [('LoopBreeze', .010), ('LoopVoices1', .007)],
    'Chalke': [('LoopCourt', .008), ('LoopVoices0', .004), ('LoopBreeze', .008)],
    'Triumph': [('LoopStill', .012), ('LoopCourt', .006)],
    'Court': [('LoopCourt', .010), ('LoopBreeze', .006)],
    'Dusk': [('LoopStill', .012), ('LoopEvening', .006)],
    'Headland': [('LoopBreeze', .009), ('LoopEvening', .006)],
    'Map': [('LoopBreeze', .009), ('LoopVoices1', .005)],
    'Market': [('LoopVoices0', .013), ('LoopVoices1', .008), ('LoopBreeze', .008)],
    'Weaver': [('LoopVoices1', .009), ('LoopBreeze', .008)],
    'Well': [('LoopSpout', .012), ('LoopVoices0', .006), ('LoopBreeze', .006)],
    'Bakery': [('LoopOven', .018), ('LoopVoices0', .004)],
    'Pottery': [('LoopVoices1', .010), ('LoopBreeze', .007)],
    'Journal': [('LoopSpout', .010), ('LoopBreeze', .005), ('LoopVoices1', .005)],
    'Balance': [('LoopOven', .014), ('LoopVoices0', .004)],
    'Knot': [('LoopSpout', .012), ('LoopVoices0', .006), ('LoopBreeze', .006)],
    'City': [('LoopBreeze', .010), ('LoopBosphorus', .004)]
}
YARD = [('LoopBreeze', .007), ('LoopVoices1', .004)]
MENUS = ('Arm', 'Fitting', 'Talent', 'Magic', 'Train')


def read_wav(path):
    with wave.open(str(path), 'rb') as w:
        channels, width, hz, frames = w.getparams()[:4]
        if channels not in (1, 2) or width != 2 or not 8000 <= hz <= 192000 or not 0 < frames <= hz*180:
            raise ValueError(f'Unexpected audio format {path} {w.getparams()}')
        data = np.frombuffer(w.readframes(frames), '<i2').reshape(frames, channels).astype(np.float32) / 32768
    if hz != RATE:
        divisor = gcd(RATE, hz)
        data = resample_poly(data, RATE // divisor, hz // divisor, axis=0)
    if channels == 1:
        data = data.repeat(2, axis=1)
    return data


def rms(data):
    return float(np.sqrt(np.mean(data**2, dtype=np.float64))) if len(data) else 0.


@lru_cache(maxsize=16)
def native(name):
    data = read_wav(ROOT / (name + '.wav'))
    data -= data.mean(axis=0)
    return data


def lay(dst, sound, position):
    start = max(0, -position)
    position = max(0, position)
    count = min(len(dst)-position, len(sound)-start)
    if count > 0:
        dst[position:position+count] += sound[start:start+count]


def menu_markers(voices, room, events):
    """Locate each short menu cue in the live mix before using it alone."""
    if not events or len(events) > 12:
        return []
    found = []
    for row in events:
        i = int(row['frame'])*SPF
        length = min(len(voices)-i, int(row['frames'])*3//2, int(.13*RATE))
        if row['kind'].lower() not in ('learn', 'select', 'equip') or i < 0 or length < 512:
            return []
        lead = min(i, SPF*2)
        a = voices[i:i+length].mean(axis=1)
        b = room[i-lead:i+length+SPF*2].mean(axis=1)
        peaks = correlate(b, a, mode='valid', method='fft')
        k = int(np.argmax(peaks))
        correlation = float(peaks[k])/max(1e-7, float(np.linalg.norm(a)*np.linalg.norm(b[k:k+length])))
        if correlation < .38 or abs(k-lead) > SPF:
            return []
        found.append(dict(frame=int(row['frame']), delay_ms=round(1000*(k-lead)/RATE, 2),
                          correlation=round(correlation, 3)))
    return found


def source_mix(folder, count, ledger, menu=False):
    """Choose just one recording. Prefer the complete room on matched menus."""
    yard = folder / 'Yard.wav'
    room = folder / 'Room.wav'
    n = count * SPF
    backup = None
    if yard.is_file():
        with wave.open(str(yard), 'rb') as w:
            if w.getparams()[:4] != (2, 2, 32000, round(count*32000/30)):
                raise ValueError(f'Expected {count} frames of yard audio at 32 kHz in {yard}')
        voices = read_wav(yard)[:n]
        with (folder / 'Yard.tsv').open(encoding='utf-8-sig', newline='') as stream:
            notes = csv.DictReader(stream, delimiter='\t')
            if notes.fieldnames != ['frame', 'kind', 'actor', 'weapon', 'spell', 'frames']:
                raise ValueError(f'Unknown cue columns beside {yard}')
            events = list(notes)
        previous = -120
        for row in events:
            if (None in row or not all(row.values()) or not previous <= int(row['frame']) < count
                    or not 1 <= int(row['frames']) <= 32000*4):
                raise ValueError(f'Event outside take in {yard}')
            previous = int(row['frame'])
        ledger['events'] = events
        ledger['native_mix'] = 'Yard.wav'
        ledger['yard_samples'] = round(count*32000/30)
        ledger['yard_peak'] = round(float(np.max(np.abs(voices))), 6)
        ledger['yard_rms'] = round(rms(voices), 6)
        if rms(voices) > 1e-6:
            if not menu:
                return voices
            backup = voices
    if room.is_file():
        try:
            data = read_wav(room)
        except (ValueError, EOFError, wave.Error):
            ledger['room_rejected'] = 'Unusable format or truncated capture'
            if backup is None:
                ledger['native_mix'] = 'District sound beds'
            return backup
        lead = len(data)-n
        ledger['room_lead_s'] = round(lead/RATE, 4)
        # Some builds capture from frame zero, others include warm-up.
        if min(abs(lead), abs(lead-4*RATE)) <= .14*RATE:
            voice = np.zeros((n, 2), dtype=np.float32)
            lay(voice, data, -max(0, lead))
            if rms(voice) > 1e-5:
                if backup is not None:
                    checks = menu_markers(backup, voice, events)
                    if not checks:
                        ledger['room_rejected'] = 'Menu cues not aligned with the isolated event track'
                        return backup
                    ledger['menu_cues'] = checks
                ledger['native_mix'] = 'Room.wav'
                return voice
        ledger['room_rejected'] = 'Silent or running on a different clock'
    if backup is not None:
        return backup
    ledger['native_mix'] = 'District sound beds'
    return None


def sounds(shot, start, count, cursor, log=''):
    size = count*SPF
    ledger = {'tracks': [], 'effects': []}
    native_take = source_mix(shot.folder, shot.count, ledger, shot.name in MENUS)
    room = ledger['native_mix'] == 'Room.wav'
    total = np.zeros((size, 2), dtype=np.float32)
    if native_take is not None:
        data = native_take[start*SPF:start*SPF+size]
        level = rms(data)
        gain = min(5., .025 / max(.00001, level)) if room else 1.28
        if room and shot.name in MENUS:
            # Shared gain through quiet navigation. Allow the two longer
            # learning tones to bloom without lifting the ambience again.
            gain = min(2.2, .029 / max(.00001, level))
        total[:len(data)] += data*gain
        ledger['take_gain'] = round(gain, 4)
    if not room:
        for name, level in LOOPS.get(shot.name, YARD):
            bed = native(name)
            heard = bed[np.arange(cursor, cursor+size) % len(bed)]
            total += heard*(level / max(.001, rms(bed)))
            ledger['tracks'].append(name+'.wav')

    def event(name, frame, peak=.12, pan=0.):
        if frame < 0 or frame >= shot.count or room:
            return
        raw = native(name)
        sound = raw*(peak/max(.001, np.max(np.abs(raw))))
        sound *= np.sqrt([1-pan, 1+pan])
        lay(total, sound, (frame-start)*SPF)
        ledger['effects'].append((name+'.wav', frame))

    if shot.name == 'Pottery':
        broken = re.search(r'film clay broke frame=(\d+)', log)
        if broken:
            event('ClayBreak', int(broken[1]), .29, .1)
    elif shot.name == 'Bakery':
        # Bakehouse.cpp, seller phase runs from .603 for .794 cycles.
        # The coin sounds at .775, then the loaf moves to the visitor.
        # 30 Hz * 5.47 s * (.794 - (.775 - .603)) = 102 frames.
        contact = re.search(r'film bakery frame=(\d+) state=4 orders=1', log)
        eating = re.search(r'film bakery frame=(\d+) state=8 ', log)
        coin = re.search(r'film coin frame=(\d+)', log)
        bite = re.search(r'film bite frame=(\d+)', log)
        if coin or contact:
            event('SmallChange', int(coin[1]) if coin else int(contact[1])-102, .15, -.07)
        if bite or eating:
            event('Crust', int(bite[1]) if bite else int(eating[1])+14, .14, .04)
    elif shot.name == 'Market':
        # Estimate the heel interval along the measured 1.82 m/s route
        # only when the engine mixer wasn't captured on the fixed clock.
        for i, at in enumerate(range(6, shot.count, 12)):
            event('Road'+str((i*3) % 8), at, .121 if i % 2 else .132, (-1)**i*.115)
    # Small seam ramp. No hard splice through a playing ambient loop.
    edge = min(int(.046*RATE), size//4)
    ramp = np.sin(np.linspace(0, np.pi/2, edge, dtype=np.float32))[:, None]
    total[:edge] *= ramp
    total[-edge:] *= ramp[::-1]
    ledger['rms'] = round(rms(total), 6)
    ledger['peak'] = round(float(np.max(np.abs(total))), 6)
    return total, ledger


def blend(tail, data):
    """Run the recorded crunch under the first glimpse of the clay stall."""
    count = len(tail)
    if not 0 < count <= len(data):
        raise ValueError('The next take cannot contain this sound overlap')
    # Keep the first five frames of the crunch intact. Fade to the street
    # before pottery contact, with equal acoustic power across the edit.
    curve = np.linspace(-1/3, 1, count, dtype=np.float32).clip(0, 1)[:, None]*np.pi/2
    data[:count] = tail*np.cos(curve)+data[:count]*np.sin(curve)


def export(path, chunks):
    mixed = np.concatenate(chunks)
    n = min(len(mixed)//4, int(RATE*.61))
    mixed[:n] *= np.linspace(0, 1, n, dtype=np.float32)[:, None]
    mixed[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]
    raw_rms = rms(mixed)
    if not .0005 < raw_rms < 1:
        raise ValueError('Missing or malformed audio')
    # Gentle soft knee above -6.4 dB. Subtle details and transients below
    # that threshold are copied at their original relative level.
    gain = min(3.4, .070 / raw_rms)
    mixed *= gain
    mask = np.abs(mixed) > .48
    v = mixed[mask]
    mixed[mask] = np.sign(v)*(.48+.37*np.tanh((np.abs(v)-.48)/.37))
    with wave.open(str(path), 'wb') as w:
        w.setparams((2, 2, RATE, 0, 'NONE', ''))
        w.writeframes(np.rint(mixed*32766).astype('<i2').tobytes())
    return dict(samples=len(mixed), sample_rate=RATE, channels=2,
                gain=round(gain, 4), rms=round(rms(mixed), 6),
                peak=round(float(np.max(np.abs(mixed))), 6), limited=int(np.count_nonzero(mask)))
