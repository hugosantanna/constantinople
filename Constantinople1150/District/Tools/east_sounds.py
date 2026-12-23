"""Synthesize the East Gardens, old court and Boukoleon acoustic palette.

Invented acoustic dressing, grade D. All waveforms originate here. The game
positions these mono sources in the stereo field with its ordinary attenuation.
"""

import argparse
from io import BytesIO
from pathlib import Path
import wave

import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import maximum_filter1d, uniform_filter1d

RATE = 32000
TAU = 2.*np.pi

# Duration in seconds and intended RMS (dBFS). Several transient sounds have
# a deliberately high crest factor. Limit only the loudest coincidences.
CUES = {
    'LoopEastRill': (17.91, -20.7),
    'LoopEastFall': (16.37, -20.3),
    'LoopEastLap': (22.51, -21.6),
    'EastDrop': (1.23, -27.6), 'EastDrip': (1.62, -28.3),
    'EastFinch': (1.48, -23.3), 'EastThrush': (1.96, -23.8),
    'EastChirp': (3.74, -24.8), 'EastTrill': (3.21, -25.1),
    'EastGullA': (2.48, -23.5), 'EastGullB': (1.93, -23.7),
    'EastTow': (1.91, -24.5), 'EastFender': (1.63, -26.2),
    'EastRigging': (2.24, -26.3), 'EastSpall': (1.52, -28.1),
    'EastSluice': (2.08, -22.5), 'EastLatch': (1.92, -24.3),
}


def _time(n):
    return np.arange(n)/RATE


def _window(x, second, span):
    start = round(second*RATE)
    return x[start:start+round(span*RATE)]


def _noise(t, rng, low, high):
    sos = signal.butter(2, (low, high), fs=RATE, btype='bandpass', output='sos')
    n = signal.sosfilt(sos, rng.standard_normal(len(t)))
    return n/max(1.e-9, np.std(n))


def _swell(t, rng, step):
    """Independent, slowly drifting positive envelopes without regular beats."""
    knots = np.arange(0., t[-1]+2.*step, step)
    return PchipInterpolator(knots, rng.uniform(.58, 1.28, len(knots)))(t)


def _pulse(t, attack, decay):
    return -np.expm1(-t/attack)*np.exp(-t/decay)


def _bubble(x, at, hz, gain, rng, decay=.009, bend=None):
    # Rising resonance of a changing air pocket. A short broadband
    # impact precedes the ringing part of a drip or breaking wave.
    y = _window(x, at, 7.*decay)
    t = _time(len(y))
    sweep = rng.uniform(.011, .064) if bend is None else bend
    phase = (TAU*hz)*t*(1.+sweep*t/decay)
    y += gain*_pulse(t, .00042, decay)*(
        np.sin(phase)+.15*np.sin(1.97*phase)+.24*rng.standard_normal(len(y))*np.exp(-t/.002))


def _spray(x, rng, density, body):
    # Small splashes scatter on either side of the principal flow noise.
    for at in rng.uniform(0., len(x)/RATE, round(len(x)/RATE*density)):
        hz = np.exp(rng.uniform(np.log(body), np.log(4100.)))
        gain = rng.uniform(.04, .98)**2
        _bubble(x, at, hz, gain, rng, .0027+2.7/hz)


def _stream(x, rng, fall):
    t = _time(len(x))
    lo = _noise(t, rng, 115, 510)*_swell(t, rng, .19)
    mid = _noise(t, rng, 360, 1950)*_swell(t, rng, .044)
    top = _noise(t, rng, 1750, 8900)*_swell(t, rng, .023)
    if fall:
        x += .38*lo+.27*mid+.235*top
        _spray(x, rng, 415., 290.)
    else:
        x += .126*lo+.182*mid+.103*top
        _spray(x, rng, 305., 550.)
    x *= .36+.64*_swell(t, rng, .56)


def _lap(x, rng):
    t = _time(len(x))
    # Low reflection under the quay, with spray on the leading edge
    # and an independently timed wash retreating between the stones.
    x += .16*_noise(t, rng, 95, 395)*_swell(t, rng, .71)
    x += .065*_noise(t, rng, 380, 1520)*_swell(t, rng, .27)
    at = .02
    while at < t[-1]-.04:
        y = _window(x, at, 2.58)
        u = _time(len(y))
        size = rng.uniform(.48, 1.22)
        wash = _pulse(u, rng.uniform(.077, .24), rng.uniform(.37, .74))
        foam = _pulse(u, rng.uniform(.12, .29), rng.uniform(.22, .38))
        y += size*(wash*_noise(u, rng, 117, 780)*.71 + foam*_noise(u, rng, 870, 6100)*.39)
        z = np.zeros_like(y)
        _spray(z, rng, 121., 258.)
        y += size*wash*z*1.58
        at += rng.uniform(.68, 1.8)


