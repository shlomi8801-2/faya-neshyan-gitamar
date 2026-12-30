import asyncio
import json
import os
import urllib.request
import uuid
import random
# from ..client import LttkClient
UPLOAD_URL = ""

_SAVE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "downloads")


def _upload(data: bytes, filename: str) -> str:
    boundary = uuid.uuid4().hex
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(UPLOAD_URL, data=body, method="POST", headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Accept":       "application/json",
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())["url"]


def _save(data: bytes, filename: str):
    os.makedirs(_SAVE_DIR, exist_ok=True)
    with open(os.path.join(_SAVE_DIR, os.path.basename(filename)), "wb") as f:
        f.write(data)


async def _fetch(bot, msg):
    """download from given msg(post)"""
    if msg["kind"] == "video":
        return await bot.download_item(msg["video_id"])
    elif msg["kind"] == "photo":
        return await bot.download_item(msg["image_url"])


async def on_message(bot, msg):
    if not (msg["kind"] in ["video","photo"]): 
        return
    #got a post
    await bot.send_reaction(msg=msg, emoji="✍️")
    await asyncio.sleep(random.uniform(1.5, 3.5))
    await bot.send_message(text="starting to download post",msg=msg)
    try:
        result = await _fetch(bot, msg)
        if not result:
            answer = "there is nothing to download in that message"
        else:
            await asyncio.to_thread(_save, *result)
            answer = f"saved: {result[1]}"
    except Exception as e:
        print(f"[download] {type(e).__name__}: {e}")
        answer = "couldn't download it, try again later or not supported"
    finally:
        await bot.remove_reaction(msg=msg, emoji="✍️")
    await bot.send_message(text=answer, msg=msg)
