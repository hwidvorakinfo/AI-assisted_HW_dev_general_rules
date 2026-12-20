#!/usr/bin/env python3
"""Which EE tools are out of date? Read-only: compares installed versions with upstream tags.

usage: python3 -I tool_versions.py [--json]     (exit 0 = all current, 1 = something to update or check)

Never updates anything. How to update each tool: TOOLS_UPDATE.md next to this folder.
Upstream is read with `git ls-remote --tags` (no GitHub API, no token, no rate limit).
"""
import json, os, re, subprocess, sys

HOME = os.path.expanduser('~')
KICAD_APP = '/Applications/KiCad/KiCad.app'
PCM = f'{HOME}/Library/Preferences/kicad/10.0/installed_packages.json'
PLUGINS = f'{HOME}/.claude/plugins/installed_plugins.json'
SETTINGS = f'{HOME}/.claude/settings.json'
# skills of third-party plugins that Petr agreed to keep ON (2026-12-20); any other one must be "off"
ALLOWED_ON = {'kicad-happy:spice', 'kicad-happy:datasheets', 'kisi:kisi-prepare'}


def sh(*cmd, timeout=40):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except Exception:
        return ''


def vkey(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:4])


def latest_tag(url, pattern=r'^v?(\d+\.\d+(?:\.\d+)?)$'):
    tags = []
    for line in sh('git', 'ls-remote', '--tags', '--refs', url).splitlines():
        name = line.split('refs/tags/')[-1]
        m = re.match(pattern, name)
        if m and not re.search(r'\.9[89](\.|$)', m.group(1)):   # x.98/x.99 = KiCad development tags
            tags.append(m.group(1))
    return max(tags, key=vkey) if tags else None


def pcm(ident):
    try:
        for p in json.load(open(PCM))['packages']:
            if p['package']['identifier'] == ident:
                return p['current_version']
    except Exception:
        pass
    return None


def plugin(name):
    try:
        return json.load(open(PLUGINS))['plugins'][name][0]['version']
    except Exception:
        return None


def kicad_version():
    v = sh('defaults', 'read', f'{KICAD_APP}/Contents/Info.plist', 'CFBundleShortVersionString')
    return v or None


def git_tag(path):
    return (sh('git', '-C', path, 'describe', '--tags', '--abbrev=0') or '').lstrip('v') or None


def pin_fill_resistance():
    try:
        t = open(f'{HOME}/.claude/skills/kicad-pdn-dc/scripts/setup.sh').read()
        m = re.search(r'Fill Resistance (\d+\.\d+\.\d+)', t)
        return m.group(1) if m else None
    except Exception:
        return None


def kisi_cli():
    out = sh('node', f'{HOME}/.kisi/kisi.mjs', '--version')
    m = re.search(r'kisi (\d+\.\d+\.\d+)', out)
    return m.group(1) if m else None


def brew(formula):
    out = sh('brew', 'info', '--json=v2', formula, timeout=60)
    try:
        f = json.loads(out)['formulae'][0]
        inst = f['installed'][0]['version'] if f['installed'] else None
        return inst, f['versions']['stable']
    except Exception:
        return None, None


TOOLS = [
    # name, installed(), upstream git url, tag pattern, used by
    ('KiCad', kicad_version, 'https://gitlab.com/kicad/code/kicad.git', r'^(\d+\.\d+\.\d+)$', 'everything'),
    ('KRT CLI (~/krt)', lambda: git_tag(f'{HOME}/krt'), 'https://github.com/drandyhaas/KiCadRoutingTools.git', None, 'krt-* skills'),
    ('Fill Resistance (pin)', pin_fill_resistance, 'https://git.b4l.co.th/B4L/kicad-zone-resistance.git', None, '/kicad-pdn-dc'),
    ('kicad-happy (plugin)', lambda: plugin('kicad-happy@kicad-happy'), 'https://github.com/aklofas/kicad-happy.git', None, '/hw-review'),
    ('kisi (plugin)', lambda: plugin('kisi@kisi'), 'https://github.com/riehlies/kisi.git', None, '/hw-review, kisi-prepare'),
    ('kisi CLI (~/Tools/kisi)', kisi_cli, 'https://github.com/riehlies/kisi.git', None, '/hw-review'),
    ('InteractiveHtmlBom (PCM)', lambda: pcm('org.openscopeproject.InteractiveHtmlBom'), 'https://github.com/openscopeproject/InteractiveHtmlBom.git', None, '/kicad-mfg-export'),
]


def main():
    rows, problems = [], []
    for name, inst_f, url, pat, used in TOOLS:
        inst = inst_f()
        latest = latest_tag(url, pat) if pat else latest_tag(url)
        if name == 'KiCad' and inst and latest and vkey(latest)[0] > vkey(inst)[0]:
            # a new major is a project decision, not a routine update: report the newest of our major too
            same = latest_tag(url, r'^(%d\.\d+\.\d+)$' % vkey(inst)[0])
            status = 'UPDATE' if same and vkey(same) > vkey(inst) else 'OK'
            note = f'new major {latest} exists (decide per project)'
            latest = same or latest
        else:
            if not inst or not latest:
                status, note = 'CHECK', 'installed or upstream version not found'
            elif vkey(latest) > vkey(inst):
                status, note = 'UPDATE', ''
            else:
                status, note = 'OK', ''
        rows.append({'tool': name, 'installed': inst, 'latest': latest, 'status': status, 'used_by': used, 'note': note})

    inst, stable = brew('ngspice')
    rows.append({'tool': 'ngspice (brew)', 'installed': inst, 'latest': stable,
                 'status': 'OK' if inst and stable and vkey(inst) >= vkey(stable) else ('CHECK' if not inst else 'UPDATE'),
                 'used_by': 'kicad-happy SPICE', 'note': ''})

    # consistency checks
    pk, ck = plugin('kisi@kisi'), kisi_cli()
    if pk and ck and pk != ck:
        problems.append(f'kisi plugin {pk} != kisi CLI {ck}: update ~/Tools/kisi together with the plugin')
    krt_pcm = pcm('com.github.drandyhaas.kicadroutingtools')
    if krt_pcm:
        problems.append(f'KRT also registered in KiCad PCM ({krt_pcm}): never update it there (AI_EE_WORKFLOW §14.1)')
    try:
        over = json.load(open(SETTINGS)).get('skillOverrides', {})
        for plug, mp in (('kicad-happy', 'kicad-happy/skills'), ('kisi', 'kisi/claude-plugin/skills')):
            d = f'{HOME}/.claude/plugins/marketplaces/{mp}'
            for s in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                key = f'{plug}:{s}'
                if os.path.exists(f'{d}/{s}/SKILL.md') and key not in ALLOWED_ON and over.get(key) != 'off':
                    problems.append(f'skill {key} is ON (new after an update?) - turn it off in skillOverrides or allow it')
    except Exception as e:
        problems.append(f'skill check failed: {e}')

    if '--json' in sys.argv:
        print(json.dumps({'tools': rows, 'problems': problems}, indent=1))
    else:
        w = max(len(r['tool']) for r in rows)
        for r in rows:
            print(f"{r['status']:6}  {r['tool']:{w}}  {r['installed'] or '?':>10} -> {r['latest'] or '?':<10}  {r['used_by']}  {r['note']}")
        for p in problems:
            print('NOTE   ' + p)
    return 1 if any(r['status'] != 'OK' for r in rows) or any(not p.startswith('KRT also') for p in problems) else 0


sys.exit(main())
