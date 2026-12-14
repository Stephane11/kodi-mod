"""Generate the repetitive expressions/variables for IncludesTopMenu.xml.
Prints XML fragments to stdout."""

N_RECENT_MOVIES = 15
N_RECENT_EPISODES = 25
N_TOP = 10

out = []
ind = "    "

# --- Recently added ---
mv = " | ".join(
    f"String.IsEqual(Container(90080).ListItemAbsolute({i}).Title,Container(1508).ListItem.Title)"
    for i in range(N_RECENT_MOVIES))
ep = " | ".join(
    f"String.IsEqual(Container(90081).ListItemAbsolute({i}).TVShowTitle,Container(1508).ListItem.TVShowTitle)"
    for i in range(N_RECENT_EPISODES))
out.append(f'{ind}<expression name="TopHeroIsRecentMovie">String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.Title) + [{mv}]</expression>')
out.append(f'{ind}<expression name="TopHeroIsRecentShow">!String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.TVShowTitle) + [{ep}]</expression>')

# --- Top 10 (Trakt trending via TMDbHelper) ---
def mv_match(i):
    return f"String.IsEqual(Container(90082).ListItemAbsolute({i}).Title,Container(1508).ListItem.Title)"

def tv_match(i):
    return (f"[String.IsEqual(Container(90083).ListItemAbsolute({i}).Title,Container(1508).ListItem.TVShowTitle) | "
            f"String.IsEqual(Container(90083).ListItemAbsolute({i}).TVShowTitle,Container(1508).ListItem.TVShowTitle)]")

out.append(f'{ind}<variable name="TopHeroTop10Label">')
for i in range(N_TOP):
    out.append(f'{ind}{ind}<value condition="String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.Title) + {mv_match(i)}">$LOCALIZE[320247] {i + 1} $LOCALIZE[320248]</value>')
for i in range(N_TOP):
    out.append(f'{ind}{ind}<value condition="!String.IsEqual(Container(1508).ListItem.DBType,movie) + !String.IsEmpty(Container(1508).ListItem.TVShowTitle) + {tv_match(i)}">$LOCALIZE[320247] {i + 1} $LOCALIZE[320249]</value>')
out.append(f'{ind}</variable>')

# --- Search action: find the main-menu item whose labelID is "search" ---
out.append(f'{ind}<variable name="TopMenuSearchAction">')
for i in range(12):
    out.append(f'{ind}{ind}<value condition="String.IsEqual(Container(900).ListItemAbsolute({i}).Property(labelID),search)">$INFO[Container(900).ListItemAbsolute({i}).Property(path)]</value>')
out.append(f'{ind}{ind}<value>ActivateWindow(1109)</value>')
out.append(f'{ind}</variable>')

# --- Age rating (short code + colour) from the spotlight item's Mpaa ---
M = "Container(1508).ListItem.Mpaa"
# order matters: longer / more specific codes first
ratings = [
    ("TV-MA", "ffd32f2f"), ("TV-14", "fff57c00"), ("TV-PG", "fffbc02d"), ("TV-Y7", "ff43a047"),
    ("TV-Y", "ff43a047"), ("TV-G", "ff43a047"), ("NC-17", "ffb71c1c"), ("PG-13", "fff57c00"),
    ("R18", "ffb71c1c"), ("12A", "fff57c00"), ("18", "ffd32f2f"), ("16", "ffe91e63"),
    ("15", "ffe91e63"), ("12", "fff57c00"), ("PG", "fffbc02d"),
]
def cond(code):
    return f"[String.IsEqual({M},{code}) | String.EndsWith({M},:{code}) | String.EndsWith({M}, {code}) | String.EndsWith({M},-{code})]" \
        if code[0].isdigit() else f"[String.IsEqual({M},{code}) | String.EndsWith({M},:{code}) | String.EndsWith({M}, {code})]"
single = [("R", "ffd32f2f"), ("G", "ff43a047"), ("U", "ff43a047")]

out.append(f'{ind}<variable name="TopHeroMPAA">')
for code, _ in ratings:
    out.append(f'{ind}{ind}<value condition="{cond(code)}">{code}</value>')
for code, _ in single:
    out.append(f'{ind}{ind}<value condition="String.IsEqual({M},{code}) | String.EndsWith({M},:{code}) | String.IsEqual({M},Rated {code})">{code}</value>')
out.append(f'{ind}{ind}<value>$INFO[{M}]</value>')
out.append(f'{ind}</variable>')

out.append(f'{ind}<variable name="TopHeroMPAAColor">')
for code, col in ratings:
    out.append(f'{ind}{ind}<value condition="{cond(code)}">{col}</value>')
for code, col in single:
    out.append(f'{ind}{ind}<value condition="String.IsEqual({M},{code}) | String.EndsWith({M},:{code}) | String.IsEqual({M},Rated {code})">{col}</value>')
out.append(f'{ind}{ind}<value>ff6d6d6e</value>')
out.append(f'{ind}</variable>')

print("\n".join(out))
