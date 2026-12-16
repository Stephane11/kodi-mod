# -*- coding: utf-8 -*-
"""Bingie Mod top-menu layout helper (run by the skin from Home, see Home.xml).

Sets Window(Home) properties used by the card / hero badges:
  TopMenu.Date.0 .. TopMenu.Date.30   the last 31 days (today first), in the same format
                                      Kodi uses for ListItem.Premiered (region short date)
  TopMenu.NewSeason.0 .. 39           titles of TV shows whose latest season (2+) first aired
                                      in the last 31 days, read from Fen Light+'s metadata cache
Nothing is written anywhere else; Fen Light+'s database is opened read-only.

Arguments (RunScript(special://skin/scripts/topmenu_helper.py,<action>)):
  (none)       badge data above (Home onload)
  toggletrailer  Trailer button of the enlarged card (play in the card / stop)
  togglewatched  eye button of the enlarged card: Fen Light+ mark watched / unwatched (to Trakt when
               Fen's "Watched Indicators" is Trakt); Fen then refreshes the widgets
  trailer      play ListItem.Trailer of the hovered card in the card's video window (Timers.xml)
  stoptrailer  stop that trailer again, only if it is still the one playing (never real playback)
  startup      from the welcome wizard (1101): new profile -> copy the master setup, skip the wizard

Own add-on id (skin.titan.bingie.mod.custom, so the Bingie repository can never update over it):
  the first time it loads in a profile, it takes over that profile's skin settings, profile marker and
  skinshortcuts menus/widgets from the original skin.titan.bingie.mod (which is left untouched), then rebuilds.

Profiles (Kodi profiles; every Home load):
  TopMenu.Profile.N.Name / .Avatar, TopMenu.ProfileAvatar   profile menu in the top bar
  First start of a new (non-master) profile: copies from the master profile the skin settings, the
  skinshortcuts menus/widgets and Fen Light+'s setup (debrid etc.) WITHOUT the personal accounts
  (Trakt, SIMKL, TMDb account) and personal Fen data (watched, Trakt cache, favourites); then rebuilds.
  Every start of a non-master profile: hub settings (bingiehub-*) are re-synced from the master profile.
"""
import ast
import datetime
import os
import re
import sqlite3
import sys
import time

import xbmc
import xbmcgui
import xbmcvfs
import shutil
import xml.etree.ElementTree as ET

DAYS = 31
MAX_SHOWS = 40
FEN_DB = 'special://profile/addon_data/plugin.video.fenlight/databases/metacache.db'


def log(msg):
    xbmc.log('[%s topmenu_helper] %s' % (SKIN_ID, msg), xbmc.LOGINFO)


def date_format():
    fmt = xbmc.getRegion('dateshort') or '%d/%m/%Y'
    return fmt.replace('%#', '%').replace('%-', '%')  # strip platform-specific "no padding" flags


def parse_date(value):
    # no strptime: inside Kodi it only works on the first run of a session (embedded-interpreter bug)
    try:
        y, m, d = str(value)[:10].split('-')
        return datetime.date(int(y), int(m), int(d))
    except Exception:
        return None


def new_season_titles(today, first_day):
    path = xbmcvfs.translatePath(FEN_DB)
    if not os.path.exists(path):
        return []
    found = []
    con = sqlite3.connect('file:%s?mode=ro' % path.replace('\\', '/'), uri=True, timeout=5)
    try:
        for (meta_text,) in con.execute("SELECT meta FROM metadata WHERE db_type = 'tvshow' AND meta IS NOT NULL"):
            try:
                meta = ast.literal_eval(meta_text)
            except Exception:
                continue
            latest = None
            for season in meta.get('season_data') or []:
                number = season.get('season_number') or 0
                aired = parse_date(season.get('air_date'))
                if number >= 2 and aired and aired <= today and (latest is None or number > latest[0]):
                    latest = (number, aired)
            if latest and latest[1] >= first_day and meta.get('title'):
                found.append((latest[1], meta['title']))
    finally:
        con.close()
    found.sort(reverse=True)
    titles, seen = [], set()
    for _, title in found:
        if title not in seen:
            seen.add(title)
            titles.append(title)
    return titles[:MAX_SHOWS]


MASTER = 'special://masterprofile/'
SKIN_ID = 'skin.titan.bingie.mod.custom'
OLD_SKIN_ID = 'skin.titan.bingie.mod'  # the Bingie repository's id: settings and menus are taken over from it once
FEN_PERSONAL_KEYS = ('trakt.token', 'trakt.refresh', 'trakt.expires', 'trakt.user', 'trakt.next_daily_clear',
                     'simkl.token', 'simkl.user', 'tmdb.access_token', 'tmdb.account_id')
FEN_COPY_DBS = ('settings.db', 'navigator.db', 'discover.db', 'episode_groups.db', 'metacache.db')
HUB_EXTRA_KEYS = ('lockhubwidgets', 'hubwidgetsdefaults', 'spotlightmyhub.path')


def tp(path):
    return xbmcvfs.translatePath(path)


def is_master():
    return os.path.normcase(os.path.normpath(tp('special://profile/'))) == os.path.normcase(os.path.normpath(tp(MASTER)))


def read_profiles():
    try:
        root = ET.parse(tp(MASTER + 'profiles.xml')).getroot()
    except Exception:
        return []
    return [((p.findtext('name') or '').strip(), (p.findtext('thumbnail') or '').strip()) for p in root.findall('profile')]


