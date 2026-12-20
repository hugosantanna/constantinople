"""Match the 'One hit point' lesson to the exchanges in a native Duel capture."""
from dataclasses import dataclass

import yard_duel
from yard_reel_audio import SPF, source_mix


# Yard.tsv names the attacker even when the defender successfully parries.
# The last field comes from the attacker's action before the collision.
CONTACTS = (
    ('impact', 0, 'light'), ('impact', 1, 'light'), ('parry', 0, 'light'),
    ('block', 1, 'heavy'), ('impact', 0, 'light'), ('impact', 0, 'light'),
    ('parry', 1, 'light'), ('impact', 0, 'heavy'), ('impact', 1, 'light'),
    ('impact', 0, 'heavy'), ('break', 1, 'heavy'), ('break', 1, 'heavy'),
)
NAMES = ('Warden', 'Leon')
WEAPONS = ('sword', 'longsword')
REPEAT = 3  # One original frame shown three times at the native 30 Hz clock.
INTRO = 42  # Source frames
HOLD = 96   # Output frames on the paired contact
CREDIT = 138


def require(condition, message):
    if not condition:
        raise ValueError(f'Incompatible Duel. {message}. Use yard_duel.py for an uncut match.')


def frames(count):
    words = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')
    number = words[count] if 0 <= count < len(words) else str(count)
    return number + (' frame' if count == 1 else ' frames')


@dataclass(frozen=True)
class Contact:
    frame: int
    kind: str
    attacker: int
    action: str
    wind: int
    guard: int | None

    @property
    def lead(self):
        return self.frame - self.guard if self.guard is not None else None


@dataclass(frozen=True)
class Moment:
    start: int
    title: str
    lines: tuple[str, str]
    cues: tuple[tuple[int, str], tuple[int, str]]


@dataclass
class Lesson:
    fight: int
    score: int
    health: list[tuple[float, float]]
    strikes: list[Contact]
    moments: list[Moment]
    approach: int

    @property
    def preview(self):
        # Tease the first guard break, then return to the opening approach.
        return self.strikes[-2].frame - INTRO + 7

    @property
    def pair(self):
        return self.strikes[3], self.strikes[6]

    def replay(self, source):
        """Start of a native frame in the continuous third-speed section."""
        return (INTRO + source - self.fight) * REPEAT

    @property
    def study(self):
        return self.replay(self.score) + yard_duel.HOLD

    @property
    def freeze(self):
        return self.study + self.approach * REPEAT

    @property
    def end_card(self):
        return self.freeze + HOLD

    @property
    def length(self):
        return self.end_card + CREDIT

    def chapters(self):
        cuts = [(0, 'One hit point')]
        for i, name in [(0, 'Trading blows'), (2, 'The early block'), (4, 'Parry and counter'),
                        (6, 'One HP remains'), (8, 'Two guard breaks')]:
            cuts.append((self.replay(self.moments[i].start), name))
        return cuts + [(self.replay(self.score), 'Result'),
                       (self.study, 'Block and parry side by side'), (self.end_card, 'Next attempt')]


def read_contacts(events, actions, first, finish):
    """Pair each hit with the recorded windup, guard and swing on its own side."""
    winds, swings, contacts, ending = {}, {}, [], []
    for event in events:
        n, kind, side = int(event['frame']), event['kind'].lower(), int(event['actor'])
        if n < 0 or kind in ('step', 'breath', 'pulse'):
            continue
        require(first <= n <= finish and side in (0, 1), f'Unexpected combat cue at frame {n}')
        require(event['weapon'].lower() == WEAPONS[side] and event['spell'].lower() == 'none',
                f'Unexpected weapon or spell at frame {n}')
        if kind in ('down', 'lose'):
            ending.append((n, kind, side))
        elif kind == 'wind':
            require(side not in winds, f'Duplicate windup at frame {n}')
            winds[side] = n
        elif kind == 'swing':
            require(side in winds and side not in swings and winds[side] < n,
                    f'No matching windup at frame {n}')
            swings[side] = n
        else:
            require(swings.pop(side, None) == n, f'Unexpected {kind} or missing swing at frame {n}')
            wind = winds.pop(side)
            # Contact may have replaced the move with stagger or idle already.
            action = actions[n-1][side]
            i = len(contacts)
            require(i < len(CONTACTS) and (kind, side, action) == CONTACTS[i],
                    f'Contact {i+1} differs at frame {n} ({NAMES[side]} {action}, {kind})')
            require(all(pair[side] == action for pair in actions[wind:n]),
                    f'Interrupted {action} at frame {n}')
            guard = None
            if kind in ('block', 'parry', 'break'):
                # A broken guard is no longer active on the frame of impact.
                guard = n - int(kind == 'break')
                require(actions[guard][1-side] == 'block', f'No guard for {kind} at frame {n}')
                while guard > first and actions[guard-1][1-side] == 'block':
                    guard -= 1
            if kind == 'parry':
                require(actions[n][side] == 'stagger', f'No parry stagger at frame {n}')
            contacts.append(Contact(n, kind, side, action, wind, guard))
    require(len(contacts) == len(CONTACTS) and not winds and not swings, 'Incomplete exchanges')
    require(all(a.frame < b.frame for a, b in zip(contacts, contacts[1:])),
            'Expected separate contact frames')
    require(ending == [(finish, 'down', 0), (finish, 'lose', 1)] and contacts[-1].frame == finish,
            'Expected the second guard break to decide the round')
    return contacts


