# prismMOS 0.4.1

prismMOS weighs a plan or a claim against evidence, looks for the strongest objection, and says what to do next. It can also check a skill package, write a prompt, or pick up agreed work.

Much of its text is in Danish. The prismMOS desktop app is a separate, closed product and is not part of this package.

The bundled `ubmaMOS.pdf` and `ubmaMOS.full.txt` are © Morten Oxholm Skjærbæk, all rights reserved, and are included unmodified. The MIT license covers the other files.

The built-in self-test needs Python 3.10 or later with PyYAML and markdown-it-py.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install prismmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add prismmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `prismmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./prismmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
