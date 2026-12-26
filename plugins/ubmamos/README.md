# ubmaMOS 0.1.2

ubmaMOS runs bounded audits of a plan, text or result in three sizes: 2-Line, Minimal and Full.

The two bundled ubmaMOS documents, `ubmaMOS.pdf` and `ubmaMOS.full.txt`, are © Morten Oxholm Skjærbæk, all rights reserved, and are included unmodified. The MIT license covers the other files.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install ubmamos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add ubmamos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `ubmamos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./ubmamos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
