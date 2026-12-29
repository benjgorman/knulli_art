# Write CREDITS.md: every image used in the set, by panel, with its source. Stops if build.py used an image not listed here.
from pathlib import Path
from urllib.parse import unquote
import json
urls=dict(l.split(' ',1) for l in Path('scripts/urls.txt').read_text().splitlines())
used=set(json.loads(Path('scripts/used.json').read_text()))
SITES={'mario.wiki.gallery':'Super Mario Wiki','halo.wiki.gallery':'Halopedia','ssb.wiki.gallery':'SmashWiki','cdn.wikirby.com':'WiKirby','www.serebii.net':'Serebii.net','sonic.sega.jp':'SEGA, sonic.sega.jp','shared.fastly.steamstatic.com':'Steam store page','www.c64-wiki.com':'C64-Wiki','raw.githubusercontent.com':'GitHub'}
# Clearer names for files whose own names say little.
NAMES={'gba/scene3':'Rayquaza scene background, pret/pokeemerald','gba/rayquaza-battle':'Rayquaza sprite, PokéAPI','gba/groudon-battle':'Groudon sprite, PokéAPI','gba/kyogre-battle':'Kyogre sprite, PokéAPI','ports/hero2x':'DOOM + DOOM II library banner','dreamcast/street1':'Crazy Taxi screenshot 1','dreamcast/street4':'Crazy Taxi screenshot 2','dreamcast/street10':'Crazy Taxi screenshot 3','dreamcast/street8':'Crazy Taxi screenshot 4','gba/sky7':'Pokémon Emerald screenshot, eon5.png','gba/sky8':'Pokémon Emerald screenshot, latias.png','gba/sky12':'Pokémon Emerald screenshot, birth3.png','gba/sky13':'Pokémon Emerald screenshot, toolbar1.png'}
NONE='supplied by the repository owner, original source not known'
nin='Nintendo';poke='Nintendo, Creatures, GAME FREAK, The Pokémon Company'
# Panel, file, what is shown, rights holders to the best of our knowledge, images used.
P=[
('Xbox','xbox','Halo: Combat Evolved cover art, magazine version','Microsoft',['xbox/wiki23']),
('NES','nes','Super Mario Bros. screenshots and sprite, rearranged',nin,['nes/start1','nes/start2','nes/pixel143']),
('SNES','snes','Donkey Kong Country artwork','Nintendo, Rare',['snes/jungle','snes/dkcjp']),
('Nintendo 64','n64','Kirby 64: The Crystal Shards artwork over Super Mario 64’s castle','Nintendo, HAL Laboratory',['n64/wiki5','n64/castle2']),
('Game Boy Color','gbc','Wario Land 3 artwork over the Tetris DX cover','Nintendo, The Tetris Company',['gbc/wiki4','gbc/dxcover']),
('Game Boy Advance','gba','Pokémon Emerald sprites and background',poke,['gba/scene3','gba/rayquaza-battle','gba/groudon-battle','gba/kyogre-battle']),
('Wii','wii','Super Smash Bros. Brawl renders of Mario and Pikachu over its opening scene',poke,['wii/wiki13','wii/mario-render','wii/pikachu-render']),
('Ports','ports','DOOM + DOOM II store banner','id Software, Bethesda Softworks',['ports/hero2x']),
('Mega Drive','megadrive','Sonic Origins character renders over Sonic the Hedgehog 2','SEGA',['megadrive/md6','megadrive/other-orig','megadrive/sonic-orig']),
('Dreamcast','dreamcast','Crazy Taxi screenshot, retouched','SEGA',['dreamcast/street1']),
('PlayStation','psx','Crash Bandicoot illustration','Activision',['psx/polar']),
('All Games','auto-allgames','A wall of screens from the games and series in the other panels','as listed for the other panels',['nes/start1','n64/castle2','snes/scenery','dreamcast/street4','megadrive/md6','gba/sky7','n64/extra96','c64/title','dreamcast/street1','gba/sky8','megadrive/md5','n64/castle13','snes/extra185','dreamcast/street10','gba/sky12','n64/castle1','n64/sky','n64/extra98','dreamcast/street8','gba/sky13']),
('Favorites','auto-favorites','Mario Kart 8 Super Star over Super Mario Galaxy’s Comet Observatory',nin,['auto-favorites/wiki25','auto-favorites/galaxy728']),
('Last Played','auto-lastplayed','Crash Bandicoot illustration','Activision',['auto-lastplayed/supplied']),
('Commodore 64','c64','Bubble Bobble title screen and level art, rearranged','Taito',['c64/title','c64/level']),
('Emulators','emulators','Super Smash Bros. Ultimate renders of Mega Man and R.O.B. The circuit board was drawn for this set','Capcom, Nintendo',['emulators/megaman','emulators/rob']),
('Tools','tools','Super Mario Maker 2 artwork with Super Mario Bros. blocks. The blueprint grid was drawn for this set',nin,['tools/mario','tools/hammer','nes/start1']),
]
listed={k for p in P for k in p[4]}
assert listed==used,('not matching build.py',listed^used)
assert {p[1] for p in P}=={p.stem for p in Path('deploy').rglob('*.png')}
def link(k):
 if k not in urls:return NONE[0].upper()+NONE[1:]
 u=urls[k];return f"[{NAMES.get(k) or unquote(u.rsplit('/',1)[1])}]({u}) ({SITES[u.split('/')[2]]})"
