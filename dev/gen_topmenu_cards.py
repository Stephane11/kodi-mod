# Generates the rows block of IncludesTopMenu.xml (between the "generated" markers): Netflix-TV style rows.
#
#   Focused row : the focused title is a big landscape tile (920x518, logo + badges inside, white outline),
#                 the other titles are posters (290x482); type / genre / year / length / age + plot under the tile.
#   Other rows  : small landscape tiles (292x164). The focused row sits under the top bar; the next row peeks in.
#   Top 10 rows : outlined numbers in front of each title.
#   Watched     : the skin's tick (card_watched.png) and percentage circle (card_percent.png), top right.
#   OK          : films / shows open the info page; anything else keeps its normal action.
#
# Kodi picks the item layouts by condition (Control.HasFocus(<row>)), so one row switches between the two looks.
import os as _os
SKIN = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))).replace("\\", "/")  # skin folder (this file lives in dev/)
P = SKIN + r"/xml/IncludesTopMenu.xml"
DAYS, SHOWS, TOP = 31, 40, 10

# ---- geometry (1080p) ----
TL, TT = 60, 14                     # tiles start 60 px from the left, 14 px under the row title
BIG_W, BIG_H, BIG_GAP = 920, 518, 26
PO_W, PO_H, PO_GAP = 290, 482, 18
SM_W, SM_H, SM_GAP = 292, 164, 16
PO_TOP = TT + BIG_H - PO_H          # posters share the big tile's bottom edge
LIST_H = 720                        # tile + info line + 2 lines of plot
HEADER_H = 40
ROW_PITCH = HEADER_H + LIST_H       # 760: the next row's title lands at the bottom of the screen
FIRST_STEP = 248                    # banner -> first row: brings the first row title up under the top bar
RANK_BIG, RANK_PO, RANK_SM = 150, 120, 64   # room for the outlined number in Top 10 rows

def ors(parts): return "[" + " | ".join(parts) + "]"

def recent(info):
    return "!String.IsEmpty(%s) + %s" % (info, ors(["String.IsEqual(%s,Window(Home).Property(TopMenu.Date.%d))" % (info, i) for i in range(DAYS)]))
def newseason(title):
    return ors(["String.IsEqual(%s,Window(Home).Property(TopMenu.NewSeason.%d))" % (title, i) for i in range(SHOWS)])
def top10(title, lists=(90082, 90083)):
    # guard each list with NumItems: while a list is still loading Kodi can resolve its items to the row's own item
    return ors(["[Integer.IsGreater(Container(%d).NumItems,0) + !Container(%d).IsUpdating + %s]" % (c, c, ors(["String.IsEqual(%s,Container(%d).ListItemAbsolute(%d).Title)" % (title, c, i) for i in range(TOP)])) for c in lists])

def top10_label(prefix):
    """'No. 3 in Films' / 'No. 3 in Series' for the item at prefix (ListItem or Container(1508).ListItem)"""
    v = []
    for c, kind in ((90082, "movie"), (90083, "tv")):
        for i in range(TOP):
            if kind == "movie":
                cond = 'String.IsEqual(%s.DBType,movie) + !String.IsEmpty(%s.Title) + String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,%s.Title)' % (prefix, prefix, c, i, prefix)
                lab = '$LOCALIZE[320247] %d $LOCALIZE[320248]' % (i + 1)
            else:
                cond = '!String.IsEqual(%s.DBType,movie) + [String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,%s.Title) | String.IsEqual(Container(%d).ListItemAbsolute(%d).Title,%s.TVShowTitle)] + !String.IsEmpty(Container(%d).ListItemAbsolute(%d).Title)' % (prefix, c, i, prefix, c, i, prefix, c, i)
                lab = '$LOCALIZE[320247] %d $LOCALIZE[320249]' % (i + 1)
            v.append('        <value condition="%s">%s</value>' % (cond, lab))
    return "\n".join(v)

