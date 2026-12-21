"""Daphne, the Apollo bowls. Original synthesis for a fictional encounter (E).

From District, run python -B Tools/palace_lyre.py Art/Sound before import.
The three bronze strikes and the kithara answer are spatial mono one-shots.
Use unity playback pitch for D3, A3 and F-sharp 4 in equal temperament.
The gate starts 1.240 s into ApolloChord at the downstroke.
"""
import argparse
from io import BytesIO
from math import pi, tau
from pathlib import Path
import wave

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d


RATE = 32000
D, A, FS = (440. * 2.**(n / 12.) for n in (-19, -12, -3))
STRIKES = (
    # Key, Hz, pick point along the string, coupling delay, sound length.
    ('ApolloLow',  D,  .219, .10904, 2.94),
    ('ApolloMid',  A,  .187, .09555, 2.76),
    ('ApolloHigh', FS, .163, .08656, 2.60),
)
GATE = 1.240


def _time(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def _noise(t, rng, lo, hi):
    edge = signal.butter(3, (lo, hi), fs=RATE, btype='bandpass', output='sos')
    x = signal.sosfilt(edge, rng.standard_normal(t.size))
    return x / np.sqrt(np.mean(x*x))


def _put(track, at, sound, volume=1.):
    i = round(at * RATE)
    n = min(len(track) - i, len(sound))
    track[i:i+n] += sound[:n] * volume


def _bowl(t, hz, size, rng):
    """A mallet and a slightly asymmetric bronze rim with split modes."""
    x = np.zeros_like(t)
    u = t[:round(.165 * RATE)]
    click = _noise(u, rng, 1320.+350.*size, 9200.+1120.*size) * np.exp(-u/(.00454-.00076*size))
    grain = _noise(u, rng, 310., 3650.) * np.exp(-u/.013)
    hit = .309*click + .232*grain
    hit += .449*np.sin(tau*(154.+33.*size)*(u+.0013*(1.-np.exp(-u/.003)))) * np.exp(-u/.017)
    _put(x, 0., hit * (1.-np.exp(-u/.00021)))
    _put(x, .0067-.0011*size, hit, .128)
    # Upper modes vary with the bowl. The sustained note stabilises on
    # the same pitch as its string after the harder, brighter rim stroke.
    ratios = (
        (2.683, 4.091, 5.368,  7.17, 10.11, 14.34, 19.13),
        (2.734, 4.388, 5.553,  7.82, 10.86, 13.67, 18.78),
        (2.578, 4.127, 5.391,  7.65,  9.61, 13.22, 17.57),
    )[size]
    modes = [(1., .547, .414), (1.0044, .235, .521), (2.0008, .369, .309),
             (2.012, .162, .338), (.501, .196, .206), (4.012, .244, .273), (6.997, .182, .231)]
    for j, ratio in enumerate(ratios):
        gain = .429 / (1.+.246*j)**1.18
        fall = .364 / (1.+.245*j)
        modes.extend(((ratio, gain, fall), (ratio*1.0067, .405*gain, .72*fall)))
    for ratio, gain, decay in modes:
        u = t[:round(7.*decay*RATE)]
        phase = tau*ratio*hz*(u+.000048*(1.-np.exp(-u/.009)))
        v = np.sin(phase+rng.uniform(-.72,.72))
        x[:len(u)] += gain*v*(1.-np.exp(-u/.00084))*np.exp(-u/decay)
    return x


def _string(t, hz, pick, hold, rng):
    """Two transverse polarisations, a stiff string and a wooden bridge."""
    x = np.zeros_like(t)
    # Short pick scrape, bridge knock and the instrument's hollow body.
    u = t[:round(.210*RATE)]
    grain = _noise(u, rng, 930., 8210.)
    offset = max(1, round(pick*RATE/hz))
    grain[offset:] -= .58*grain[:-offset].copy()
    hand = .111*grain*np.exp(-u/.0072)
    for f, gain, fade in ((109., .139, .039), (176., .131, .027), (413., .109, .019)):
        hand += gain*np.sin(tau*f*u)*np.exp(-u/fade)
    x[:len(u)] = hand*(1.-np.exp(-u/.00043))

    # A little tension is released as the pick leaves. String dispersion
    # spreads the upper partials, which lose energy much faster at the bridge.
    bent = t + rng.uniform(.000097, .000188)*(1.-np.exp(-t/.033))
    split = rng.choice((-1., 1.))*rng.uniform(.0012, .0026)
    stiffness = .000029*(hz/220.)**.58
    for n in range(1, 49):
        freq = hz*n*np.sqrt(1.+stiffness*(n*n-1))
        if freq > 12000.:
            break
        amp = np.sin(pi*n*pick) / (np.sin(pi*pick)*n**1.34)
        amp *= rng.uniform(.92, 1.08) / (1.+(freq/5400.)**2)
        decay = hold/(1.+.095*(n-1)+.002*(n-1)**2)
        u = t[:round(7.*decay*RATE)]
        phase = tau*freq*bent[:len(u)] + rng.uniform(-.215, .215)
        tone = np.sin(phase)*np.exp(-u/decay)
        if n <= 8:
            across = np.sin((1.+split)*phase+.57)*np.exp(-u/(1.31*decay))
            tone += .238*across*(1.-np.exp(-u/.021))
        x[:len(u)] += amp*tone*(1.-np.exp(-u/(.00141/n**.35)))
    return x


def _answer(t, hz, rng):
    """Quiet sympathetic strings bloom after the direct pluck."""
    x = np.zeros_like(t)
    for ratio, gain, fall in ((.5,.149,.813), (1.0009,.187,.79),
                              (2.0021,.172,.625), (3.003,.115,.47)):
        phase = tau*hz*ratio*t+rng.uniform(-pi, pi)
        x += gain*np.sin(phase)*np.exp(-t/fall)
    return x*(1.-np.exp(-t/.099))


def _voice(track, at, index, rng, level=1., rim=1.031):
    _, hz, pick, gap, _ = STRIKES[index]
    t = _time(3.14)
    _put(track, at, _bowl(t,hz,index,rng), level*rim)
    _put(track, at+gap, _string(t,hz,pick,.548-.041*index,rng), level)
    _put(track, at+gap+.034, _answer(t,hz,rng), level)


def _courses(t, rng):
    """Slower rise as the broad bridge sets the unplayed string lengths ringing."""
    x = np.zeros_like(t)
    for f, body in ((D/2.,.455), (A/2.,.233), (D,.353), (A,.285),
                    (FS,.224), (A*2.,.131), (D*4.,.142)):
        scale = (D/f)**.173
        for n, colour in ((1,1.), (2,.397), (3,.127)):
            pitch = n*f*rng.uniform(.9986,1.0014)
            phase = tau*pitch*t + rng.uniform(-pi,pi)
            fall = np.exp(-t/(scale*(1.32-.21*n)))
            x += body*colour*np.sin(phase)*fall
    return x*(1.-np.exp(-t/.192))**2


def _chord(track, rng):
    # Three recognisable questions, a breath, then a downward stroke that
    # catches the open bass and octave courses alongside the recovered notes.
    for index, at in enumerate((.004, .342, .646)):
        _voice(track, at, index, rng, (.501,.671,.551)[index], .694)
    _put(track, GATE, _bowl(_time(3.68),D,0,rng), .565)
    t = _time(4.24)
    for dt, hz, gain, pick in (
            (.000, D/2., .809, .236), (.0154, A/2., .302, .209),
            (.0315, D, .825, .226), (.0482, A, .704, .191),
            (.0618, FS, .638, .203), (.0821, 2.*A, .336, .167),
            (.1061, 4.*D, .326, .188)):
        hold = .791*(D/hz)**.122
        _put(track, GATE+dt, _string(t,hz,pick,hold,rng), gain)
        _put(track, GATE+dt+.054, _answer(t,hz,rng), .91*gain)
    _put(track, GATE+.084, _courses(t,rng))


def _vault(track):
    """Early stone returns and a diffuse, darker low-frequency tail."""
    rng = np.random.default_rng(1527)
    t = _time(2.74)
    impulse = np.zeros_like(t)
    for delay, gain in ((.022,.185), (.036,-.132), (.052,.111), (.093,.090),
                        (.126,-.081), (.181,.057), (.243,-.043)):
        impulse[round(delay*RATE)] += gain
    impulse = signal.sosfilt(signal.butter(2, 5260., fs=RATE, output='sos'), impulse)
    u = np.maximum(0., t-.029)
    for lo, hi, decay, send in ((68.,346.,2.78,.274), (302.,2150.,2.33,.252),
                                (1860.,7810.,1.49,.155)):
        tap = _noise(t,rng,lo,hi)*np.exp(-u*6.908/decay)*(1.-np.exp(-u/.027))
        # Hold the in-band return steady across different filter widths.
        impulse += send*tap*np.sqrt(2.*(hi-lo)/(RATE*np.sum(tap*tap)))
    return track + signal.fftconvolve(track, impulse)[:len(track)]


def _render(index):
    single = index < len(STRIKES)
    rng = np.random.default_rng(99863+index)
    t = _time(STRIKES[index][4] if single else 5.4)
    x = np.zeros_like(t)
    if single:
        _voice(x,.004,index,rng)
    else:
        _chord(x,rng)
    x = _vault(x)
    x = signal.sosfilt(signal.butter(2, 38., fs=RATE, btype='highpass', output='sos'),x)
    fade = np.sin(.5*pi*np.clip((t[-1]-.009-t)/(.32 if single else .54),0.,1.))**2
    x *= fade
    target = (-20.55,-20.94,-21.51,-19.72)[index]
    x *= 10.**(target/20.) / np.sqrt(np.mean(x*x))
    # Peak look-ahead protects brief coincidences of the seven open courses.
    # The gain envelope reaches the ceiling before the peak itself.
    width = round(.004*RATE)
    peak = maximum_filter1d(np.abs(x), size=4*width+1)
    gain = .695 / np.maximum(.695, peak)
    for _ in range(2):
        gain = uniform_filter1d(gain, size=2*width+1)
    x *= gain
    if not np.isfinite(x).all() or np.max(np.abs(x)) > .696:
        raise ValueError('Check Apollo cue levels before encoding')
    dither = (rng.random(len(t))-rng.random(len(t)))*fade*(t>.003)
    return np.rint(32767.*x+dither).astype('<i2')


def generate(directory):
    """Write the four mono PCM sources and return per-cue mix measurements."""
    dest = Path(directory)
    dest.mkdir(parents=True,exist_ok=True)
    report = {}
    for i, key in enumerate([r[0] for r in STRIKES]+['ApolloChord']):
        pcm = _render(i)
        buf = BytesIO()
        with wave.open(buf,'wb') as wav:
            wav.setparams((1,2,RATE,len(pcm),'NONE',''))
            wav.writeframes(pcm.tobytes())
        path = dest/(key+'.wav')
        if not path.exists() or path.read_bytes()!=buf.getvalue():
            path.write_bytes(buf.getvalue())
        x = pcm.astype(float)/32768.
        report[key] = dict(seconds=len(x)/RATE,
                           peakDb=round(float(20.*np.log10(np.max(np.abs(x)))),2),
                           rmsDb=round(float(10.*np.log10(np.mean(x*x))),2))
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='District sound source directory')
    for name, data in generate(parser.parse_args().output).items():
        print(name,data)
