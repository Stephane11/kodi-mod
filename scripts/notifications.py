# -*- coding: utf-8 -*-
"""Notifications (the bell in the top bar): upcoming releases in the next DAYS days for
  - TV shows you watch or have watched (Trakt history / progress / watchlist, as cached by Fen Light+): next episode
  - films on your Trakt watchlist: cinema or digital release
  - films in a collection you have watched a film of (sequels): release
Sources: Fen Light+'s Trakt cache and metadata cache (read only), TMDb with Fen Light+'s own TMDb key.
The key is only sent to TMDb, never logged or shown.

RunScript(special://skin/scripts/notifications.py)          refresh if older than REFRESH_HOURS, set the bell count
RunScript(special://skin/scripts/notifications.py,show)     open the list (refreshes first when stale)
"""
import ast
import datetime
import json
import os
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import xbmc
import xbmcgui
import xbmcvfs

SKIN_ID = 'skin.titan.bingie.mod.custom'
DAYS = 31
REFRESH_HOURS = 12
MAX_MOVIES = 250            # most recently watched films checked for sequels
FEN = 'special://profile/addon_data/plugin.video.fenlight/databases/'
OUT = 'special://profile/addon_data/%s/notifications.json' % SKIN_ID
CACHE = 'special://profile/addon_data/%s/notifications_cache.json' % SKIN_ID
TMDB = 'https://api.themoviedb.org/3/'
IMG = 'https://image.tmdb.org/t/p/w342'
ENDED = ('Ended', 'Canceled', 'Cancelled')


def log(msg):
    xbmc.log('[%s notifications] %s' % (SKIN_ID, msg), xbmc.LOGINFO)


def tp(path):
    return xbmcvfs.translatePath(path)


def read_db(name, sql, args=()):
    path = tp(FEN + name)
    if not os.path.exists(path):
        return []
    con = sqlite3.connect('file:%s?mode=ro' % path, uri=True, timeout=5)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def fen_setting(sid):
    rows = read_db('settings.db', 'select setting_value from settings where setting_id=?', (sid,))
    return rows[0][0] if rows and rows[0][0] else ''


def literal(text):
    try:
        return ast.literal_eval(text)
    except Exception:
        try:
            return json.loads(text)
        except Exception:
            return None


def load_json(path, default):
    try:
        with open(tp(path), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    full = tp(path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    tmp = full + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f)
    os.replace(tmp, full)


class Tmdb(object):
    def __init__(self, key):
        self.key = key

    def get(self, path, **params):
        params['api_key'] = self.key
        params.setdefault('language', 'en-US')
        url = TMDB + path + '?' + urllib.parse.urlencode(params)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=15) as r:
                    return json.loads(r.read().decode('utf-8'))
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(2 + attempt * 2)
                    continue
                return None
            except Exception:
                time.sleep(1)
        return None


