<h1 align="center">XFCE4-PANEL RICE</h1>

<p align="center">A clean, minimal aesthetic and customizable top-bar/panel rice.</p>

<p align="center"><img width="1280" height="1024" alt="preview" title="preview" src="https://github.com/user-attachments/assets/95f61bc2-0bfc-432d-a7a3-b5fd54b7edab" /><p/>
<p align="center"><img width="1280" height="360" alt="collage" title="collage" src="https://github.com/user-attachments/assets/863e574b-0afc-4d01-bfe4-25bba0253487" /><p/>

*It also includes a script that dynamically changes the panel colors depending on your wallpaper.*

> [!CAUTION]
> This setup is meant for Linux Mint 22.3 XFCE, it might not work the same way in other Linux distributions. You can also check the [pre-requisites](#dependencies-) for this to work
>
> This is just a personal project, thus I'm not providing support or promising any future update.

## Setting up the panels ⚙️

1. Create three panels and set your preferred height and width for them.

2. We're gonna use the following command in the terminal for manual positioning of the panels:

   `xfconf-query -c xfce4-panel -p /panels/panel-0/position -s "p=0;x=0;y=0"`

> [!NOTE]
> The `p` value in the command is basically a preset, in this case we use `0` for free positioning in order to be precise.

But first we need to get the correct coordinate values, here is a simple way to calculate them:

### Coordinate Calculation

**Values:**

`x` = x axis (horizontal)\
`y` = y axis (vertical)\
`W` = Screen width\
`L` = Left panel\
`C` = Center panel\
`R` = Right panel\
`P` = Padding\
`w` = panel width\
`h` = panel height

**Formulas:**

Center panel: `x = W / 2`\
Left panel: `x = ((W - Cw) / 2) - P - (Lw / 2)`\
Right panel: `x = ((W + Cw) / 2) + P + (Rw / 2)`\
Y axis value (same for all panels): `y = h / 2 + P`

**Example:**
- Screen width (`W`) = `1920`
- Center panel width (`Cw`) = `200`
- Left and right panel width (`Lw` & `Rw`) = `600`
- Panels height (`h`) = `40`
- Desired padding (`P`) = `10`

We'd just need to substitute the values:

Center panel: `x = 1920 / 2 = 960`\
Left panel: `x = ((1920 - 200) / 2) - 10 - (600 / 2) = 550`\
Right panel: `x = ((1920 + 200) / 2) + 10 + (600 / 2) = 1370`\
Y axis: `y = 40 / 2 + 10 = 30`

So the commands would be:
- Center panel: `xfconf-query -c xfce4-panel -p /panels/panel-2/position -s "p=0;x=960;y=30"`
- Left panel: `xfconf-query -c xfce4-panel -p /panels/panel-1/position -s "p=0;x=550;y=30"`
- Right panel: `xfconf-query -c xfce4-panel -p /panels/panel-3/position -s "p=0;x=1370;y=30"`

> [!IMPORTANT]
> Replace the `panel-x` in the command with your corresponding panel ID in case they're not `panel-1`, `panel-2` and `panel-3`.
>
> If you don't know what are your panel IDs open Panel Preferences and you'll see their IDs in the top drop-down list.

### **Panel contents** 🔲

<table>
<tr>
<td align="center">
<b>Panel 1</b><br>
<img width="1306" height="657" alt="panel-1_content" title="panel 1 content" src="https://github.com/user-attachments/assets/faf9cfa9-e7fc-49cc-96d0-9d111c53238f" />
</td>
</tr>
</table>

<table>
<tr>
<td align="center">
<b>Panel 2</b><br>
<img width="1306" height="657" alt="panel-2_content" title="panel 2 content" src="https://github.com/user-attachments/assets/cc159e81-88e5-4a8e-9b33-1080e7266490" />
</td>
</tr>
</table>

<table>
<tr>
<td align="center">
<b>Panel 3</b><br>
<img width="1306" height="657" alt="panel-3_content" title="panel 3 content" src="https://github.com/user-attachments/assets/b407973a-64de-4167-b1b8-3e6cf09ea810" />
</td>
</tr>
</table>

### Plugins configuration 🛠️

**All you need to know:**

- Genmon (`xfce4-genmon-plugin`): Both genmon scripts are in the [genmon-scripts](genmon-scripts) folder.
> [!NOTE]
> You need a [Nerd Font](https://www.nerdfonts.com/font-downloads) to properly display some symbols.

>[!NOTE]
> You need to edit the configs in `weather-mon.sh` (for it to get your location's weather).
- Actions-button
  - Appearance: Session menu
  - Title: Custom
  - Custom title: 󰤄
> [!TIP]
> In `Custom title` you can paste any symbol from the Nerd Fonts [Cheat Sheet](https://www.nerdfonts.com/cheat-sheet) website.

## Theming the panel 🎨

- Copy the contents of the provided [`gtk.css`](gtk.css) file and paste it into yours at `~/.config/gtk-3.0/gtk.css` (if you already had a style for the panel you can back it up and replace it).
- From there you can tweak any style or value you want to change.
> [!IMPORTANT]
> You need to replace the widget IDs in the `gtk.css` with your respective IDs. To know the widgets IDs go to Panel Preferences > Items and hover a widget. The hover tooltip will appear with the corresponding widget ID (`internal name`).

> [!IMPORTANT]
> If you plan to use the colors script you'll need to keep the defined colors variables in the `gtk.css`, so the script can read and replace those variables.

## Colors script ✳️

The script in [Wal-Color](Wal-Color) is written in Python, it uses a bash script as a watcher that waits for wallpaper changes so it picks its colors and applies them to the panel. There is also a toggler script in case you want to disable or enable dynamic colors.

### Dependencies 📦

- `XFCE on X11` What the script expects.
- `xfce4-panel` (of course)
- `python3` & `Pillow` (`python3-pil`)
- `xprop` (`x11-utils`)
- `gtk.css` with already defined color variables that the panel can use.
- `notify-send` (`libnotify-bin`, optional for the script toggle notification)
> [!TIP]
> Quick installation: `sudo apt install python3-pil x11-utils libnotify-bin`

**Usage:**

1. Place the `/Wal-Color` folder in `~/bin` or in your scripts folder.
2. Give permissions to the scripts: `(cd ~/route/to/Wal-Color && chmod +x wallpaper-colors.py wallpaper-watcher.sh wal-watcher-toggle.sh)`
3. Set the `wallpaper-watcher.sh` to run on login.
4. (Optional) Bind the `wal-watcher-toggle.sh` to a keyboard shortcut for toggling on/off the script.

You can also adjust some color parameters to your liking directly in the `wallpaper-colors.py` file so you get the perfect look.

>[!NOTE]
>You might notice a blink in the panel when new colors are applied, that is because the panel needs to restart to refresh the colors.

Feel free to modify, adjust, or port the script — I don't really mind it.
