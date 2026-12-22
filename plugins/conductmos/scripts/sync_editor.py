"""Refresh the standalone editor after changing a shared runtime asset."""
import json
from pathlib import Path
import re

RUNTIME = Path(__file__).resolve().parents[1] / "skills" / "conductmos" / "runtime"


def script_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def replace_once(source, pattern, value):
    result, count = re.subn(pattern, lambda match: match[1] + value + match[2], source, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one editor asset binding, found {count}: {pattern}")
    return result


def main():
    template = (RUNTIME / "player.template.html").read_bytes().decode("utf-8")
    if template.count("__PROJECT_DATA__") != 1:
        raise ValueError("Player must have exactly one project placeholder")
    editor = RUNTIME / "conductMOS.html"
    source = editor.read_text(encoding="utf-8")
    example = json.loads((RUNTIME / "Example.conductmos.json").read_text(encoding="utf-8"))
    for name, value in (("player-source", template), ("example-project", example)):
        pattern = rf'(<script type="application/json" id="{name}">).*?(</script>)'
        source = replace_once(source, pattern, script_json(value))
    catalog = json.loads((RUNTIME / "motion-presets.json").read_text(encoding="utf-8"))
    source = replace_once(source, r"(\nconst motionCatalog=)[^\n]+(;\n)", script_json(catalog))
    newline = "\r\n" if b"\r\n" in editor.read_bytes() else "\n"
    editor.write_text(source, encoding="utf-8", newline=newline)


if __name__ == "__main__":
    main()