def _landing(x, rng, at, hz, level):
    y = _window(x, at, .32)
    t = _time(len(y))
    y += level*(.108*_pulse(t, .00096, .017)*_noise(t, rng, 430, 2800)+
                .076*_pulse(t, .0027, .034)*_noise(t, rng, 1640, 7680)+
                .115*_pulse(t, .002, .021)*_noise(t, rng, 153, 615))
    _bubble(y, .003, hz, level*.81, rng, .0136, .053)
    _bubble(y, .009, hz*.59, level*.34, rng, .022, .039)
    for _ in range(13):
        _bubble(y, rng.exponential(.021), rng.uniform(710., 3900.),
                level*rng.uniform(.055, .15), rng, rng.uniform(.002, .006))


def _drops(x, rng, second):
    # Distinct cavity responses at the fountain and at a damp stone lip.
    hits = [(.055, 870, .83), (.31, 1340, .24), (.82, 1150, .58)] if second else [
        (.037, 1630, .74), (.124, 810, 1.), (.203, 2350, .22)]
    for at, hz, strength in hits:
        _landing(x, rng, at, hz, strength)


def _call(x, rng, at, length, pitch, level, gull):
    y = _window(x, at, length)
    t = _time(len(y))
    f = PchipInterpolator(np.linspace(0., length, len(pitch)), pitch)(t)
    f *= 1.+.013*np.sin(TAU*rng.uniform(14., 23.)*t)+.003*_noise(t, rng, 30., 220.)
    if gull:
        f *= 1.+.026*_noise(t, rng, 8., 26.)+.017*_noise(t, rng, 60., 95.)
    phase = TAU*np.cumsum(f)/RATE
    # The gull has a coarse, asymmetric reed-like buzz, the orchard
    # birds a cleaner whistle with a soft rush of air at the onset.
    if gull:
        phase += .19*np.sin(TAU*82.*t)+.085*_noise(t, rng, 110., 650.)
        voice = np.sin(phase)+.68*np.sin(2.*phase+.35)+.38*np.sin(3.*phase+.7)
        voice += .19*np.sin(4.*phase)+.13*np.sin(5.*phase)+.064*np.sin(6.*phase)
        voice *= .81+.13*np.sin(TAU*44.*t)+.22*_noise(t, rng, 15., 90.)
        voice += .142*_noise(t, rng, 420., 3680.)+.073*_noise(t, rng, 2950., 6710.)
    else:
        voice = np.sin(phase)+.114*np.sin(2.*phase)+.03*np.sin(3.*phase)
        voice += .04*_noise(t, rng, 1900., 6050.)
    y += level*voice*np.sin(np.pi*t/length)**.86*_swell(t, rng, .032 if gull else .023)


_PHRASES = {
    'EastFinch': [
        (.048, .13, (2450, 3230, 3140, 2490), .75),
        (.238, .105, (2780, 3700, 2750), 1.),
        (.52, .154, (2500, 3120, 3430, 2240), .86),
        (.72, .092, (3160, 3820, 2660), .67),
        (.847, .078, (3640, 3230, 2440), .51)],
    'EastThrush': [
        (.04, .284, (1740, 2380, 2310, 1800, 2020), 1.),
        (.488, .251, (1520, 1850, 2240, 1920), .85),
        (.957, .117, (1890, 2540, 1860), .71),
        (1.10, .128, (2020, 2570, 1780), .84),
        (1.24, .156, (1810, 2160, 1700), .53)],
    'EastGullA': [
        (.049, .521, (610, 970, 1050, 902, 690), .62),
        (.768, .806, (722, 1190, 1150, 1110, 949, 570), 1.),
        (1.677, .218, (676, 843, 546), .45)],
    'EastGullB': [
        (.039, .884, (590, 950, 1160, 1170, 1070, 850, 530), 1.),
        (1.15, .262, (710, 870, 670), .48)]
}