x = []
a = x.append
a('    <!-- ===== generated (gen_topmenu_cards.py): Netflix-style rows + badges ===== -->')
a('    <!-- Badge rules: Recently Added = released (ListItem.Premiered) in the last %d days;' % DAYS)
a('         New Season = show whose latest season (2+) first aired in the last %d days (scripts/topmenu_helper.py, from the Fen Light+ cache);' % DAYS)
a('         TOP 10 = in the Fen Light+ "Trending UK" lists (Trakt, gb), containers 90082 (films) / 90083 (series). -->')
a('    <expression name="TopCardIsNewSeason">String.IsEqual(ListItem.DBType,tvshow) + !String.IsEmpty(ListItem.Title) + %s</expression>' % newseason("ListItem.Title"))
a('    <expression name="TopCardIsRecent">[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)] + !$EXP[TopCardIsNewSeason] + %s</expression>' % recent("ListItem.Premiered"))
a('    <expression name="TopCardIsTop10">[String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)] + !String.IsEmpty(ListItem.Title) + %s</expression>' % top10("ListItem.Title"))
a('    <expression name="TopHeroIsNewSeason">!String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.Title) + [%s | %s]</expression>' % (newseason("Container(1508).ListItem.Title"), newseason("Container(1508).ListItem.TVShowTitle")))
a('    <expression name="TopHeroIsRecent">!$EXP[TopHeroIsNewSeason] + %s</expression>' % recent("Container(1508).ListItem.Premiered"))
a('    <variable name="TopHeroTop10Label">\n%s\n    </variable>' % top10_label("Container(1508).ListItem"))
a('    <variable name="TopCardTop10Label">\n%s\n    </variable>' % top10_label("ListItem"))

# ---- vertical scrolling: the focused row sits under the top bar ----
a('    <include name="TopMenu_Fixed_Focus_Navigation">')
a('        <!-- grouplist 77777: banner (1508) = position 0, then row N = title 2N-1 + tiles 2N. Each row is %d px (title %d + tiles %d). -->' % (ROW_PITCH, HEADER_H, LIST_H))
a('        <animation effect="slide" end="0,-%d" time="300" tween="cubic" easing="out" condition="Control.IsVisible(1508) + Integer.IsGreater(Container(77777).Position,0)">Conditional</animation>' % FIRST_STEP)
for k in range(2, 61, 2):
    a('        <animation effect="slide" end="0,-%d" time="300" tween="cubic" easing="out" condition="Integer.IsGreater(Container(77777).Position,%d)">Conditional</animation>' % (ROW_PITCH, k))
a('    </include>')
a('    <include name="Bingie_TopMenu_AutoPreview" />')

# ---- pieces ----
def watched(right, top, scale=1.0):
    t, c = int(32 * scale), int(38 * scale)
    f = "Bold16" if scale > 1.2 else "Bold12"
    return '''            <control type="image">
                <!-- watched (Fen Light+ / Trakt play count) -->
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>%d</height>
                <texture>topmenu/card_watched.png</texture>
                <visible>Integer.IsGreater(ListItem.PlayCount,0)</visible>
            </control>
            <control type="group">
                <!-- part watched: percentage in a circle; films/episodes = resume point, shows = episodes watched -->
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>%d</height>
                <visible>!Integer.IsGreater(ListItem.PlayCount,0) + [Integer.IsGreater(ListItem.PercentPlayed,0) | Integer.IsGreater(ListItem.Property(watchedprogress),0)]</visible>
                <control type="image">
                    <texture>topmenu/card_percent.png</texture>
                </control>
                <control type="label">
                    <width>%d</width>
                    <height>%d</height>
                    <font>%s</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <align>center</align>
                    <aligny>center</aligny>
                    <label>$VAR[TopCardPercent]%%</label>
                </control>
            </control>''' % (right - t - 6, top + 6, t, t, right - c - 4, top + 4, c, c, c, c, f)

