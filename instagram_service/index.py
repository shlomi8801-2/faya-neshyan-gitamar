import asyncio
from playwright.async_api import async_playwright
from dotenv import dotenv_values
from instagram_packet import handle_websocket
# from threading import Event


config = dotenv_values(".env")
COOKIES = [
    # {"name": "csrftoken", "value": config["INSTAGRAM_CSRFTOKEN"], "domain": "www.instagram.com", "path": "/"},
    {"name": "sessionid", "value": config["INSTAGRAM_SESSIONID"], "domain": ".instagram.com", "path": "/"},
]

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False) # Use headless=False first to verify login
        context = await browser.new_context()
        await context.add_cookies(COOKIES)

        page = await context.new_page()
        page.on("websocket", handle_websocket)
        await page.goto(f"https://www.instagram.com/direct/t/{config["INSTAGRAM_USERID"]}")
        # await page.wait_for_event("websocket")
        ALLOW_NOTIFICATIONS_SELECTOR = "button._a9--"
        await page.wait_for_selector(ALLOW_NOTIFICATIONS_SELECTOR)
        btns = await page.query_selector_all(ALLOW_NOTIFICATIONS_SELECTOR)
        if btns:
            await btns[0].click()

        await asyncio.Event().wait()


if __name__== "__main__":
    asyncio.run(main())
    