# Bleach - Bankai Voice Reveal

Say a Bankai's name out loud and watch it activate: particles converge
to the center of the screen, flash, and burst outward to reveal the
Bankai and its wielder.

- **Top-left** — description of the active Bankai and its user
- **Center** — the Bankai visual (particle-explosion reveal)
- **Bottom-right** — full Bankai roster, shown as "Japanese - English",
  with the active one highlighted
- **Bottom status bar** — shows the last thing the app heard, for debugging

This is 100% voice-controlled, no camera involved.

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

`PyAudio` is the one that sometimes needs extra system libraries:

- **Windows**: `pip install pyaudio` usually works directly. If not:
  `pip install pipwin && pipwin install pyaudio`
- **macOS**: `brew install portaudio` first, then `pip install pyaudio`
- **Linux (Debian/Ubuntu)**: `sudo apt install portaudio19-dev python3-pyaudio`
  first, then `pip install pyaudio`

## 2. Run it

```bash
python main.py
```

You need an internet connection — voice recognition uses Google's free
speech API through the `SpeechRecognition` library.

## 3. Say a Bankai's name

Just speak clearly toward your mic. You can say either the **Japanese
name** or its **English translation** — English tends to be recognized
far more reliably by Google's speech API than romanized Japanese, so
if the Japanese name isn't triggering, try the English one instead.
Recognition is fuzzy on purpose (mishearing "tensor" for "tensa" still
works), and you only need a couple of the name's key words, not the
whole phrase, to trigger it.

| Bankai (Japanese)                      | English translation                                                   | User               |
|-----------------------------------------|--------------------------------------------------------------------------|--------------------|
| Tensa Zangetsu                          | Heaven Chain Slaying Moon                                              | Ichigo Kurosaki     |
| Senbonzakura Kageyoshi                  | Vibrant Scape of a Thousand Cherry Blossoms                            | Byakuya Kuchiki     |
| Daiguren Hyorinmaru                     | Grand Crimson Lotus Ice Ring                                           | Toshiro Hitsugaya   |
| Kamishini no Yari                       | God-Killing Spear                                                      | Gin Ichimaru        |
| Sou Zabimaru                            | Twin Kings Snake Tail                                                  | Renji Abarai        |
| Hakka no Togame                         | White Haze Punishment                                                  | Rukia Kuchiki       |
| Katen Kyokotsu: Karamatsu Shinju        | Bones of Heavenly Blooming Madness: Withered Pine Lovers' Suicide      | Shunsui Kyoraku     |
| Kannonbiraki Benihime Aratame           | Goddess of Mercy's Inquisition of the Crimson Princess                 | Kisuke Urahara      |

For example, saying "grand crimson lotus ring" or "god killing spear"
works just as well as saying the Japanese name. A single generic
English word (like just "moon" or "white") won't trigger anything on
its own — at least two distinctive words from the translation are
required, to avoid false positives from ordinary conversation.

Say **"reset"**, **"go back"**, or **"idle"** at any time to return to
the listening screen.

## Controls

- `ESC` — quit
- `F` — toggle fullscreen

## Adding your own artwork

Right now each Bankai is drawn procedurally (stylized shapes/colors
based on its description) so the app works out of the box with zero
assets. To upgrade any Bankai with real artwork, drop an image into:

```
assets/images/<exact_filename_from_bankai_data.py>
```

For example, `assets/images/tensa_zangetsu.png`. The exact filenames
expected for each Bankai are listed in `bankai_data.py` under the
`"image_file"` key. As soon as a matching file exists, the app uses it
automatically instead of the procedural drawing — no code changes
needed.

## Project structure

```
bleach_bankai_app/
├── main.py              # pygame app: state machine + all screen drawing
├── bankai_data.py         # names (JP/EN), users, descriptions, colors, voice keywords
├── voice_listener.py       # background thread: mic -> Google API -> matching
├── particles.py            # converge/flash/burst explosion animation
├── bankai_renderer.py       # procedural + image-based Bankai visuals
├── requirements.txt
└── assets/images/           # drop your own art here (optional)
```

## Extending it

Adding a 9th Bankai is just a matter of appending a new dict to
`BANKAI_LIST` in `bankai_data.py` (name, name_en, user, description,
keywords_jp, keywords_en, colors, a `shape`) and, optionally, writing
a new procedural drawing function in `bankai_renderer.py` for that
shape — or just supplying an image and skipping the drawing function
entirely.