def publish_profiles(home):
    profiles = read_profiles()
    current = xbmc.getInfoLabel('System.ProfileName')
    home.clearProperty('TopMenu.ProfileAvatar')
    for i in range(1, 9):
        if i <= len(profiles):
            name, thumb = profiles[i - 1]
            avatar = thumb or 'topmenu/avatars/%d.png' % i
            home.setProperty('TopMenu.Profile.%d.Name' % i, name)
            home.setProperty('TopMenu.Profile.%d.Avatar' % i, avatar)
            if name == current:
                home.setProperty('TopMenu.ProfileAvatar', avatar)
        else:
            home.clearProperty('TopMenu.Profile.%d.Name' % i)
            home.clearProperty('TopMenu.Profile.%d.Avatar' % i)


def master_skin_settings():
    try:
        root = ET.parse(tp(MASTER + 'addon_data/%s/settings.xml' % SKIN_ID)).getroot()
    except Exception:
        return []
    return [(st.get('id'), st.get('type'), st.text or '') for st in root.findall('setting') if st.get('id')]


def apply_skin_setting(sid, stype, value):
    if stype == 'bool':
        on = value.strip().lower() == 'true'
        if on != xbmc.getCondVisibility('Skin.HasSetting(%s)' % sid):
            xbmc.executebuiltin('Skin.SetBool(%s)' % sid if on else 'Skin.Reset(%s)' % sid)
    elif value != xbmc.getInfoLabel('Skin.String(%s)' % sid):
        if value:
            xbmc.executebuiltin('Skin.SetString(%s,"%s")' % (sid, value.replace('"', '\\"')))
        else:
            xbmc.executebuiltin('Skin.Reset(%s)' % sid)


def sync_hubs():
    changed = 0
    for sid, stype, value in master_skin_settings():
        low = sid.lower()
        if low.startswith('bingiehub') or low in HUB_EXTRA_KEYS:
            before = xbmc.getInfoLabel('Skin.String(%s)' % sid) if stype != 'bool' else xbmc.getCondVisibility('Skin.HasSetting(%s)' % sid)
            apply_skin_setting(sid, stype, value)
            after = xbmc.getInfoLabel('Skin.String(%s)' % sid) if stype != 'bool' else xbmc.getCondVisibility('Skin.HasSetting(%s)' % sid)
            changed += before != after
    return changed


def copy_tree(src, dst, skip=lambda name: False):
    if not os.path.isdir(src):
        return
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if skip(name):
            continue
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isdir(s):
            copy_tree(s, d, skip)
        else:
            shutil.copy2(s, d)


def copy_fen():
    src = tp(MASTER + 'addon_data/plugin.video.fenlight/databases')
    dst = tp('special://profile/addon_data/plugin.video.fenlight/databases')
    if not os.path.isdir(src):
        return False
    os.makedirs(dst, exist_ok=True)
    for name in FEN_COPY_DBS:
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if not os.path.exists(s):
            continue
        if name != 'settings.db' or not os.path.exists(d):
            shutil.copy2(s, d)
            continue
        # settings.db already created by Fen in this profile: merge the master rows into it
        con = sqlite3.connect(d, timeout=10)
        try:
            con.execute('ATTACH DATABASE ? AS m', (s,))
            con.execute('INSERT OR REPLACE INTO settings SELECT * FROM m.settings')
            con.commit()
            con.execute('DETACH DATABASE m')
        finally:
            con.close()
    db = os.path.join(dst, 'settings.db')
    if os.path.exists(db):
        con = sqlite3.connect(db, timeout=10)
        try:
            con.executemany('UPDATE settings SET setting_value = setting_default WHERE setting_id = ?', [(k,) for k in FEN_PERSONAL_KEYS])
            con.commit()
        finally:
            con.close()
    return True


