# innoMOS 0.6.0

innoMOS takes a problem to unconventional solution ideas, turns them into concrete mechanisms, checks what already exists and names the cheapest test that could rule each one out.

The skill's own text is in Danish. Its added value over a plain request has not been measured, and it does not judge whether an idea is new enough to patent.

Ask for a number of loops and it works in rounds with saved checkpoints. The small script that keeps count needs Python 3; without it the same steps run in the chat.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install innomos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add innomos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `innomos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./innomos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
