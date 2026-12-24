# innoMOS 0.7.0

innoMOS plays first. Give it a problem and it dreams up seven silly, childish ideas with no criticism attached. Give it nothing and it draws three to five random things and asks what they could become together.

Pick an idea you like and it can then make it real: a concrete mechanism, what already exists, and the cheapest test that could rule it out. Ask for a number of loops and that part works in rounds with saved checkpoints.

The skill's own text is in Danish; it answers in your language. The random draw and the loop counter need Python 3. Its added value over a plain request has not been measured, and it does not judge whether an idea is new.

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