def migrate_from_old_id(home):
    """First load under the new add-on id: copy this profile's settings and menus from the original skin."""
    if SKIN_ID == OLD_SKIN_ID or home.getProperty('TopMenu.MigrateRunning'):
        return False
    new_dir = tp('special://profile/addon_data/%s' % SKIN_ID)
    old_dir = tp('special://profile/addon_data/%s' % OLD_SKIN_ID)
    done = os.path.join(new_dir, 'migrated_from_%s.done' % OLD_SKIN_ID)
    if os.path.exists(done):
        return False
    os.makedirs(new_dir, exist_ok=True)
    old_settings = os.path.join(old_dir, 'settings.xml')
    if not os.path.exists(old_settings):
        with open(done, 'w') as f:
            f.write('nothing to migrate')
        return False
    home.setProperty('TopMenu.MigrateRunning', '1')
    try:
        log('taking over settings and menus from %s' % OLD_SKIN_ID)
        old_path, new_path = 'addon_data/%s/' % OLD_SKIN_ID, 'addon_data/%s/' % SKIN_ID
        root = ET.parse(old_settings).getroot()
        for st in root.findall('setting'):
            if st.get('id'):
                apply_skin_setting(st.get('id'), st.get('type'), (st.text or '').replace(old_path, new_path))
        # other files of the old skin data (profile set-up marker, custom images, ...)
        for name in os.listdir(old_dir):
            src, dst = os.path.join(old_dir, name), os.path.join(new_dir, name)
            if name == 'settings.xml' or os.path.exists(dst):
                continue
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
        # skinshortcuts keeps the menus/widgets per skin id: copy them to the new id
        ss = tp('special://profile/addon_data/script.skinshortcuts')
        copied = 0
        if os.path.isdir(ss):
            for name in os.listdir(ss):
                if not ((name.startswith(OLD_SKIN_ID + '-') and name.endswith('.DATA.xml')) or name == OLD_SKIN_ID + '.properties'):
                    continue
                dst = os.path.join(ss, SKIN_ID + name[len(OLD_SKIN_ID):])
                if os.path.exists(dst):
                    continue
                with open(os.path.join(ss, name), encoding='utf-8') as f:
                    text = f.read()
                with open(dst, 'w', encoding='utf-8') as f:
                    f.write(text.replace('|%s|' % OLD_SKIN_ID, '|%s|' % SKIN_ID))
                copied += 1
        stale = tp(MASTER + 'addon_data/script.skinshortcuts/%s.hash' % SKIN_ID)
        if os.path.exists(stale):
            os.remove(stale)
        with open(done, 'w') as f:
            f.write(datetime.datetime.now().isoformat())
        log('migrated %d menu files' % copied)
        xbmc.executebuiltin('RunScript(script.skinshortcuts,type=buildxml&mainmenuID=900&group=mainmenu|powermenu)')
        return True
    finally:
        home.clearProperty('TopMenu.MigrateRunning')


def rebuild_after_update():
    """After the skin was updated (e.g. from the repository) its folder is replaced, including the menu
    include file skinshortcuts generates there: rebuild it from this profile's menus (kept in addon_data)."""
    try:
        import xbmcaddon
        version = xbmcaddon.Addon(SKIN_ID).getAddonInfo('version')
    except Exception:
        return
    stamp = tp('special://profile/addon_data/%s/skin_version.txt' % SKIN_ID)
    try:
        with open(stamp) as f:
            last = f.read().strip()
    except IOError:
        last = ''
    if last == version:
        return
    os.makedirs(os.path.dirname(stamp), exist_ok=True)
    with open(stamp, 'w') as f:
        f.write(version)
    # (no record yet = installed or updated by a version without this check: rebuild to be safe)
    log('skin version %s -> %s: rebuilding menus' % (last or '?', version))
    try:
        clean_widget_titles()
    except Exception as exc:
        log('row titles: %s' % exc)
    stale = tp(MASTER + 'addon_data/script.skinshortcuts/%s.hash' % SKIN_ID)
    if os.path.exists(stale):
        os.remove(stale)
    xbmc.executebuiltin('RunScript(script.skinshortcuts,type=buildxml&mainmenuID=900&group=mainmenu|powermenu)')
    return True


# ---------------- widget titles: "Fen Light+ - Movies" -> "Movies" ----------------
TITLE_PREFIXES = ['Fen Light+', 'Fen Light', 'FenLight+', 'FenLight', 'Fen', 'TheMovieDb Helper', 'TMDbHelper',
                  'TMDb Helper', 'Skin Helper Widgets', 'Library Node Editor']


def addon_names():
    """names of the installed video add-ons, used as prefixes skinshortcuts puts before a widget's own name"""
    import json
    names = list(TITLE_PREFIXES)
    try:
        req = {'jsonrpc': '2.0', 'id': 1, 'method': 'Addons.GetAddons',
               'params': {'type': 'xbmc.python.pluginsource', 'properties': ['name']}}
        res = json.loads(xbmc.executeJSONRPC(json.dumps(req)))
        for a in res.get('result', {}).get('addons', []):
            n = re.sub(r'\[/?[A-Za-z]+[^\]]*\]', '', a.get('name') or '').strip()
            if n and n not in names:
                names.append(n)
    except Exception:
        pass
    return sorted(names, key=len, reverse=True)  # longest first: "Fen Light+" before "Fen"


def clean_title(title, names):
    """drop the add-on name before the widget's name and a trailing "| [I]list author[/I]" """
    new = title
    for n in names:
        m = re.match(r'\s*%s\s*[-\u2013:|]\s*(.+)$' % re.escape(n), new, re.I)
        if m:
            new = m.group(1)
            break
    new = re.sub(r'\s*\|\s*\[I\].*?\[/I\]\s*$', '', new).strip()
    return new or title


def clean_widget_titles():
    """Home rows (skinshortcuts properties) and hub rows / spotlights (skin strings). Returns True when the
    menus have to be rebuilt."""
    names = addon_names()
    # hub rows, spotlights: Skin.String(<id>.label)
    try:
        root = ET.parse(tp('special://profile/addon_data/%s/settings.xml' % SKIN_ID)).getroot()
        for st in root.findall('setting'):
            sid, val = st.get('id') or '', st.text or ''
            if sid.endswith('.label') and val:
                new = clean_title(val, names)
                if new != val:
                    apply_skin_setting(sid, 'string', new)
    except Exception as exc:
        log('hub titles: %s' % exc)
    # Home rows: script.skinshortcuts/<skin>.properties, entries [group, item, 'widgetName[.n]', label]
    path = tp('special://profile/addon_data/script.skinshortcuts/%s.properties' % SKIN_ID)
    try:
        with open(path, encoding='utf-8') as f:
            data = ast.literal_eval(f.read())
    except Exception:
        return False
    changed = 0
    for entry in data:
        if len(entry) == 4 and str(entry[2]).startswith('widgetName') and entry[3]:
            new = clean_title(entry[3], names)
            if new != entry[3]:
                entry[3] = new
                changed += 1
    if not changed:
        return False
    with open(path, 'w', encoding='utf-8') as f:
        f.write(repr(data).replace('],', '],\n'))
    log('%d row titles shortened' % changed)
    return True


