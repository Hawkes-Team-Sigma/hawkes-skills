"""Run student actions in the open walk window (CDP 9333), then save a picture.
python w_do.py <tab 0|1> <shot name> <action> [arg] [<action> [arg] ...]
actions: click_text <t>, click_text_last <t>, click_xy <x,y>, dbl_xy <x,y>, type <s>, key <k>, wait <ms>, text (print page text)"""
import sys, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path.cwd()   # run from the run folder; pictures go to ./window_shots
tab, name = int(sys.argv[1]), sys.argv[2]
ops = sys.argv[3:]
(HERE / "window_shots").mkdir(exist_ok=True)
NOARG = {"text"}
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    pg = b.contexts[0].pages[tab]
    pg.bring_to_front()
    i = 0
    while i < len(ops):
        act = ops[i]; arg = None
        if act not in NOARG:
            arg = ops[i + 1]; i += 1
        i += 1
        if act == "click_text":
            pg.get_by_text(arg, exact=True).first.click()
        elif act == "click_text_last":
            pg.get_by_text(arg, exact=True).last.click()
        elif act == "click_xy":
            x, y = map(float, arg.split(",")); pg.mouse.click(x, y)
        elif act == "hover_xy":
            x, y = map(float, arg.split(",")); pg.mouse.move(x, y)
        elif act == "dbl_xy":
            x, y = map(float, arg.split(",")); pg.mouse.dblclick(x, y)
        elif act == "type":
            pg.keyboard.type(arg, delay=40)
        elif act == "key":
            pg.keyboard.press(arg)
        elif act == "wait":
            pg.wait_for_timeout(int(arg))
        elif act == "text":
            print(pg.locator("body").inner_text()[:4000])
        pg.wait_for_timeout(700)
    pg.wait_for_timeout(1200)
    pg.screenshot(path=str(HERE / "window_shots" / f"{name}.png"))
    print("shot", name, pg.url[:80])
