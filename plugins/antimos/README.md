# antiMOS 0.1.4

An editorial ghostwriter for distinctive writing, images and websites.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install antimos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add antimos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `antimos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./antimos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