def rebuild_menus():
    stale = tp('special://profile/addon_data/script.skinshortcuts/%s.hash' % SKIN_ID)
    if os.path.exists(stale):
        os.remove(stale)
    xbmc.executebuiltin('RunScript(script.skinshortcuts,type=buildxml&mainmenuID=900&group=mainmenu|powermenu)')


def categories_source():
    """streaming-only setups (no Kodi library): the Categories page uses Fen Light+'s genre lists"""
    if xbmc.getInfoLabel('Skin.String(categories_types)') in ('', 'LibraryList') \
            and xbmc.getCondVisibility('System.AddonIsEnabled(plugin.video.fenlight)') \
            and not xbmc.getCondVisibility('Library.HasContent(movies) | Library.HasContent(tvshows)'):
        xbmc.executebuiltin('Skin.SetString(categories_types,FenLightList)')
        xbmc.executebuiltin('Skin.SetString(categories_types.label,Fen Light+ genre lists)')
        log('categories: no library, using the Fen Light+ genre lists')


MYLIST_ROWS = (('510', 'Movies', 'plugin://plugin.video.fenlight/?mode=build_movie_list&action=trakt_watchlist&category_name=Movies+Watchlist'),
               ('520', 'TV Shows', 'plugin://plugin.video.fenlight/?mode=build_tvshow_list&action=trakt_watchlist&category_name=TV+Shows+Watchlist'))


def mylist_source():
    """My List shows the Trakt watchlist through Fen Light+ (its "Add to My List" becomes add to the Trakt watchlist).
    Done once per profile, so turning the option off again in the skin settings is respected."""
    marker = tp('special://profile/addon_data/%s/mylist_trakt.done' % SKIN_ID)
    if os.path.exists(marker) or not xbmc.getCondVisibility('System.AddonIsEnabled(plugin.video.fenlight)'):
        return
    for row, label, path in MYLIST_ROWS:
        cur = xbmc.getInfoLabel('Skin.String(bingiehub-mylist-%s.path)' % row)
        if not cur or 'themoviedb.helper?info=trakt_watchlist' in cur:
            apply_skin_setting('bingiehub-mylist-%s.path' % row, 'string', path)
            apply_skin_setting('bingiehub-mylist-%s.label' % row, 'string', label)
            apply_skin_setting('bingiehub-mylist-%s.target' % row, 'string', 'videos')
    apply_skin_setting('AddToWatchlist', 'bool', 'true')
    os.makedirs(os.path.dirname(marker), exist_ok=True)
    open(marker, 'w').close()
    log('My List: Trakt watchlist rows from Fen Light+')


_FEN = 'plugin://plugin.video.fenlight/?'
HUB_DEFAULTS = (
    ('bingiehub-movies-510', 'In Progress', 'name=In+Progress&mode=build_movie_list&action=in_progress_movies'),
    ('bingiehub-movies-520', 'Trending', 'name=Trending&mode=build_movie_list&action=trakt_movies_trending&random_support=true'),
    ('bingiehub-movies-530', 'Popular', 'name=Popular&mode=build_movie_list&action=tmdb_movies_popular'),
    ('bingiehub-movies-540', 'Latest Releases', 'name=Latest+Releases&mode=build_movie_list&action=tmdb_movies_latest_releases'),
    ('bingiehub-movies-550', 'Blockbusters', 'name=Blockbusters&mode=build_movie_list&action=tmdb_movies_blockbusters'),
    ('bingiehub-movies-560', 'Movies Watchlist', 'mode=build_movie_list&action=trakt_watchlist&category_name=Movies+Watchlist'),
    ('bingiehub-new-510', 'Trending Movies', 'name=Trending+Recent&mode=build_movie_list&action=trakt_movies_trending_recent'),
    ('bingiehub-new-520', 'Popular TV Today', 'name=Popular+Today&mode=build_tvshow_list&action=tmdb_tv_popular_today'),
    ('bingiehub-new-530', 'Popular Movies Today', 'name=Popular+Today&mode=build_movie_list&action=tmdb_movies_popular_today'),
    ('bingiehub-new-540', 'New TV Premieres', 'name=Premieres&mode=build_tvshow_list&action=tmdb_tv_premieres'),
    ('bingiehub-new-550', 'Coming Soon', 'name=Upcoming&mode=build_movie_list&action=tmdb_movies_upcoming'),
    ('bingiehub-tvshows-510', 'Next Episodes', 'name=Next+Episodes&mode=build_next_episode'),
    ('bingiehub-tvshows-520', 'In Progress', 'name=In+Progress&mode=build_tvshow_list&action=in_progress_tvshows'),
    ('bingiehub-tvshows-530', 'Trending', 'name=Trending&mode=build_tvshow_list&action=trakt_tv_trending&random_support=true'),
    ('bingiehub-tvshows-540', 'TV Shows', 'mode=build_tvshow_list&action=trakt_watchlist&category_name=TV+Shows+Watchlist'),
)
SPOTLIGHT_DEFAULTS = (
    ('spotlightmovies', 'Popular Today', 'name=Popular+Today&mode=build_movie_list&action=tmdb_movies_popular_today'),
    ('spotlightnew', 'Trending Recent', 'name=Trending+Recent&mode=build_movie_list&action=trakt_movies_trending_recent'),
    ('spotlighttvshows', 'Popular Today', 'name=Popular+Today&mode=build_tvshow_list&action=tmdb_tv_popular_today'),
)


