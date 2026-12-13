"""Screenshots for the category-lead / contact-box handoff."""
import asyncio, sys, os
from playwright.async_api import async_playwright

BASE = os.environ.get("BASE") or "http://127.0.0.1:8811"
OUT = os.path.abspath("handoffs_shot")
PAGES = sys.argv[1].split(",") if len(sys.argv) > 1 else [
    "frameworks/ko.html", "books.html", "papers/", "essays/", "contact.html",
]

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        for w, tag in ((390, "m"), (1280, "pc")):
            ctx = await b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2)
            pg = await ctx.new_page()
            for path in PAGES:
                name = path.strip("/").replace("/", "-") or "root"
                url = f"{BASE}/{path}"
                await pg.goto(url, wait_until="networkidle")
                await pg.wait_for_timeout(400)
                full = f"{OUT}/{tag}-{name}.png"
                await pg.screenshot(path=full, full_page=True)
                head = f"{OUT}/{tag}-{name}-top.png"
                await pg.screenshot(path=head)
                print(full)
                print(head)
            await ctx.close()
        await b.close()

asyncio.run(main())
