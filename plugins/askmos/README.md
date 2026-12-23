# askMOS 1.0.0

askMOS works out what you mean with as few clicks and words as possible, and then does the task. It includes guided templates for a photo prompt, a video prompt, a prompt and a meeting.

The skill and its templates are in Danish. It is written for chats that can show clickable forms, such as ChatGPT. Where the app cannot show one, it is told to say so.

This is a small edition: the askMOS web library is private and is not part of it.

The bundled `ubmaMOS.full.txt` is © Morten Oxholm Skjærbæk, all rights reserved, and is included unmodified. The MIT license covers the other files.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install askmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add askmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `askmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./askmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