def hub_defaults():
    """A fresh install (e.g. a TV with no Kodi library) has no hub rows or hub spotlights set, and the skin's
    fallbacks read the library, so the Movies, New & Popular and TV Shows hubs come up empty. Fill the empty
    ones with Fen Light+ lists. Done once per profile, so rows cleared on purpose later stay cleared."""
    marker = tp('special://profile/addon_data/%s/hub_defaults.done' % SKIN_ID)
    if os.path.exists(marker) or not xbmc.getCondVisibility('System.AddonIsEnabled(plugin.video.fenlight)'):
        return
    n = 0
    for base, label, query in HUB_DEFAULTS + SPOTLIGHT_DEFAULTS:
        if xbmc.getInfoLabel('Skin.String(%s.path)' % base):
            continue
        apply_skin_setting(base + '.path', 'string', _FEN + query)
        apply_skin_setting(base + '.label', 'string', label)
        if base.startswith('bingiehub-'):
            apply_skin_setting(base + '.target', 'string', 'videos')
        n += 1
    os.makedirs(os.path.dirname(marker), exist_ok=True)
    open(marker, 'w').close()
    log('hub defaults: %d empty hub rows/spotlights set to Fen Light+ lists' % n)


def init_new_profile(home):
    marker = tp('special://profile/addon_data/%s/topmenu_profile_init.done' % SKIN_ID)
    if is_master() or os.path.exists(marker) or home.getProperty('TopMenu.ProfileInitRunning'):
        return
    home.setProperty('TopMenu.ProfileInitRunning', '1')
    try:
        master_name = read_profiles()[0][0] if read_profiles() else 'master'
        log('setting up profile %s from %s' % (xbmc.getInfoLabel('System.ProfileName'), master_name))
        for sid, stype, value in master_skin_settings():
            apply_skin_setting(sid, stype, value)
        copy_tree(tp(MASTER + 'addon_data/script.skinshortcuts'), tp('special://profile/addon_data/script.skinshortcuts'),
                  skip=lambda n: n.endswith('.hash'))
        fen = copy_fen()
        yt_src, yt_dst = tp(MASTER + 'addon_data/plugin.video.youtube'), tp('special://profile/addon_data/plugin.video.youtube')
        for name in ('settings.xml', 'api_keys.json'):  # trailers; YouTube sign-in (access_manager.json) stays personal
            if os.path.exists(os.path.join(yt_src, name)):
                os.makedirs(yt_dst, exist_ok=True)
                shutil.copy2(os.path.join(yt_src, name), os.path.join(yt_dst, name))
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, 'w') as f:
            f.write(datetime.datetime.now().isoformat())
        if fen:
            xbmc.executebuiltin('RunPlugin(plugin://plugin.video.fenlight/?mode=sync_settings&silent=true)')
        xbmc.executebuiltin('Notification("%s","Profile set up from %s",6000)' % (xbmc.getInfoLabel('System.ProfileName'), master_name))
        # skinshortcuts keeps its "nothing changed" hash in the MASTER profile: drop it so the copied menus get built
        stale = tp(MASTER + 'addon_data/script.skinshortcuts/%s.hash' % xbmc.getSkinDir())
        if os.path.exists(stale):
            os.remove(stale)
        xbmc.executebuiltin('RunScript(script.skinshortcuts,type=buildxml&mainmenuID=900&group=mainmenu|powermenu)')
    finally:
        home.clearProperty('TopMenu.ProfileInitRunning')


def main():
    home = xbmcgui.Window(10000)
    try:
        publish_profiles(home)
        if not migrate_from_old_id(home):
            if not rebuild_after_update() and clean_widget_titles():
                rebuild_menus()
        init_new_profile(home)
        categories_source()
        mylist_source()
        if is_master():
            hub_defaults()  # other profiles copy the master's hubs below
        if not is_master():
            n = sync_hubs()
            if n:
                log('%d hub settings synced from the master profile' % n)
    except Exception as exc:
        log('profile handling failed: %s' % exc)
    today = datetime.date.today()
    first_day = today - datetime.timedelta(days=DAYS - 1)
    fmt = date_format()
    for i in range(DAYS):
        home.setProperty('TopMenu.Date.%d' % i, (today - datetime.timedelta(days=i)).strftime(fmt))
    try:
        titles = new_season_titles(today, first_day)
    except Exception as exc:  # keep the skin working if Fen Light+ changes its cache
        log('new season lookup failed: %s' % exc)
        titles = []
    for i in range(MAX_SHOWS):
        if i < len(titles):
            home.setProperty('TopMenu.NewSeason.%d' % i, titles[i])
        else:
            home.clearProperty('TopMenu.NewSeason.%d' % i)
    log('dates %s..%s, %d shows with a new season' % (first_day, today, len(titles)))
    # upcoming releases for the bell (runs on its own, refreshes at most every 12 h)
    xbmc.executebuiltin('RunScript(special://skin/scripts/notifications.py)')


