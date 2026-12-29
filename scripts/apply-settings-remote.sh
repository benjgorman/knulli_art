# Runs on the handheld, sent over SSH by apply-settings.sh.
CFG=${CFG:-/userdata/system/configs/emulationstation/es_settings.cfg}
S31=${S31:-/etc/init.d/S31emulationstation}
MINE=${MINE:-/userdata/themes}
OLD=${OLD:-/userdata/system/configs/emulationstation/themes}
THEMES=${THEMES:-/usr/share/emulationstation/themes $MINE $OLD}
LOG=${LOG:-/userdata/system/configs/emulationstation/es_log.txt /userdata/system/logs/es_log.txt}
MARK="Added by apply-settings.sh for the controller icon"
ART=${ART:-/userdata/theme-customizations/art-book-next}
WAIT=${WAIT:-15}
NAMES="system-view-artwork system-logos color-scheme"
SET='name="(subset\.(system-view-artwork|system-logos|color-scheme)|ShowController(Activity|Battery))"'
say(){ echo "$*" >&2; }
die(){ say "STOPPED: $*"; exit 1; }
values(){ grep -E 'name="(subset\.([^"]*\.)?(system-view-artwork|system-logos|color-scheme)|ShowController(Activity|Battery))"' "$CFG" | sed 's/^[[:space:]]*/   /' >&2 || say "   (not set, so the theme defaults apply)"; }
running(){ pidof emulationstation >/dev/null 2>&1; }
launch(){ if command -v setsid >/dev/null 2>&1; then setsid "$S31" start </dev/null >/dev/null 2>&1 & else nohup "$S31" start </dev/null >/dev/null 2>&1 & fi; }
# The theme hides the controller indicator in its own theme.xml, which can be a system file. Leave it alone and add a small
# theme to the user themes folder: it loads the real theme, then shows the indicator again. It needs its own name, because
# this KNULLI version ignored one with the same name. Deleting its folder undoes it: the menu goes back to the real theme.
ours(){ grep -q "$MARK" "$1/theme.xml" 2>/dev/null; }
clear_ours(){ ours "$1" && rm -f "$1/theme.xml" "$1/splash.xml" "$1/collections.info" && rmdir "$1"; }
use_theme(){ sed "s#\(name=\"ThemeSet\" value=\"\)[^\"]*#\1$1#" "$CFG" > "$CFG.new" && grep -q "name=\"ThemeSet\" value=\"$1\"" "$CFG.new" && grep -q '</config>' "$CFG.new" && cat "$CFG.new" > "$CFG"; rm -f "$CFG.new"; sync; }
remove_ours(){ use_theme "$base"; clear_ours "$to"; }
controller_icon(){
 real=${xml%/theme.xml}
 if [ -e "$to" ] && ! ours "$to"; then say "Controller icon: skipped, there is already something in $to"; return 1; fi
 [ -f "$ART/icons/controller.svg" ] || { say "Controller icon: skipped, the icon is missing"; return 1; }
 # The line about addon.loaded is never true. EmulationStation logs it, which shows that this file was read this time.
 stamp=$(date +%Y%m%d%H%M%S)
 mkdir -p "$to" && cat > "$to/theme.xml" <<X
<!-- $MARK. Delete this folder to undo it. -->
<theme>
  <formatVersion>7</formatVersion>
  <variables>
    <themePath>$real</themePath>
  </variables>
  <include>$real/theme.xml</include>
  <include if="\${addon.loaded} == '$stamp'">$real/theme.xml</include>
  <view name="screen" ifSubset="color-scheme:custom,aspect-ratio:4-3|4-3-auto|16-9|16-9-auto">
    <controllerActivity name="controllerActivity">
      <visible>true</visible>
    </controllerActivity>
  </view>
</theme>
X
 [ -f "$real/splash.xml" ] && cat > "$to/splash.xml" <<X
<!-- $MARK. Delete this folder to undo it. -->
<theme>
  <formatVersion>7</formatVersion>
  <include>$real/splash.xml</include>
</theme>
X
 [ -f "$real/collections.info" ] && cp "$real/collections.info" "$to/collections.info"
 more=$(ls "$real/resources" 2>/dev/null | grep -v '^customizations$' | tr '\n' ' ')
 [ -z "$more" ] || say "Note: the theme also has its own menu resources, which the added theme does not use: $more"
 if tail -1 "$to/theme.xml" | grep -q '^</theme>$'; then sync; else say "Controller icon: skipped, could not write to $to"; clear_ours "$to"; return 1; fi
}
start_menu(){
 say "Starting EmulationStation"
 launch
 n=0; until running; do n=$((n+1)); [ $n -gt 60 ] && die "EmulationStation has not started. Restart the handheld"; sleep 1; done
 n=0; until curl -s -m 3 http://127.0.0.1:1234/caps </dev/null >/dev/null 2>&1; do n=$((n+1)); [ $n -gt 45 ] && break; sleep 1; done
 sleep "$WAIT"
 running || die "EmulationStation closed again after starting. Restart the handheld"
}
main(){
 [ -f "$CFG" ] || die "settings file not found, nothing changed"
 grep -q '</config>' "$CFG" || die "settings file has an unexpected layout, nothing changed"
 theme=$(sed -n 's/.*name="ThemeSet" value="\([^"]*\)".*/\1/p' "$CFG" | head -1)
 say "Theme in use: ${theme:-unknown}"
 case "$theme" in *art-book-next*) ;; *) die "Art Book Next is not the selected theme, nothing changed";; esac
 base=$theme; { ours "$MINE/$theme" || [ ! -e "$MINE/$theme" ]; } && base=${theme%-custom}
 to="$MINE/$base-custom"
 xml=; for d in $THEMES; do [ -f "$d/$base/theme.xml" ] && ! ours "$d/$base" && xml="$d/$base/theme.xml" && break; done
 [ -n "$xml" ] || die "could not find the theme's files, nothing changed"
 for n in $NAMES; do grep -q "subset name=\"$n\"" "$xml" || die "this theme version has no $n option, nothing changed"; done
 say "Artwork files: $(ls "$ART"/artwork/*.png 2>/dev/null | wc -l), logo files: $(ls "$ART"/logos/*.png 2>/dev/null | wc -l)"
 [ -f "$ART/colors.xml" ] || die "colors.xml is missing, nothing changed"
 say "Before:"; values
 if running; then
  game=$(curl -s -m 5 http://127.0.0.1:1234/runningGame </dev/null 2>/dev/null)
  idle=$(curl -s -m 5 http://127.0.0.1:1234/isIdle </dev/null 2>/dev/null)
  emu=$(batocera-es-swissknife --emupid </dev/null 2>/dev/null)
  case "$game" in ''|*"NO GAME RUNNING"*) ;; *) die "a game is running. Quit it and run this again, nothing changed";; esac
  case "$idle" in *false*) die "EmulationStation is busy (game, scrape or update). Try again shortly, nothing changed";; esac
  case "${emu:-0}" in 0) ;; *) die "a game is running. Quit it and run this again, nothing changed";; esac
 fi
 # If the menu is not running at the end, take the added file away before trying once more.
 trap 'running || { remove_ours; launch; }' EXIT
 trap 'exit 1' HUP INT TERM PIPE
 say "Stopping EmulationStation"
 "$S31" stop </dev/null >/dev/null 2>&1
 running && die "EmulationStation would not stop, nothing changed"
 bak="$CFG.bak-$(date +%Y%m%d-%H%M%S)"
 cp -p "$CFG" "$bak" && cmp -s "$CFG" "$bak" || die "could not back up the settings, nothing changed"
 say "Settings backup: $bak"
 new="$CFG.new"
 grep -vE "$SET" "$CFG" | sed '/<\/config>/,$d' > "$new"
 kept=$(wc -l < "$new")
 for n in $NAMES; do printf '\t<string name="subset.%s" value="custom" />\n' "$n" >> "$new"; done
 # The extra controller icon needs the indicator on. Its battery reading would take the icon's place, so that is off.
 printf '\t<bool name="ShowControllerActivity" value="true" />\n\t<bool name="ShowControllerBattery" value="false" />\n' >> "$new"
 echo '</config>' >> "$new"
 old=$(grep -vcE "$SET|</config>" "$CFG")
 if [ "$kept" -ne "$old" ] || [ "$(grep -c 'value="custom" />' "$new")" -lt 3 ]; then rm -f "$new"; die "the edited settings did not look right, original kept"; fi
 cat "$new" > "$CFG" && rm -f "$new"; sync
 clear_ours "$OLD/$base" && say "Removed the earlier add-on that the menu ignored"
 icon=; controller_icon && use_theme "$base-custom" && grep -q "value=\"$base-custom\"" "$CFG" && icon=1
 [ -n "$icon" ] || remove_ours
 start_menu
 # Seen working on the handheld, so leave the added theme in place even if the log cannot confirm it.
 if [ -n "$icon" ]; then
  if grep -q "addon.loaded} == '$stamp'" $LOG 2>/dev/null; then say "Controller icon: ON, the menu has loaded $to"
  else say "Controller icon: on, but the menu's log does not confirm it. Check the picture"; fi
 fi
 say "After:"; values
 grep 'name="ThemeSet"' "$CFG" | sed 's/^[[:space:]]*/   /' >&2
 for k in $NAMES; do grep -q "name=\"subset.$k\" value=\"custom\"" "$CFG" || die "$k did not stay on Custom"; done
 say "SETTINGS OK: all three are on Custom and EmulationStation is running."
 shot=/tmp/art-book-check.png; rm -f "$shot"
 for c in knulli-screenshot batocera-screenshot; do command -v $c >/dev/null 2>&1 && $c "$shot" </dev/null >/dev/null 2>&1 && [ -s "$shot" ] && break; done
 if [ -s "$shot" ]; then cat "$shot"; rm -f "$shot"; else say "(No screenshot tool available)"; fi
}
main
