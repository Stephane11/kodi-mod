# Generates the "cards" block of IncludesTopMenu.xml (between the CARDS markers).
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
import re, sys
P = SKIN + r"/xml/IncludesTopMenu.xml"
DAYS, SHOWS, TOP = 31, 40, 10
CARD_W, CARD_H, GAP, ROW_GAP = 274, 154, 8, 32
ITEM_W, ITEM_H = CARD_W + GAP, CARD_H + ROW_GAP          # 282 x 186
PITCH = 40 + ITEM_H                                       # header + row = 226
POS_W, POS_H, RANK_W = 137, 194, 170
RANK_ITEM_W = RANK_W - 28 + POS_W + 9                     # 288
CARD_LEFT = 137

def ors(parts): return "[" + " | ".join(parts) + "]"

def recent(info):
    return "!String.IsEmpty(%s) + %s" % (info, ors(["String.IsEqual(%s,Window(Home).Property(TopMenu.Date.%d))" % (info, i) for i in range(DAYS)]))
def newseason(title):
    return ors(["String.IsEqual(%s,Window(Home).Property(TopMenu.NewSeason.%d))" % (title, i) for i in range(SHOWS)])
def top10(title, lists=(90082, 90083)):
    # guard each list with NumItems: while a list is still loading Kodi can resolve its items to the row's own item
    return ors(["[Integer.IsGreater(Container(%d).NumItems,0) + !Container(%d).IsUpdating + %s]" % (c, c, ors(["String.IsEqual(%s,Container(%d).ListItemAbsolute(%d).Title)" % (title, c, i) for i in range(TOP)])) for c in lists])

x = []
a = x.append
a('    <!-- ===== generated (gen_topmenu_cards.py): Home rows as design cards + badges ===== -->')
a('    <!-- Badge rules: Recently Added = released (ListItem.Premiered) in the last %d days;' % DAYS)
a('         New Season = show whose latest season (2+) first aired in the last %d days (scripts/topmenu_helper.py, from the Fen Light+ cache);' % DAYS)
a('         TOP 10 = in the Fen Light+ "Trending UK" lists (Trakt, gb), containers 90082 (films) / 90083 (series). -->')
a('    <expression name="TopCardIsNewSeason">String.IsEqual(ListItem.DBType,tvshow) + !String.IsEmpty(ListItem.Title) + %s</expression>' % newseason("ListItem.Title"))
a('    <expression name="TopCardIsRecent">[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)] + !$EXP[TopCardIsNewSeason] + %s</expression>' % recent("ListItem.Premiered"))
a('    <expression name="TopCardIsTop10">[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)] + !String.IsEmpty(ListItem.Title) + %s</expression>' % top10("ListItem.Title"))
a('    <expression name="TopHeroIsNewSeason">!String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.Title) + [%s | %s]</expression>' % (newseason("Container(1508).ListItem.Title"), newseason("Container(1508).ListItem.TVShowTitle")))
a('    <expression name="TopHeroIsRecent">!$EXP[TopHeroIsNewSeason] + %s</expression>' % recent("Container(1508).ListItem.Premiered"))
a('    <variable name="TopHeroTop10Label">')
for c, kind in ((90082, "movie"), (90083, "tv")):
    for i in range(TOP):
        if kind == "movie":
            cond = 'String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.Title) + String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,Container(1508).ListItem.Title)' % (c, i)
            lab = '$LOCALIZE[320247] %d $LOCALIZE[320248]' % (i + 1)
        else:
            cond = '!String.IsEqual(Container(1508).ListItem.DBType,movie) + [String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,Container(1508).ListItem.Title) | String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,Container(1508).ListItem.TVShowTitle)] + !String.IsEmpty(Container(%d).ListItemAbsolute(%d).Title)' % (c, i, c, i, c, i)
            lab = '$LOCALIZE[320247] %d $LOCALIZE[320249]' % (i + 1)
        a('        <value condition="%s">%s</value>' % (cond, lab))
a('    </variable>')

# vertical scrolling of the rows (replaces the classic fixed-focus slide amounts in the top layout)
a('    <include name="TopMenu_Fixed_Focus_Navigation">')
a('        <!-- rows below the spotlight slide up 130 (not the full 250) so the enlarged card has room under the top bar; the hover card follows (+120) -->')
a('        <animation effect="slide" end="0,-130" time="300" condition="Control.IsVisible(1508) + Integer.IsGreater(Container(77777).Position,0)">Conditional</animation>')
for k in range(4, 61, 2):
    a('        <animation effect="slide" end="0,-%d" time="300" condition="Integer.IsGreater(Container(77777).Position,%d)">Conditional</animation>' % (PITCH, k))
a('    </include>')
a('    <include name="Bingie_TopMenu_AutoPreview" />')



