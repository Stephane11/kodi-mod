# Kodi Mod Mix: one list made from several add-on lists, one title from each in turn.
#
#   plugin://plugin.video.kodimod.mix/?list=uktop10            UK Top 10 series + films (Fen Light+ / Trakt), alternating
#   plugin://plugin.video.kodimod.mix/?path=<url>&path=<url>   any lists (URL-encoded), alternating
#   &limit=8                                                   how many titles (default 8)
#
# The items keep their own paths, so OK / info / play behave as in the add-on they come from.
import ast
import json
import os
import re
import sqlite3
import sys
from urllib.parse import parse_qs

import xbmc
import xbmcgui
import xbmcplugin
import xbmcvfs

PRESETS = {
    'uktop10': ['plugin://plugin.video.fenlight/?mode=build_tvshow_list&action=trakt_tv_trending_uk',
                'plugin://plugin.video.fenlight/?mode=build_movie_list&action=trakt_movies_trending_uk'],
}
FIELDS = ['title', 'art', 'genre', 'year', 'mpaa', 'runtime', 'plot', 'imdbnumber', 'uniqueid', 'premiered',
          'rating', 'playcount', 'resume', 'showtitle', 'studio', 'trailer', 'country', 'director', 'originaltitle']


def log(msg):
    xbmc.log('[plugin.video.kodimod.mix] %s' % msg, xbmc.LOGINFO)


def get_dir(path):
    req = {'jsonrpc': '2.0', 'id': 1, 'method': 'Files.GetDirectory',
           'params': {'directory': path, 'media': 'video', 'properties': FIELDS}}
    try:
        res = json.loads(xbmc.executeJSONRPC(json.dumps(req)))
    except Exception as e:  # noqa: BLE001
        log('list failed: %s' % e)
        return []
    if 'error' in res:
        log('list failed: %s' % res['error'].get('message'))
        return []
    return [f for f in (res.get('result') or {}).get('files') or [] if f.get('type') in ('movie', 'tvshow', 'episode')]


def fen_show_counts():
    """tmdb id -> (seasons, episodes) from Fen Light+'s metadata cache, for the 'N Seasons' part of the info line"""
    db = xbmcvfs.translatePath('special://profile/addon_data/plugin.video.fenlight/databases/metacache.db')
    out = {}
    if not os.path.exists(db):
        return out
    try:
        con = sqlite3.connect(db, timeout=3)
        for tmdb, meta in con.execute("SELECT tmdb_id, meta FROM metadata WHERE db_type = 'tvshow'"):
            try:
                m = ast.literal_eval(meta)          # Fen stores a Python dict repr
            except (ValueError, SyntaxError):
                try:
                    m = json.loads(meta)
                except ValueError:
                    continue
            out[str(tmdb)] = (m.get('total_seasons'), m.get('total_aired_eps'))
        con.close()
    except sqlite3.Error as e:
        log('metacache: %s' % e)
    return out


def interleave(lists, limit):
    out, seen, i = [], set(), 0
    while len(out) < limit and any(i < len(lst) for lst in lists):
        for lst in lists:
            if i < len(lst) and len(out) < limit:
                key = (lst[i].get('type'), lst[i].get('title'))
                if key not in seen:
                    seen.add(key)
                    out.append(lst[i])
        i += 1
    return out


def to_listitem(f, counts):
    li = xbmcgui.ListItem(f.get('label') or f.get('title') or '', offscreen=True)
    li.setArt(f.get('art') or {})
    tag = li.getVideoInfoTag()
    kind = f.get('type')
    tag.setMediaType(kind)
    tag.setTitle(f.get('title') or '')
    tag.setGenres(f.get('genre') or [])
    tag.setPlot(f.get('plot') or '')
    tag.setMpaa(f.get('mpaa') or '')
    tag.setStudios(f.get('studio') or [])
    tag.setCountries(f.get('country') or [])
    tag.setDirectors(f.get('director') or [])
    tag.setOriginalTitle(f.get('originaltitle') or '')
    tag.setTrailer(f.get('trailer') or '')
    if f.get('showtitle'):
        tag.setTvShowTitle(f['showtitle'])
    premiered = f.get('premiered') or ''
    if premiered:
        tag.setPremiered(premiered)
    year = f.get('year') or (int(premiered[:4]) if premiered[:4].isdigit() else 0)
    if year:
        tag.setYear(int(year))
    if f.get('runtime'):
        tag.setDuration(int(f['runtime']))
    if f.get('rating'):
        tag.setRating(float(f['rating']))
    if f.get('playcount'):
        tag.setPlaycount(int(f['playcount']))
    resume = f.get('resume') or {}
    if resume.get('position'):
        tag.setResumePoint(resume['position'], resume.get('total') or 0)
    ids = {k: str(v) for k, v in (f.get('uniqueid') or {}).items() if v and k in ('imdb', 'tmdb', 'tvdb')}
    # JSON-RPC reports a plugin item's tmdb id as its imdb id; the real one is in Fen's path (tmdb_id=...)
    m = re.search(r'[?&]tmdb_id=(\d+)', f.get('file') or '')
    if m:
        ids['tmdb'] = m.group(1)
    elif not ids.get('tmdb', '').isdigit():
        ids.pop('tmdb', None)
    if ids:
        # default id = imdb, as Fen Light+ does: setIMDBNumber writes into the default id and would overwrite tmdb
        tag.setUniqueIDs(ids, 'imdb' if 'imdb' in ids else next(iter(ids)))
    if f.get('imdbnumber'):
        tag.setIMDBNumber(f['imdbnumber'])
    if kind == 'tvshow':
        seasons, episodes = counts.get(ids.get('tmdb', ''), (None, None))
        if seasons:
            li.setProperty('TotalSeasons', str(seasons))
        if episodes:
            li.setProperty('TotalEpisodes', str(episodes))
    li.setPath(f.get('file') or '')
    return li, f.get('filetype') == 'directory'


def main():
    handle = int(sys.argv[1])
    q = parse_qs(sys.argv[2][1:] if len(sys.argv) > 2 else '')
    paths = PRESETS.get((q.get('list') or [''])[0], []) + (q.get('path') or [])
    try:
        limit = max(1, int((q.get('limit') or ['8'])[0]))
    except ValueError:
        limit = 8
    items = interleave([get_dir(p) for p in paths], limit)
    counts = fen_show_counts() if any(f.get('type') == 'tvshow' for f in items) else {}
    xbmcplugin.setContent(handle, 'videos')
    for f in items:
        li, folder = to_listitem(f, counts)
        xbmcplugin.addDirectoryItem(handle, f.get('file') or '', li, isFolder=folder)
    xbmcplugin.endOfDirectory(handle, succeeded=True, cacheToDisc=False)


main()
