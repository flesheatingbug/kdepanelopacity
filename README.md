<p align="center"><img src="docs/icon.png" width="96" alt="Panel Opacity icon"></p>

# Panel Opacity for KDE Plasma 6

![Demo: the panel fades to opaque when windows tile against it, then the slider sets any level](docs/demo.gif)

A small Plasma 6 widget that sets the opacity of the panel it sits on, anywhere from **0% (fully transparent)** to **100% (fully opaque)**. Plasma's own setting only offers Opaque, Translucent or Adaptive.

- Opacity slider from 0–100%, with 0/25/50/75/100% presets
- A **separate opacity for when a window is maximised, fullscreen, or tiled against the panel** (optional), like Plasma's Adaptive mode but with levels you choose
- Option to **turn off the blur** behind the panel, so low opacity looks like clear glass instead of frosted glass
- **No icon in the panel** by default, so the widget takes up no space
- Scroll and middle-click controls when the icon is shown
- Fully reversible: turn it off or remove it and Plasma's own settings come back, with no restart

![Panel at 30% opacity with the Panel Opacity popup open](docs/hero.png)

![The same panel at 0%, 50% and 100%](docs/range.png)

![Transparent with no windows, opaque when tiled windows touch the panel](docs/adaptive.png)

*Images and the animation are illustrations drawn for this README, not screenshots. App and tray icons are from KDE's [Breeze icon theme](https://github.com/KDE/breeze-icons) (LGPL-3.0, see [docs/icons](docs/icons/)).*

Made on CachyOS with Plasma 6.8. It should work on any Plasma 6 desktop.

---

## Install

### Option 1: download the widget (easiest)

