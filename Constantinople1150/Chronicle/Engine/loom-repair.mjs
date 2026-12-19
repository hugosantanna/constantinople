// A playable study of a slipped band. One slipped pick duplicates the picks
// above and below. Unpick from the top, then alternate two sets of warps.
// No clock or skill gate. The caller decides which band and who keeps it.
import { THREADS, editThread, sampleDraft } from './loom.mjs';

const last = THREADS - 1;
export const FIND_ROWS = Object.freeze([18, 19, 20, 21, 22, 23]);
export const MARKS = Object.freeze(['match', 'sign']);
const odd = '5', even = 'a'; // alternating thread groups, numbered from 1 in the UI

export const liftFor = row => row % 2 ? even : odd;
export const fromLeft = row => row % 2 === 0;
export const parity = row => liftFor(row) === odd ? 'odd' : 'even';

export function startRepair(fault = 20) {
    if (![19, 20, 21].includes(fault)) throw RangeError('Pick must have a neighbour on both sides');
    return Object.freeze({ v: 1, fault, phase: 'locate', row: THREADS, mark: null });
}

function next(s, action, id) {
    switch (s.phase) {
        case 'locate':
            return action === 'find' && id === s.fault ? { phase: 'lift', row: s.fault } : null;
        case 'lift':
            return action === 'lift' && id === parity(s.row) ? { phase: 'pass' } : null;
        case 'pass':
            return action === 'pass' ? { phase: 'beat' } : null;
        case 'beat':
            return action === 'beat' ? {
                phase: s.row === last ? 'finished' : s.row + 1 === last ? 'choose' : 'lift',
                row: s.row + 1
            } : null;
        case 'choose':
            return action === 'mark' && MARKS.includes(id) ? { phase: 'lift', mark: id } : null;
        default:
            return null;
    }
}

export function progress(s, action, id) {
    const change = next(s, action, id);
    return change ? Object.freeze({ ...s, ...change }) : s;
}

export function undoPick(s) {
    const move = patch => Object.freeze({ ...s, ...patch });
    switch (s.phase) {
        case 'pass': return move({ phase: 'lift' });
        case 'beat': return move({ phase: 'pass' });
        case 'lift':
            if (s.mark) return move({ phase: 'choose', mark: null });
            if (s.row === s.fault) return startRepair(s.fault);
            break;
        case 'choose': break;
        default: return s;
    }
    return move({ row: s.row - 1, phase: 'beat' });
}

// Reconstruct rather than accepting mutable counters or a claimed draft.
// There are at most 17 legal steps, and no coordinates, rewards or timers.
export function readRepair(input) {
    if (typeof input === 'string') {
        if (input.length > 512) throw RangeError('Oversize repair');
        input = JSON.parse(input);
    }
    if (!input || input.v !== 1 || Object.keys(input).length !== 5) throw TypeError('Invalid repair');
    let s = startRepair(input.fault);
    for (let i = 0; i < 18; i++) {
        if (Object.keys(s).every(k => s[k] === input[k])) return s;
        switch (s.phase) {
            case 'locate': s = progress(s, 'find', s.fault); break;
            case 'lift': s = progress(s, 'lift', parity(s.row)); break;
            case 'choose': s = progress(s, 'mark', input.mark); break;
            case 'pass': case 'beat': s = progress(s, s.phase); break;
            default: throw TypeError('Unreachable repair');
        }
    }
    throw TypeError('Unreachable repair');
}

export function repairDraft(s) {
    const d = sampleDraft('bench');
    if (s.phase === 'locate') return editThread(d, 'lifts', s.fault, parseInt(liftFor(s.fault - 1), 16));
    return s.mark === 'sign' ? editThread(d, 'weft', last, 3) : d;
}
