# BINGIE MOD: new Netflix-style layout, changelog

Session of 14 Dec 2026. Built from the screenshots in `captures/`; greyed-out parts of the designs were deliberately not built.
Tested on Kodi 21 (Omega).

To go back to the old layout: Skin settings → Home menu → "Use classic side menu (instead of top menu bar)".

---

## 0. Packaging (later the same day)

- Own add-on id `skin.titan.bingie.mod.custom` ("BINGIE MOD Custom"), so the Bingie repository can't update over it. On first load it takes over each profile's settings, menus and widgets from `skin.titan.bingie.mod`.
- Installable and updatable from its own Kodi repository (`repository.kodimod`, see README). After an update the skin rebuilds its menus from your saved menu data; settings are never touched.
- Build scripts in `dev/`.

## 0b. Version 2.2.6

- **Movies and TV shows pages:** the spotlight shows again (it was never added on the hub pages), so the rows no longer stop halfway down the screen.
- **Scrolling below a spotlight:** the rows slide up 130 px instead of 250, and the enlarged card moves with them, so it is no longer pushed against the top bar.
- **Row titles:** "Fen Light+ - Movies" becomes "Movies" (also on the hub pages). A trailing "| list author" is dropped too. This runs at every start, so rows added later are cleaned as well.
- **Watched button on the card:** a tick in a circle (outline = not watched, white = watched) instead of the eye. The + button always shows a +.
- **Categories:** new source "Fen Light+ genre lists" (Skin settings → Categories). It is used automatically when there is no Kodi library. Each category opens Fen Light+'s TMDb genre list (anime: Fen Light+'s popular anime).
- **My List:** shows two rows from your Trakt watchlist through Fen Light+ (Movies, TV Shows). "Add to My List" in the info screen adds to the Trakt watchlist. This is set once per profile, and can be switched off again in the skin settings.
- **Notifications (bell):** `scripts/notifications.py` lists what comes out in the next 31 days:
  - the next episode or new season of shows you watch, have watched or have on your watchlist;
  - cinema and digital releases of films on your watchlist;
  - the next film in a series you have watched a film of.
  The data comes from Fen Light+'s Trakt cache and TMDb, using Fen Light+'s own TMDb key, and refreshes at most every 12 hours. A red badge on the bell counts releases you have not seen yet. Choosing one opens Fen Light+'s extras for it.
- **Power button** at the right of the top bar: Kodi's power menu (Exit, Reboot, Power off).

## 0c. Version 2.2.7

- **Movies page cut off halfway:** the rows list only got its full height when Kodi already saw the page as active while it loaded, which is not reliable. When it did not, the list stayed 509 px tall and was clipped at mid-screen once it slid up under the top bar. The height now follows the page's own flag (and always applies in the top-menu layout).

## 0d. Version 2.2.8

- **Row titles over the focus border:** the title sat about 5 px above the focused tile, so its descenders covered the white border. Titles are lifted 10 px in the top-menu layout (a slide, so rows and the card keep their positions).
- **IMDb rating missing on the card:** the rating comes from TMDbHelper, whose ratings thread sometimes stays stuck (TMDbHelper 6.22.9) until Kodi restarts. The card now falls back to a TMDb badge with the TMDb rating when no IMDb rating is available (`media/topmenu/hc_tmdb.png`, from `dev/make_topmenu_media9.py`).

## 0e. Version 2.2.9

- **Entering the enlarged card:** its buttons are dimmed (35%) while focus is still on the row. OK lights them up and puts a white outline round the card.
- **Button names:** the focused button gets a label above it: Play, Menu, Mark as watched / Mark as unwatched (follows the state), More info. Trailer already says what it is.
- **Menu button:** the + opened the context menu, so it is now a burger icon named "Menu" (`hc_menu*.png`).
- **Age pill:** drawn with a 28 px pill (`pill28.png`, the 34 px one was squashed into a hexagon) and even padding, so "12A" sits in the centre.
- Graphics from `dev/make_topmenu_media10.py` (menu icon, pill, tooltip box and arrow, card outline).

