from playwright.sync_api import sync_playwright

p = sync_playwright().start()
b = p.chromium.launch(headless=True)
pg = b.new_page()
pg.goto("https://www.google.com/maps", timeout=60000)
pg.wait_for_timeout(3000)
for s in ['form[action*="consent"] button']:
    el = pg.query_selector(s)
    if el and el.is_visible():
        el.click()
pg.wait_for_timeout(8000)
pg.query_selector('input[role="combobox"]').fill("hotel near rome")
pg.keyboard.press("Enter")
pg.wait_for_timeout(8000)
arts = pg.query_selector_all('div[role="article"]')
print("ARTICLES:", len(arts))
art = arts[0]
# Dump the text of the first few child divs to understand structure
for i, d in enumerate(art.query_selector_all("div")[:25]):
    txt = (d.inner_text() or "").strip().replace("\n", " | ")
    if txt:
        print(f"[{i}] {txt[:120]}")
b.close()
p.stop()
