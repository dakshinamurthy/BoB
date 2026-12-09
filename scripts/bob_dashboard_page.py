"""The dashboard's page file: its shell and styles, its "generated at" stamp, and writing it once or on a timer."""
import os
import time
from datetime import datetime

PAGE_SHELL = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>BoB project dashboard</title><style>
:root{--bg:#F7F8F5;--card:#fff;--text:#202923;--muted:#526158;--line:#d7e0d8;--band:#DAEADF;--ok:#cfe6d8;--wip:#fff0c2;--bad:#fde8e8;--leak:#f8d0c8}
@media (prefers-color-scheme:dark){:root{--bg:#0B0D10;--card:#171A20;--text:#F4F6FA;--muted:#B2BAC8;--line:#373737;--band:#1f3a2e;--ok:#24513d;--wip:#5a4a14;--bad:#4d1f1f;--leak:#6b2a20}}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 Inter,"Source Sans 3",system-ui,sans-serif}main{max-width:76rem;margin:0 auto;padding:1.5rem 1rem}
h1{background:var(--band);margin:-1.5rem -1rem 1rem;padding:1rem}h2{margin-top:2rem}h3{font-size:1rem;margin:1.25rem 0 .4rem}
.strip{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:.75rem}
.tile{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.75rem 1rem;display:flex;flex-direction:column}.tile b{font-size:1.4rem}.tile span{color:var(--muted);font-size:.85rem}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:.9rem}th,td{border:1px solid var(--line);padding:.4rem .5rem;text-align:left;vertical-align:top}th{background:var(--band)}
.bar{display:flex;min-width:16rem;gap:2px}.wave{display:flex;flex-wrap:wrap;align-items:center;gap:3px;margin-top:4px;font-size:.8rem}.seg{font-size:.7rem;padding:.15rem .25rem;border-radius:4px;overflow:hidden;white-space:nowrap}
.ok{background:var(--ok)}.wip{background:var(--wip)}.bad{background:var(--bad)}.leak{background:var(--leak);font-weight:600}.muted{color:var(--muted)}.seg.muted{background:var(--line)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.75rem 1rem;margin:.5rem 0}.card summary{font-weight:650;cursor:pointer}
.groups{display:grid;grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));gap:1rem;margin-top:.5rem}.group h4{margin:0 0 .25rem;font-size:.85rem;color:var(--muted)}
dl{margin:0}dl div{display:flex;justify-content:space-between;gap:.75rem;padding:.2rem .35rem;border-bottom:1px solid var(--line);font-size:.88rem;border-radius:4px}dt{color:var(--muted)}dd{margin:0;text-align:right}.leak dt{color:inherit}
@media (max-width:48rem){table{display:block;overflow-x:auto}}
</style></head><body><main><h1>BoB project dashboard</h1>"""


def page_head(watch_seconds):
    """The page's opening HTML with the time it was generated; with a watch interval the page reloads itself."""
    stamp = f"Generated {datetime.now().astimezone():%Y-%m-%d %H:%M:%S %Z}"
    if not watch_seconds:
        return PAGE_SHELL + f'<p class="muted">{stamp}. Run the script again to refresh.</p>'
    reload_script = f"<script>setTimeout(() => location.reload(), {int(watch_seconds * 1000)})</script>"
    return PAGE_SHELL + f'<p class="muted">{stamp}. Refreshes every {watch_seconds:g} seconds while the script runs.</p>{reload_script}'


def write_page(path, page):
    # Written beside the target and swapped in, so a browser reloading mid-write never gets half a page.
    partial = path + ".partial"
    with open(partial, "w") as f:
        f.write(page)
    os.replace(partial, path)


def write_on_timer(path, build, watch_seconds):
    """Write the page now; with a watch interval, rewrite it every interval until Ctrl-C. `build` returns (page, note)."""
    try:
        while True:
            page, note = build()
            write_page(path, page)
            print(f"wrote {path}: {note}", flush=True)
            if not watch_seconds:
                return
            time.sleep(watch_seconds)
    except KeyboardInterrupt:
        print("stopped watching")
