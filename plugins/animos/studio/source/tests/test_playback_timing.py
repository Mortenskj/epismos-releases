"""Run against the rebuilt, offline Studio with Python Playwright and Chromium."""

import json
import os
from math import isclose
from pathlib import Path

from playwright.sync_api import sync_playwright


STUDIO = Path(__file__).resolve().parents[2] / "aniMOS-Studio-Live-v0.1.html"
LEGACY_PROJECT = Path(__file__).with_name("legacy-three-seconds.json")
# Application input events call performance.now() and animation frames receive a
# timestamp. Drive both from the same clock, including between rendered frames.
CLOCK = """
(() => {
    let time = 0;
    let nextId = 0;
    const callbacks = new Map();
    Object.defineProperty(performance, 'now', { value: () => time });
    window.requestAnimationFrame = callback => {
        callbacks.set(++nextId, callback);
        return nextId;
    };
    window.cancelAnimationFrame = id => callbacks.delete(id);
    window.advanceFrame = milliseconds => {
        time += milliseconds;
        const pending = Array.from(callbacks.values());
        callbacks.clear();
        pending.forEach(callback => callback(time));
    };
})();
"""


def check_playback(browser, frames_per_second):
    page = browser.new_page(reduced_motion="no-preference")
    try:
        page.add_init_script(CLOCK)
        page.goto(STUDIO.as_uri())
        page.wait_for_function("window.__aniMOS_STUDIO_READY === true", polling=20)
        page.locator("#importFile").set_input_files(LEGACY_PROJECT)
        page.wait_for_function(
            "document.querySelector('#sceneMessage').textContent === 'Projekt indlæst.'",
            polling=20,
        )
        state = page.evaluate("__aniMOS_STUDIO.getState()")
        assert state == json.loads(LEGACY_PROJECT.read_text(encoding="utf-8"))
        assert page.locator("#durationSeconds").input_value() == "3"
        page.evaluate("document.querySelector('#restartBtn').click()")
        # The final frame should be the first one on which the scene is complete.
        page.evaluate(
            """hz => {
                for (let frame = 1; frame < 3 * hz; frame++) advanceFrame(1000 / hz);
            }""",
            frames_per_second,
        )
        assert page.evaluate("__aniMOS_STUDIO_EVIDENCE.playing")
        page.evaluate("hz => advanceFrame(1000 / hz)", frames_per_second)
        assert not page.evaluate("__aniMOS_STUDIO_EVIDENCE.playing")
        assert page.locator("#timeLabel").text_content() == "3.00 / 3.00 s"

        duration = page.locator("#durationSeconds")
        duration.fill("4.25")
        duration.press("Tab")
        assert isclose(page.evaluate("__aniMOS_STUDIO.getState().parameters.speed"), 0.8)
        duration.fill("0")
        duration.press("Tab")
        assert duration.input_value() == "4.25"
    finally:
        page.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("ANIMOS_BROWSER_EXECUTABLE"),
            args=["--enable-unsafe-swiftshader"],
        )
        try:
            for rate in (10, 60):
                check_playback(browser, rate)
                print(f"PASS: legacy three-second scene completed on frame {3 * rate} at {rate} Hz")
        finally:
            browser.close()
