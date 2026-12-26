# picMOS 0.4.1

picMOS helps you create, edit and review images with concise art direction, and keeps the details you have locked.

It uses the image tool your host already has. Claude Code has none of its own, so there picMOS writes the brief and reviews images, but cannot make them. The optional helper scripts need Python 3, and Pillow for the image checks.

Two skills named in the instructions, `codex-image` and `api-image`, are not part of this package.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install picmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add picmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `picmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./picmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
