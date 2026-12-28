"""Exercise the deployed dashboard with a real browser and API."""
import os
from playwright.sync_api import sync_playwright, expect

URL = os.getenv("AGRITWIN_URL", "http://127.0.0.1:8014/")

def check(browser,width):
    page=browser.new_page(viewport={"width":width,"height":850})
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(URL)
    expect(page.locator("#health")).to_have_text("सेवा चालू",timeout=20000)
    expect(page.locator("#estimate")).not_to_have_text("—",timeout=20000)
    expect(page.locator("#quotes article")).to_have_count(3)
    def ask(question,expected):
        page.fill("#question",question)
        page.click("#ask button")
        expect(page.locator("#answers")).to_contain_text(expected,timeout=15000)
    ask("उपज कितनी है?",page.locator("#estimate").inner_text())
    ask("mandi ka bhav 15 din ka","2017")
    ask("मुनाफ़ा","पहले")
    page.click("#lang")
    expect(page.locator("h1")).to_have_text("Farm dashboard")
    page.select_option("#crop","Wheat")
    page.select_option("#horizon","30")
    expect(page.locator("#quotes")).to_contain_text("2017-07-20")
    expect(page.locator("#estimate")).not_to_have_text("—")
    ask("yield and risk","20%")
    ask("NDVI","Choose coordinates")
    page.locator("summary[data-t=custom]").click()
    page.fill("#history","1000,1200")
    page.fill("#daily","1,20,30\n"*90)
    page.click("#weather button")
    expect(page.locator("#source")).to_contain_text("Estimate from your data")
    for field,value in zip(["area_ha","yield_kg_ha","rain_mm","price_rs_q","cultivation_rs","transport_rs","commission_pct"],[2,1000,500,2000,20000,1000,1]):
        page.fill('[name='+field+']',str(value))
    page.click("#scenario button")
    expect(page.locator("#result")).to_contain_text("18,600")
    ask("profit","18,600")
    page.click("#scenario button")
    expect(page.locator("#answers")).to_be_empty()
    expect(page.locator("#result")).to_contain_text("18,600")
    page.fill('[name=price_rs_q]',"1000")
    expect(page.locator("#answers")).to_be_empty()
    page.click("#scenario button")
    expect(page.locator("#result")).to_contain_text("Loss")
    if width==360:
        page.click("#mapForm button")
        expect(page.locator("#ndvi")).to_be_visible(timeout=120000)
        ask("NDVI",page.locator("#summary").inner_text().split(" · ")[0])
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    print(width,"passed")
    page.close()

if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        for size in (360,1280):
            check(browser,size)
        browser.close()