def top10_tag(left, top):
    return '''            <control type="image">
                <left>%d</left>
                <top>%d</top>
                <width>20</width>
                <height>28</height>
                <texture>topmenu/top10_tag.png</texture>
                <visible>$EXP[TopCardIsTop10]</visible>
            </control>''' % (left, top)

def small(left):
    """landscape tile of a row that does not have focus"""
    return '''            <control type="group">
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>%d</height>
                <control type="image">
                    <texture colordiffuse="FF2A2A2A">topmenu/nf_small_mask.png</texture>
                </control>
                <control type="image">
                    <texture background="true" diffuse="topmenu/nf_small_mask.png">$VAR[LandscapeImage]</texture>
                    <aspectratio scalediffuse="false">scale</aspectratio>
                </control>
                <control type="image">
                    <!-- no landscape art: the clear logo over the fanart -->
                    <left>24</left>
                    <top>30</top>
                    <width>%d</width>
                    <height>%d</height>
                    <texture background="true">$INFO[ListItem.Art(clearlogo)]</texture>
                    <aspectratio align="center" aligny="center">keep</aspectratio>
                    <visible>String.IsEmpty(ListItem.Art(landscape)) + String.IsEmpty(ListItem.Art(tvshow.landscape)) + String.IsEmpty(ListItem.Art(season.landscape))</visible>
                    <visible>!String.IsEqual(ListItem.DBType,episode)</visible>
                </control>
%s
%s
            </control>''' % (left, TT, SM_W, SM_H, SM_W - 48, SM_H - 60, top10_tag(4, 0), watched(SM_W, 0))

def poster(left):
    """poster in the focused row (every title but the focused one)"""
    return '''            <control type="group">
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>%d</height>
                <control type="image">
                    <texture colordiffuse="FF2A2A2A">topmenu/nf_poster_mask.png</texture>
                </control>
                <control type="image">
                    <texture background="true" diffuse="topmenu/nf_poster_mask.png">$VAR[TopCardPoster]</texture>
                    <aspectratio scalediffuse="false">scale</aspectratio>
                </control>
%s
%s
            </control>''' % (left, PO_TOP, PO_W, PO_H, top10_tag(6, 0), watched(PO_W, 0))

