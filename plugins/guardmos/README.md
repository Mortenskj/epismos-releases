# guardMOS 0.1.2

guardMOS is a defensive AI-security plugin. It turns services, threats and requirements into owned, testable defences with evidence.

It does not guarantee prevention, certify compliance or replace accountable security and legal roles, and it does not help with attacks.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install guardmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add guardmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `guardmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./guardmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
