# Gargantua Gravity

An animated Linux cursor theme built around a miniature black hole. Light flows inward along resize arrows, two cores orbit the copy badge, and the disk spins faster when an application is busy.

![Animated arrow, link, grab, copy, zoom and busy cursors](assets/Gravity-detail.gif)

The native Xcursor theme contains **36 animated roles**, 104 compatibility aliases and six sizes (24, 32, 40, 48, 64 and 96 px). The optional Cinnamon extension adds desktop lensing, orbiting particles and stationary click ripples. The theme works independently.

## Prebuilt downloads

Download the theme from [GitHub Releases](https://github.com/nishantnaagnihotri/gargantua-cursors/releases/latest). The Cinnamon extension is optional. From your download folder, set the version to match your files.

```bash
version=v1.0.0
mkdir -p ~/.icons
tar -xzkf "Gargantua-Gravity-$version.tar.gz" -C ~/.icons
```

For Cinnamon 6.4 on X11, you can also install the companion extension.

```bash
mkdir -p ~/.local/share/cinnamon/extensions
tar -xzkf "Gargantua-Cinnamon-$version.tar.gz" -C ~/.local/share/cinnamon/extensions
```

Move any previous installation aside before extracting. Select **Gargantua-Gravity** in your cursor settings and follow [Optional Cinnamon effects](#optional-cinnamon-effects) if applicable. To verify both downloads, place both archives and the matching SHA256SUMS file together and run `sha256sum -c SHA256SUMS`.

## Build and install

On Linux Mint, install the build tools and clone the repository.

```bash
sudo apt install git make gcc libc6-dev python3-pil fonts-dejavu-core x11-apps
git clone https://github.com/nishantnaagnihotri/gargantua-cursors.git
cd gargantua-cursors
make
```

Choose **one** installation command. Run it as your desktop user.

| What to install | Command |
| --- | --- |
| Cursor theme | `python3 install.py` |
| Theme and Cinnamon extension | `python3 install.py --extension` |

In Cinnamon, open **System Settings → Themes → Advanced settings → Mouse Pointer** and select **Gargantua-Gravity**. Try 48 px in **Mouse and Touchpad**. Reopen apps that cache the old pointer.

The installer copies files into your home directory and leaves desktop preferences unchanged. It stops if a destination already exists. To add the extension later, copy the `extension` directory to `~/.local/share/cinnamon/extensions/gargantua-gravity@ni2` if that path is free.

For manual installation, extract `build/Gargantua-Gravity.tar.gz` into `~/.icons/`. The archive contains only the theme.

## Optional Cinnamon effects

The extension targets Cinnamon 6.4 on X11. Other versions, Wayland and other desktop environments have not been verified. Disable any older Gargantua extension first because they share a shortcut.

1. Open **System Settings → Extensions → Manage** and enable **Gargantua Gravity**.
2. Press **Super + Shift + G** to turn the effects on or off. They start paused.
3. Use the extension settings to adjust radius, strength, particle count, colour, fullscreen pause and power saving.

The lens follows the black hole. Click rings stay where you pressed. Left clicks are gold, middle clicks cyan and right clicks purple. Dragging dims the initial ring. Quiet mode suppresses the lens and new ripples on precision cursors while native animations continue.

The extension infers cursor roles from hotspot geometry. Custom app pointers can be misidentified. Where Cinnamon supplies only sampled button states, short clicks can be missed. Toggle the effects off if rendering slows down.

## All cursor roles

![All 36 cursor shapes with their Xcursor names](assets/roles.png)

## Development

The renderer uses Python, Pillow, a small C disk renderer and xcursorgen. Build from the repository root. No previous Gargantua theme is required.

```bash
sudo apt install libxcursor1 nodejs
make test
make preview
```

Tests decode every cursor size with libXcursor, check hotspots and fixed precision silhouettes, simulate Cinnamon interactions, and exercise installation in temporary home directories. The simulations do not test a live compositor. Preview images are generated from the compiled theme.

## Release process

Pull requests, pushes to main and manual workflow runs build and test the project and save snapshot packages for 14 days. To reproduce the packaging step locally, run `make test` followed by `bash scripts/package.sh`. Find the results under `build/packages/snapshot/`.

Pushing a new stable tag matching `vMAJOR.MINOR.PATCH` to the upstream repository publishes both tested archives and SHA256SUMS. Manual runs do not publish releases.

## Uninstall

Choose your previous cursor and disable Gargantua Gravity in Extensions. Remove only the installed `~/.icons/Gargantua-Gravity` and, if installed, `~/.local/share/cinnamon/extensions/gargantua-gravity@ni2` folders.

## License

[MIT](LICENSE)
