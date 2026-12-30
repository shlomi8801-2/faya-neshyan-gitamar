from playwright.async_api import WebSocket
import base64
import json

def parse_ig_ws_payload(payload: bytes) -> list[dict]:
  if not isinstance(payload, bytes) or len(payload) <= 10:
    return []

  #skip the protocol buffer info before the message then its like an json of request_id and payload so { will be the first character for that
  start = payload.find(b"{")
  if start == -1:
    return []
  
  decoder = json.JSONDecoder()
  try:
    outer, _ = decoder.raw_decode(payload[start:].decode("utf-8", errors="ignore")) #grabs the valid json from the package after the start
  except json.JSONDecodeError:
    return []

  b64_payload = outer.get("payload") # instagram decodes the payload in base64
  try:
    decoded_bytes = base64.b64decode(b64_payload)
  except Exception:
    return []

  #the package can start with [ as list of objects or just one object with { because the decoded base64 also has starting buffer
  arr_idx = decoded_bytes.find(b"[")
  obj_idx = decoded_bytes.find(b"{")
  #check if one of them is found if both pick the minimum between them else one of them else(none is found) exit
  first_idx = -1 if arr_idx == obj_idx == -1 else (min(arr_idx,obj_idx) if arr_idx!=-1 and obj_idx!= -1 else (obj_idx if obj_idx !=-1 else arr_idx))
  if first_idx==-1:
    return []
  try:
    payload_decoded, _ = decoder.raw_decode(decoded_bytes[first_idx :].decode("utf-8", errors="ignore"))
  except json.JSONDecodeError:
    return []
  #if the data is a list of packages pick the first
  data_root = payload_decoded[0] if isinstance(payload_decoded, list) and payload_decoded else payload_decoded
  if not isinstance(data_root, dict):
    return []
  
  deltas = data_root.get("data", {}).get("slide_delta_processor", [])# the data_root is usually json with {data: {slide_delta_processor: ...}}
  return deltas
async def handle_payload(payload:dict):
  if len(payload) < 5:
    #might be empty
    return
  basedata = parse_ig_ws_payload(payload)
  if (len(basedata)<1):
    return
  basedata = basedata[0] # from list with dict to just dict
  if (basedata.get("__typename","") == "SlideUQPPNewMessage"):
    try:
      print(f"new message:\n  sender: {basedata["message"]["sender"]["name"]}\n content:{json.dumps(basedata["message"]["content"],indent=2)}")
    except Exception as e:
      print(f"error parsing new message: {e}")
async def handle_websocket(ws: WebSocket):
  #gateway.instagram.com/ws/lightspeed messages
  #'wss://gateway.instagram.com/ws/rpsignaling', 'wss://edge-chat.instagram.com/chat', 'wss://gateway.instagram.com/ws/realtime', 'wss://gateway.instagram.com/ws/streamcontroller', 'wss://gateway.instagram.com/ws/lightspeed'}
  if "gateway.instagram.com/ws/lightspeed" not in ws.url:
    return
  ws.on("framereceived",lambda payload: handle_payload(payload=payload))