def big(left, wid):
    """the focused title: big landscape tile, info line and plot under it"""
    return '''            <control type="group">
                <left>%(L)d</left>
                <top>%(T)d</top>
                <width>%(W)d</width>
                <height>%(H)d</height>
                <control type="image">
                    <texture colordiffuse="FF2A2A2A">topmenu/nf_big_mask.png</texture>
                </control>
                <control type="image">
                    <fadetime>200</fadetime>
                    <texture background="true" diffuse="topmenu/nf_big_mask.png">$VAR[TopCardBigArt]</texture>
                    <aspectratio scalediffuse="false" aligny="top">scale</aspectratio>
                </control>
                <control type="image">
                    <texture>topmenu/nf_big_shade.png</texture>
                </control>
                <!-- title logo bottom left (the title in text when there is no logo and no landscape art) -->
                <control type="image">
                    <left>36</left>
                    <top>%(LOGO_T)d</top>
                    <width>400</width>
                    <height>150</height>
                    <fadetime>200</fadetime>
                    <aspectratio align="left" aligny="bottom">keep</aspectratio>
                    <texture background="true">$VAR[TopCardLogo]</texture>
                    <visible>$EXP[TopCardHasLogo]</visible>
                </control>
                <control type="textbox">
                    <left>36</left>
                    <top>%(LOGO_T)d</top>
                    <width>560</width>
                    <height>150</height>
                    <aligny>bottom</aligny>
                    <font>Bold40</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <shadowcolor>99000000</shadowcolor>
                    <label>$VAR[TopCardTitle]</label>
                    <visible>!$EXP[TopCardHasLogo] + !$EXP[TopCardHasLandscape]</visible>
                </control>
                <!-- badges bottom right: No. 3 in Films at the edge, Recently added / New season left of it
                     (placed by hand: text inside a grouplist is not drawn in a list layout) -->
%(BADGES)s
%(WATCHED)s
                <control type="image">
                    <left>-5</left>
                    <top>-5</top>
                    <width>%(FW)d</width>
                    <height>%(FH)d</height>
                    <texture>topmenu/nf_big_focus.png</texture>
                    <visible>Control.HasFocus(%(WID)s)</visible>
                </control>
            </control>
            <!-- info line: Series • Drama • 2021 • 4 Seasons • (15). Button labels in a list are read from the window's
                 current item, not the tile's: right on Home (same item), wrong on the title page, which draws its own -->
            <control type="grouplist">
                <visible>!Window.IsActive(movieinformation)</visible>
                <left>%(L)d</left>
                <top>%(META_T)d</top>
                <width>%(W)d</width>
                <height>40</height>
                <orientation>horizontal</orientation>
                <itemgap>0</itemgap>
                <usecontrolcoords>true</usecontrolcoords>
                <!-- buttons, not labels: inside a list layout only buttons take an auto width -->
                <control type="button">
                    <width>auto</width>
                    <height>40</height>
                    <textoffsetx>0</textoffsetx>
                    <aligny>center</aligny>
                    <font>Bold24</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <focusedcolor>FFFFFFFF</focusedcolor>
                    <texturenofocus />
                    <texturefocus />
                    <label>$VAR[TopCardType]$INFO[ListItem.Genre,[COLOR 80FFFFFF]  •  [/COLOR],]$INFO[ListItem.Year,[COLOR 80FFFFFF]  •  [/COLOR],]$VAR[TopCardLength,[COLOR 80FFFFFF]  •  [/COLOR],]$VAR[TopCardMpaaDot]</label>
                </control>
                <control type="button">
                    <visible>!String.IsEmpty(ListItem.Mpaa)</visible>
                    <left>12</left>
                    <top>3</top>
                    <width min="34">auto</width>
                    <height>34</height>
                    <textoffsetx>8</textoffsetx>
                    <align>center</align>
                    <aligny>center</aligny>
                    <font>Bold18</font>
                    <textcolor>FFFFFFFF</textcolor>
                    <focusedcolor>FFFFFFFF</focusedcolor>
                    <texturenofocus border="17" colordiffuse="$VAR[TopCardMPAAColor]">topmenu/pill34.png</texturenofocus>
                    <texturefocus border="17" colordiffuse="$VAR[TopCardMPAAColor]">topmenu/pill34.png</texturefocus>
                    <label>$VAR[TopCardMPAA]</label>
                </control>
            </control>
            <!-- plot, 2 lines -->
            <control type="textbox">
                <left>%(L)d</left>
                <top>%(PLOT_T)d</top>
                <width>%(W)d</width>
                <height>72</height>
                <font>Reg26</font>
                <align>left</align>
                <textcolor>E6FFFFFF</textcolor>
                <autoscroll>false</autoscroll>
                <label>$INFO[ListItem.Plot]</label>
            </control>''' % dict(L=left, T=TT, W=BIG_W, H=BIG_H, LOGO_T=BIG_H - 34 - 150, BADGE_T=BIG_H - 62, BADGE_W=BIG_W - 300 - 20,
                                  WATCHED=watched(BIG_W - 6, 6, 1.4),
                                  BADGES="\n".join([
                                      badge(BIG_W - 20, BIG_H - 62, 204, "topmenu/top10.png", "$VAR[TopCardTop10Label]", "$EXP[TopCardIsTop10]"),
                                      badge(BIG_W - 20, BIG_H - 62, 188, "topmenu/recent.png", "$LOCALIZE[320250]", "$EXP[TopCardIsRecent]", (214, "$EXP[TopCardIsTop10]")),
                                      badge(BIG_W - 20, BIG_H - 62, 170, "topmenu/recent.png", "$LOCALIZE[320257]", "$EXP[TopCardIsNewSeason]", (214, "$EXP[TopCardIsTop10]"))]), FW=BIG_W + 10, FH=BIG_H + 10, WID=wid,
                                  META_T=TT + BIG_H + 20, PLOT_T=TT + BIG_H + 66)