def check_health(hp, contacts):
    require(hp[0] == (160., 140.), 'Expected the Warden and Breaker starting health')
    require(hp[-1][0] == 0 and .1 <= hp[-1][1] <= 1, 'Leon did not win with one displayed HP')
    damage = {hit.frame: 1-hit.attacker for hit in contacts if hit.kind != 'parry'}
    for n in range(1, len(hp)):
        for side in (0, 1):
            before, after = hp[n-1][side], hp[n][side]
            valid = 0 <= after < before if damage.get(n) == side else before == after
            require(valid and round(after, 1) == after,
                    f'{NAMES[side]} health disagrees with the cue log at frame {n}')


def check_actions(actions, first, finish, hits):
    """Reject unlogged attacks, unrelated abilities and premature knockdowns."""
    allowed = {'idle', 'move', 'light', 'heavy', 'block', 'hit', 'stagger'}
    starts = set()
    for n, pair in enumerate(actions):
        if n < first:
            require(pair == ('idle', 'idle'), f'Unexpected action in the countdown at frame {n}')
        elif n >= finish:
            require(pair == ('down', 'idle'), f'Unexpected action after the decision at frame {n}')
        else:
            for side, action in enumerate(pair):
                require(action in allowed, f'Unexpected {action} at frame {n}')
                if action in ('light', 'heavy') and action != actions[n-1][side]:
                    starts.add((n, side, action))
    require(starts == {(h.wind, h.attacker, h.action) for h in hits},
            'Attack starts disagree with the cue log')