1. Download **[panel-opacity.plasmoid](https://github.com/flesheatingbug/kdepanelopacity/raw/main/releases/panel-opacity.plasmoid)** (always the latest version).
   Older versions are in the [`releases/`](releases/) folder.

   Or download and install it from a terminal in one go:
   ```sh
   curl -LO https://github.com/flesheatingbug/kdepanelopacity/raw/main/releases/panel-opacity.plasmoid
   kpackagetool6 -t Plasma/Applet -i panel-opacity.plasmoid
   ```
2. If you downloaded it in a browser, install it:
   ```sh
   kpackagetool6 -t Plasma/Applet -i panel-opacity.plasmoid
   ```
   Or use the GUI: right-click the panel → **Add Widgets…** → **Get New Widgets** → **Install Widget From Local File…**
3. Right-click your panel and choose **Add Widgets…**, search for **Panel Opacity**, and drag it onto the panel you want to control.

### Option 2: from source

```sh
git clone https://github.com/flesheatingbug/kdepanelopacity.git
cd kdepanelopacity
./install.sh
```

`install.sh` installs the widget if it's new, or upgrades it and restarts plasmashell if it's already installed.

To build the `.plasmoid` file yourself, run `./build.sh` (it needs `zip`).

---

## Updating

```sh
kpackagetool6 -t Plasma/Applet -u panel-opacity.plasmoid
systemctl --user restart plasma-plasmashell
```

From source, `git pull && ./install.sh` does the same.

---

## Using it

The icon is hidden by default, so you won't see anything new on the panel. The widget is still there and working.

To change the settings, use either of these:

- **Edit Mode:** right-click the panel and choose **Show Panel Configuration**. The widget's icon appears while you're editing. Click it for the sliders, or hover over it and choose **Configure…**.
- **Keyboard shortcut (optional):** in **Configure… → Keyboard Shortcuts**, set a key that opens the slider popup from anywhere.

If you'd rather always see the icon, tick **Show icon in panel** at the bottom of the popup (or in Configure). With the icon showing:

| Action | What it does |
| --- | --- |
| Click | Opens the popup with the sliders and presets |
| Scroll | Raises or lowers the opacity in steps (5% by default) |
| Middle-click | Switches the widget off or on. Off means Plasma's own Opacity setting is used |

The front square of the icon fills to show the current opacity.

### Settings

| Setting | Default | What it does |
| --- | --- | --- |
| Controlled by this widget | On | Turn this off to hand control back to Plasma |
| Opacity | 60% | The normal panel opacity |
| Use a different opacity when a window is maximised | On | Switches to a second level when a maximised or fullscreen window is on the same screen, desktop and activity |
| Also when a window touches the panel | On | Counts tiled or snapped windows whose edge reaches the panel, using Plasma's own "window touching" flag as well as the widget's check (small tiling gaps are allowed) |
| When maximised | 100% | The opacity used while a window is maximised |
| Turn off blur behind the panel | On | Removes the blur, and the background contrast effect, from behind the panel |
| Scroll wheel step | 5% | How much one scroll notch changes the opacity |
| Show icon in panel | Off | Shows the widget's icon on the panel |
| Animate changes | On | Fades smoothly between opacity levels |

### More than one panel

Each widget controls **only the panel it's on**. To control more panels, add a separate widget to each one. Each can have its own settings.

---

## How it works

The panel view in Plasma (`Panel.qml` in plasma-desktop) draws two backgrounds: the theme's translucent one and a solid one. The widget finds the panel it lives in, makes the solid background show, and sets that background's opacity itself. Because it uses your theme's solid panel background, the colours match your Plasma theme.

**Blur:** plasmashell turns blur and background contrast off when a panel says it has no background. With **Turn off blur** enabled, the widget tells plasmashell the panel has no background, then puts the background images straight back so the panel still draws normally.

Every change is made with QML `Binding` elements. When the widget is switched off or removed, those bindings undo themselves and Plasma's original behaviour comes back straight away.

---

## Troubleshooting

**Nothing changes after adding the widget**
The widget has to be *on* the panel you want to control, not on the desktop. Open the popup (Edit Mode → click the icon). If it says "Put this widget on a panel", it isn't on one.

**The panel lost its shadow**
That's a side effect of **Turn off blur**, because plasmashell skips the shadow for panels without a background. Untick the option if you want the shadow back, though that also brings the blur back.

**I want blur, but there isn't any**
The widget can only switch blur *off*. Blur needs the KWin **Blur** desktop effect (System Settings → Desktop Effects), and your Plasma theme has to allow it.

**The maximised level doesn't switch**
It only counts windows on the same screen as the panel, on the current virtual desktop and activity, and not minimised. While **Show Desktop** (Meta+D) is active, windows are ignored, so the normal level is used. For tiled windows, make sure **Also when a window touches the panel** is ticked. A window counts as touching if its edge is within about one line-height of the panel.

**Checking what the widget sees**
Click the small grey hint line in the popup ("Using the normal level right now.") to show a status line: whether the widget found the panel, how many windows it can see, and whether it thinks a window is maximised or touching the panel. If the panel isn't changing when you expect, open the popup and check that line.

**Seeing errors**
Run this, then remove and re-add the widget:
```sh
journalctl --user -f | grep -i -E "panelopacity|qml"
```
Please include the output when you [open an issue](https://github.com/flesheatingbug/kdepanelopacity/issues).

**The panel looks wrong after an update**
Restart plasmashell:
```sh
systemctl --user restart plasma-plasmashell
```

---

## Uninstall

First remove the widget from the panel (Edit Mode → hover over it → remove). Then run:

```sh
kpackagetool6 -t Plasma/Applet -r org.flesheatingbug.panelopacity
```

Your panel goes back to Plasma's own Opacity setting.

---

## Project layout

```
package/
├── metadata.json              Widget info (id, name, version)
└── contents/
    ├── config/
    │   ├── main.xml           Settings and their defaults
    │   └── config.qml         Settings page list
    └── ui/
        ├── main.qml           The widget: panel lookup, opacity, blur, popup
        ├── LevelRow.qml       Popup row: label, value, slider, presets
        ├── CleanSlider.qml    The minimal slider used in the popup
        ├── ShowingDesktop.qml Watches Show Desktop (Meta+D)
        └── configGeneral.qml  The Configure… page
releases/                      Ready-to-install .plasmoid files
docs/                          README images and demo.gif (regenerate with python3 docs/make_images.py)
build.sh                       Builds panel-opacity.plasmoid
install.sh                     Installs or upgrades from source
```

## License

GPL-2.0-or-later. See [LICENSE](LICENSE).
