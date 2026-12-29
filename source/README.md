# MK3075 Pro v2 keyboard studio

Use a USB data cable in wired mode. The editor runs on your computer and opens a local browser tab. All artwork stays local. Close other keyboard utilities before writing. Use one matching wired keyboard at a time.

## Ubuntu 24.04 and KDE

Copy MK3075.pyz to the machine connected to the keyboard. It is a Python zip application. Leave it packed. In Dolphin, open a terminal in its folder and run

```sh
python3 MK3075.pyz --grant
```

Python 3.10 or later is required. If setfacl is missing, install it with `sudo apt install acl`. Start the app as your desktop user. Only setfacl needs sudo. The command grants your user read and write access to the matched device nodes until disconnect. On the tested USB layout that includes the whole keyboard USB device and its display hidraw node. Repeat after replugging. There is no permanent udev rule, service or driver install.

Use `python3 MK3075.pyz` to open the editor again. For an access check without changing keyboard settings use `python3 MK3075.pyz --check`. For preview only, start normally without a keyboard. Keep the terminal open while editing. Use Ctrl+C after an upload finishes to stop the helper. With --no-browser, open the printed 127.0.0.1 URL yourself. A new port is assigned each time.

### If the keyboard is missing

- Check the data cable, wired mode and the output of `lsusb -t`. Seeing an Apple name for 05ac:024f is expected with this model. The app also checks the SONiX identity and display descriptor.
- On the original Linux laptop, USB interfaces 0 and 1 handle input. Interface 2 has 4096-byte screen output. Interface 3 is HID with no driver bound. The app claims only interface 3 through Linux usbfs, validates a vendor 64-byte feature report, and uses hidraw on interface 2. On machines where 3 has its own hidraw node, it uses that instead. The device numbers can change.
- If access fails, run `python3 MK3075.pyz --grant --check`. If reporting a problem, include the exact message, `uname -r` and the keyboard section from `lsusb -t`. Close other controller apps. After a failed upload, reconnect and grant access again before retrying.
- On a Windows PC running WSL without USB forwarding, launch the Windows version directly.

## Windows

In PowerShell in the folder containing MK3075.pyz, use

```powershell
python -m pip install hidapi==0.16.0
python MK3075.pyz
```

The Windows test workstation already has this dependency. The original Windows program and DLLs are unnecessary. Stop editing in the original program before applying settings here.

## macOS

With Python 3 installed, create an isolated environment in Terminal.

```sh
python3 -m venv ~/.venvs/mk3075
~/.venvs/mk3075/bin/python -m pip install hidapi==0.16.0
~/.venvs/mk3075/bin/python MK3075.pyz
```

This backend checks both vendor interfaces and their physical USB parent, then requests shared access. It has only been simulated. Use the same virtual environment for the agent commands.

## Editor

- **Screen** offers twelve pixel pets, animated landscapes, a badge and imported files. Pick any of them from the scrollable strip under the preview, or drop a PNG, JPEG, WebP still or GIF onto the preview. Open Scale, timing & text overlay for fit, rotation, optional text and frame delay. Save PNG captures the current frame. Upload replaces screen slot 1. Clock sync selects slot 1 and sets local time.
- **Lighting** simulates effects on 81 keys. Choose an animated preset or one of six per-key designs. Pick a swatch or type a hex code. For reactive effects, click a simulated key. Try direction, speed, brightness or Shuffle. Pause stops the preview only. If your desktop requests reduced motion, click Play to start the animation. Timing and colors are approximate.
- **Freeze frame** turns the current preview into a static per-key design. Drag to paint, then use Undo or Ctrl+Z to revert a stroke. Apply lighting sends either the selected firmware effect or your static design. Previewing never writes to USB. Capture current LED colors samples one frame from the keyboard. Hardware scaling can change the sampled colors. This does not recover effect parameters.
- **Keymap** works one layer at a time. Select a physical key, choose its output, then optionally add modifiers. Fn itself is reserved. Presets add shortcuts to the selected layer. KDE terminal uses Ctrl+Alt+T. Windows snipping uses Meta+Shift+S. The Mac preset exchanges left Alt and Meta. Actual shortcuts depend on the OS configuration.
- **Export profile** saves both edited key layers and the per-key color table to JSON. Import loads them into the editor. Apply each desired section separately. Unsaved edits are lost on reload. This file excludes the display artwork and built-in effect settings.

**Applying a layer replaces all assignments in that layer.** The app starts from defaults and cannot back up the keyboard's existing remaps or screen. To remove custom assignments on one layer, clear that layer and apply it. Keep USB connected until the app reports completion. No firmware, macro, Bluetooth or receiver configuration is included.

## Pet notifications