## 0f. Version 2.3.0: Netflix-style rows

From photos of the Netflix TV app (`captures/new layout/`) and the approved mock-ups (`captures/mockups/nf_*.png`).

- **Rows.** The focused title grows into a big landscape picture (920×518) with its logo bottom left, badges bottom right ("Recently added", "New season", "No. 3 in Films") and a white outline. The other titles in that row are posters. Under the big picture: Film/Series • genres • year • running time or seasons • age pill, then two lines of plot.
- **Other rows** show small landscape tiles. The focused row always sits under the top bar and the next row peeks in at the bottom; titles to the left of the focused one disappear, as on Netflix.
- **Top 10 rows** have outlined numbers in front of each title (`media/topmenu/rank_nf/`).
- **Watched icons kept:** the tick and the percentage circle, top right of the big picture and of each poster (no red progress bar).
- **OK** on a film or show opens the title page; episodes and other items keep their normal action.
- **Enlarged card removed** (the 2.2.6–2.2.9 hover card and its buttons, section 3). Play, trailer, watched and menu will move to the new title page.
- **Banner:** no Play / More Info buttons; OK opens the title page. It now holds **8 titles**, moves to the next one **every minute** while it has focus (stops when you go down to the rows), **Left/Right** flips through them, and dots show which one is showing.
  - **Home banner:** the UK Top 10 series and films, one of each in turn. A small new add-on from the same repository, **Kodi Mod Mix** (`plugin.video.kodimod.mix`, in `repo/`), merges the two Fen Light+ lists. The skin requires it, so Kodi installs it with the update.
  - Other pages keep their banner source (Skin settings), now 8 titles instead of 1.
- Row titles line up with the tiles (60 px from the left), on Home and on the hub pages.
- Generators: `dev/gen_topmenu_cards.py` rewritten for the new rows (the card part is gone), images from `dev/make_topmenu_media11.py`.

## 0g. Version 3.0.0: major update (title page, top bar, search)

From the same Netflix TV photos (`captures/new layout/`) and the approved mock-ups (`captures/mockups/nf_E` to `nf_I`).

**Title page** (replaces the info page in the top-menu layout; `xml/IncludesTitlePage.xml`)
- Still background picture, logo, info line, the next episode to watch (for shows: "S3: E1 • title • 44m"), plot.
- Buttons, with their name shown above the focused one:
  - **Play**: films start; shows start the **next unwatched episode** (found from Fen Light+'s play counts; with none found, it opens the Episodes tab).
  - **Watched tick**: mark as watched or unwatched.
  - **Trailer**, when the title has one.
  - **Menu**: Fen Light+'s Trakt Manager, Extras and Options for the title.
- Tabs (Down from the buttons):
  - **Episodes** (shows): seasons across the top, episode stills with watched ticks, title, running time and plot of the focused one. Opens on the next unwatched episode's season and episode.
  - **Details**: logo, info line, plot, genres, network or studio, director, awards, age rating explained ("Suitable for ages 15 and up"), and **cast photos** with their roles. OK on an actor opens their page.
  - **More like this**: recommendations as Netflix-style rows. OK opens that title's page.
  - **Previews & Extras**: trailers and clips from TMDb.

**Top bar and profile drop-down**
- Netflix layout: profile picture with a small arrow on the left, search and the menu items centred, the bell on the right, no grey bar.
- OK on the picture opens a **profile drop-down**: your profile ("Switch profiles" opens Who's watching), your other profiles (one press switches), Settings and Exit (Kodi's power menu; since 3.0.1 Exit closes Kodi directly). The settings and power icons left the bar; "Manage profiles" is reached from Kodi's settings.

**Search** (`xml/Custom_1172_NFSearch.xml`, top-menu layout; the classic layout keeps its old search)
- Left: search field (OK opens Kodi's keyboard, also for voice input), Space and Delete, an a–z / 0–9 keyboard, and the **People** found (OK opens their actor page).
- Right: one grid of **films and TV shows from Fen Light+**, merged by Kodi Mod Mix. Before typing: "Top searches" (the UK Top 10). Results follow about a second after you stop typing. OK opens the title page; Back from a title or an actor page keeps the search.

**Fixes**
- **Banner rotation** never worked in 2.3.0: Kodi does not accept a named expression in a list's auto-scroll, so it is now written out in full.
- Rows inside the title page showed the wrong title's details (Kodi reads some values from the page's own title, not the drawn tile); fixed for More like this and the hidden-title rule.
- TV show info lines show seasons before episodes.

**Kodi Mod Mix 1.0.1**: keeps each title's TMDb id (Fen Light+'s id was replaced by the IMDb one, so the title page could not find the next episode).

