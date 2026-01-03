import asyncio
import json
import os
import uuid
import aiohttp
from aiohttp import web

# --- 🛠 CONFIGURATION (Original Source) ---
def load_config():
    if os.path.exists("config.json"):
        with open("config.json", "r") as f:
            return json.load(f)
    return {"video_url": "None", "amount_of_boosts": 10}

config = load_config()
TARGET_URL = config.get("video_url")
PORT = int(os.environ.get("PORT", 8080)) # Render automatic port

# --- 🌐 HTTP SERVER FOR RENDER (Original Source) ---
async def handle_health_check(request):
    return web.Response(text="Bot is Alive and Running!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle_health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', PORT)
    await site.start()

# --- ⚡ ZEFAME API ENGINE (Original Source) ---
class ZefameEngine:
    def __init__(self, url, s_type='views'):
        self.url = url
        # 237 for views, 234 for likes
        self.service_id = 237 if s_type == 'views' else 234 
        [span_1](start_span)self.endpoint = "https://zefame-free.com/api_free.php?action=order"[span_1](end_span)
    
    async def request_boost(self):
        try:
            # [span_2](start_span)Extract PostId: split by "/" and take index 4[span_2](end_span)
            pid = self.url.split("/")[4] if "/" in self.url else "" 
            async with aiohttp.ClientSession() as session:
                # [span_3](start_span)Original data structure[span_3](end_span)
                data = {
                    "service": self.service_id, 
                    "link": self.url, 
                    "uuid": str(uuid.uuid4()), 
                    "postId": pid
                }
                async with session.post(self.endpoint, data=data, timeout=15) as r:
                    res = await r.json()
                    if res.get('success'): 
                        return "OK", None
                    if 'timeLeft' in str(res): 
                        return "WAIT", res['data']['timeLeft']
        except: 
            return "ERR", "Connection Timeout"
        return "FAIL", "Unknown"

# --- 🚀 AUTOMATED LOOP (Modified logic from) ---
async def run_auto_boost():
    if not TARGET_URL or TARGET_URL == "None":
        print("❌ Error: No URL found in config.json")
        return

    print(f"🛰️ INITIALIZING SERVER CONNECTION...")
    print(f"🎯 Target URL: {TARGET_URL}")
    
    engine = ZefameEngine(TARGET_URL, 'views')
    done = 0
    total_needed = config.get("amount_of_boosts", 999999)

    while done < total_needed:
        status, data = await engine.request_boost()
        
        if status == "OK":
            done += 1
            print(f"✅ BATCHES COMPLETED: {done}/{total_needed}")
            # Safe Delay Timer
            await asyncio.sleep(5) 
            
        elif status == "WAIT":
            # Smart API Cooldown handling
            print(f"⏳ API LIMIT! WAITING {data} SECONDS...")
            await asyncio.sleep(int(data))
            
        else:
            # Auto-Retry on Failures
            print("⚠️ ERROR DETECTED. RETRYING IN 10 SECONDS...")
            await asyncio.sleep(10)
            
    print("🏆 TASK COMPLETED SUCCESSFULLY!")

# --- 🏁 MAIN ENTRY POINT ---
async def main():
    # Start Render constant alive server and automation loop
    await asyncio.gather(
        start_web_server(),
        run_auto_boost()
    )

if __name__ == "__main__":
    print("💎 Premium Insta-Booster is Online (Auto-Mode)!")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
        