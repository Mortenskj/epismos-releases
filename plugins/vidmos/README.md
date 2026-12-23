# vidMOS 0.3.1

vidMOS directs a video from the brief to the finished cut: story, shot cards, editing of your own footage, review of takes and delivery.

Editing runs on your own computer and needs Python 3 and FFmpeg. Text needs Pillow, the scene compositor also needs OpenCV and NumPy, and the animated camera needs Playwright with Chromium. Without them you get the plan, the shot cards and the edit instructions. The compositor uses masks you help draw; it is a pilot, not automatic rotoscoping.

The bundled `ubma-full.txt` is © Morten Oxholm Skjærbæk, all rights reserved, and is included unmodified. The MIT license covers the other files.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install vidmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add vidmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `vidmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./vidmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
