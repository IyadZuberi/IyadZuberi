#!/usr/bin/env python3
"""Draw contribution stats from the GitHub contribution calendar.
Usage: activity.py OUTDIR [DATA.json]   (without DATA.json it needs GITHUB_TOKEN and GH_USER)"""
import datetime as dt, json, os, sys, urllib.request

def fetch():
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql',
        json.dumps({'query': q, 'variables': {'u': os.environ['GH_USER']}}).encode(),
        {'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN']})
    r = json.load(urllib.request.urlopen(req, timeout=30))
    weeks = r['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return [[d['date'], d['contributionCount']] for w in weeks for d in w['contributionDays']]

def stats(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = counts[:-1] if counts and not counts[-1] else counts  # today may still be empty
    cur = 0
    for c in reversed(tail):
        if not c: break
        cur += 1
    return [('CONTRIBUTIONS', sum(counts)), ('CURRENT STREAK', cur), ('LONGEST STREAK', longest),
            ('ACTIVE DAYS', sum(map(bool, counts))), ('BEST DAY', max(counts, default=0))]

def draw(days, mobile=False):
    W, H = (450, 168) if mobile else (900, 100)
    s = stats(days)
    mono = 'font-family="Consolas,monospace"'
    body = []
    for i, (k, v) in enumerate(s):
        x, y = [(79, 48), (225, 48), (371, 48), (152, 122), (298, 122)][i] if mobile else (90 + i * 180, 50)
        body.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="30" font-weight="700" fill="#ffd166" {mono}>{v}</text>'
                    f'<text x="{x}" y="{y+22}" text-anchor="middle" font-size="11" letter-spacing="1" fill="#9aa0aa" {mono}>{k}</text>')
    label = ', '.join(f'{v} {k.lower()}' for k, v in s)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">'
            f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="#0b0c0e" stroke="#24262c"/>' + ''.join(body) + '</svg>')

if __name__ == '__main__':
    out = sys.argv[1]
    days = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch()
    os.makedirs(out, exist_ok=True)
    for name, m in (('activity.svg', False), ('activity-mobile.svg', True)):
        open(os.path.join(out, name), 'w', encoding='utf8').write(draw(days, m))
    print(dict(stats(days)))