def play_trailer():
    home = xbmcgui.Window(10000)
    # snapshot taken when the card was opened (focus is on the card's buttons, so ListItem is empty there)
    url = home.getProperty('TopCard.Trailer') or xbmc.getInfoLabel('ListItem.Trailer')
    player = xbmc.Player()
    if not url or player.isPlaying():
        return
    home.setProperty('TopCard.TrailerPlaying', '1')
    home.clearProperty('TopCard.TrailerFile')
    player.play(url, windowed=True)
    # the YouTube add-on needs a moment to resolve; remember what started, so stop never hits real playback
    for _ in range(150):
        xbmc.sleep(100)
        if not player.isPlayingVideo():
            continue
        if not home.getProperty('TopCard.TrailerPlaying'):
            # a key was pressed while it was resolving: drop the late trailer, but never a film/episode
            if not xbmc.getCondVisibility('VideoPlayer.Content(movies) | VideoPlayer.Content(episodes)'):
                player.stop()
            return
        try:
            home.setProperty('TopCard.TrailerFile', player.getPlayingFile())
        except RuntimeError:
            pass
        return
    home.clearProperty('TopCard.TrailerPlaying')


def stop_trailer():
    home = xbmcgui.Window(10000)
    started = home.getProperty('TopCard.TrailerFile')
    home.clearProperty('TopCard.TrailerPlaying')
    home.clearProperty('TopCard.TrailerFile')
    if not started:
        return  # nothing playing yet (play_trailer drops it if it arrives late)
    player = xbmc.Player()
    try:
        if player.isPlayingVideo() and player.getPlayingFile() == started:
            player.stop()
    except RuntimeError:
        pass


def startup():
    """Welcome wizard (window 1101): in a new profile, copy the master setup and go straight to Home."""
    home = xbmcgui.Window(10000)
    if migrate_from_old_id(home):  # first load under the new id: the old settings say the wizard was done
        for _ in range(50):
            if xbmc.getCondVisibility('Skin.HasSetting(BingieFirstStartupDone) + Skin.HasSetting(BingieSecondStartupDone)'):
                break
            xbmc.sleep(100)
        xbmc.executebuiltin('ReplaceWindow(Home)')
        return
    marker = tp('special://profile/addon_data/%s/topmenu_profile_init.done' % SKIN_ID)
    if is_master() or os.path.exists(marker) or not master_skin_settings() or home.getProperty('TopMenu.ProfileInitRunning'):
        return  # (the wizard window can load twice; only the first run does the work)
    init_new_profile(home)
    for _ in range(50):  # Skin.SetBool is queued: wait for the wizard flags before leaving, or Home sends us back
        if xbmc.getCondVisibility('Skin.HasSetting(BingieFirstStartupDone) + Skin.HasSetting(BingieSecondStartupDone)'):
            break
        xbmc.sleep(100)
    xbmc.executebuiltin('ReplaceWindow(Home)')


def toggle_trailer():
    """Trailer button of the enlarged card: play it in the card, or stop it if it is the one playing."""
    home = xbmcgui.Window(10000)
    if home.getProperty('TopCard.TrailerPlaying') and xbmc.Player().isPlayingVideo():
        stop_trailer()
    else:
        home.clearProperty('TopCard.TrailerPlaying')
        play_trailer()


def toggle_watched():
    """Eye button of the enlarged card: let Fen Light+ mark the snapshot item (TopCard.*) watched or unwatched."""
    try:
        from urllib.parse import urlencode
    except ImportError:
        from urllib import urlencode
    home = xbmcgui.Window(10000)
    prop = lambda k: home.getProperty('TopCard.' + k)
    dbtype, tmdb_id = prop('DBType'), prop('TmdbId')
    if not tmdb_id or dbtype not in ('movie', 'tvshow', 'episode'):
        return
    watched = prop('Watched') not in ('', '0')
    action = 'mark_as_unwatched' if watched else 'mark_as_watched'
    params = {'action': action, 'tmdb_id': tmdb_id}
    if dbtype == 'movie':
        params.update(mode='watched_status.mark_movie', title=prop('Title'))
    else:
        show = prop('ShowTitle') or prop('Title')
        params.update(title=show, tvdb_id=prop('TvdbId') or '0')
        if dbtype == 'tvshow':
            # a whole show: every aired episode, so ask first
            question = 'Mark every episode of %s as %s?' % (show, 'unwatched' if watched else 'watched')
            if not xbmcgui.Dialog().yesno(show, question):
                return
            params.update(mode='watched_status.mark_tvshow')
        else:
            if not prop('Season') or not prop('Episode'):
                return
            params.update(mode='watched_status.mark_episode', season=prop('Season'), episode=prop('Episode'))
    home.setProperty('TopCard.Watched', '0' if watched else '1')  # the button flips straight away
    log('mark %s %s %s' % (dbtype, tmdb_id, action))
    xbmc.executebuiltin('RunPlugin(plugin://plugin.video.fenlight/?%s)' % urlencode(params))


