# XFCE Pomodoro 🍅

[![Download](https://img.shields.io/github/v/release/JithinAji/xfce-pomodoro-app?label=Download%20.deb&logo=debian&color=red)](https://github.com/JithinAji/xfce-pomodoro-app/releases/latest)


A minimalist **Pomodoro timer** for the **XFCE desktop menubar**, built in **Python 3 + GTK3 + AppIndicator**.  
It’s fast, lightweight, and designed to help you focus — not stare at yet another productivity app.

---

## ✨ Features

- 🍅 **Work / Break cycles** with auto-switching  
- ⏸️ **Pause / Resume / Reset** directly from the menubar  
- 🔔 **Desktop notifications** for session transitions  
- 📊 **Daily stats tracking** (stored in `~/.local/share/xfce_pomodoro/`)  
- ⚙️ **Settings window** to customize work/break durations  
- 💾 **Persists settings and stats** between sessions  
- 🧠 **No Electron. No bloat. Just focus.**

---

## 🧰 Requirements

These are usually preinstalled on XFCE, but if not:

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 gir1.2-appindicator3-0.1 gir1.2-notify-0.7
```

## Installation

```
wget -qO xfce-pomodoro.deb https://github.com/JithinAji/xfce-pomodoro-app/releases/download/v1.0.0/xfce-pomodoro_1.0-1_all.deb && sudo apt install ./xfce-pomodoro.deb
```

## Uninstall

```
sudo apt remove xfce-pomodoro
```

## Run from source

```
git clone https://github.com/<yourusername>/xfce-pomodoro.git
cd xfce-pomodoro
chmod +x xfce_pomodoro.py
./xfce_pomodoro.py
```

## Building the .deb Package

```
sudo apt install build-essential debhelper dh-python python3-gi
dpkg-buildpackage -us -uc
sudo apt install ./../xfce-pomodoro_1.0-1_all.deb
```

MIT License

Copyright (c) 2025 Aji

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the “Software”), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