def badge(right, top, width, icon, label, visible, shift_if=None):
    """dark badge with icon + text, right edge at `right`; slides left when `shift_if` is true"""
    shift = ('\n                    <animation effect="slide" end="-%d,0" time="0" condition="%s">Conditional</animation>' % shift_if) if shift_if else ''
    return '''                <control type="group">
                    <left>%d</left>
                    <top>%d</top>
                    <width>%d</width>
                    <height>42</height>
                    <visible>%s</visible>%s
                    <control type="image">
                        <texture border="8" colordiffuse="B3000000">topmenu/round8.png</texture>
                    </control>
                    <control type="image">
                        <left>10</left>
                        <top>10</top>
                        <width>22</width>
                        <height>22</height>
                        <aspectratio>keep</aspectratio>
                        <texture>%s</texture>
                    </control>
                    <control type="label">
                        <left>40</left>
                        <width>%d</width>
                        <height>42</height>
                        <aligny>center</aligny>
                        <font>Bold18</font>
                        <textcolor>FFFFFFFF</textcolor>
                        <label>%s</label>
                    </control>
                </control>''' % (right - width, top, width, visible, shift, icon, width - 46, label)

def rank(left, top, w, h):
    return '''            <control type="image">
                <left>%d</left>
                <top>%d</top>
                <width>%d</width>
                <height>%d</height>
                <aspectratio align="right" aligny="bottom">keep</aspectratio>
                <texture>$INFO[ListItem.CurrentItem,topmenu/rank_nf/,.png]</texture>
            </control>''' % (left, top, w, h)

def layouts(wid, ranked=False, hidden_button=True):
    """the four item layouts of a row; wid = the row's id ($PARAM[...])"""
    F = "Control.HasFocus(%s)" % wid
    # titles left of the focused one have scrolled off (Netflix): hide them, or their edge shows at the screen's left
    # (the item's own value must come first: Kodi reads the second value from the window, not from the tile)
    gone = '            <visible>!Integer.IsLess(ListItem.CurrentItem,Container(%s).CurrentItem)</visible>' % wid
    rb, rp, rs = (RANK_BIG, RANK_PO, RANK_SM) if ranked else (0, 0, 0)
    hb = '''            <include content="HiddenWidgetButton">
                <param name="widget" value="TopMenu" />
                <param name="widgetstyle" value="landscape" />
                <param name="widgetid" value="%s" />
            </include>''' % wid if hidden_button else ''
    o = []
    # focused row: posters ...
    o.append('        <itemlayout width="%d" height="%d" condition="%s">' % (rp + PO_W + PO_GAP, LIST_H, F))
    o.append('            <control type="group">')
    o.append(gone)
    if ranked: o.append(rank(TL - 30, PO_TOP + PO_H - 300, rp + 30, 300))
    o.append(poster(TL + rp))
    o.append('            </control>')
    o.append('        </itemlayout>')
    # ... and the big tile
    o.append('        <focusedlayout width="%d" height="%d" condition="%s">' % (rb + BIG_W + BIG_GAP, LIST_H, F))
    if ranked: o.append(rank(TL - 40, TT + BIG_H - 340, rb + 60, 340))
    o.append(big(TL + rb, wid))
    if hb: o.append(hb)
    o.append('        </focusedlayout>')
    # other rows: small landscape tiles (the cursor item looks the same)
    for tag in ("itemlayout", "focusedlayout"):
        o.append('        <%s width="%d" height="%d" condition="!%s">' % (tag, rs + SM_W + SM_GAP, LIST_H, F))
        o.append('            <control type="group">')
        o.append(gone)
        if ranked: o.append(rank(TL - 10, TT, rs + 10, SM_H))
        o.append(small(TL + rs))
        o.append('            </control>')
        if tag == "focusedlayout" and hb: o.append(hb)
        o.append('        </%s>' % tag)
    return "\n".join(o)

