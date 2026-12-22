# Activation testing — normal ChatGPT first

OpenAI's current skill model first exposes skill metadata (name/description) and loads the full instructions when the request matches or the user invokes the skill directly. `agents/openai.yaml` can explicitly allow implicit invocation for CHAT/CODEX. These are routing mechanisms, not a guarantee that every model/surface will select the skill for every paraphrase.

## Test layers

1. **Direct control:** invoke loopMOS explicitly and issue a canonical directive. This tests installed access + loaded workflow, not implicit routing.
2. **Implicit positive:** in a fresh normal ChatGPT chat, do not mention the plugin name; use a prompt from `tests/routing_eval.json` labelled `positive`.
3. **Negative:** use quoted examples, source-code discussion, ordinary descriptive mentions, and requests with no iterative intent. loopMOS should not hijack them.
4. **Ambiguous:** use competing counts/scopes. Correct behavior is scope resolution, not silent selection or multiplication.
5. **Execution quality:** activation alone is not success. Check that N semantic loops were actually closed and that loop 2+ used prior feedback.

Record activation and execution separately. A package-level parser test is not a native ChatGPT routing test. Re-run fresh-chat tests after materially changing the skill description or activation metadata.

Current primary references (re-check when platform behavior changes):
- https://developers.openai.com/plugins/concepts/skills
- https://developers.openai.com/plugins/build/skills
- https://developers.openai.com/plugins/deploy/submission-errors
- https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
