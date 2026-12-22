# bookMOS 0.2.3

bookMOS guides a complete book: audience, story, manuscript and dummy, character and world references, illustrations, layout, repair and checked delivery.

In Codex the package lists Google Drive as a required app. bookMOS uses it only when you ask to save or resume a book.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install bookmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add bookmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `bookmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./bookmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