def run_parallel(func, items, workers=6):
    results, lock, queue = {}, threading.Lock(), list(items)

    def worker():
        while True:
            with lock:
                if not queue:
                    return
                item = queue.pop()
            try:
                res = func(item)
            except Exception:
                res = None
            with lock:
                results[item] = res
    threads = [threading.Thread(target=worker) for _ in range(min(workers, len(queue)) or 1)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results


def parse_day(value):
    try:
        return datetime.date(*[int(x) for x in value[:10].split('-')])
    except Exception:
        return None


def collect():
    key = fen_setting('tmdb_api')
    if not key:
        log('no TMDb key in Fen Light+: nothing to check')
        return []
    api = Tmdb(key)
    region = fen_setting('mpaa_region') or 'US'
    today = datetime.date.today()
    last = today + datetime.timedelta(days=DAYS)
    in_window = lambda d: d is not None and today <= d <= last
    cache = load_json(CACHE, {})
    movie_coll = cache.setdefault('movie_collection', {})   # watched film -> collection id ('' = none)

    # what you watch (Fen Light+'s Trakt cache)
    shows = {}
    for media_id, title in read_db('traktcache.db', "select media_id, max(title) from watched where db_type='episode' group by media_id"):
        shows[str(media_id)] = title
    for media_id, title in read_db('traktcache.db', "select media_id, max(title) from progress where db_type='episode' group by media_id"):
        shows.setdefault(str(media_id), title)
    watched_movies = [str(r[0]) for r in read_db('traktcache.db', "select media_id from watched where db_type='movie' order by last_played desc")]
    watched_set = set(watched_movies)
    watchlist = {}
    for kind in ('movie', 'tvshow'):
        rows = read_db('traktcache.db', 'select data from trakt_data where id=?', ('trakt_watchlist_%s' % kind,))
        for item in (literal(rows[0][0]) if rows else None) or []:
            tmdb = str((item.get('media_ids') or {}).get('tmdb') or '')
            if tmdb:
                if kind == 'tvshow':
                    shows.setdefault(tmdb, item.get('title', ''))
                else:
                    watchlist[tmdb] = item.get('title', '')

    # skip shows Fen Light+ already knows have ended
    meta_status = {}
    for tmdb_id, meta in read_db('metacache.db', "select tmdb_id, meta from metadata where db_type='tvshow'"):
        m = literal(meta) or {}
        meta_status[str(tmdb_id)] = m.get('status') or (m.get('extra_info') or {}).get('status') or ''
    live_shows = [s for s in shows if meta_status.get(s) not in ENDED]

    notes = []

    def show_next(tmdb_id):
        d = api.get('tv/%s' % tmdb_id)
        if not d or d.get('status') in ENDED:
            return None
        nxt = d.get('next_episode_to_air') or {}
        day = parse_day(nxt.get('air_date') or '')
        if not in_window(day):
            return None
        s, e = nxt.get('season_number'), nxt.get('episode_number')
        what = 'New season %s' % s if e == 1 and s and s > 1 else ('Season %s, episode %s' % (s, e))
        if e == 1 and s == 1:
            what = 'Series premiere'
        return {'kind': 'episode', 'tmdb_id': str(tmdb_id), 'media_type': 'tvshow', 'title': d.get('name') or shows[tmdb_id],
                'what': what, 'detail': '' if re.match(r'^Episode \d+$', nxt.get('name') or '') else nxt.get('name') or '',
                'date': day.isoformat(),
                'poster': IMG + d['poster_path'] if d.get('poster_path') else '',
                'fanart': 'https://image.tmdb.org/t/p/w780' + d['backdrop_path'] if d.get('backdrop_path') else ''}

    for res in run_parallel(show_next, live_shows).values():
        if res:
            notes.append(res)

    def release_events(d):
        """cinema / digital release dates of a film within the window, for the region (else the US)"""
        out = {}
        by_country = {r.get('iso_3166_1'): r.get('release_dates') or [] for r in ((d.get('release_dates') or {}).get('results') or [])}
        dates = by_country.get(region) or by_country.get('US') or []
        for r in dates:
            day = parse_day(r.get('release_date') or '')
            typ = r.get('type')
            label = {3: 'In cinemas', 2: 'In cinemas', 4: 'Digital release', 5: 'On disc'}.get(typ)
            if label and in_window(day) and label not in out:
                out[label] = day
        if not out:
            day = parse_day(d.get('release_date') or '')
            if in_window(day):
                out['Release'] = day
        return out

    def movie_entries(d, why):
        res = []
        for label, day in sorted(release_events(d).items(), key=lambda x: x[1]):
            res.append({'kind': why, 'tmdb_id': str(d.get('id')), 'media_type': 'movie', 'title': d.get('title') or '',
                        'what': label, 'detail': 'On your watchlist' if why == 'watchlist' else (d.get('_why') or ''),
                        'date': day.isoformat(), 'poster': IMG + d['poster_path'] if d.get('poster_path') else '',
                        'fanart': 'https://image.tmdb.org/t/p/w780' + d['backdrop_path'] if d.get('backdrop_path') else ''})
        return res

    def watchlist_movie(tmdb_id):
        d = api.get('movie/%s' % tmdb_id, append_to_response='release_dates')
        return movie_entries(d, 'watchlist') if d else None

    for res in run_parallel(watchlist_movie, list(watchlist)).values():
        notes.extend(res or [])

    # sequels: collections of the films you watched (collection ids from Fen Light+'s metadata, else TMDb, kept)
    for tmdb_id, meta in read_db('metacache.db', "select tmdb_id, meta from metadata where db_type='movie'"):
        if str(tmdb_id) in watched_set and str(tmdb_id) not in movie_coll:
            info = (literal(meta) or {}).get('extra_info') or {}
            if 'collection_id' in info:
                movie_coll[str(tmdb_id)] = str(info.get('collection_id') or '')
    missing = [m for m in watched_movies[:MAX_MOVIES] if m not in movie_coll]

    def collection_of(tmdb_id):
        d = api.get('movie/%s' % tmdb_id)
        if d is None:
            return None
        return str((d.get('belongs_to_collection') or {}).get('id') or '')

    for tmdb_id, coll in run_parallel(collection_of, missing).items():
        if coll is not None:
            movie_coll[tmdb_id] = coll
    collections = {}
    for m in watched_movies[:MAX_MOVIES]:
        c = movie_coll.get(m)
        if c:
            collections.setdefault(c, m)

    def collection_new(coll_id):
        d = api.get('collection/%s' % coll_id)
        if not d:
            return None
        res = []
        for part in d.get('parts') or []:
            pid = str(part.get('id'))
            if pid in watched_set or pid in watchlist:
                continue
            day = parse_day(part.get('release_date') or '')
            # a part with no date yet, or released lately, may still get a digital release in the window
            if day is None or day > last or day < today - datetime.timedelta(days=200):
                continue
            full = api.get('movie/%s' % pid, append_to_response='release_dates')
            if full:
                full['_why'] = 'Next in %s' % (d.get('name') or 'the collection')
                res.extend(movie_entries(full, 'sequel'))
        return res

    for res in run_parallel(collection_new, list(collections)).values():
        notes.extend(res or [])

    save_json(CACHE, cache)
    seen, unique = set(), []
    for n in sorted(notes, key=lambda n: (n['date'], n['title'])):
        k = (n['media_type'], n['tmdb_id'], n['what'])
        if k not in seen:
            seen.add(k)
            unique.append(n)
    log('%d upcoming releases (%d shows, %d watchlist films, %d collections checked)' % (len(unique), len(live_shows), len(watchlist), len(collections)))
    return unique


def refresh(force=False):
    data = load_json(OUT, {})
    if force or time.time() - data.get('time', 0) > REFRESH_HOURS * 3600:
        home = xbmcgui.Window(10000)
        busy = home.getProperty('TopMenu.NotifyBusy')
        if busy and time.time() - float(busy or 0) < 300:  # another run is busy (a stuck one is ignored after 5 min)
            return data
        home.setProperty('TopMenu.NotifyBusy', str(time.time()))
        try:
            data = {'time': time.time(), 'items': collect()}
            save_json(OUT, data)
        except Exception as exc:
            log('refresh failed: %s' % exc)
        finally:
            home.clearProperty('TopMenu.NotifyBusy')
    publish(data)
    return data


def publish(data):
    """bell badge: number of releases not yet seen in the list"""
    home = xbmcgui.Window(10000)
    today = datetime.date.today().isoformat()
    items = [i for i in data.get('items', []) if i['date'] >= today]
    seen = set(load_json(CACHE, {}).get('seen', []))
    new = [i for i in items if '%s|%s|%s' % (i['media_type'], i['tmdb_id'], i['what']) not in seen]
    if new:
        home.setProperty('TopMenu.NotifyCount', str(len(new)) if len(new) < 100 else '99+')
    else:
        home.clearProperty('TopMenu.NotifyCount')
    return items


def when(day_text):
    day = parse_day(day_text)
    delta = (day - datetime.date.today()).days
    if delta == 0:
        return 'Today'
    if delta == 1:
        return 'Tomorrow'
    if delta < 7:
        return day.strftime('%A')
    return day.strftime('%a %d %b').replace(' 0', ' ')


def show():
    data = load_json(OUT, {})
    if not data or time.time() - data.get('time', 0) > REFRESH_HOURS * 3600:
        dlg = xbmcgui.DialogProgressBG()
        dlg.create('Notifications', 'Checking upcoming releases...')
        try:
            data = refresh(force=True)
        finally:
            dlg.close()
    items = publish(data)
    if not items:
        xbmcgui.Dialog().ok('Notifications', 'Nothing from your shows, watchlist or film series is coming out in the next %d days.' % DAYS)
        return
    cache = load_json(CACHE, {})
    cache['seen'] = sorted(set(cache.get('seen', [])) | {'%s|%s|%s' % (i['media_type'], i['tmdb_id'], i['what']) for i in items})
    save_json(CACHE, cache)
    publish(data)
    rows = []
    for i in items:
        li = xbmcgui.ListItem('%s  [COLOR FF9A9A9A]-  %s[/COLOR]' % (i['title'], i['what']))
        li.setLabel2('%s%s' % (when(i['date']), ('  -  ' + i['detail']) if i.get('detail') else ''))
        li.setArt({'thumb': i.get('poster', ''), 'icon': i.get('poster', ''), 'poster': i.get('poster', ''), 'fanart': i.get('fanart', '')})
        rows.append(li)
    while True:
        pick = xbmcgui.Dialog().select('Coming up in the next %d days' % DAYS, rows, useDetails=True)
        if pick < 0:
            return
        i = items[pick]
        xbmc.executebuiltin('RunPlugin(plugin://plugin.video.fenlight/?mode=extras_menu_choice&media_type=%s&tmdb_id=%s)' % (i['media_type'], i['tmdb_id']))
        return


if __name__ == '__main__':
    action = sys.argv[1] if len(sys.argv) > 1 else ''
    if action == 'show':
        show()
    elif action == 'force':
        refresh(force=True)
    else:
        refresh()
