# SPDX-License-Identifier: Apache-2.0
"""Recalculate the reported timings from anonymous measurements with Python 3."""
import csv
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / 'data' / (name + '.csv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def change(before, after):
    return (after / before - 1) * 100


def speed():
    rows = read('flint')
    print('Flint Q8  |  rates in tokens/s, elapsed times in seconds')
    for task in ('short', 'long-chat', 'long-raw'):
        group = [r for r in rows if r['workload'] == task]
        before, after = sorted(group, key=lambda r: r['build'] != 'control')
        if len({(r['prompt_tokens'], r['output_tokens']) for r in group}) != 1:
            raise ValueError('Mismatched lengths for ' + task)
        a, b = (float(r['tokens_per_s']) for r in (before, after))
        print(f'{task:11} speed {a:.2f} -> {b:.2f} ({change(a,b):+.2f}%)')
        for key in ('first_stream_s', 'total_s'):
            if before[key] and after[key]:
                a, b = (float(r[key]) for r in (before, after))
                print(f'  {key:15} {a:.4f} -> {b:.4f} ({1000*(b-a):+.1f} ms)')


def chart(pairs):
    """Write a self-contained scatter plot with the same scale on both axes."""
    wins = sum(a > b for a, b in pairs)
    loss = max(b-a for a, b in pairs)
    before = sum(a for a, b in pairs)
    after = sum(b for a, b in pairs)
    if max(max(pair) for pair in pairs) > 14:
        raise ValueError('The fixed chart axes need rescaling')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 528" width="1000" height="528" role="img">',
           f'<title>{wins} of {len(pairs)} paired sends showed the answer sooner.</title>',
           '<desc>Each point compares one send in two builds. Below the diagonal means the updated build was faster.</desc>',
           '<rect width="1000" height="528" rx="14" fill="#101e2a"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#f4f8ff">']

    def label(x, y, text, size=16, fill='#d4e2ee', weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')

    def line(x1, y1, x2, y2, color):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}"/>')

    for tick in range(0, 15, 2):
        x, y = 70 + tick*28, 448 - tick*28
        line(70, y, 462, y, '#304352')
        line(x, 56, x, 448, '#304352')
        label(55, y+5, tick, 14, anchor='end')
        label(x, 473, tick, 14, anchor='middle')
    label(70, 36, 'Updated wait (s)', 16)
    label(266, 506, 'Original wait (s)', 16, anchor='middle')
    line(70,448,462,56,'#91a8bd')
    label(98,102,'Above the line',15)
    label(98,125,'Longer wait',16,'#ffb171',700)
    for a, b in sorted(pairs, key=lambda p: p[1]-p[0]):
        color = '#55e6c2' if b < a else '#ffb171'
        svg.append(f'<circle cx="{70+a*28:.3f}" cy="{448-b*28:.3f}" r="5" fill="{color}" '
                   f'fill-opacity=".86" stroke="#101e2a" stroke-width="1.1"><title>{a:.3f} s to {b:.3f} s</title></circle>')
    label(423,406,'Shorter wait',16,'#55e6c2',700,'end')
    line(500,48,500,480,'#304352')
    label(541,73,'PHOENIX   /   BERNARD     •     GEMMA 4',15,'#9cb7cc',700)
    label(541,130,'Time to first answer',33,'#f4f8ff',700)
    label(541,166,'From Send to visible text in the app',19)
    label(541,253,f'{wins} of {len(pairs)}',51,'#55e6c2',700)
    label(541,290,'paired sends showed text sooner.',20)
    label(541,330,f'The one slower reply added {loss:.3f} s.',17,'#ffb171')
    line(541,366,947,366,'#304352')
    label(541,416,f'{before-after:.2f} seconds saved',27,'#f4f8ff',700)
    label(541,452,f'{before:.2f} s to {after:.2f} s across all pairs',18)
    svg.append('</g></svg>')
    (ROOT / 'wait.svg').write_text('\n'.join(svg) + '\n', encoding='utf8')


def application():
    rows = read('bernard')
    if len(rows) != 103 or len({r['pair'] for r in rows}) != len(rows):
        raise ValueError('Expected 103 distinct pairs')
    pairs = [(float(r['before_seconds']), float(r['after_seconds'])) for r in rows]
    print('\nGemma 4  |  time from Send to visible answer')
    print('Faster', sum(a > b for a, b in pairs), 'slower', sum(a < b for a, b in pairs))
    for key in ('seconds', 'prefill', 'decode', 'expert_gb'):
        a, b = (sum(float(r[s+'_'+key]) for r in rows) for s in ('before','after'))
        print(f'{key:10} {a:.3f} -> {b:.3f} ({change(a,b):+.2f}%, delta {b-a:+.3f})')
    for side in ('before','after'):
        waits = sorted(float(r[side+'_seconds']) for r in rows)
        med = statistics.median(waits)
        p90 = waits[math.ceil(.9*len(waits))-1]
        passed = sum(r[side+'_grade']=='pass' for r in rows)
        calls = sum(int(r[side+'_calls']) for r in rows)
        print(f'{side:8} median {med:.3f} s, p90 {p90:.3f} s, {passed} passes, {calls} calls')
    if '--chart' in sys.argv:
        chart(pairs)


def callback():
    print('\nBernard  |  first text in the callback test')
    for r in read('callback'):
        print(f"{r['suite']:6} {r['prefix_tokens_reused']:>4} tokens reused, {r['visible_s']} s")


def voice():
    print('\nBernard  |  December 20 voice observations')
    cases = read('punchlines')
    for row in cases:
        delay = float(row['speech_end_to_send_ms'])
        text = float(row['send_to_text_ms'])
        player = float(row['send_to_player_ms'])
        total = float(row['speech_end_to_player_ms'])
        if abs(delay + player - total) > 0.05 or not 0 <= text <= player:
            raise ValueError(f"Check the timing boundaries for {row['sample']}")
        print(f"{row['sample']}  Send to text {text/1000:.3f} s   "
              f"Send to player {player/1000:.3f} s   "
              f"speech end to player {total/1000:.3f} s   "
              f"voice cache {row['audio_cache']}")
    session = read('voice-session')
    print(f"Earlier conversation  |  {len(session)} voice turns")
    for key in session[0]:
        times = [int(row[key])/1000 for row in session]
        print(f"{key[:-3].replace('_', ' '):26} median {statistics.median(times):.3f} s")
    print(f"Shortest speech end to player {min(int(row['speech_end_to_player_ms']) for row in session)/1000:.3f} s")


if __name__ == '__main__':
    speed()
    application()
    callback()
    voice()
