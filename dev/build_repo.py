"""Build the Kodi repository for this skin.

    python dev/build_repo.py            build zips into dist/ and refresh docs/ (addons.xml, .md5, index page)
    python dev/build_repo.py --publish  same, then upload the zips to GitHub Releases (needs the gh CLI)

Layout (repository add-on: repo/repository.kodimod/addon.xml; other add-ons in repo/ are published too, e.g. plugin.video.kodimod.mix):
    docs/addons.xml(.md5)    read by Kodi from raw.githubusercontent.com (branch main)
    docs/index.html + repository zip   GitHub Pages page for Kodi's File manager "Add source"
    Releases: tag = add-on id, asset = <id>-<version>.zip   (Kodi's datadir: .../releases/download/<id>/<id>-<ver>.zip)
The skin zip is over GitHub's 100 MB file limit, which is why zips go to Releases instead of the git tree.
Bump the version in addon.xml before publishing, or Kodi won't see an update.
"""
import hashlib, os, re, shutil, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST, DOCS = os.path.join(ROOT, 'dist'), os.path.join(ROOT, 'docs')
REPO_ADDON = os.path.join(ROOT, 'repo', 'repository.kodimod')
EXTRA_ADDONS = sorted(os.path.join(ROOT, 'repo', d) for d in os.listdir(os.path.join(ROOT, 'repo'))
                      if d != 'repository.kodimod' and os.path.isfile(os.path.join(ROOT, 'repo', d, 'addon.xml')))
GH_REPO = 'Stephane11/kodi-mod'
SKIN_SKIP_DIRS = {'.git', 'dev', 'docs', 'repo', 'dist', 'captures', '__pycache__'}
SKIN_SKIP_FILES = {'.gitignore', 'README.md'}


def addon_info(folder):
    xml = open(os.path.join(folder, 'addon.xml'), encoding='utf-8').read()
    m = re.search(r'<addon\s[^>]*id="([^"]+)"[^>]*version="([^"]+)"', xml) or \
        re.search(r'<addon\s[^>]*version="([^"]+)"[^>]*id="([^"]+)"', xml)
    aid, ver = (m.group(1), m.group(2)) if 'id="%s"' % m.group(1) in xml else (m.group(2), m.group(1))
    body = re.sub(r'^\s*<\?xml[^>]*\?>\s*', '', xml).strip()
    return aid, ver, body


def make_zip(folder, aid, ver, skip_dirs=(), skip_files=()):
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, '%s-%s.zip' % (aid, ver))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if d not in skip_dirs and not d.startswith('_backup'))
            for f in sorted(files):
                if f in skip_files or f.endswith(('.zip', '.pyc')):
                    continue
                full = os.path.join(root, f)
                z.write(full, aid + '/' + os.path.relpath(full, folder).replace(os.sep, '/'))
    return out


def main():
    publish = '--publish' in sys.argv
    built = []
    for folder, sd, sf in [(ROOT, SKIN_SKIP_DIRS, SKIN_SKIP_FILES), (REPO_ADDON, (), ())] + \
            [(f, ('__pycache__',), ()) for f in EXTRA_ADDONS]:
        aid, ver, body = addon_info(folder)
        built.append((aid, ver, body, make_zip(folder, aid, ver, sd, sf)))
    os.makedirs(DOCS, exist_ok=True)
    addons = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n' + \
             '\n'.join(b for _, _, b, _ in built) + '\n</addons>\n'
    data = addons.encode('utf-8')
    open(os.path.join(DOCS, 'addons.xml'), 'wb').write(data)
    open(os.path.join(DOCS, 'addons.xml.md5'), 'w').write(hashlib.md5(data).hexdigest())
    open(os.path.join(DOCS, '.nojekyll'), 'w').close()
    repo_id, repo_ver, _, repo_zip = built[1]
    for f in os.listdir(DOCS):  # keep only the current repository zip on the page
        if f.startswith(repo_id + '-') and f.endswith('.zip'):
            os.remove(os.path.join(DOCS, f))
    shutil.copy2(repo_zip, DOCS)
    name = os.path.basename(repo_zip)
    open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(
        '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>Kodi Mod Repository</title></head><body>\n'
        '<h1>Kodi Mod Repository</h1>\n<p>Add this page as a source in Kodi\'s File manager, then '
        'Add-ons &gt; Install from zip file &gt; this source &gt; %s</p>\n<a href="%s">%s</a>\n</body></html>\n' % (name, name, name))
    for aid, ver, _, z in built:
        print('%s %s  %s (%.1f MB)' % (aid, ver, z, os.path.getsize(z) / 1e6))
    if not publish:
        return
    for aid, ver, _, z in built:
        if subprocess.run(['gh', 'release', 'view', aid, '-R', GH_REPO], capture_output=True).returncode != 0:
            subprocess.run(['gh', 'release', 'create', aid, '-R', GH_REPO, '--title', aid,
                            '--notes', 'Kodi repository downloads for %s (one asset per version).' % aid], check=True)
        subprocess.run(['gh', 'release', 'upload', aid, z, '--clobber', '-R', GH_REPO], check=True)
        print('uploaded', os.path.basename(z))
    print('now commit and push docs/ so Kodi sees the new addons.xml')


if __name__ == '__main__':
    main()