Graphics: `dev/make_topmenu_media12.py` (title page) and `dev/make_topmenu_media13.py` (drop-down and search keys). Helper actions in `scripts/topmenu_helper.py`: `nextup`, `opentitle`, `menu`, `searchupdate`, `searchedit`.

Known limit: Back from an actor page opened from the title page returns to Home.

## 0h. Version 3.0.1

- **Exit** in the profile drop-down closes Kodi straight away, instead of opening Kodi's power menu.

## 0i. Version 3.0.2

- **Hubs on a new install (e.g. a TV with no Kodi library):** the Movies, New & Popular and TV Shows rows and their spotlights were empty ("add content to your library"), because they are skin settings saved per device. On first start, empty ones are now filled with Fen Light+ lists (the same as on the main PC). Done once per profile, only when Fen Light+ is enabled; rows set or cleared later are left alone (`hub_defaults()` in `scripts/topmenu_helper.py`).
- **Spotlights (top-menu layout):** Home shows one title, the most popular upcoming movie (Fen Light+ / TMDb upcoming), instead of the UK Top 10 mix. The hubs show 3 titles instead of 8: Movies the top 3 popular movies, TV Shows the top 3 popular shows, New & Popular the top 3 trending movies.
- **Spotlights no longer reload every 5 minutes** (the `widgetreload2` timer was taken out of their paths); they load once per Kodi session.

## 1. Home top: top bar and hero card

**Top menu bar** (replaces the left side menu)
- Horizontal bar with your existing menu items (Home, New & Popular, TV shows, Movies, Categories, My List).
- The current page sits in a grey pill; the focused item turns white with dark text. Pills fit each word; the text is smaller (22) and the current page is bold.
- _Since 3.0.0 (section 0g): profile picture and drop-down on the left, search and the menu items centred, bell on the right, no grey bar. The text below is the original 2.x bar._
- Dark blue-grey gradient background taken from the design.
- Right-hand icons:
  - **Search** (magnifier): runs your Search menu entry (Fen Light+ search).
  - **Bell**: opens the Kodi Log Viewer add-on if it is installed, otherwise Kodi's Event log (since 2.2.6: upcoming releases, section 0b).
  - **Settings** (gear): opens Kodi's Settings.
  - **Profile avatar**: see section 5.
- Up from the hero goes to the bar and lands on the current page. Back from a row goes to the hero first, then to the bar. Left on the hero no longer opens a menu.
- The bar stays visible while you browse the rows.

**Hero card**
- Rounded card inset from the screen edges, showing the fanart or the trailer. The trailer can't have rounded corners in Kodi, so its corners are covered with pieces in the background colour.
- The left shade is lighter and the card has a faint rounded outline, so all four sides show against the black page.
- Bottom left:
  - the clear logo (smaller);
  - the info line: Series/Film • genre • year • episodes or runtime • coloured age-rating circle;
  - the description, up to 3 lines;
  - rounded Play / More Info buttons (50 high, More Info without an icon). The selected button gets a white outline. _Removed in 2.3.0: OK on the banner opens the title page._
- Bottom right:
  - the ratings row (kept from the classic layout);
  - the "Recently added", "New Season" and "No. X in Series/Films" badges.