def get_dir(path, fields):
    import json
    q = {'jsonrpc': '2.0', 'id': 1, 'method': 'Files.GetDirectory',
         'params': {'directory': path, 'media': 'video', 'properties': fields}}
    return json.loads(xbmc.executeJSONRPC(json.dumps(q))).get('result', {}).get('files') or []


def next_up(tmdb_id):
    """Title page: the next unwatched episode of a show (Fen Light+ watched status), for the Play button,
    the episode line and the Episodes tab's starting season. Written to Home TitlePage.Next.*"""
    home = xbmcgui.Window(10000)
    pre = 'TitlePage.Next.'
    for k in ('TmdbId', 'Season', 'Episode', 'Title', 'Plot', 'Minutes', 'Path', 'SeasonIndex', 'EpisodeIndex'):
        home.clearProperty(pre + k)
    if not tmdb_id.isdigit():
        return
    fen = 'plugin://plugin.video.fenlight/?mode='
    seasons = get_dir(fen + 'build_season_list&tmdb_id=' + tmdb_id, ['season', 'playcount'])
    if not seasons:
        return
    real = [(i, s) for i, s in enumerate(seasons) if (s.get('season') or 0) > 0] or list(enumerate(seasons))
    # the first season not fully watched; all watched -> start again from the first one
    s_idx, season = next(((i, s) for i, s in real if not s.get('playcount')), real[0])
    eps = get_dir(season['file'], ['title', 'season', 'episode', 'plot', 'runtime', 'playcount'])
    if not eps:
        return
    e_idx, ep = next(((i, e) for i, e in enumerate(eps) if not e.get('playcount')), (0, eps[0]))
    vals = {'Season': ep.get('season'), 'Episode': ep.get('episode'), 'Title': ep.get('title') or ep.get('label'),
            'Plot': ep.get('plot'), 'Minutes': (ep.get('runtime') or 0) // 60 or '', 'Path': ep.get('file'),
            'SeasonIndex': s_idx, 'EpisodeIndex': e_idx}
    for k, v in vals.items():
        home.setProperty(pre + k, str(v if v is not None else ''))
    home.setProperty(pre + 'TmdbId', tmdb_id)  # last: the skin shows the line once this matches the page
    log('next up %s: S%sE%s' % (tmdb_id, vals['Season'], vals['Episode']))
    preselect_episode(tmdb_id)


def preselect_episode(tmdb_id):
    """Title page Episodes tab: move the season list (9310) and the episode row (9320) to the next unwatched
    episode, without taking the focus. Kodi fills those lists once the tab is shown, so wait for them
    while this title's page stays open."""
    home = xbmcgui.Window(10000)
    get = lambda k: home.getProperty('TitlePage.Next.' + k)
    try:
        s_idx, e_idx = int(get('SeasonIndex') or 0), int(get('EpisodeIndex') or 0)
    except ValueError:
        return
    if not s_idx and not e_idx:
        return
    season = get('Season')
    cond, info, monitor = xbmc.getCondVisibility, xbmc.getInfoLabel, xbmc.Monitor()
    alive = lambda: cond('Window.IsVisible(movieinformation)') and home.getProperty('TP.TmdbId') == tmdb_id
    while not monitor.abortRequested() and alive():
        if cond('Integer.IsGreater(Container(9310).NumItems,%d)' % s_idx):
            break
        monitor.waitForAbort(0.2)
    else:
        return
    if s_idx and info('Container(9310).CurrentItem') == '1':  # not moved by hand yet
        xbmc.executebuiltin('Control.Move(9310,%d)' % s_idx)
    if not e_idx:
        return
    for _ in range(100):  # that season's episodes
        monitor.waitForAbort(0.1)
        if not alive():
            return
        if info('Container(9320).ListItem.Season') == season and \
                cond('Integer.IsGreater(Container(9320).NumItems,%d)' % e_idx):
            if info('Container(9320).CurrentItem') == '1':
                xbmc.executebuiltin('Control.Move(9320,%d)' % e_idx)
            return


def open_title(position):
    """More like this on a title page: open that title's page. Kodi closes the info page on Info, so the
    list (path in Home TP.Open.Path) is loaded in window 1170, the title picked there and its info opened."""
    home = xbmcgui.Window(10000)
    try:
        index = max(0, int(position) - 1)
    except ValueError:
        return
    tmdb_id = home.getProperty('TP.TmdbId')
    if not tmdb_id:
        return
    if home.getProperty('TopCard.DBType') == 'tvshow':
        path = 'build_tvshow_list&action=tmdb_tv_recommendations'
    else:
        path = 'build_movie_list&action=tmdb_movies_recommendations'
    # the same list as the title page's More like this row (IncludesTitlePage.xml TPRecsPath)
    home.setProperty('TP.Open.Path', 'plugin://plugin.video.fenlight/?mode=%s&key_id=%s' % (path, tmdb_id))
    token = str(int(home.getProperty('TP.Open.Token') or 0) + 1)
    home.setProperty('TP.Open.Token', token)
    cond = xbmc.getCondVisibility
    xbmc.executebuiltin('Dialog.Close(movieinformation,true)')
    xbmc.executebuiltin('ActivateWindow(1170)')
    for _ in range(100):
        xbmc.sleep(100)
        if cond('Window.IsActive(1170) + Integer.IsGreater(Container(100).NumItems,%d)' % index):
            break
    else:
        xbmc.executebuiltin('Dialog.Close(1170)')
        return
    xbmc.executebuiltin('SetFocus(100,%d,absolute)' % index)
    xbmc.sleep(100)
    xbmc.executebuiltin('Action(Info)')
    monitor = xbmc.Monitor()
    for _ in range(50):
        if cond('Window.IsVisible(movieinformation)'):
            break
        monitor.waitForAbort(0.1)
    # stay until that page is left (a newer opentitle takes over)
    while not monitor.abortRequested() and cond('Window.IsVisible(movieinformation)'):
        monitor.waitForAbort(0.5)
    if home.getProperty('TP.Open.Token') == token:
        xbmc.executebuiltin('Dialog.Close(1170)')


