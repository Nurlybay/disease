"""Set ?v= cache-busting versions from file contents.

Rewrites local .js/.css references in site/*.html (src, href, data-training-src),
the app.js reference in characters/loader.js and the locale version in i18n.js,
so a browser refetches a file exactly when its content changes.

  python3 tools/stamp-assets.py          # update in place
  python3 tools/stamp-assets.py --check  # exit 1 if anything is stale
"""
import hashlib, re, sys
from pathlib import Path

site = Path(__file__).resolve().parents[1] / 'site'
check = '--check' in sys.argv
stale = []


def digest(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update((site / p).read_bytes())
    return h.hexdigest()[:10]


def rewrite(rel, pattern, repl):
    path = site / rel
    text = path.read_text(encoding='utf-8')
    new = re.sub(pattern, repl, text)
    if new != text:
        stale.append(rel)
        if not check:
            path.write_text(new, encoding='utf-8')


# Files whose content embeds versions go first, so their own hashes are final.
rewrite('i18n.js', r"LOCALE_VERSION='[^']*'",
        lambda m: f"LOCALE_VERSION='{digest('locales/en.js', 'locales/kk.js')}'")
rewrite('characters/loader.js', r"load\('app\.js(?:\?v=[^']*)?'\)",
        lambda m: f"load('app.js?v={digest('app.js')}')")

ref = re.compile(r'((?:src|href|data-training-src)=")([^"?#:]+\.(?:js|css))(?:\?v=[^"]*)?(")')


def stamp(m):
    rel = m.group(2)
    if not (site / rel).is_file():
        return m.group(0)
    return f'{m.group(1)}{rel}?v={digest(rel)}{m.group(3)}'


for html in sorted(site.glob('*.html')):
    rewrite(html.name, ref, stamp)

if check and stale:
    sys.exit('Stale asset versions, run tools/stamp-assets.py: ' + ', '.join(stale))
print(('Up to date' if not stale else 'Updated: ' + ', '.join(stale)))