def overlays(w, h, showtag):
    o = []
    if showtag:
        o.append('''            <control type="image">
                <left>4</left>
                <top>0</top>
                <width>20</width>
                <height>28</height>
                <texture>topmenu/top10_tag.png</texture>
                <visible>$EXP[TopCardIsTop10]</visible>
            </control>''')
    for label, bw, cond in (("$LOCALIZE[320256]", 112, "$EXP[TopCardIsRecent]"), ("$LOCALIZE[320257]", 96, "$EXP[TopCardIsNewSeason]")):
        o.append('''            <control type="group">
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>22</height>
                <visible>%s + !Integer.IsGreater(ListItem.PercentPlayed,0)</visible>
                <control type="image">
                    <width>%d</width>
                    <height>22</height>
                    <texture border="4,4,4,0">topmenu/card_badge.png</texture>
                </control>
                <control type="label">
                    <top>1</top>
                    <width>%d</width>
                    <height>22</height>
                    <font>Bold14</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <align>center</align>
                    <aligny>center</aligny>
                    <label>%s</label>
                </control>
            </control>''' % ((w - bw) // 2, h - 22, bw, cond, bw, bw, label))
    o.append('''            <control type="image">
                <!-- watched (Fen Light+ / Trakt play count) -->
                <left>%d</left>
                <top>6</top>
                <width>32</width>
                <height>32</height>
                <texture>topmenu/card_watched.png</texture>
                <visible>Integer.IsGreater(ListItem.PlayCount,0)</visible>
            </control>''' % (w - 38))
    # part watched: percentage in a circle (same style as the tick); films/episodes = resume point, shows = episodes watched
    o.append('''            <control type="group">
                <left>%d</left>
                <top>4</top>
                <width>38</width>
                <height>38</height>
                <visible>!Integer.IsGreater(ListItem.PlayCount,0) + [Integer.IsGreater(ListItem.PercentPlayed,0) | Integer.IsGreater(ListItem.Property(watchedprogress),0)]</visible>
                <control type="image">
                    <texture>topmenu/card_percent.png</texture>
                </control>
                <control type="label">
                    <width>38</width>
                    <height>38</height>
                    <font>Bold12</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <align>center</align>
                    <aligny>center</aligny>
                    <label>$VAR[TopCardPercent]%%</label>
                </control>
            </control>''' % (w - 42))
    return "\n".join(o)

def card(focused):
    s = ['            <control type="group">',
         '                <left>%d</left>' % CARD_LEFT,
         '                <width>%d</width>' % CARD_W,
         '                <height>%d</height>' % CARD_H]
    if focused:
        s.append('                <animation effect="zoom" start="100" end="104" center="auto" time="150" tween="sine" condition="Control.HasFocus($PARAM[widgetid])">Conditional</animation>')
    s.append('''                <control type="image">
                    <texture colordiffuse="FF2A2A2A">topmenu/card_mask.png</texture>
                </control>
                <control type="image">
                    <texture background="true" diffuse="topmenu/card_mask.png">$VAR[LandscapeImage]</texture>
                    <aspectratio scalediffuse="false">scale</aspectratio>
                </control>
                <control type="image">
                    <!-- no landscape art: put the clear logo over the fanart, like the design -->
                    <left>24</left>
                    <top>30</top>
                    <width>%d</width>
                    <height>%d</height>
                    <texture background="true">$INFO[ListItem.Art(clearlogo)]</texture>
                    <aspectratio align="center" aligny="center">keep</aspectratio>
                    <visible>String.IsEmpty(ListItem.Art(landscape)) + String.IsEmpty(ListItem.Art(tvshow.landscape)) + String.IsEmpty(ListItem.Art(season.landscape))</visible>
                    <visible>!String.IsEqual(ListItem.DBType,episode)</visible>
                </control>''' % (CARD_W - 48, CARD_H - 60))
    s.append(overlays(CARD_W, CARD_H, True))
    if focused:
        s.append('''                <control type="image">
                    <left>-5</left>
                    <top>-5</top>
                    <width>%d</width>
                    <height>%d</height>
                    <texture border="14">topmenu/card_focus.png</texture>
                    <visible>Control.HasFocus($PARAM[widgetid])</visible>
                </control>''' % (CARD_W + 10, CARD_H + 10))
    s.append('            </control>')
    return "\n".join(s)

a('''    <variable name="TopCardPercent">
        <value condition="Integer.IsGreater(ListItem.PercentPlayed,0)">$INFO[ListItem.PercentPlayed]</value>
        <value>$INFO[ListItem.Property(watchedprogress)]</value>
    </variable>''')
a('    <!-- landscape card row (used for every widget row while the top-menu layout is on) -->')
a('    <include name="widget_layout_topmenu">')
a('        <height>%d</height>' % ITEM_H)
a('        <itemlayout width="%d" height="%d">' % (ITEM_W, ITEM_H))
a(card(False))
a('        </itemlayout>')
a('        <focusedlayout width="%d" height="%d">' % (ITEM_W, ITEM_H))
a(card(True))
a('''            <include content="HiddenWidgetButton">
                <param name="widget" value="TopMenu" />
                <param name="widgetstyle" value="landscape" />
                <param name="widgetid" value="$PARAM[widgetid]" />
            </include>''')
a('        </focusedlayout>')
a('    </include>')

def poster(focused):
    s = ['''            <control type="image">
                <left>%d</left>
                <width>%d</width>
                <height>%d</height>
                <texture>$INFO[ListItem.CurrentItem,topmenu/rank/,.png]</texture>
            </control>''' % (CARD_LEFT, RANK_W, POS_H),
         '            <control type="group">',
         '                <left>%d</left>' % (CARD_LEFT + RANK_W - 28),
         '                <width>%d</width>' % POS_W,
         '                <height>%d</height>' % POS_H]
    if focused:
        s.append('                <animation effect="zoom" start="100" end="104" center="auto" time="150" tween="sine" condition="Control.HasFocus($PARAM[id])">Conditional</animation>')
    s.append('''                <control type="image">
                    <texture colordiffuse="FF2A2A2A">topmenu/poster_mask.png</texture>
                </control>
                <control type="image">
                    <texture background="true" diffuse="topmenu/poster_mask.png">$INFO[ListItem.Art(poster)]</texture>
                    <aspectratio scalediffuse="false">scale</aspectratio>
                </control>''')
    s.append(overlays(POS_W, POS_H, False))
    if focused:
        s.append('''                <control type="image">
                    <left>-5</left>
                    <top>-5</top>
                    <width>%d</width>
                    <height>%d</height>
                    <texture border="14">topmenu/poster_focus.png</texture>
                    <visible>Control.HasFocus($PARAM[id])</visible>
                </control>''' % (POS_W + 10, POS_H + 10))
    s.append('            </control>')
    return "\n".join(s)

a('    <!-- numbered "Top 10" row (Home only) -->')
a('''    <include name="TopMenuTop10Row">
        <param name="id" />
        <param name="label" />
        <param name="path" />
        <definition>
            <control type="group" id="20$PARAM[id]">
                <height>40</height>
                <visible>Container($PARAM[id]).IsUpdating | Integer.IsGreater(Container($PARAM[id]).NumItems,0)</visible>
                <include>TopMenu_Fixed_Focus_Navigation</include>
                <control type="label">
                    <left>135</left>
                    <width>1500</width>
                    <height>40</height>
                    <font>Bold26</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <aligny>center</aligny>
                    <label>$PARAM[label]</label>
                </control>
            </control>
            <control type="fixedlist" id="$PARAM[id]">
                <visible>Container($PARAM[id]).IsUpdating | Integer.IsGreater(Container($PARAM[id]).NumItems,0)</visible>
                <orientation>horizontal</orientation>
                <width>100%%</width>
                <height>%d</height>
                <include>ScrollTime</include>
                <preloaditems>2</preloaditems>
                <include content="WidgetBaseBingieIncludes">
                    <param name="widgetid" value="$PARAM[id]" />
                </include>
                <onfocus>SetProperty(ShowWidget,1,home)</onfocus>
                <onfocus>SetProperty(TopCardPath,"$PARAM[path]",home)</onfocus>
                <onfocus>SetProperty(TMDbHelper.WidgetContainer,$PARAM[id],home)</onfocus>
                <include>TopCardOpenOnClick</include>
                <itemlayout width="%d" height="%d">''' % (POS_H + ROW_GAP, RANK_ITEM_W, POS_H + ROW_GAP))
a(poster(False))
a('                </itemlayout>')
a('                <focusedlayout width="%d" height="%d">' % (RANK_ITEM_W, POS_H + ROW_GAP))
a(poster(True))
a('''                </focusedlayout>
                <content target="videos" browse="never" limit="10">$PARAM[path]</content>
            </control>
        </definition>
    </include>
    <include name="TopMenuTop10Rows">
        <include content="TopMenuTop10Row">
            <param name="id" value="9301" />
            <param name="label" value="$LOCALIZE[320258]" />
            <param name="path" value="plugin://plugin.video.fenlight/?mode=build_tvshow_list&amp;action=trakt_tv_trending_uk" />
        </include>
        <include content="TopMenuTop10Row">
            <param name="id" value="9302" />
            <param name="label" value="$LOCALIZE[320259]" />
            <param name="path" value="plugin://plugin.video.fenlight/?mode=build_movie_list&amp;action=trakt_movies_trending_uk" />
        </include>
    </include>''')
a('    <!-- ===== end generated cards block ===== -->')

block = "\n".join(l for l in x if l is not None)
src = open(P, encoding="utf-8").read()
start, end = "    <!-- ===== generated (gen_topmenu_cards.py)", "    <!-- ===== end generated cards block ===== -->"
if start in src:
    i = src.index(start); j = src.index(end) + len(end)
    src = src[:i] + block + src[j:]
else:
    k = src.rindex("</includes>")
    src = src[:k] + block + "\n" + src[k:]
open(P, "w", encoding="utf-8", newline="\r\n").write(src)
print("written", len(block))

# ---------------- hover card (pass 6: still image + buttons, OK opens it) ----------------
src = open(P, encoding="utf-8").read()
def grab(name):
    i = src.index('<variable name="%s">' % name); j = src.index('</variable>', i) + len('</variable>')
    return src[i:j]
H_START, H_END = "    <!-- ===== generated hover card ===== -->", "    <!-- ===== end generated hover card ===== -->"
OPEN = "ControlGroup(9400).HasFocus()"
PROP = "Window(Home).Property(TopCard.%s)"
# card geometry (1080p): 480 wide, 16:9 picture + panel
W, MH, PH = 480, 270, 200
H = MH + PH
LEFT, TOP = 120, 452 - H // 2
BTN, GAP = 44, 10
HELPER = "special://skin/scripts/topmenu_helper.py"

def either(open_cond, hover_cond):
    """condition true for the snapshot (card opened) or the live focused item (hover)"""
    return "[[%s + %s] | [!%s + %s]]" % (OPEN, open_cond, OPEN, hover_cond)
def li_cond(tmpl):
    """tmpl uses {} for the info source, e.g. String.IsEqual({DBType},episode)"""
    return either(tmpl.format(**{k: PROP % k for k in FIELDS}), tmpl.format(**{k: v[1] for k, v in FIELDS.items()}))
# snapshot fields: name -> (value written on OK, live infolabel used for conditions)
FIELDS = {
    "DBType": ("$INFO[ListItem.DBType]", "ListItem.DBType"),
    "Mpaa": ("$ESCINFO[ListItem.Mpaa]", "ListItem.Mpaa"),
    "Res": ("$INFO[ListItem.VideoResolution]", "ListItem.VideoResolution"),
    "Trailer": ("$ESCINFO[ListItem.Trailer]", "ListItem.Trailer"),
    "Genre": ("$ESCINFO[ListItem.Genre]", "ListItem.Genre"),
    "Watched": ("$INFO[ListItem.PlayCount]", "ListItem.PlayCount"),
    "TmdbId": ("$INFO[ListItem.UniqueID(tmdb)]", "ListItem.UniqueID(tmdb)"),
    "TvdbId": ("$INFO[ListItem.UniqueID(tvdb)]", "ListItem.UniqueID(tvdb)"),
    "Season": ("$INFO[ListItem.Season]", "ListItem.Season"),
    "Episode": ("$INFO[ListItem.Episode]", "ListItem.Episode"),
    "Title": ("$ESCINFO[ListItem.Title]", "ListItem.Title"),
    "ShowTitle": ("$ESCINFO[ListItem.TVShowTitle]", "ListItem.TVShowTitle"),
    "ImdbNumber": ("$INFO[ListItem.IMDBNumber]", "ListItem.IMDBNumber"),
}
SHOWN = {  # labels/textures shown in the card: name -> live value
    "Fanart": "$VAR[TopCardFanart]",
    "Logo": "$VAR[TopCardLogo]",
    "MPAA": "$VAR[TopCardMPAA]",
    "MPAAColor": "$VAR[TopCardMPAAColor]",
    "Length": "$VAR[TopCardLength]",
    "Genre": "$INFO[ListItem.Genre]",
}

h = [H_START]
for n in ("TopHeroType", "TopHeroMPAA", "TopHeroMPAAColor"):
    h.append("    " + grab(n).replace("Container(1508).ListItem", "ListItem").replace('name="TopHero', 'name="TopCard'))
h.append('''    <variable name="TopCardLength">
        <value condition="String.IsEqual(ListItem.DBType,episode)">$INFO[ListItem.Season,S,]$INFO[ListItem.Episode,:E,]$INFO[ListItem.Title,  ,]</value>
        <value condition="!String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Property(TotalSeasons))">$INFO[ListItem.Property(TotalSeasons)] $LOCALIZE[320254]</value>
        <value condition="!String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Property(TotalEpisodes))">$INFO[ListItem.Property(TotalEpisodes)] $LOCALIZE[320253]</value>
        <value condition="String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Duration) + String.IsEqual(ListItem.Duration(h),0)">$INFO[ListItem.Duration(mm)]m</value>
        <value condition="String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Duration)">$INFO[ListItem.Duration(h)]h $INFO[ListItem.Duration(mm)]m</value>
    </variable>
    <variable name="TopCardFanart">
        <value condition="!String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value>
        <value>$VAR[LandscapeImage]</value>
    </variable>
    <variable name="TopCardLogo">
        <value condition="!String.IsEmpty(ListItem.Art(clearlogo))">$INFO[ListItem.Art(clearlogo)]</value>
        <value>$INFO[ListItem.Art(tvshow.clearlogo)]</value>
    </variable>''')
# what the card shows: the snapshot while its buttons have focus, else the hovered item
for n, live in SHOWN.items():
    h.append('''    <variable name="TopCardShown%s">
        <value condition="%s">$INFO[%s]</value>
        <value>%s</value>
    </variable>''' % (n, OPEN, PROP % n, live))
h.append('''    <!-- personal lists: Trakt watchlist / collection / own lists, favourites, skin My List (tick instead of +) -->
    <expression name="TopCardIsPersonal">String.Contains(Window(Home).Property(TopCardPath),watchlist) | String.Contains(Window(Home).Property(TopCardPath),trakt_collection) | String.Contains(Window(Home).Property(TopCardPath),my_lists) | String.Contains(Window(Home).Property(TopCardPath),favorites) | String.Contains(Window(Home).Property(TopCardPath),favourites) | String.Contains(Window(Home).Property(TopCardPath),mylist)</expression>
    <expression name="TopCardIsMedia">String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow) | String.IsEqual(ListItem.DBType,episode) | String.IsEqual(ListItem.DBType,season)</expression>
    <!-- hover: shown after 1 s without a key press (TopCard.Open bridges the key press that opens it) -->
    <expression name="TopCardShow">$EXP[IsTopMenuLayout] + ControlGroup(77777).HasFocus() + !$EXP[IsCurrentWidgetSpotlight] + [System.IdleTime(1) | !String.IsEmpty(Window(Home).Property(TopCard.Open))] + !System.HasVisibleModalDialog + !Window.IsActive(DialogVideoInfo.xml) + [$EXP[TopCardIsMedia]]</expression>
    <expression name="TopCardCanOpen">$EXP[IsTopMenuLayout] + !$EXP[IsCurrentWidgetSpotlight] + String.IsEmpty(Window(Home).Property(TopCard.Skip)) + [$EXP[TopCardIsMedia]]</expression>
    <expression name="TopCardTrailerOn">%s + !String.IsEmpty(Window(Home).Property(TopCard.TrailerPlaying)) + $EXP[IsPlayingUnrecognizedContent]</expression>''' % OPEN)

# OK on a row card: copy the item into TopCard.* and move focus to the card's Play button
oc = ['    <!-- on every row list of the top-menu layout: OK opens the enlarged card instead of playing straight away -->',
      '    <include name="TopCardOpenOnClick">',
      '        <onclick condition="$EXP[TopCardCanOpen]">SetProperty(TopCard.List,$INFO[System.CurrentControlId],home)</onclick>']
for n, live in SHOWN.items():
    if n in FIELDS:
        continue
    oc.append('        <onclick condition="$EXP[TopCardCanOpen]">SetProperty(TopCard.%s,%s,home)</onclick>' % (n, live.replace("$VAR[", "$ESCVAR[").replace("$INFO[", "$ESCINFO[")))
for n, (val, _) in FIELDS.items():
    oc.append('        <onclick condition="$EXP[TopCardCanOpen]">SetProperty(TopCard.%s,%s,home)</onclick>' % (n, val))
oc += ['        <onclick condition="$EXP[TopCardCanOpen]">SetProperty(TopCard.Open,1,home)</onclick>',
       '        <onclick condition="$EXP[TopCardCanOpen]">SetFocus(9401)</onclick>',
       '    </include>']
h.append("\n".join(oc))
BACK = "SetFocus($INFO[Window(Home).Property(TopCard.List)])"
h.append('''    <!-- leaving the card (Back / Up / Down / Left): stop its trailer, give focus back to the row -->
    <include name="TopCardClose_onback">
        <onback>RunScript(%s,stoptrailer)</onback>
        <onback>ClearProperty(TopCard.Open,home)</onback>
        <onback>%s</onback>
    </include>\n    <include name="TopCardClose_onup">
        <onup>RunScript(%s,stoptrailer)</onup>
        <onup>ClearProperty(TopCard.Open,home)</onup>
        <onup>%s</onup>
    </include>\n    <include name="TopCardClose_ondown">
        <ondown>RunScript(%s,stoptrailer)</ondown>
        <ondown>ClearProperty(TopCard.Open,home)</ondown>
        <ondown>%s</ondown>
    </include>\n    <include name="TopCardClose_onleft">
        <onleft>RunScript(%s,stoptrailer)</onleft>
        <onleft>ClearProperty(TopCard.Open,home)</onleft>
        <onleft>%s</onleft>
    </include>
    <include name="TopCardButtonNav">
        <include>TopCardClose_onback</include>
        <include>TopCardClose_onup</include>
        <include>TopCardClose_ondown</include>
    </include>
    <!-- hand an action to the row item itself (its normal OK / info / context menu) -->
    <include name="TopCardToRow">
        <param name="action" />
        <definition>
            <onclick>RunScript(%s,stoptrailer)</onclick>
            <onclick>SetProperty(TopCard.Skip,1,home)</onclick>
            <onclick>ClearProperty(TopCard.Open,home)</onclick>
            <onclick>%s</onclick>
            <onclick>Action($PARAM[action])</onclick>
            <onclick>AlarmClock(topcardskip,ClearProperty(TopCard.Skip,home),00:02,silent)</onclick>
        </definition>
    </include>''' % ((HELPER, BACK) * 5))

def circle(cid, tex, tex_fo, left=None, extra=""):
    pos = "" if left is None else "\n                <left>%d</left>\n                <top>0</top>" % left
    return '''            <control type="button" id="%d">%s
                <width>%d</width>
                <height>%d</height>
                <texturenofocus>%s</texturenofocus>
                <texturefocus>%s</texturefocus>
                <animation effect="zoom" end="112" center="auto" time="120">Focus</animation>
                <include>TopCardButtonNav</include>%s
            </control>''' % (cid, pos, BTN, BTN, tex, tex_fo, extra)

h.append('''    <!-- enlarged card over the focused row card (design: captures/card new.JPG): still picture + info.
         Hover (1 s idle) only shows it; OK moves focus to its buttons: Play (the item's normal OK),
         Trailer (plays in the picture, OK again stops it), Menu (context menu), Watched, More (info).
         Buttons are dimmed until OK; the focused one gets a name above it. -->
    <include name="TopMenuHoverCard">
        <control type="group">
            <visible>$EXP[TopCardShow] | %(OPEN)s</visible>
            <left>%(LEFT)d</left>
            <top>%(TOP)d</top>
            <width>%(W)d</width>
            <height>%(H)d</height>
            <animation effect="slide" end="0,-180" time="0" condition="!Integer.IsGreater(Container(77777).Position,2)">Conditional</animation>
            <animation effect="slide" end="0,120" time="0" condition="Control.IsVisible(1508) + Integer.IsGreater(Container(77777).Position,0)">Conditional</animation>
            <animation effect="slide" end="0,20" time="0" condition="Control.HasFocus(9301) | Control.HasFocus(9302) | [%(OPEN)s + [String.IsEqual(Window(Home).Property(TopCard.List),9301) | String.IsEqual(Window(Home).Property(TopCard.List),9302)]]">Conditional</animation>
            <animation type="Visible">
                <effect type="fade" start="0" end="100" time="200" />
                <effect type="zoom" start="70" end="100" center="%(CX)d,%(CY)d" time="220" tween="cubic" easing="out" />
            </animation>
            <animation effect="fade" start="100" end="0" time="80">Hidden</animation>
            <control type="image">
                <left>-30</left>
                <top>-24</top>
                <width>%(SW)d</width>
                <height>%(SH)d</height>
                <texture>topmenu/hc_shadow.png</texture>
            </control>
            <!-- picture + logo; the trailer replaces it while it plays -->
            <control type="image">
                <width>%(W)d</width>
                <height>%(MH)d</height>
                <texture colordiffuse="FF2A2A2A">topmenu/hc_media_mask.png</texture>
            </control>
            <control type="image">
                <width>%(W)d</width>
                <height>%(MH)d</height>
                <texture background="true" diffuse="topmenu/hc_media_mask.png">$VAR[TopCardShownFanart]</texture>
                <aspectratio scalediffuse="false">scale</aspectratio>
            </control>
            <control type="image">
                <top>%(SHADE_T)d</top>
                <width>%(W)d</width>
                <height>%(SHADE_H)d</height>
                <texture colordiffuse="B3000000">topmenu/hero_shade.png</texture>
                <visible>!$EXP[TopCardTrailerOn]</visible>
            </control>
            <control type="image">
                <left>20</left>
                <top>%(LOGO_T)d</top>
                <width>245</width>
                <height>77</height>
                <texture background="true">$VAR[TopCardShownLogo]</texture>
                <aspectratio align="left" aligny="bottom">keep</aspectratio>
                <visible>!$EXP[TopCardTrailerOn]</visible>
            </control>
            <control type="videowindow">
                <width>%(W)d</width>
                <height>%(MH)d</height>
                <visible>$EXP[TopCardTrailerOn]</visible>
            </control>
            <!-- panel -->
            <control type="image">
                <top>%(MH)d</top>
                <width>%(W)d</width>
                <height>%(PH)d</height>
                <texture colordiffuse="FF181818">topmenu/hc_panel.png</texture>
            </control>
            <control type="group" id="9400">
                <left>20</left>
                <top>%(BTN_T)d</top>
                <!-- dimmed while focus is still on the row: OK enters the card and lights them up -->
                <animation effect="fade" start="100" end="35" time="150" condition="!%(OPEN)s">Conditional</animation>
                <width>%(BW)d</width>
                <height>%(BTN)d</height>
                <control type="grouplist" id="9406">
                    <width>%(GW)d</width>
                    <height>%(BTN)d</height>
                    <orientation>horizontal</orientation>
                    <itemgap>%(GAP)d</itemgap>
                    <usecontrolcoords>true</usecontrolcoords>
                    <onright condition="Control.IsVisible(9404)">SetFocus(9404)</onright>
                    <onright condition="!Control.IsVisible(9404)">SetFocus(9405)</onright>
                    <include>TopCardClose_onleft</include>
''' % dict(OPEN=OPEN, LEFT=LEFT, TOP=TOP, W=W, H=H, MH=MH, PH=PH, CX=W // 2, CY=H // 2, SW=W + 60, SH=H + 60,
           SHADE_T=MH - 117, SHADE_H=117, LOGO_T=MH - 95, BTN_T=MH + 20, BTN=BTN, BW=W - 40, GW=W - 40 - BTN - 10, GAP=GAP))
play = circle(9401, "topmenu/hc_play.png", "topmenu/hc_play_fo.png", extra="\n                <include content=\"TopCardToRow\"><param name=\"action\" value=\"Select\" /></include>")
trailer = '''            <control type="button" id="9402">
                <width min="120">auto</width>
                <height>%d</height>
                <textoffsetx>22</textoffsetx>
                <font>Bold22</font>
                <align>center</align>
                <aligny>center</aligny>
                <textcolor>FFFFFFFF</textcolor>
                <focusedcolor>FF141414</focusedcolor>
                <texturenofocus border="22">topmenu/hc_pill.png</texturenofocus>
                <texturefocus border="22">topmenu/hc_pill_fo.png</texturefocus>
                <label>$LOCALIZE[20410]</label>
                <animation effect="zoom" end="106" center="auto" time="120">Focus</animation>
                <onclick>RunScript(%s,toggletrailer)</onclick>
                <include>TopCardButtonNav</include>
                <visible>%s</visible>
            </control>''' % (BTN, HELPER, li_cond("!String.IsEmpty({Trailer})"))
# + (or a tick on personal lists): two buttons, button textures do not take variables
CTX = "\n                <include content=\"TopCardToRow\"><param name=\"action\" value=\"ContextMenu\" /></include>"
CTX += "\n                <onright condition=\"Control.IsVisible(9404)\">SetFocus(9404)</onright>\n                <onright condition=\"!Control.IsVisible(9404)\">SetFocus(9405)</onright>"
add = '''            <control type="radiobutton" id="9403">
                <width>%d</width>
                <height>%d</height>
                <texturefocus />
                <texturenofocus />
                <radioposx>6</radioposx>
                <radioposy>0</radioposy>
                <radiowidth>%d</radiowidth>
                <radioheight>%d</radioheight>
                <textureradioofffocus>topmenu/hc_menu_fo.png</textureradioofffocus>
                <textureradiooffnofocus>topmenu/hc_menu.png</textureradiooffnofocus>
                <textureradioonfocus>topmenu/hc_menu_fo.png</textureradioonfocus>
                <textureradioonnofocus>topmenu/hc_menu.png</textureradioonnofocus>
                <selected>$EXP[TopCardIsPersonal]</selected>
                <animation effect="zoom" end="112" center="auto" time="120">Focus</animation>
                <include>TopCardButtonNav</include>%s
            </control>''' % (BTN + 6, BTN, BTN, BTN, CTX)
# watched / not watched (Fen Light+ marks it, and with Watched Indicators = Trakt it goes to Trakt)
like = '''            <control type="radiobutton" id="9404">
                <left>%d</left>
                <width>%d</width>
                <height>%d</height>
                <texturefocus />
                <texturenofocus />
                <radioposx>0</radioposx>
                <radioposy>0</radioposy>
                <radiowidth>%d</radiowidth>
                <radioheight>%d</radioheight>
                <textureradioofffocus>topmenu/hc_watch_fo.png</textureradioofffocus>
                <textureradiooffnofocus>topmenu/hc_watch.png</textureradiooffnofocus>
                <textureradioonfocus>topmenu/hc_watched_fo.png</textureradioonfocus>
                <textureradioonnofocus>topmenu/hc_watched.png</textureradioonnofocus>
                <selected>%s</selected>
                <animation effect="zoom" end="112" center="auto" time="120">Focus</animation>
                <onclick>RunScript(%s,togglewatched)</onclick>
                <onleft>9406</onleft>
                <onright>9405</onright>
                <include>TopCardButtonNav</include>
                <visible>%s</visible>
            </control>''' % (W - 40 - 2 * BTN - GAP, BTN, BTN, BTN, BTN, li_cond("Integer.IsGreater({Watched},0)"), HELPER,
                       li_cond("[String.IsEqual({DBType},movie) | String.IsEqual({DBType},tvshow) | String.IsEqual({DBType},episode)]"))
more = circle(9405, "topmenu/hc_more.png", "topmenu/hc_more_fo.png", left=W - 40 - BTN,
              extra="\n                <onleft condition=\"Control.IsVisible(9404)\">SetFocus(9404)</onleft>\n                <onleft condition=\"!Control.IsVisible(9404)\">SetFocus(9406)</onleft>\n                <include content=\"TopCardToRow\"><param name=\"action\" value=\"Info\" /></include>")
ind = lambda b: "\n".join("    " + l for l in b.split("\n"))
h.append("\n".join([ind(play), ind(trailer), ind(add), "                </control>", like, more, "            </control>"]))

# ---- names for the focused button (tooltip above it) + outline while the card has focus ----
TIP_T = MH + 20 - 44          # tooltip box top (32 high), arrow right under it
TRAILER_W = 120               # Trailer pill width (auto, min 120: "Trailer" fits in it)
def tip(cid, text, cx, align, visible=None):
    """align: center (box centred on cx) | left (box starts near the card's left) | right (box ends near the card's right)"""
    if align == "center": gl = cx - 150
    elif align == "left": gl = 12
    else: gl = W - 12 - 300
    vis = "Control.HasFocus(%d)" % cid + (" + " + visible if visible else "")
    return """            <control type="group">
                <visible>%(VIS)s</visible>
                <animation effect="fade" start="0" end="100" time="120">Visible</animation>
                <control type="grouplist">
                    <left>%(GL)d</left>
                    <top>%(TT)d</top>
                    <width>300</width>
                    <height>32</height>
                    <orientation>horizontal</orientation>
                    <align>%(AL)s</align>
                    <control type="button">
                        <width min="40">auto</width>
                        <height>32</height>
                        <textoffsetx>12</textoffsetx>
                        <font>Bold20</font>
                        <align>left</align>
                        <aligny>center</aligny>
                        <enable>false</enable>
                        <disabledcolor>FF141414</disabledcolor>
                        <texturenofocus border="8">topmenu/hc_tip.png</texturenofocus>
                        <texturefocus border="8">topmenu/hc_tip.png</texturefocus>
                        <label>%(TXT)s</label>
                    </control>
                </control>
                <control type="image">
                    <left>%(AX)d</left>
                    <top>%(AT)d</top>
                    <width>16</width>
                    <height>9</height>
                    <texture>topmenu/hc_tip_arrow.png</texture>
                </control>
            </control>""" % dict(VIS=vis, GL=gl, TT=TIP_T, AL=align, TXT=text, AX=cx - 8, AT=TIP_T + 31)
WATCHED = li_cond("Integer.IsGreater({Watched},0)")
tips = [
    """            <!-- outline round the card while it has focus -->
            <control type="image">
                <left>-4</left>
                <top>-4</top>
                <width>%d</width>
                <height>%d</height>
                <texture border="14">topmenu/hc_outline.png</texture>
                <visible>%s</visible>
            </control>""" % (W + 8, H + 8, OPEN),
    tip(9401, "$LOCALIZE[208]", 20 + BTN // 2, "left"),
    tip(9403, "Menu", 20 + BTN + GAP + TRAILER_W + GAP + 6 + BTN // 2, "center", "Control.IsVisible(9402)"),
    tip(9403, "Menu", 20 + BTN + GAP + 6 + BTN // 2, "center", "!Control.IsVisible(9402)"),
    tip(9404, "Mark as watched", W - 20 - 2 * BTN - GAP + BTN // 2, "right", "![" + WATCHED + "]"),
    tip(9404, "Mark as unwatched", W - 20 - 2 * BTN - GAP + BTN // 2, "right", WATCHED),
    tip(9405, "More info", W - 20 - BTN // 2, "right"),
]
h.append("\n".join(tips))

h.append('''            <control type="grouplist">
                <left>20</left>
                <top>%(META_T)d</top>
                <width>%(BW)d</width>
                <height>34</height>
                <orientation>horizontal</orientation>
                <itemgap>14</itemgap>
                <usecontrolcoords>true</usecontrolcoords>
                <control type="group">
                    <width>%(IMDB_W)d</width>
                    <height>34</height>
                    <visible>%(HAS_IMDB)s</visible>
                    <control type="image">
                        <top>4</top>
                        <width>54</width>
                        <height>26</height>
                        <texture>topmenu/hc_imdb.png</texture>
                    </control>
                    <control type="label">
                        <left>62</left>
                        <width>%(IMDB_LW)d</width>
                        <height>34</height>
                        <font>Bold22</font>
                        <textcolor>FFFFFFFF</textcolor>
                        <aligny>center</aligny>
                        <label>$INFO[Container(99950).ListItem.Property(IMDb_Rating)]</label>
                    </control>
                </control>
                <!-- fallback: TMDbHelper sometimes stops adding the OMDb ratings until Kodi restarts;
                     show the TMDb rating it still passes on instead of an empty spot -->
                <control type="group">
                    <width>%(TMDB_W)d</width>
                    <height>34</height>
                    <visible>%(HAS_TMDB)s</visible>
                    <control type="image">
                        <top>4</top>
                        <width>60</width>
                        <height>26</height>
                        <texture>topmenu/hc_tmdb.png</texture>
                    </control>
                    <control type="label">
                        <left>68</left>
                        <width>%(IMDB_LW)d</width>
                        <height>34</height>
                        <font>Bold22</font>
                        <textcolor>FFFFFFFF</textcolor>
                        <aligny>center</aligny>
                        <label>$INFO[Container(99950).ListItem.Rating]</label>
                    </control>
                </control>
                <control type="button">
                    <top>3</top>
                    <width min="30">auto</width>
                    <height>28</height>
                    <textoffsetx>10</textoffsetx>
                    <font>Bold20</font>
                    <align>left</align>
                    <aligny>center</aligny>
                    <textcolor>FFFFFFFF</textcolor>
                    <focusedcolor>FFFFFFFF</focusedcolor>
                    <texturefocus border="14" colordiffuse="$VAR[TopCardShownMPAAColor]">topmenu/pill28.png</texturefocus>
                    <texturenofocus border="14" colordiffuse="$VAR[TopCardShownMPAAColor]">topmenu/pill28.png</texturenofocus>
                    <label>$VAR[TopCardShownMPAA]</label>
                    <enable>false</enable>
                    <disabledcolor>FFFFFFFF</disabledcolor>
                    <visible>%(HAS_MPAA)s</visible>
                </control>
                <control type="label">
                    <width>auto</width>
                    <height>34</height>
                    <font>Reg23</font>
                    <textcolor>B3FFFFFF</textcolor>
                    <aligny>center</aligny>
                    <label>$VAR[TopCardShownLength]</label>
                </control>
                <control type="button">
                    <top>5</top>
                    <width>42</width>
                    <height>25</height>
                    <font>Bold16</font>
                    <align>center</align>
                    <aligny>center</aligny>
                    <textoffsetx>0</textoffsetx>
                    <label>HD</label>
                    <enable>false</enable>
                    <disabledcolor>B3FFFFFF</disabledcolor>
                    <texturenofocus>topmenu/hc_box.png</texturenofocus>
                    <texturefocus>topmenu/hc_box.png</texturefocus>
                    <visible>%(HD)s</visible>
                </control>
            </control>
            <control type="label">
                <left>20</left>
                <top>%(GENRE_T)d</top>
                <width>%(BW)d</width>
                <height>34</height>
                <font>Reg23</font>
                <textcolor>FFFFFFFF</textcolor>
                <aligny>center</aligny>
                <label>$VAR[TopCardShownGenre]</label>
            </control>
        </control>
    </include>''' % dict(META_T=MH + 84, GENRE_T=MH + 132, BW=W - 40,
                         IMDB_W=104, IMDB_LW=42,
                         HAS_IMDB=li_cond("!String.IsEmpty({ImdbNumber}) + String.IsEqual(Container(99950).ListItem.IMDBNumber,{ImdbNumber}) + !String.IsEmpty(Container(99950).ListItem.Property(IMDb_Rating))"),
                         TMDB_W=110,
                         HAS_TMDB=li_cond("!String.IsEmpty({ImdbNumber}) + String.IsEqual(Container(99950).ListItem.IMDBNumber,{ImdbNumber}) + String.IsEmpty(Container(99950).ListItem.Property(IMDb_Rating)) + !String.IsEmpty(Container(99950).ListItem.Rating) + !String.IsEqual(Container(99950).ListItem.Rating,0.0)"),
                         HAS_MPAA=li_cond("!String.IsEmpty({Mpaa})"),
                         HD=li_cond("[String.IsEqual({Res},720) | String.IsEqual({Res},1080)]")))
h.append(H_END)
hblock = "\n".join(h)
if H_START in src:
    i = src.index(H_START); j = src.index(H_END) + len(H_END); src = src[:i] + hblock + src[j:]
else:
    k = src.rindex("</includes>"); src = src[:k] + hblock + "\n" + src[k:]
open(P, "w", encoding="utf-8", newline="\r\n").write(src)
print("hover card written")