def title_menu():
    """Menu button of the title page: Fen Light+'s Trakt Manager, Extras and Options for the title."""
    try:
        from urllib.parse import urlencode
    except ImportError:
        from urllib import urlencode
    home = xbmcgui.Window(10000)
    prop = lambda k: home.getProperty('TopCard.' + k)
    media = prop('DBType')
    tmdb_id = home.getProperty('TP.TmdbId')
    if media not in ('movie', 'tvshow') or not tmdb_id:
        return
    fen = 'plugin://plugin.video.fenlight/?'
    entries = [
        ('Trakt Manager', {'mode': 'trakt_manager_choice', 'tmdb_id': tmdb_id, 'imdb_id': prop('ImdbId'),
                           'tvdb_id': prop('TvdbId') or 'None', 'media_type': media, 'icon': prop('Poster')}),
        ('Extras', {'mode': 'extras_menu_choice', 'tmdb_id': tmdb_id, 'media_type': media, 'is_external': 'true'}),
        ('Options', {'mode': 'options_menu_choice', 'content': media, 'tmdb_id': tmdb_id, 'poster': prop('Poster'),
                     'is_external': 'true'}),
    ]
    choice = xbmcgui.Dialog().contextmenu([e[0] for e in entries])
    if choice >= 0:
        xbmc.executebuiltin('RunPlugin(%s%s)' % (fen, urlencode(entries[choice][1])))


# ---- Netflix-style search screen (xml/Custom_1172_NFSearch.xml) -------------------------------------
# The skin adds letters itself (instant); these keep the term tidy and turn it into the result lists:
# Home NFSearch.Path = films + TV shows from Fen Light+ merged by plugin.video.kodimod.mix,
# Home NFSearch.PeoplePath = people (TMDbHelper, so OK opens the same actor page as the title page).
def search_apply(term):
    try:
        from urllib.parse import quote
    except ImportError:
        from urllib import quote
    home = xbmcgui.Window(10000)
    q = ' '.join(term.split())
    if len(q) < 2:
        for k in ('Path', 'PeoplePath', 'Query'):
            home.clearProperty('NFSearch.' + k)
        return
    if home.getProperty('NFSearch.Query') == q:
        return
    fen = 'plugin://plugin.video.fenlight/?mode=%s&action=%s&query=%s&key_id=%s'
    films = fen % ('build_movie_list', 'tmdb_movies_search', quote(q), quote(q))
    shows = fen % ('build_tvshow_list', 'tmdb_tv_search', quote(q), quote(q))
    home.setProperty('NFSearch.Query', q)
    home.setProperty('NFSearch.Path', 'plugin://plugin.video.kodimod.mix/?path=%s&path=%s&limit=40'
                     % (quote(films, safe=''), quote(shows, safe='')))
    home.setProperty('NFSearch.PeoplePath',
                     'plugin://plugin.video.themoviedb.helper/?info=search&tmdb_type=person&query=%s' % quote(q))


def search_update():
    """after a key press: search once typing pauses"""
    home = xbmcgui.Window(10000)
    term = home.getProperty('NFSearch.Term')
    xbmc.Monitor().waitForAbort(0.8)
    if home.getProperty('NFSearch.Term') == term:
        search_apply(term)


def search_edit(op):
    home = xbmcgui.Window(10000)
    term = home.getProperty('NFSearch.Term')
    if op == 'del':
        term = term[:-1]
    elif op == 'space':
        if term and not term.endswith(' '):
            term += ' '
    elif op == 'clear':
        term = ''
    elif op == 'input':
        typed = xbmcgui.Dialog().input('Search', term)
        if not typed and not term:
            return
        term = typed
        home.setProperty('NFSearch.Term', term)
        search_apply(term)
        return
    home.setProperty('NFSearch.Term', term)
    search_update()


ACTION = sys.argv[1] if len(sys.argv) > 1 else ''
if ACTION == 'toggletrailer':
    toggle_trailer()
elif ACTION == 'togglewatched':
    toggle_watched()
elif ACTION == 'startup':
    startup()
elif ACTION == 'trailer':
    play_trailer()
elif ACTION == 'stoptrailer':
    stop_trailer()
elif ACTION == 'searchupdate':
    search_update()
elif ACTION == 'searchedit':
    search_edit(sys.argv[2] if len(sys.argv) > 2 else '')
elif ACTION == 'menu':
    title_menu()
elif ACTION == 'opentitle':
    open_title(sys.argv[2] if len(sys.argv) > 2 else '')
elif ACTION == 'nextup':
    next_up(sys.argv[2] if len(sys.argv) > 2 else '')
else:
    main()