Choose Mochi the puppy, Pip the kitten, Byte the penguin, Bean the frog, Boo the ghost, Yuki the fox, Boba the hamster, Ember the dragon, Miso the Shih Tzu, Hehe the panda, Chips the party pup or Scarlet the captain. Each pet has seven states. Select Ready, Working, Needs input, Done, Stretch, Asleep or Error. An empty status line uses the state's built-in label.

Type a source such as CODEX at the top and a message such as BUILD OK at the bottom. The pixel font uses uppercase characters, strips Vietnamese accents and displays a question mark for unknown symbols. Add time inserts a snapshot of local time. It stays fixed. Copy event JSON exports the pet, state and captions for scripts. Rotation, custom overlay and frame timing belong to the editor only.

Preview, typing, copying JSON and saving a return screen cause no keyboard writes. Upload to screen sends one animation. The keyboard loops it locally. There is no per-frame USB stream, periodic clock rewrite, AI chat watcher or automatic usage tracking. We have not verified a RAM-only screen interface. Treat uploads as persistent writes.

**Save return screen** saves the entire prepared animation locally in ~/.cache/mk3075/return.bin, replacing the previous saved file. Use it on your preferred artwork before enabling temporary alerts. It saves the editor preview and cannot recover artwork from the device. Optional --restore sends this file again after a notification and costs one extra screen upload. Choose a short return animation for a faster switch. Read the [Agent guide](AUTOMATION.md) for low-write settings, JSON and hooks.

## Upload estimate and limits

The estimate beside Upload to screen appears after decoding and before confirmation. It uses the number of 4096-byte transfers required for 160 × 96 RGB565 frames plus a 256-byte header. Compressed file size and animation speed do not determine transfer duration. The initial model is roughly 0.35 seconds plus 0.132 seconds per block, based on a four-frame Windows transfer. During upload the app displays progress and remaining time using actual block acknowledgements. Successful uploads refine the estimate for this tab. USB performance varies.

- The local file limit is 32 MiB. A GIF over 255 frames uses the first 255. Delays are limited to 30–500 ms. Use Chrome or Edge for animated GIF decoding.
- Four frames use 31 blocks, initially estimated at 5 seconds. A 95-frame GIF uses 713 blocks, initially estimated at 1 minute 35 seconds.
- A preview or estimate does not verify firmware capacity or guarantee a successful transfer. Keep the cable connected until completion. After an error, reconnect and check access before retrying.

## Settings and Fn lock

If F1 changes brightness on Ubuntu, open Settings and look under Function row. For a keyboard bound to the Linux Apple driver, choose F1–F12 first and click Apply Linux priority. This is independent of the keyboard profile. The OS change affects all keyboards handled by hid_apple until the driver reloads or the system restarts. Automatic returns to kernel selection. If KDE authentication is unavailable, the equivalent command for F1–F12 first is

```sh
echo 2 | sudo tee /sys/module/hid_apple/parameters/fnmode
```

The [Linux driver](https://github.com/torvalds/linux/blob/v6.8/drivers/hid/hid-apple.c) defines modes 0 (no translation), 1 (media first), 2 (function first) and 3 (automatic). This control only affects keycodes translated by that driver. If the keyboard itself sends brightness commands, check its OS mode and Fn behavior.

Use **Hold Fn** to use the second layer only while holding Fn. Use **Toggle Fn** to switch layers with a tap. If a layer is already latched, try tapping Fn once before changing any settings. Click the test area to see function keys the browser receives. System shortcuts can be intercepted first.

Apply keyboard settings is experimental. It writes profile 1 Fn behavior, game mode restrictions, key response and lighting sleep together. The editor starts with suggested values because it cannot retrieve the previous ones. Check every field before confirming. This operation does not rewrite the key assignments. The Linux priority button operates separately.

## Verification and source

The wired Windows device acknowledged an animated screen upload, a temporary Caps to Esc assignment, a reset of Base to defaults, per-key lighting, and static lighting. A separate LED sample confirmed the lighting changes. The display's appearance and physical keypress behavior need human verification. Native Linux USB access and macOS hardware are unverified. Ubuntu 24.04 WSL 2 ran the automated tests with simulated USB I/O. Fn and clock sync were only tested in simulation.

See [Agent and automation guide](AUTOMATION.md) for reminders, command examples and optional hooks. The local server accepts fixed operations on 127.0.0.1 with an origin check and a per-launch token. Tools should use the CLI.

Run the source version with `python3 .` in the source folder. Run `python3 -B -m unittest discover -s tests -v` for offline tests. Run `python3 build.py` to generate MK3075.pyz in the parent folder. The app contains only the runtime assets. It does not require the analysis tools or Windows driver files.
