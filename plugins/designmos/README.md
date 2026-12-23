# designMOS 0.6.4

designMOS plans rooms and kitchens, protects a design you have already chosen, and improves a website one tested step at a time.

It does not check building codes, prices or structure, and a drawing it makes is not proof that something fits. The small script that checks measured boxes for overlap needs Python 3; the rest is text.

Five of its procedures adapt ideas from *50 Claude Use Cases for Architects* by June Chow and Tianyu Xu (June 2026). The book's skills and case texts are not part of this package.

The example prompts are in Danish.

## Claude Code

```sh
claude plugin marketplace add Mortenskj/epismos-releases
claude plugin install designmos@epismos-releases
```

## Codex

```sh
codex plugin marketplace add Mortenskj/epismos-releases
codex plugin add designmos@epismos-releases
```

## From the release ZIP

Extract the ZIP. The folder `designmos/` is the plugin. To try it in Claude Code for one session:

```sh
claude --plugin-dir ./designmos
```

The package also holds a `gemini-extension.json`. Use with Gemini CLI has not been tested.

[MIT license](LICENSE)
