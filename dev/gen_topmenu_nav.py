"""Generate the top-bar nav buttons (auto-width pills) for IncludesTopMenu.xml.
Each button i shows main-menu item i of the hidden skinshortcuts list 900."""
N = 12
WINDOWS = ["Home:home", "1110", "1111", "1112", "1113", "1114", "1115", "1109", "1119", "1116", "1118"]
ind = "    "
out = []

def item(i, what):
    return f"Container(900).ListItemAbsolute({i}).{what}"

def active(i):
    parts = []
    for w in WINDOWS:
        win, path = (w.split(":") if ":" in w else (w, w))
        parts.append(f"[Window.IsActive({win}) + String.IsEqual({item(i, 'Property(path)')},ActivateWindow({path},return))]")
    return " | ".join(parts)

for i in range(N):
    out.append(f'{ind}<expression name="TopMenuNav{i}Active">{active(i)}</expression>')

for i in range(N):
    out.append(f'{ind}<variable name="TopMenuNav{i}Label">')
    out.append(f'{ind*2}<value condition="$EXP[TopMenuNav{i}Active]">[B]$INFO[{item(i, "Label")}][/B]</value>')
    out.append(f'{ind*2}<value>$INFO[{item(i, "Label")}]</value>')
    out.append(f'{ind}</variable>')
    out.append(f'{ind}<variable name="TopMenuNav{i}Pill">')
    out.append(f'{ind*2}<value condition="$EXP[TopMenuNav{i}Active]">30FFFFFF</value>')
    out.append(f'{ind*2}<value>00FFFFFF</value>')
    out.append(f'{ind}</variable>')
    out.append(f'{ind}<variable name="TopMenuNav{i}Text">')
    out.append(f'{ind*2}<value condition="$EXP[TopMenuNav{i}Active]">FFFFFFFF</value>')
    out.append(f'{ind*2}<value>E5FFFFFF</value>')
    out.append(f'{ind}</variable>')

# where focus lands when the bar is entered: the active page's button, else the grouplist
out.append(f'{ind}<variable name="TopMenuNavFocusId">')
for i in range(N):
    out.append(f'{ind*2}<value condition="$EXP[TopMenuNav{i}Active] + Control.IsVisible({9110 + i})">{9110 + i}</value>')
out.append(f'{ind*2}<value>9105</value>')
out.append(f'{ind}</variable>')

out.append(f'{ind}<include name="TopMenuNavButtons">')
out.append(f'{ind*2}<param name="downfocus" default="77777" />')
out.append(f'{ind*2}<definition>')
for i in range(N):
    b = ind * 3
    lid = item(i, "Property(labelID)")
    out += [
        f'{b}<control type="button" id="{9110 + i}">',
        f'{b}{ind}<visible>!String.IsEmpty({item(i, "Label")}) + !String.IsEqual({lid},search) + !String.IsEqual({lid},137)</visible>',
        f'{b}{ind}<width min="60">auto</width>',
        f'{b}{ind}<height>50</height>',
        f'{b}{ind}<textoffsetx>20</textoffsetx>',
        f'{b}{ind}<align>center</align>',
        f'{b}{ind}<aligny>center</aligny>',
        f'{b}{ind}<font>Reg22</font>',
        f'{b}{ind}<textcolor>$VAR[TopMenuNav{i}Text]</textcolor>',
        f'{b}{ind}<focusedcolor>FF141414</focusedcolor>',
        f'{b}{ind}<label>$VAR[TopMenuNav{i}Label]</label>',
        f'{b}{ind}<texturefocus border="25" colordiffuse="FFFFFFFF">topmenu/pill50.png</texturefocus>',
        f'{b}{ind}<texturenofocus border="25" colordiffuse="$VAR[TopMenuNav{i}Pill]">topmenu/pill50.png</texturenofocus>',
        f'{b}{ind}<onup>noop</onup>',
        f'{b}{ind}<ondown>ClearProperty(ShowViewSubMenu,Home)</ondown>',
        f'{b}{ind}<ondown>$PARAM[downfocus]</ondown>',
        f'{b}{ind}<onback>ClearProperty(ShowViewSubMenu,Home)</onback>',
        f'{b}{ind}<onback>$PARAM[downfocus]</onback>',
        f'{b}{ind}<onclick condition="$EXP[IsPlayingUnrecognizedContent]">PlayerControl(Stop)</onclick>',
        f'{b}{ind}<onclick>ClearProperty(ShowViewSubMenu,Home)</onclick>',
        f'{b}{ind}<onclick condition="$EXP[TopMenuNav{i}Active]">SetFocus($PARAM[downfocus])</onclick>',
        f'{b}{ind}<onclick condition="!$EXP[TopMenuNav{i}Active]">SetProperty(flushWidgetProps,1,Home)</onclick>',
        f'{b}{ind}<onclick condition="!$EXP[TopMenuNav{i}Active]">$INFO[{item(i, "Property(path)")}]</onclick>',
        f'{b}</control>',
    ]
out.append(f'{ind*2}</definition>')
out.append(f'{ind}</include>')
print("\n".join(out))
