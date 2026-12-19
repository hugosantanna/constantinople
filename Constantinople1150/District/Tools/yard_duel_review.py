"""Make One hit point from a compatible 1080p Bronze Yard Duel capture."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

import yard_duel as duel
import yard_reel as reel
import yard_reel_audio as audio
from yard_duel_review_art import pictures
from yard_duel_review_data import INTRO, NAMES, REPEAT, read_take

OUTPUT = reel.DEFAULT / 'Constantinople-1150-Duel-Review.mp4'
RATE, SPF = audio.RATE, audio.SPF


def mix(lesson, signal):
    """Slow the native stereo mix and retain the sharp attack of each contact.

    Each contact starts on the same 30 Hz tick as its image. Fold in only
    the bright onset of that hit at the original pitch, stopping before
    the next one. The quieter stretched tail continues below it.
    """
    high = sosfilt(butter(2, 460, fs=RATE, btype='highpass', output='sos'),
                   signal, axis=0).astype(np.float32)
    slow = resample_poly(signal, REPEAT, 1, axis=0)*.82
    frames = [h.frame for h in lesson.strikes]
    for frame, following in zip(frames, frames[1:] + [lesson.score]):
        src = frame*SPF
        start = src*REPEAT
        n = min(8, following-frame)*SPF
        if audio.rms(signal[src:src+SPF]) < .0001:
            raise ValueError(f'Missing contact sound at source frame {frame}')
        window = np.cos(np.linspace(0, np.pi/2, n))[:, None]**2
        slow[start:start+n] += high[src:src+n]*(window*.78)
    out = np.zeros((lesson.length*SPF, 2), np.float32)

    def put(at, first, stop, gain=1., tail=.12):
        samples = slow[first*SPF*REPEAT:stop*SPF*REPEAT].copy()*gain
        fade = min(len(samples)//2, int(RATE*.04))
        samples[:fade] *= np.linspace(0, 1, fade)[:, None]
        fade = min(len(samples)//2, int(RATE*tail))
        samples[-fade:] *= np.linspace(1, 0, fade)[:, None]
        audio.lay(out, samples, at*SPF)

    put(0, lesson.preview, lesson.preview+INTRO, .89, .3)
    put(lesson.replay(lesson.fight), lesson.fight, lesson.score)
    out[lesson.replay(lesson.score)*SPF:lesson.study*SPF] = signal[
        lesson.score*SPF:(lesson.score+duel.HOLD)*SPF]
    # Align those two recorded contacts. Each side can ring into the freeze
    # until the next strike would sound off screen.
    block, parry = lesson.pair
    put(lesson.study, block.frame-lesson.approach, lesson.strikes[4].frame,
        np.array([.8, .17], np.float32), .4)
    put(lesson.study, parry.frame-lesson.approach, lesson.strikes[7].frame,
        np.array([.17, .8], np.float32), .62)
    for name, level in [('LoopVoices1', .011), ('LoopBreeze', .026)]:
        bed = audio.native(name)
        for start in range(0, len(out), len(bed)):
            audio.lay(out, bed*level, start)
    return out*1.18


def encode_picture(stage, files, lesson, threads):
    """Stream RGB plates into the encoder without writing a second PNG set."""
    path = stage/'Picture.mp4'
    cuts = ','.join(str(frame/reel.FPS) for frame, _ in lesson.chapters())
    args = [reel.tool('ffmpeg'), '-v', 'error', '-nostdin', '-y', '-threads', '1',
            '-filter_threads', '1', '-f', 'rawvideo', '-pixel_format', 'rgb24',
            '-s', '1920x1080', '-framerate', str(reel.FPS), '-i', 'pipe:0',
            '-vf', 'scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos,format=yuv420p',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-threads', str(threads),
            '-x264-params', 'lookahead-threads=1', '-colorspace', 'bt709', '-color_primaries', 'bt709',
            '-color_trc', 'bt709', '-force_key_frames', cuts, str(path)]
    written = 0
    with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
        for image, repeat in pictures(files, lesson):
            if image.mode != 'RGB' or image.size != reel.FRAME:
                raise ValueError(f'Wrong picture format at output frame {written}')
            rgb = image.tobytes()
            for _ in range(repeat):
                process.stdin.write(rgb)
            written += repeat
            if written//300 != (written-repeat)//300:
                print(f'  Encoded {written} of {lesson.length} frames', flush=True)
    if process.returncode or written != lesson.length:
        raise ValueError(f'Incomplete picture after {written} frames, FFmpeg exit {process.returncode}')
    return path


def mux(stage, video, stereo, lesson, threads):
    chapters = stage/'Chapters.ffmeta'
    clock = lesson.chapters()
    records = [';FFMETADATA1']
    for (at, title), (stop, _) in zip(clock, clock[1:] + [(lesson.length, '')]):
        records.append(f'[CHAPTER]\nTIMEBASE=1/{reel.FPS}\nSTART={at}\nEND={stop}\ntitle={title}')
    chapters.write_text('\n'.join(records)+'\n', encoding='utf-8')
    movie = stage/'Review.mp4'
    comment = ('The Bronze Yard, Veteran. Warden with scripted inputs against Leon, the live trainer. '
               f'Replay at one-third speed. Source frames {lesson.fight} to {lesson.score-1} '
               'in order. No interpolation.')
    reel.ffmpeg('-i', video, '-i', stereo, '-i', chapters, '-map', '0:v:0', '-map', '1:a:0',
                '-map_chapters', '2', '-c:v', 'copy', '-c:a', 'aac', '-threads', threads,
                '-b:a', '224k', '-ar', RATE, '-ac', 2, '-metadata', 'artist='+duel.ARTIST,
                '-metadata', 'title=One hit point | Constantinople 1150', '-metadata', 'comment='+comment,
                '-movflags', '+faststart', movie)
    return movie


def verify(movie, lesson, threads):
    stats = reel.probe(movie, lesson.length)
    info = json.loads(subprocess.check_output([reel.tool('ffprobe'), '-v', 'error', '-show_streams',
                                              '-show_chapters', '-show_format', '-of', 'json', str(movie)]))
    sound = [s for s in info['streams'] if s['codec_type'] == 'audio']
    if len(sound) != 1 or info['format']['tags'].get('artist') != duel.ARTIST:
        raise ValueError('Missing or duplicate soundtrack or missing game credits')
    track = sound[0]
    if (track['codec_name'], track['channels'], int(track['sample_rate'])) != ('aac', 2, RATE):
        raise ValueError('Expected stereo AAC at 48 kHz')
    for stream in info['streams']:
        if stream['codec_type'] in ('audio', 'video') and (
                abs(float(stream['start_time'])) > .001 or
                abs(float(stream['duration'])-lesson.length/reel.FPS) > .022):
            raise ValueError('Movie streams lost the capture clock')
    cuts = lesson.chapters()
    if len(info['chapters']) != len(cuts):
        raise ValueError('Missing review chapters')
    for (n, title), saved in zip(cuts, info['chapters']):
        if abs(float(saved['start_time'])-n/reel.FPS) > .002 or title != saved['tags']['title']:
            raise ValueError(f'Bad chapter timing for {title}')
    # The shared meter also prints a caption summary for the feature reel.
    with redirect_stdout(StringIO()):
        stats.update(reel.verify_delivery(movie, (), threads))
    stats.update(audio_seconds=float(track['duration']), sha256=reel.digest(movie))
    return stats


def receipt(lesson, take, native):
    events = []
    for contact in lesson.strikes:
        n = contact.frame
        events.append(dict(frame=n, movie_frame=lesson.replay(n), kind=contact.kind,
                           attacker=NAMES[contact.attacker], defender=NAMES[1-contact.attacker],
                           guard_start=contact.guard, windup=contact.wind, action=contact.action,
                           hp_before=lesson.health[n-1], hp_after=lesson.health[n]))
    inputs = {name: reel.digest(take.folder/name)
              for name in ['result.txt', 'stamps.tsv', 'Yard.tsv', 'Yard.wav']}
    return dict(input_frames=take.count, png_sha256=take.digest, source_sha256=inputs, native=native,
                hp_order=NAMES, contacts=events, repeat=REPEAT, replay_source=lesson.fight,
                result_source=lesson.score, study_source=[hit.frame for hit in lesson.pair],
                freeze_frame=lesson.freeze, frames=lesson.length, chapters=lesson.chapters())


def review(folder, output=OUTPUT, threads=2, check=False):
    output = output.resolve()
    if output.suffix.lower() != '.mp4':
        raise ValueError('Choose an MP4 output')
    lesson, take, signal, native = read_take(folder.resolve())
    audit = receipt(lesson, take, native)
    print(f'Duel {take.count} frames, replay {lesson.fight}–{lesson.score-1}, '
          f'review {lesson.length} frames ({lesson.length/reel.FPS:.2f} s)', flush=True)
    result = {'impact': 'takes a hit', 'parry': 'parries', 'block': 'blocks', 'break': 'loses guard'}
    print('  Frame  Attacker        Defender              HP Warden / Leon')
    for hit in lesson.strikes:
        outcome = f'{NAMES[1-hit.attacker]} {result[hit.kind]}'
        print(f'  {hit.frame:5d}  {NAMES[hit.attacker]:7} {hit.action:5}   {outcome:20}  '
              f'{lesson.health[hit.frame][0]:8.1f} / {lesson.health[hit.frame][1]:5.1f}')
    stereo = mix(lesson, signal)
    if check:
        return audit
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='DuelReview-', dir=output.parent) as temp:
        stage = Path(temp)
        track = stage/'Stereo.wav'
        audit['mix'] = audio.export(track, [stereo])
        if audit['mix']['samples'] != lesson.length*SPF:
            raise ValueError('The mix lost the replay clock')
        video = encode_picture(stage, take.files, lesson, threads)
        movie = mux(stage, video, track, lesson, threads)
        audit['movie'] = verify(movie, lesson, threads)
        notes = stage/'Review.json'
        notes.write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
        movie.replace(output)
        notes.replace(output.with_suffix('.json'))
    print(f"{output}  {audit['movie']['integrated_lufs']} LUFS, {audit['movie']['peak_dbtp']} dBTP")
    return audit


def main(argv=None):
    p = ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--group', help='Capture group passed to Yard.ps1')
    source.add_argument('--take', type=Path, help='Folder containing Duel PNGs and stamps.tsv')
    p.add_argument('--check', action='store_true', help='Check the source sequence and mix without writing files')
    p.add_argument('--output', type=Path, default=OUTPUT)
    p.add_argument('--threads', type=int, choices=range(1, 17), default=2)
    args = p.parse_args(argv)
    folder = args.take or reel.find_group([args.group], 'Duel')[0]/'Duel'
    review(folder, args.output, args.threads, args.check)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, OSError, ValueError, wave.Error, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
