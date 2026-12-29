# Art Book Next panels for KNULLI

Custom artwork, logos and layout tweaks for the [Art Book Next](https://github.com/anthonycaccese/art-book-next-es) EmulationStation theme, made for a KNULLI handheld (RG35XX H, 640 × 480).

![The Nintendo 64 panel on the handheld](docs/handheld.png)

> [!IMPORTANT]
> **This is an unofficial fan project. I don't own the game artwork, characters, screenshots or logos in it.** They belong to their creators and publishers, who haven't approved this project and aren't connected with it. It is shared for personal, non-commercial use only, and nothing here gives you permission to reuse or sell that artwork.
>
> **[CREDITS.md](CREDITS.md) lists the source of every image, panel by panel.** Four images have no known source and are marked. If you hold the rights to something here and want it changed or removed, please open an issue.

## What you get

- **17 panels:** Xbox, NES, SNES, Nintendo 64, Game Boy Color, Game Boy Advance, Wii, Ports, Mega Drive, Dreamcast, PlayStation, All Games, Favorites, Last Played, Commodore 64, Emulators and Tools
- **17 logos** with colour accents, sized to stay readable in the [game lists](docs/game-list-logos.png)
- **Dimmed neighbours,** so the selected panel stands out
- **Clock, Wi-Fi and battery at the top left,** clear of the artwork
- **A controller icon** that shows while an extra controller is connected (needs the script below)

![All 17 panels](docs/panels.jpg)

## Install

You need KNULLI with the Art Book Next theme installed and selected.

1. Back up `/userdata/theme-customizations/art-book-next/` on the handheld if it exists.
2. Download and extract [Art-Book-Next-Accents.zip](Art-Book-Next-Accents.zip).
3. Copy its `theme-customizations` folder into `/userdata/` on the handheld. If you have your own `colors.xml`, merge the two files by hand.
4. In the theme's options, set **Distribution** to **Batocera/Knulli**, and set **System Artwork**, **System Logos** and **Color Scheme** to **Custom**.
5. Restart EmulationStation.

To undo it, set those three options back to **Default** and restart.

### Or install over SSH from a Mac

```sh
scripts/deploy.sh <handheld address>
```

It asks for the handheld's password, backs up your current files and settings, copies everything over, sets the options above and restarts the menu. It also adds the controller icon. To skip typing the address, put it in a file called `.handheld`.

The controller icon needs a small extra theme, which the script adds in `/userdata/themes/es-theme-art-book-next-custom` and selects. Your original theme isn't changed. To remove the icon, delete that folder and restart the menu. If a different theme appears, select Art Book Next again and set its options back to **Custom**.

Changing **Theme Set** in the menu clears the theme's options. If that happens, select Art Book Next and run the script again.

## Tested on

An RG35XX H with KNULLI Scarab (2026/05/11), on its own screen. The layout also covers 16:9 for HDMI, but that hasn't been checked on a TV. Panels are named after the theme's system names, such as `psx.png` and `megadrive.png`, so other regions may need a renamed copy.

## How it was made

The scripts in `scripts/` crop and combine the original images into panels, colour the logos and write `colors.xml`. They are here for reference. A full rebuild isn't possible from this repository alone, because the original images aren't included and four of them have no download link.

## Licence

- **Game artwork, screenshots, characters and logos:** no licence is given. All rights stay with their owners.
- **Parts adapted from Art Book Next** (the panel shape, logo lettering and `colors.xml`): [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/), the same as the theme, by Anthony Caccese.
