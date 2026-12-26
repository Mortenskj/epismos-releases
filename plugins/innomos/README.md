# innoMOS 0.8.0

innoMOS plays first. Give it a problem and it dreams up seven silly, childish ideas with no criticism attached. Give it nothing and it draws three to five random things and asks what they could become together.

Pick an idea you like and it can then make it real: a concrete mechanism, what already exists, and the cheapest test that could rule it out. Ask for a number of loops and that part works in rounds with saved checkpoints.

The skill's own text is in Danish; it answers in your language. The play, the random draw and the loop counter use Python 3; without it, play still works but repeats itself more.

In a small blind test on three problems, 0.8.0 repeated the same trick between runs less often than 0.7.0 (20 of 84 ideas against 56 of 84), and its answers were preferred in 21 of 24 comparisons. The writer and the judges were the same AI model, no people took part, and it was not compared with a plain request. innoMOS does not judge whether an idea is new.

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