def make_lesson(rows, events, score):
    """Build timing and editorial copy from the validated 12-field native status rows."""
    require(all((r[2], r[6]) == WEAPONS for r in rows), 'Expected sword versus longsword')
    first = next(i for i, r in enumerate(rows) if r[-1] == 'fight')
    finish = next(i for i, r in enumerate(rows) if r[-1] == 'finish')
    hp = [(float(r[5]), float(r[9])) for r in rows]
    actions = [(r[3], r[7]) for r in rows]
    hits = read_contacts(events, actions, first, finish)
    check_health(hp, hits)
    check_actions(actions, first, finish, hits)
    opening, reply, turned, block, cut, second, parry, counter, race, last, broken, fall = hits
    require(actions[broken.frame][0] == 'stagger', 'Expected a stagger on the first guard break')
    require(parry.frame < counter.wind and actions[counter.frame-1][1] == 'stagger',
            'The heavy reply no longer lands during the stagger')
    recover = next((n for n in range(broken.frame+1, fall.wind) if actions[n][0] == 'move'), None)
    require(recover is not None, 'No recovery between the last two strikes')
    require(0 < parry.lead < min(block.lead, broken.lead, fall.lead),
            'The successful parry must start closer to impact than the three held guards')
    # Keep the preceding damage out of the comparison. Both views hit together.
    approach = min(22, block.frame-turned.frame-1, parry.frame-second.frame-1)
    require(approach >= block.lead+2, 'Too little space to compare the two guard starts')

    def loss(hit):
        side = 1-hit.attacker
        return f'{hp[hit.frame-1][side]-hp[hit.frame][side]:.1f}'

    def held(hit):
        return f'The shield rises {hit.lead} frames early.'

    def cue(hit, name):
        return hit.frame, name

    def guard(hit):
        return hit.guard, 'Shield up'

    delay = reply.frame-opening.frame
    require(0 < delay < turned.wind-reply.frame, 'The opening is no longer a quick exchange')
    stepping_back = any(r[7] == 'move' and float(r[10]) > float(rows[broken.frame][10])
                        for r in rows[broken.frame:recover])
    recovery = (('Leon steps back. The Warden', 'has time to lower the shield.') if stepping_back else
                ('The Warden recovers.', 'Leon winds up another strike.'))
    moments = [
        Moment(first, 'Trading blows', ('The Warden hits first. Leon', f'answers {frames(delay)} later.'),
               (cue(opening, 'Warden strikes'), cue(reply, 'Leon strikes'))),
        Moment(turned.wind-2, 'Leon parries', ('Leon turns the sword away.', 'The Warden staggers.'),
               ((turned.wind, 'Warden winds up'), cue(turned, 'Leon parries'))),
        Moment(block.guard-8, 'An early block', (held(block), f'The block still costs {loss(block)} HP.'),
               (guard(block), cue(block, 'Heavy strike'))),
        Moment(cut.frame, 'Two quick cuts', ('Two light strikes take Leon',
               f'from {hp[cut.frame-1][1]:.1f} to {hp[second.frame][1]:.1f} HP.'),
               (cue(cut, 'First cut'), cue(second, 'Second cut'))),
        Moment(parry.wind-1, 'A later guard', (f'{frames(parry.lead).capitalize()} before contact,',
               'the Warden raises the shield.'),
               (guard(parry), cue(parry, 'Warden parries'))),
        Moment((parry.frame+counter.frame)//2, 'The counter', ('Leon staggers. The heavy',
               f'counter takes {loss(counter)} HP.'), (cue(parry, 'Warden parries'), cue(counter, 'Counter lands'))),
        Moment(min(race.wind, last.wind), 'One hit point', ('Leon strikes first. The reply',
               f'leaves him at {hp[last.frame][1]:.1f} HP, shown as 1.'),
               (cue(race, 'Leon strikes'), cue(last, 'Warden strikes'))),
        Moment(last.frame+12, 'The windup', ('Watch the longsword rise.', 'Leon is preparing a heavy strike.'),
               ((broken.wind, 'Leon winds up'), guard(broken))),
        Moment(broken.guard, 'Guard broken', (f'The guard starts {broken.lead} frames early.',
               f'Leon breaks through for {loss(broken)} HP.'),
               (guard(broken), cue(broken, 'First break'))),
        Moment(fall.wind-17, 'A second chance', recovery,
               ((recover, 'Warden moves'), (fall.wind, 'Leon winds up'))),
        Moment(fall.guard-2, 'The last blow', (held(fall), 'This time the Warden falls.'),
               (guard(fall), cue(fall, 'Second break'))),
        Moment(fall.frame+19, 'The margin', ('Five hits each. Leon wins', f'with just {hp[-1][1]:.1f} HP left.'),
               (cue(broken, 'First break'), cue(fall, 'Second break'))),
    ]
    # The captions are brief but each still needs roughly two seconds.
    ends = [m.start for m in moments[1:]] + [score]
    for i, (m, end) in enumerate(zip(moments, ends)):
        a, b = (tick for tick, _ in m.cues)
        require(end-m.start >= 19 and a < b <= end, f'Incompatible timing near {m.title}')
        if i not in (5, 11):  # Counter and margin intentionally recall earlier contacts.
            require(m.start <= a, f'Missing first cue near {m.title}')
    return Lesson(first, score, hp, hits, moments, approach)


def read_take(folder):
    """Use the same native result, PNG and sound checks as the uncut delivery."""
    count, score, _ = yard_duel.timeline(folder)
    # Match the capture limits in Yard.ps1 before allocating the mix.
    require(145 <= count <= 2168 and count-score == yard_duel.HOLD,
            'Expected a full Duel with exactly 69 frames of score')
    report = (folder/'result.txt').read_text(encoding='utf-8-sig').splitlines()
    require(not any(row.startswith('camera=') and row != 'camera=Player' for row in report),
            'The coaching close-ups use the player camera. Use the uncut film for alternate angles.')
    require(f'PASS rehearsal frames={score+1} hits=5/5 parries=1/1' in report,
            'Expected five hits and a parry for each fighter')
    rows = [line.lower().split() for line in report if line.strip()[:1].isdigit()]
    if not (folder/'Yard.wav').is_file():
        raise ValueError('Missing native Yard.wav')
    ledger = {}
    signal = source_mix(folder, count, ledger)
    if ledger['native_mix'] != 'Yard.wav' or signal is None or len(signal) != count*SPF:
        raise ValueError('A frame-synchronized, non-silent Yard.wav is required')
    lesson = make_lesson(rows, ledger.pop('events'), score)
    shot = yard_duel.footage(folder, count, score+yard_duel.HOLD)
    return lesson, shot, signal, ledger