def _insects(x, rng, trill):
    # A single individual. The player hears changing positions between
    # phrases, not a bed of insects everywhere in the district.
    at = .055
    carrier = 3750. if trill else 4510.
    while at < len(x)/RATE-.43:
        count = int(rng.integers(6, 10) if trill else rng.integers(3, 5))
        level = rng.uniform(.49, 1.)
        for n in range(count):
            y = _window(x, at, rng.uniform(.018, .027))
            t = _time(len(y))
            f = carrier*rng.uniform(.982, 1.01)*(1.-.027*t/t[-1])
            phase = TAU*np.cumsum(f)/RATE
            pulse = np.sin(np.pi*t/(len(t)/RATE))**1.38
            y += level*pulse*(.7+.3*np.sin(np.pi*n/count))*(
                np.sin(phase)+.08*np.sin(2.*phase)+.065*rng.standard_normal(len(t)))
            at += rng.uniform(.030, .036) if trill else rng.uniform(.039, .048)
        at += rng.uniform(.43, .97) if trill else rng.uniform(.205, .468)


_WOOD = ((102, .65, .129), (177, 1., .099), (286, .46, .075),
         (361, .39, .067), (630, .38, .031), (947, .25, .024))
_STONE = ((544, .44, .036), (885, .85, .033), (1532, .79, .075),
          (2127, .51, .054), (3370, .34, .034), (4510, .33, .014))


def _strike(x, rng, at, tune, strength, body=_WOOD):
    y = _window(x, at, .61)
    t = _time(len(y))
    # Contact at several points as the striking surfaces find their seat.
    stone = body is _STONE
    y += strength*(.73*_noise(t, rng, 620., 7920.)*_pulse(t, .00017, .005) +
                   .6*_noise(t, rng, 186., 1910.)*_pulse(t, .00048, .013))
    for hz, gain, decay in body:
        f = hz*tune*rng.uniform(.972, 1.02)
        env = _pulse(t, .00069, (.47 if stone else .65)*decay)
        y += strength*gain*env*((.81 if stone else .43)*np.sin(TAU*f*t)+.283*_noise(t, rng, f*.74, f*1.24))
    for _ in range(5):
        z = _window(y, rng.uniform(.001, .031), .064)
        u = _time(len(z))
        z += strength*rng.uniform(.06, .29)*_noise(u, rng, 1430., 6210.)*_pulse(u, .00021, .006)


def _strain(x, rng, at, span, level, tune):
    # Hemp fibres alternately gripping and slipping against timber.
    # Each tiny displacement excites a different set of wood resonances.
    y = _window(x, at, span)
    t = _time(len(y))
    rub = _noise(t, rng, 240., 1350.)*.113+_noise(t, rng, 1710., 4720.)*.064
    rub *= _swell(t, rng, .039)
    point = .003
    while point < span-.031:
        speed = np.sin(np.pi*point/span)**2
        z = _window(rub, point, .093)
        u = _time(len(z))
        h = tune*rng.uniform(.88, 1.12)*(1.+speed*.16)
        energy = rng.uniform(.38, 1.08)
        z += energy*_noise(u, rng, 380, 4990)*_pulse(u, .00024, .0047)*.64
        for hz, gain, decay in [(204, .67, .009), (475, 1., .009), (916, .46, .007), (1709, .28, .005)]:
            z += energy*gain*_pulse(u, .00048, decay)*np.sin(TAU*hz*h*u)
        point += rng.uniform(.021, .043)*(1.-.53*speed)
    y += level*rub*np.sin(np.pi*t/span)**1.22


def _work(x, rng, key):
    if key == 'EastTow':
        _strain(x, rng, .054, .641, .74, .83)
        _strain(x, rng, .672, .244, .47, .91)
        _strain(x, rng, 1.12, .323, .21, .82)
    elif key == 'EastFender':
        _strike(x, rng, .056, .68, .73)
        _strain(x, rng, .041, .428, .126, .69)
        _strike(x, rng, .417, .74, .34)
        _strike(x, rng, .623, .93, .135)
    elif key == 'EastRigging':
        _strain(x, rng, .043, 1.362, .108, 1.47)
        for at, tune, gain in [(.188, 2.1, .76), (.343, 2.19, .28), (1.218, 1.91, .54)]:
            _strike(x, rng, at, tune, gain)
    elif key == 'EastSpall':
        for at, tune, gain in [(.06, .58, .74), (.27, .82, .33), (.388, 1.13, .18), (.619, .83, .21)]:
            _strike(x, rng, at, tune, gain, _STONE)
            y = _window(x, at, .35)
            t = _time(len(y))
            y += gain*_pulse(t, .004, .043)*_noise(t, rng, 1190., 7900.)*.18
        for _ in range(13):
            at = rng.uniform(.208, .942)
            _strike(x, rng, at, rng.uniform(.85, 1.46), rng.uniform(.027, .109), _STONE)
    elif key == 'EastSluice':
        _strike(x, rng, .042, 1.61, .71)
        _strain(x, rng, .079, .453, .28, 1.13)
        _strike(x, rng, .492, .94, .52)
        flow = _window(x, .246, 1.834)
        t = _time(len(flow))
        _stream(flow, rng, True)
        flow *= .91*_pulse(t, .208, .679)
    elif key == 'EastLatch':
        _strain(x, rng, .02, .342, .19, .78)
        _strike(x, rng, .28, .91, .93)
        _strike(x, rng, .371, 1.74, .28)
        for at, hz in [(.496, 630), (.789, 960), (1.228, 713)]:
            _landing(x, rng, at, hz, .24)
        tail = _window(x, .301, .665)
        _spray(tail, rng, 230., 450.)
        tail *= .81*_pulse(_time(len(tail)), .021, .128)
    else:
        raise KeyError(key)