a('''    <variable name="TopCardPercent">
        <value condition="Integer.IsGreater(ListItem.PercentPlayed,0)">$INFO[ListItem.PercentPlayed]</value>
        <value>$INFO[ListItem.Property(watchedprogress)]</value>
    </variable>''')
a('    <!-- every widget row while the top-menu layout is on -->')
a('    <include name="widget_layout_topmenu">')
a('        <height>%d</height>' % LIST_H)
a('        <focusposition>0</focusposition>')
a('        <movement>0</movement>')
a(layouts("$PARAM[widgetid]"))
a('    </include>')

a('    <!-- numbered "Top 10" rows (Home only) -->')
a('''    <include name="TopMenuTop10Row">
        <param name="id" />
        <param name="label" />
        <param name="path" />
        <definition>
            <control type="group" id="20$PARAM[id]">
                <height>%d</height>
                <visible>Container($PARAM[id]).IsUpdating | Integer.IsGreater(Container($PARAM[id]).NumItems,0)</visible>
                <include>TopMenu_Fixed_Focus_Navigation</include>
                <control type="label">
                    <left>%d</left>
                    <width>1500</width>
                    <height>%d</height>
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
                <focusposition>0</focusposition>
                <movement>0</movement>
                <include>ScrollTime</include>
                <preloaditems>2</preloaditems>
                <include content="WidgetBaseBingieIncludes">
                    <param name="widgetid" value="$PARAM[id]" />
                </include>
                <onfocus>SetProperty(ShowWidget,1,home)</onfocus>
                <onfocus>SetProperty(TopCardPath,"$PARAM[path]",home)</onfocus>
                <onfocus>SetProperty(TMDbHelper.WidgetContainer,$PARAM[id],home)</onfocus>
                <include>TopCardOpenOnClick</include>''' % (HEADER_H, TL, HEADER_H, LIST_H))
