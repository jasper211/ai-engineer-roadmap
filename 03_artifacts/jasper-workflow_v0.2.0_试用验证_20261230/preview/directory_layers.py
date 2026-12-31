"""Read-only presentation metadata. Approval records remain in the ledger."""
import json
import re
from pathlib import Path

LAYERS = json.loads(Path(__file__).with_name('layers.json').read_text(encoding='utf-8'))


def scan_entries(home):
    found = {}
    for base in ('.codex', '.agents'):
        root = home / base / 'skills'
        for path in sorted(root.glob('*/SKILL.md')):
            slug = path.parent.name
            if slug.startswith('.') or path.is_symlink() or path.parent.is_symlink():
                continue
            try:
                with path.open(encoding='utf-8') as f:
                    header = f.read(8192).split('---', 2)
            except (OSError, UnicodeError):
                continue
            if len(header) != 3 or header[0].strip():
                continue
            name = re.search(r'^name:[ \t]*(.+)$', header[1], re.M)
            if name and name.group(1).strip().strip('"\'') == slug:
                found.setdefault(slug, []).append(str(path.parent.relative_to(home)))
    return found


def describe(skills, home=None):
    home = home or Path.home()
    found = scan_entries(home)
    used = set()
    for s in skills:
        body = s['body']
        default = {'来源待核实':'pending','已取代':'linked'}.get(s['status'],'special')
        meta = dict(LAYERS.get(s['id'], {'tier':default}))
        s['directory'] = meta
        # Never infer an installation from a title / same slug across publishers.
        result = body.get('installation_result') or {}
        target = result.get('installed_path') if s['status']=='已接入' else None
        name = Path(target).name if target else meta.get('entry')
        if not name and s['status'] != '已接入':
            continue
        candidates = found.get(name, [])
        if target:
            candidates = [p for p in candidates if home / p == Path(target)]
        if len(candidates) != 1:
            meta['local'] = 'check'
            continue
        meta.update(local='dependency' if meta.get('dependency') else 'installed',
                    entry=name, path='~/'+candidates[0]+'/SKILL.md')
        used.add(candidates[0])
    return {'count':sum(map(len,found.values())),
            'others':sorted(p.split('/')[-1] for paths in found.values() for p in paths if p not in used)}
