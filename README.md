# MK3075 Studio: screen, RGB and keymap editor for the Monka 3075 Pro V2

**[English](#english)** · **[Tiếng Việt](#tiếng-việt)** · [Download MK3075.pyz](MK3075.pyz?raw=true)

![MK3075 Studio screen editor showing the pixel pet Mochi celebrating a passed build on the Monka 3075 Pro V2 keyboard display](docs/screenshots/screen.png)

## English

MK3075 Studio customizes the **Monka 3075 Pro V2** mechanical keyboard (also sold as Monka 3075 V2 Pro, or MK3075 Pro v2) over its USB cable. Upload images and GIFs to the built-in screen, design per-key RGB lighting, remap keys and show pixel pet notifications from Claude Code, Codex or your own scripts.

- **No vendor software needed.** One 110 KB Python file opens an editor in your browser.
- **Local only.** Images are processed on your computer and the server listens on `127.0.0.1`.
- **Preview first.** Every editor works without a keyboard connected. Nothing is written until you press Upload or Apply.

[Full guide](source/README.md) · [Claude Code and Codex integration](source/AUTOMATION.md) · [All 84 pet animations](Pet-Gallery.gif)

### Compatibility

| System | Status |
| --- | --- |
| Windows | Tested on a real keyboard: animations, RGB lighting and Base layer changes |
| Linux (Ubuntu 24.04, KDE) | Automated tests pass in WSL 2 with simulated USB. Direct USB access still needs confirmation |
| macOS | Simulated only. Needs confirmation on real hardware |

Only wired mode is supported, not Bluetooth or the 2.4 GHz receiver. Other Monka keyboards, including the first Monka 3075 Pro, are untested.

### Install and run

You need Python 3.10 or later. Download [`MK3075.pyz`](MK3075.pyz?raw=true), leave it packed, connect the keyboard by cable in wired mode and run the commands from the folder that contains the file. Keep the terminal open while you use the editor.

#### Windows

```powershell
python -m pip install hidapi==0.16.0
python MK3075.pyz
```

After the first setup, double-click **Start MK3075.cmd** if you downloaded the whole repository. Close other keyboard software before writing settings.

#### Linux (Ubuntu, KDE)

```sh
python3 MK3075.pyz --grant
```

If `setfacl` is missing, install it with `sudo apt install acl`. Run Studio as your normal user. `--grant` gives your account access to the keyboard until you unplug it, so run it again after reconnecting. Use `python3 MK3075.pyz --check` to test the connection, or `python3 MK3075.pyz` to open the editor without requesting access.

#### macOS

```sh
python3 -m venv ~/.venvs/mk3075
~/.venvs/mk3075/bin/python -m pip install hidapi==0.16.0
~/.venvs/mk3075/bin/python MK3075.pyz
```

### Upload an image or GIF to the keyboard screen

Open **Screen**, then pick a pet or drop a PNG, JPEG, WebP or GIF onto the preview. The display uses **160 × 96 pixels in RGB565**. Open **Scale, timing & text overlay** to rotate, fit, change the speed or add text. Use Chrome or Edge for animated GIFs.

| Content | Data sent | Initial estimate |
| --- | ---: | ---: |
| Still image | 8 USB blocks | 2 seconds |
| Pet with 4 frames | 31 USB blocks | 5 seconds |
| GIF with 95 frames | 713 USB blocks | 1 minute 35 seconds |

Studio accepts files up to 32 MiB and uses the first 255 frames. These are app limits. The safe capacity of the firmware has not been verified.

> [!WARNING]
> **Upload to screen** overwrites screen slot 1. Studio cannot read the previous image back from the keyboard. Keep your original file and wait for the upload to finish before unplugging the cable.

### Customize RGB lighting

Try animated effects such as Rainbow, Rain and Vortex on all 81 keys. Select **Freeze frame** to turn the current frame into a per-key design, then drag to paint keys. **Apply lighting** sends the selected effect or design. Colors and speed on the keyboard can differ from the preview.

![Per-key RGB lighting editor for the Monka 3075 Pro V2 with the Rainbow effect, color swatches and speed control](docs/screenshots/lighting.png)

### Remap keys and change Fn behavior

| [Keymap](docs/screenshots/keymap.png) | [Settings](docs/screenshots/settings.png) |
| --- | --- |
| ![Remapping Caps Lock to Ctrl+Alt+T on the Monka 3075 Pro V2](docs/screenshots/keymap.png) | ![Fn lock settings and F1 to F12 test area](docs/screenshots/settings.png) |
| Map Caps to Ctrl+Alt+T to open a terminal in KDE. | Choose Hold Fn or Toggle Fn and test F1–F12. |

> [!WARNING]
> **Apply layer** replaces every assignment in the selected Base or Fn layer. The editor starts from defaults and cannot read existing remaps.

**Export profile** saves both edited layers and the per-key colors to JSON. It does not include the screen image or remaps made outside Studio.

### Fix F1 changing brightness on Ubuntu

Open **Settings → Function row**. If the keyboard uses the `hid_apple` driver, choose **F1–F12 first**, then **Apply Linux priority**. This affects every keyboard using that driver until you restart or reload it. See [Settings and Fn lock](source/README.md#settings-and-fn-lock) for details.

### Pixel pets for Claude Code, Codex and scripts

Mochi, Pip, Byte, Bean, Boo, Yuki, Boba, Ember, Miso, Hehe, Chips and Scarlet each have seven states: ready, working, needs input, done, stretch, asleep and error. Choose one in **Screen**, enter a source and message, then use **Copy event JSON** to reuse it in a script.

![Gallery of 12 animated pixel art pets with 7 states each for the keyboard display](Pet-Gallery.gif)

Preview a notification without touching USB. On Windows, use `python` instead of `python3`.

```sh
python3 MK3075.pyz --pet Mochi --state done --title CODEX --text "BUILD PASSED" --dry-run
```

Remove `--dry-run` to send it. Automatic commands skip identical content for 5 minutes and leave 15 seconds between uploads. The [agent guide](source/AUTOMATION.md) covers hooks for approval requests and finished responses, break reminders and `--restore`. Studio never installs hooks by itself.

### Development

Run these from the repository root. After changing the source, run the tests and rebuild `MK3075.pyz`.

```sh
python3 -B source
python3 -B -m unittest discover -s source/tests -v
python3 -B tools/package.py
```

- `source/` holds the interface, USB protocol code, CLI, in-app guides and tests.
- `source/build.py` builds only `MK3075.pyz`. `tools/package.py` also creates `MK3075-Studio.zip` with the source, README and images.
- `tools/screenshots.py` recreates `docs/screenshots/`. Install Playwright with `python3 -m pip install playwright` and `python3 -m playwright install chromium`. With Edge installed, run `python tools/screenshots.py msedge`.
- `tools/gallery.py` recreates `Pet-Gallery.gif` and requires Pillow.

### License

Released under the [MIT License](LICENSE). MK3075 Studio is an unofficial project and is not affiliated with Monka. The interface uses the [Saira](https://github.com/Omnibus-Type/Saira) font under the [SIL Open Font License](source/OFL.txt).

---

## Tiếng Việt

MK3075 Studio là phần mềm tùy chỉnh bàn phím cơ **Monka 3075 Pro V2** (còn gọi là Monka 3075 V2 Pro hoặc MK3075 Pro v2) qua cáp USB. Bạn có thể đưa ảnh và GIF lên màn hình bàn phím, chỉnh đèn RGB từng phím, đổi phím tắt và hiện thông báo pet pixel từ Claude Code, Codex hoặc script riêng.

- **Không cần phần mềm của hãng.** Một tệp Python 110 KB mở trình chỉnh sửa ngay trong trình duyệt.
- **Chạy trên máy của bạn.** Ảnh được xử lý tại chỗ, máy chủ chỉ mở ở `127.0.0.1`.
- **Xem trước rồi mới ghi.** Dùng thử được khi chưa cắm bàn phím. Studio chỉ ghi khi bạn bấm Upload hoặc Apply.

[Hướng dẫn đầy đủ bằng tiếng Anh](source/README.md) · [Tích hợp Claude Code và Codex](source/AUTOMATION.md) · [Xem 84 animation](Pet-Gallery.gif)

### Khả năng tương thích

| Hệ điều hành | Tình trạng |
| --- | --- |
| Windows | Đã thử trên bàn phím thật với animation, đèn RGB và thay đổi lớp Base |
| Linux (Ubuntu 24.04, KDE) | Đã qua bộ kiểm thử trong WSL 2 với USB mô phỏng. Kết nối USB trực tiếp vẫn cần kiểm chứng |
| macOS | Mới chạy mô phỏng. Cần kiểm chứng trên máy thật |

Ứng dụng chỉ hỗ trợ kết nối có dây, không hỗ trợ Bluetooth hay đầu thu 2.4 GHz. Các mẫu Monka khác, kể cả Monka 3075 Pro đời đầu, chưa được thử.

### Cài đặt và chạy

Dùng Python 3.10 trở lên. Tải [`MK3075.pyz`](MK3075.pyz?raw=true), không giải nén, cắm cáp ở chế độ có dây rồi chạy lệnh từ thư mục chứa tệp. Giữ cửa sổ terminal mở trong lúc dùng.

#### Cài trên Windows

```powershell
python -m pip install hidapi==0.16.0
python MK3075.pyz
```

Sau lần cài đầu, nhấp đúp **Start MK3075.cmd** nếu bạn đã tải cả repo. Đóng phần mềm điều khiển khác trước khi ghi cấu hình.

#### Cài trên Linux (Ubuntu, KDE)

```sh
python3 MK3075.pyz --grant
```

Nếu thiếu `setfacl`, cài bằng `sudo apt install acl`. Chạy Studio bằng tài khoản thường. Tham số `--grant` cấp quyền truy cập bàn phím đến khi rút USB, nên cần chạy lại sau mỗi lần cắm. Dùng `python3 MK3075.pyz --check` để kiểm tra kết nối hoặc `python3 MK3075.pyz` để mở trình chỉnh sửa mà không yêu cầu cấp quyền.

#### Cài trên macOS

```sh
python3 -m venv ~/.venvs/mk3075
~/.venvs/mk3075/bin/python -m pip install hidapi==0.16.0
~/.venvs/mk3075/bin/python MK3075.pyz
```

### Đổi ảnh và GIF trên màn hình bàn phím

Mở **Screen**, chọn một pet hoặc thả ảnh PNG, JPEG, WebP hay GIF vào khung xem trước. Màn hình dùng **160 × 96 pixel, RGB565**. Mở **Scale, timing & text overlay** để xoay, căn ảnh, chỉnh tốc độ hoặc chèn chữ. Dùng Chrome hoặc Edge để đọc GIF động.

| Nội dung | Dữ liệu gửi | Ước tính ban đầu |
| --- | ---: | ---: |
| Ảnh tĩnh | 8 khối USB | 2 giây |
| Pet 4 khung hình | 31 khối USB | 5 giây |
| GIF 95 khung hình | 713 khối USB | 1 phút 35 giây |

Studio nhận tệp tối đa 32 MiB và lấy tối đa 255 khung hình đầu. Đây là giới hạn của ứng dụng. Dung lượng an toàn của firmware chưa được xác minh.

> [!WARNING]
> **Upload to screen** ghi đè ô màn hình số 1. Studio chưa đọc lại được ảnh cũ từ bàn phím. Hãy giữ bản gốc và chờ gửi xong trước khi rút cáp.

### Chỉnh đèn RGB từng phím

Thử các hiệu ứng động như Rainbow, Rain hoặc Vortex trên 81 phím. Chọn **Freeze frame** để giữ một khung màu rồi kéo chuột tô từng phím. **Apply lighting** gửi hiệu ứng hoặc bảng màu đã chọn. Màu và tốc độ thực tế có thể khác bản xem trước.

![Chỉnh đèn RGB từng phím cho bàn phím Monka 3075 Pro V2 với hiệu ứng Rainbow, các mẫu màu và thanh tốc độ](docs/screenshots/lighting.png)

### Đổi phím tắt và chế độ Fn

| [Keymap](docs/screenshots/keymap.png) | [Settings](docs/screenshots/settings.png) |
| --- | --- |
| ![Đổi phím Caps thành Ctrl+Alt+T trên bàn phím Monka 3075 Pro V2](docs/screenshots/keymap.png) | ![Cài đặt khóa Fn và vùng thử hàng phím F1 đến F12](docs/screenshots/settings.png) |
| Gán Caps thành Ctrl+Alt+T để mở terminal trên KDE. | Chọn Hold Fn hoặc Toggle Fn và thử F1–F12. |

> [!WARNING]
> **Apply layer** thay toàn bộ lớp Base hoặc Fn đang chọn. Trình chỉnh sửa bắt đầu từ mặc định và không đọc được các gán phím cũ.

**Export profile** lưu hai lớp đang chỉnh và màu từng phím vào JSON. Tệp này không chứa ảnh màn hình hay các gán phím tạo ngoài Studio.

### Sửa lỗi F1 chỉnh độ sáng trên Ubuntu

Mở **Settings → Function row**. Khi bàn phím dùng `hid_apple`, chọn **F1–F12 first** rồi **Apply Linux priority**. Thay đổi này áp dụng cho mọi bàn phím dùng cùng driver đến khi khởi động lại hoặc nạp lại driver. Xem thêm [chi tiết về Fn](source/README.md#settings-and-fn-lock).

### Pet pixel cho Claude Code, Codex và script

Mochi, Pip, Byte, Bean, Boo, Yuki, Boba, Ember, Miso, Hehe, Chips và Scarlet đều có bảy trạng thái: chờ, làm việc, hỏi, hoàn thành, nghỉ, ngủ và báo lỗi. Chọn một bé trong **Screen**, nhập tên nguồn và lời nhắn, sau đó dùng **Copy event JSON** để lấy dữ liệu cho script.

![Bộ sưu tập 12 pet pixel với 7 trạng thái mỗi bé cho màn hình bàn phím](Pet-Gallery.gif)

Thử tạo thông báo mà không truy cập USB. Trên Windows dùng `python` thay cho `python3`.

```sh
python3 MK3075.pyz --pet Mochi --state done --title CODEX --text "BUILD PASSED" --dry-run
```

Bỏ `--dry-run` khi muốn ghi lên màn hình. Các lệnh tự động bỏ qua nội dung trùng trong 5 phút và giãn cách lần gửi 15 giây. Xem [hướng dẫn cho agent](source/AUTOMATION.md) để tạo hook khi cần duyệt thao tác hoặc khi agent trả lời xong, đặt lời nhắc nghỉ và dùng `--restore`. Studio không tự cài hook.

### Phát triển

Chạy từ thư mục gốc của repo. Sau khi sửa mã nguồn, chạy kiểm thử rồi đóng gói lại `MK3075.pyz`.

```sh
python3 -B source
python3 -B -m unittest discover -s source/tests -v
python3 -B tools/package.py
```

- `source/` chứa giao diện, mã giao tiếp USB, CLI, tài liệu trong ứng dụng và kiểm thử.
- `source/build.py` tạo riêng `MK3075.pyz`. `tools/package.py` tạo thêm `MK3075-Studio.zip` kèm mã nguồn, README và ảnh.
- `tools/screenshots.py` chụp lại `docs/screenshots/`. Cài Playwright bằng `python3 -m pip install playwright` và `python3 -m playwright install chromium`. Trên máy có Edge, chạy `python tools/screenshots.py msedge`.
- `tools/gallery.py` tạo lại `Pet-Gallery.gif` và cần Pillow.

### Giấy phép

Phát hành theo [giấy phép MIT](LICENSE). MK3075 Studio là dự án không chính thức, không liên kết với Monka. Giao diện dùng phông [Saira](https://github.com/Omnibus-Type/Saira) theo giấy phép [SIL Open Font License](source/OFL.txt).