def _render(key):
    duration, target = CUES[key]
    loop = key.startswith('Loop')
    n = round(duration*RATE)
    overlap = round(1.10*RATE) if loop else 0
    x = np.zeros(n+overlap)
    # Each cue has its own stream so adding an event leaves existing
    # waveforms byte-identical. No game or player RNG is involved.
    rng = np.random.default_rng(int.from_bytes(key.encode('ascii'), 'little'))
    if key == 'LoopEastRill' or key == 'LoopEastFall':
        _stream(x, rng, key == 'LoopEastFall')
    elif key == 'LoopEastLap':
        _lap(x, rng)
    elif key in ('EastDrop', 'EastDrip'):
        _drops(x, rng, key == 'EastDrip')
    elif key in _PHRASES:
        for note in _PHRASES[key]:
            _call(x, rng, *note, key.startswith('EastGull'))
    elif key in ('EastChirp', 'EastTrill'):
        _insects(x, rng, key == 'EastTrill')
    else:
        _work(x, rng, key)

    if not loop:
        # Sparse, darkened early returns. A longer cluster for the dry
        # walls, very little reflection on the open water and in foliage.
        court = key == 'EastSpall' or key == 'EastDrip'
        dull = signal.sosfilt(signal.butter(2, 3520., fs=RATE, output='sos'), x)
        count, decay, strength = (104, .113, .087) if court else (42, .072, .043)
        for _ in range(count):
            delay = rng.uniform(.017, decay*4.7)
            shift = round(RATE*delay)
            amount = strength*np.exp(-delay/decay)*rng.choice((-1., 1.))
            x[shift:] += amount*dull[:-shift]

    x = signal.sosfilt(signal.butter(2, 62., fs=RATE, btype='highpass', output='sos'), x)
    fade = 1.
    if loop:
        # Cross the continuation back into the head. The last and first
        # samples follow each other in the unedited signal at the splice.
        phi = np.linspace(0., .5*np.pi, overlap)
        x[:overlap] = x[n:]*np.cos(phi)+x[:overlap]*np.sin(phi)
        x = x[:n].copy()
    else:
        t = _time(n)
        fade = np.sin(.5*np.pi*np.clip((t[-1]-t-.002)/.211, 0., 1.))**2
        fade *= np.minimum(1., t/.005)
        x *= fade
    x *= 10.**(target/20.)/np.sqrt(np.mean(x*x))
    # Subtle peak protection with four milliseconds of look-ahead.
    if np.max(np.abs(x)) > .747:
        w = round(.004*RATE)
        peak = maximum_filter1d(np.abs(x), size=4*w+1)
        gain = .747/np.maximum(.747, peak)
        for _ in range(2):
            gain = uniform_filter1d(gain, size=2*w+1)
        x *= gain
    if not np.isfinite(x).all() or np.max(np.abs(x)) > .748:
        raise ValueError('Check East Gardens cue '+key)
    x = 32767.*x+(rng.random(n)-rng.random(n))*fade
    return np.rint(x).astype('<i2')


def generate(directory):
    """Write only changed mono 16-bit sources, returning the mix audit."""
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    report = {}
    for key in CUES:
        pcm = _render(key)
        buf = BytesIO()
        with wave.open(buf, 'wb') as out:
            out.setparams((1, 2, RATE, len(pcm), 'NONE', ''))
            out.writeframes(pcm.tobytes())
        path = folder/(key+'.wav')
        if not path.exists() or path.read_bytes() != buf.getvalue():
            path.write_bytes(buf.getvalue())
        x = pcm.astype(float)/32768.
        report[key] = dict(seconds=len(x)/RATE,
                           peakDb=round(float(20.*np.log10(np.max(np.abs(x)))), 2),
                           rmsDb=round(float(10.*np.log10(np.mean(x*x))), 2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Sound source directory')
    for name, values in generate(parser.parse_args().output).items():
        print(name, values)