- Top right: a mute indicator while a trailer plays.
- Removed from Home: plot/awards line in the old position, the side menu, the separate age-rating box, the clock/weather at the top, and the classic "BINGIE MOD" corner logo over the rows.
- If there is no video library at all, the hero shows TMDb trending movies instead of staying empty.

**Other screens on the top bar**
- TV shows, Movies, New & Popular, My List and your custom hubs share the Home layout, so they have the bar and the hero too.
- **Categories:** the top bar replaces the side menu; the genre list sits lower so the bar doesn't cover it.
- **Search:** the top bar replaces the side menu; the keyboard, suggestions and results moved under the bar. Up from the keyboard's top row, or Back, reaches the bar. _Since 3.0.0 the top bar opens the new Netflix-style search (section 0g); this older search stays for the classic layout._
- Live TV is unchanged (you don't use it).

## 2. Home middle: rows and cards

_Since 2.3.0 the cards are the Netflix-style rows of section 0f; the badges and watched icons below still apply._

- All rows use wide 16:9 cards with rounded corners and the title logo (logo drawn over the fanart when there is no landscape art). The focused card gets a white outline and a slight zoom.
- Smaller, white, bold row titles; plain dark (#141414) background.
- Moving Down from the hero slides the hero away and the rows sit right under the bar.
- **Badges on cards and on the hero**
  - **Recently Added** (red label at the bottom of the card): release date within the last 31 days. For series, the show first aired in that window.
  - **New Season**: the show's latest season (2 or higher) first aired in the last 31 days. A small script, `scripts/topmenu_helper.py`, reads the dates from Fen Light+'s cache read-only each time Home opens.
  - **TOP 10** (red corner tag) and the hero's **"No. X in Series/Films"**: from Fen Light+'s Trakt "Trending UK" lists.
- **Numbered Top 10 rows** at the end of Home: "Top 10 Series in the UK Today" and "Top 10 Films in the UK Today", with big outlined numbers next to the posters.
- **Watched indicators** (added later in the session):
  - **✓ in a circle**, top right: watched (Fen Light+/Trakt play count).
  - **Percentage in a circle**, top right: part watched. For films and episodes it's how far through you are; for shows, the share of aired episodes watched. It replaced the thin red progress bar.

## 3. Enlarged card (on hover), removed in 2.3.0

_Replaced by the Netflix-style rows (section 0f). Kept here as a record._


- Resting on a row card for about 1 second shows a bigger card (480 wide, about 17% bigger than the first version). It shows a **still image** with the title logo; nothing plays by itself.
- Meta line: **IMDb badge + rating** (replaced "Film"/"Series"), age-rating pill, seasons/episodes or running time, an HD box, then the genres.
  - The IMDb score comes from TMDbHelper (your OMDb/MDBList keys). When it is missing, a **TMDB badge** with the TMDb rating shows instead.
- **OK on a row card opens the card's buttons.** Until then they are dimmed; OK lights them up and puts a white outline round the card. Left/Right moves between them; Back, Up, Down or Left (from the first button) returns to the row.
- The focused button is **named in a label above it**: Play, Menu, Mark as watched / Mark as unwatched, More info.
  - **Play**: the title's normal action (Fen Light+ finds a source and plays).
  - **Trailer**: plays the trailer inside the card's picture; press again to stop. Leaving the card also stops it. Only shown when there is a trailer.
  - **Menu** (☰, was a +): opens the context menu (Fen Light+ Trakt Manager etc.).
  - **Watched tick** (replaced the thumbs-up, then the eye): marks the title watched or unwatched through Fen Light+, which sends it to Trakt (Fen's "Watched Indicators" is set to Trakt). Outlined tick = not watched, white disc = watched. A whole show asks for confirmation first. Fen then refreshes the rows.
  - **More (⌄)**: opens the info page.
- Playing a title from the new rows is now two presses (OK, then Play). Search screens and the classic layout still open the info page on OK.
- Removed: the automatic trailer after 2 seconds, `xml/Timers.xml`, and its skin setting "Play trailers in the enlarged card".

## 4. Fixes along the way

- **Hubs showing Home's rows** (e.g. Movies on the first open after starting Kodi): each hub now tells the skin which hub it is.
- **Top 10 pop-ups blocking the remote** (TMDbHelper's Trakt sync prompts): the Top 10 lists no longer go through TMDbHelper's Trakt routes.
- **TMDbHelper ratings on Home rows**: an original skin line (`SetWidgetProps` in `xml/IncludesFunctions.xml`) gave TMDbHelper the word "Home" instead of the row's id, so no ratings were fetched for focused row items. Fixed.
- **"New Season" count dropping to 0** after the first run in a session (Kodi's Python date parsing): dates are now parsed by hand.

## 5. Profiles

- The avatar at the top right opens a menu with the other profiles, "Manage Profiles" and "Switch profile". _Since 3.0.0: the avatar is on the left and opens the Netflix-style drop-down (your profile / Switch profiles, other profiles, Settings, Exit); Manage Profiles is in Kodi's settings._
- A **"Who's watching?"** screen appears on start once there are 2+ profiles and the login screen is turned on.
- The first time a new profile loads, it copies from your main profile:
  - the skin settings, home menus and widgets;
  - Fen Light+ with your debrid accounts, but **Trakt logged out** (each profile has its own Trakt);
  - the YouTube settings.
- It also skips the Bingie welcome wizard and rebuilds the menus (the menu add-on keeps its build record in the main profile, so the script clears it first).
- **Hubs are shared:** every time another profile loads, it takes the hubs from the main profile.
- When creating a profile on the TV box, set **Media info to "Shared"**. With separate media info Kodi disables all add-ons in that profile, including this skin.

## 6. Files

- **New:**
  - `xml/IncludesTopMenu.xml` (the whole new layout; most of it is generated by scripts kept outside the skin);
  - 3.0.0: `xml/IncludesTitlePage.xml` (title page), `xml/Custom_1170_TitleOpen.xml` (opens a More like this title), `xml/Custom_1172_NFSearch.xml` and `xml/IncludesNFSearch.xml` (search);
  - `scripts/topmenu_helper.py` (New Season dates, trailer in the card, watched button, profile setup, row-title clean-up, Categories and My List sources, menu rebuild after updates; since 3.0.0 also next episode, title page menu, More like this, search);
  - `scripts/notifications.py` (upcoming releases for the bell);
  - `media/topmenu/` (PNG images, drawn by the `dev/make_topmenu_media*.py` scripts);
  - `dev/` (row/menu generators, image scripts, `build_repo.py` for publishing);
  - `repo/plugin.video.kodimod.mix/` (the Kodi Mod Mix add-on behind the Home banner).
- **Edited:**
  - `xml/Home.xml`, `DialogVideoInfo.xml` (3.0.0: title page), `Includes.xml`, `IncludesAnimations.xml`, `IncludesBingie.xml`, `IncludesFunctions.xml`, `IncludesHomeBingie.xml`, `IncludesHomeWidgets.xml`, `IncludesHubs.xml`, `IncludesSkinSettings.xml` and `LoginScreen.xml`;
  - `Custom_1101_StartUp.xml`, `Custom_1109_BingieSearch.xml`, `Custom_1110`–`1115` hub windows and `Custom_1119_Category2_Hub.xml`;
  - `language/resource.language.en_gb/strings.po`.
- **Deleted:** `xml/Timers.xml`.
- **Originals** are in `_backup_2026-12-14_before_topmenu/`.

## Still to do

- Netflix layout, next steps:
  1. ~~Title page~~ and ~~profile drop-down / top bar~~: done in 3.0.0.
  2. **Player controls** (no Skip Intro: nothing supplies intro times).
- Test on the TV box: Trailer button, Previews & Extras videos, the watched button.
- Maybe: the new rows on a Categories genre page (that page is the original Bingie grid).
- Not tested yet: choosing an entry in the notifications list.
- Watch: TMDbHelper 6.22.9's ratings sometimes stop until Kodi restarts.
- Next screens: Home bottom, Films (with the genre filter), New & Popular.
- Copy the skin to the TV box.
