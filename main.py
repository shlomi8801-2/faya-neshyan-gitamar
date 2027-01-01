#host a scrolling website for media
import instagram_service
from tiktok_service.main import _run_all as main_tiktok_bot
import asyncio
from api import *


async def start_bots():
    await asyncio.gather(
        main_tiktok_bot(),
        instagram_service.main_instagram_bot(),
    )
   
if __name__=="__main__":
    asyncio.run(start_bots())

