import asyncio
from playwright.async_api import async_playwright
from dotenv import dotenv_values
from .instagram_websocket import handle_websocket
# from threading import Event


config = dotenv_values(".env")
COOKIES = [
    # {"name": "csrftoken", "value": config["INSTAGRAM_CSRFTOKEN"], "domain": "www.instagram.com", "path": "/"},
    {"name": "sessionid", "value": config["INSTAGRAM_SESSIONID"], "domain": ".instagram.com", "path": "/"},
]

async def main_instagram_bot():
    async with async_playwright() as p:
        print("[INFO] starting to load page")
        browser = await p.chromium.launch(headless=True) # Use headless=False first to verify login
        context = await browser.new_context()
        await context.add_cookies(COOKIES)

        page = await context.new_page()
        page.on("websocket", handle_websocket)
        try:
            await page.goto(f"https://www.instagram.com/direct/t/{config["INSTAGRAM_USERID"]}")
        except Exception as e:
            print("[INFO] error during loading user chat fallback to https://www.instagram.com/direct")
            await page.goto(f"https://www.instagram.com/direct")
        try:
            ALLOW_NOTIFICATIONS_SELECTOR = "button._a9--"
            await page.wait_for_selector(ALLOW_NOTIFICATIONS_SELECTOR)
        except:
            #sometimes the popup wont show
            pass
        btns = await page.query_selector_all(ALLOW_NOTIFICATIONS_SELECTOR)
        if btns:
            await btns[0].click()
        print("[INFO] page loaded!")
        await asyncio.Event().wait()


if __name__== "__main__":
    asyncio.run(main_instagram_bot())
    