a(layouts("$PARAM[id]", ranked=True, hidden_button=False))
a('''                <content target="videos" browse="never" limit="10">$PARAM[path]</content>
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

# ---- what the tiles show (live focused item) ----
src0 = open(P, encoding="utf-8").read()
def grab(name):
    i = src0.index('<variable name="%s">' % name); j = src0.index('</variable>', i) + len('</variable>')
    return src0[i:j]
for n in ("TopHeroType", "TopHeroMPAA", "TopHeroMPAAColor"):
    a("    " + grab(n).replace("Container(1508).ListItem", "ListItem").replace('name="TopHero', 'name="TopCard'))
a('''    <variable name="TopCardLength">
        <value condition="String.IsEqual(ListItem.DBType,episode)">$INFO[ListItem.Season,S,]$INFO[ListItem.Episode,:E,]</value>
        <value condition="!String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Property(TotalSeasons))">$INFO[ListItem.Property(TotalSeasons)] $LOCALIZE[320254]</value>
        <value condition="!String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Property(TotalEpisodes))">$INFO[ListItem.Property(TotalEpisodes)] $LOCALIZE[320253]</value>
        <value condition="String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Duration) + String.IsEqual(ListItem.Duration(h),0)">$INFO[ListItem.Duration(mm)]m</value>
        <value condition="String.IsEqual(ListItem.DBType,movie) + !String.IsEmpty(ListItem.Duration)">$INFO[ListItem.Duration(h)]h $INFO[ListItem.Duration(mm)]m</value>
    </variable>
    <variable name="TopCardMpaaDot">
        <value condition="!String.IsEmpty(ListItem.Mpaa)">[COLOR 80FFFFFF]  •[/COLOR]</value>
    </variable>
    <expression name="TopCardHasLogo">!String.IsEmpty(ListItem.Art(clearlogo)) | !String.IsEmpty(ListItem.Art(tvshow.clearlogo))</expression>
    <expression name="TopCardHasLandscape">!String.IsEmpty(ListItem.Art(landscape)) | !String.IsEmpty(ListItem.Art(tvshow.landscape))</expression>
    <!-- big tile: fanart under the logo; landscape art (title already in the picture) when there is no logo -->
    <variable name="TopCardBigArt">
        <value condition="$EXP[TopCardHasLogo] + !String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value>
        <value condition="$EXP[TopCardHasLogo] + !String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(landscape))">$INFO[ListItem.Art(landscape)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(tvshow.landscape))">$INFO[ListItem.Art(tvshow.landscape)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value>
        <value>$VAR[LandscapeImage]</value>
    </variable>
    <variable name="TopCardLogo">
        <value condition="!String.IsEmpty(ListItem.Art(clearlogo))">$INFO[ListItem.Art(clearlogo)]</value>
        <value>$INFO[ListItem.Art(tvshow.clearlogo)]</value>
    </variable>
    <variable name="TopCardTitle">
        <value condition="!String.IsEmpty(ListItem.TVShowTitle)">$INFO[ListItem.TVShowTitle]</value>
        <value>$INFO[ListItem.Label]</value>
    </variable>
    <!-- episodes and seasons use the show's poster -->
    <variable name="TopCardPoster">
        <value condition="!String.IsEmpty(ListItem.Art(poster)) + !String.IsEqual(ListItem.DBType,episode)">$INFO[ListItem.Art(poster)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(tvshow.poster))">$INFO[ListItem.Art(tvshow.poster)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(season.poster))">$INFO[ListItem.Art(season.poster)]</value>
        <value condition="!String.IsEmpty(ListItem.Art(poster))">$INFO[ListItem.Art(poster)]</value>
        <value>$INFO[ListItem.Art(thumb)]</value>
    </variable>
    <!-- OK on a row: films and shows open the info page (Netflix: OK = title page); anything else keeps its normal action -->
    <expression name="TopCardIsMedia">String.IsEqual(ListItem.DBType,movie) | String.IsEqual(ListItem.DBType,tvshow)</expression>
    <expression name="TopCardCanOpen">$EXP[IsTopMenuLayout] + !$EXP[IsCurrentWidgetSpotlight] + $EXP[TopCardIsMedia]</expression>
    <include name="TopCardOpenOnClick">
        <onclick condition="$EXP[TopCardCanOpen]">Action(info)</onclick>
    </include>''')
# the title page's More like this row (IncludesTitlePage.xml) draws the focused title's info line itself
import re
cards = "\n".join(l for l in x if l is not None)
a('    <!-- title page, More like this (list 9340): the same info line, read from the list -->')
for n in ("TopCardType", "TopCardMPAA", "TopCardMPAAColor", "TopCardLength", "TopCardMpaaDot"):
    i = cards.index('<variable name="%s">' % n); j = cards.index('</variable>', i) + len('</variable>')
    v = re.sub(r'(?<![.\w])ListItem\.', 'Container(9340).ListItem.', cards[i:j]).replace('name="TopCard', 'name="TPMore')
    a("    " + v)
a('    <!-- ===== end generated cards block ===== -->')

block = "\n".join(l for l in x if l is not None)
src = src0
start, end = "    <!-- ===== generated (gen_topmenu_cards.py)", "    <!-- ===== end generated cards block ===== -->"
i = src.index(start); j = src.index(end) + len(end)
src = src[:i] + block + src[j:]
# the enlarged hover card is gone (2.3.0): drop its generated block
H_START, H_END = "    <!-- ===== generated hover card ===== -->", "    <!-- ===== end generated hover card ===== -->"
if H_START in src:
    i = src.index(H_START); j = src.index(H_END) + len(H_END)
    src = src[:i].rstrip() + "\n" + src[j:].lstrip("\r\n")
open(P, "w", encoding="utf-8", newline="\r\n").write(src)
print("written", len(block))