s='''# Image credits

**The game artwork, characters, screenshots and logos in this repository are not mine.** They belong to their creators and publishers. Listing a source here is credit, not permission, and doesn't mean that anyone below has approved or is connected with this project.

The sources are where each picture was downloaded, which is often a fan wiki and not the rights holder. Rights holders are named to the best of my knowledge. If something is wrong, missing or shouldn't be here, please open an issue and it will be corrected or removed.

The full-size originals aren't included. The panels are crops and composites made from them.

## Panels

'''
for name,f,what,who,keys in P:
 s+=f'### {name}\n\n`{f}.png` · {what}.\n\n- **Rights holders:** {who}\n'+''.join(f'- {link(k)}\n' for k in keys)+'\n'
s+=f'''## Logos

Console names and logos are trademarks of their owners, including Microsoft, Nintendo, SEGA, Sony and Commodore.

- **Lettering:** adapted from the logos in [Art Book Next](https://github.com/anthonycaccese/art-book-next-es) by Anthony Caccese, which credits [Dan Patrick's console logo collection](https://archive.org/details/console-logos-professionally-redrawn-plus-official-versions) for most of them. Recoloured and resized here.
- **Xbox emblem:** [Microsoft_Xbox_logo.png](https://halo.wiki.gallery/images/1/1d/Microsoft_Xbox_logo.png) (Halopedia)
- **SNES emblem:** [SNES_Japan_PAL_Logo.svg](https://mario.wiki.gallery/images/b/b7/SNES_Japan_PAL_Logo.svg) (Super Mario Wiki)
- **PlayStation emblem:** [playstation-logo-colour.svg](https://cdn.worldvectorlogo.com/logos/playstation-logo-colour.svg) (WorldVectorLogo)
- **Nintendo 64 logo:** {NONE}
- **Drawn for this set:** the Ports command prompt, the Emulators gamepad and the controller icon

## Theme

[Art Book Next](https://github.com/anthonycaccese/art-book-next-es) by Anthony Caccese is shared under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). The slanted panel shape, the logo lettering and the layout settings in `colors.xml` are adapted from it. Its own [acknowledgements](https://github.com/anthonycaccese/art-book-next-es#acknowledgments) cover the fonts, icons and artwork it uses.
'''
Path('CREDITS.md').write_text(s)
unknown=[k for k in sorted(used) if k not in urls];print(len(P),'panels,',len(used),'images,',len(used)-len(unknown),'with links; no known source:',', '.join(unknown),'and the Nintendo 64 logo')
