# episMOS 0.6.6

episMOS turns a request into a clear prompt, runs bounded UBMA audits of a plan or text, and points to the MOS plugin that fits a task.

The bundled `ubmaMOS.pdf` and `ubmaMOS.full.txt` are © Morten Oxholm Skjærbæk, all rights reserved, and are included unmodified. The MIT license covers the other files.

The optional format checks need Python 3, and the plugin guide works best with Node.js.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install epismos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add epismos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `epismos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./epismos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
