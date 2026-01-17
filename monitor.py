import asyncio
import aiohttp
import sys
import time
from datetime import datetime

URLS = [
    "https://google.com",
    "https://github.com",
    "https://python.org"
]
INTERVAL = 30
OUTPUT_FILE = "results.csv"

async def check_site(session, url):
    result = {
        "url": url,
        "time": datetime.now().strftime("%H:%M:%S"),
        "ok": False,
        "delay": 0,
        "code": 0,
        "title": ""
    }
    
    try:
        start = time.time()
        async with session.get(url, timeout=5) as response:
            result["delay"] = round((time.time() - start) * 1000, 1)
            result["code"] = response.status
            result["ok"] = response.status < 400
            
            html = await response.text()
            if "<title>" in html:
                start_idx = html.find("<title>") + 7
                end_idx = html.find("</title>")
                result["title"] = html[start_idx:end_idx][:50]
                
    except Exception as e:
        result["title"] = str(e)[:50]
    
    return result

async def monitor():
    print(f"Checking {len(URLS)} sites every {INTERVAL}s")
    
    urls = URLS
    if len(sys.argv) > 1:
        if sys.argv[1].endswith('.txt'):
            with open(sys.argv[1], 'r') as f:
                urls = [line.strip() for line in f if line.strip()]
        else:
            urls = sys.argv[1:]
    
    async with aiohttp.ClientSession() as session:
        while True:
            print(f"\n--- {datetime.now().strftime('%H:%M:%S')} ---")
            
            tasks = [check_site(session, url) for url in urls]
            results = await asyncio.gather(*tasks)
            
            with open(OUTPUT_FILE, 'a') as f:
                for r in results:
                    line = f"{r['time']},{r['url']},{r['ok']},{r['delay']},{r['code']},{r['title']}\n"
                    f.write(line)
                    
                    status = "OK" if r['ok'] else "FAIL"
                    print(f"{status:6} {r['url']:30} {r['delay']:6}ms {r['code']:4} {r['title']}")
            
            await asyncio.sleep(INTERVAL)

if __name__ == "__main__":
    try:
        asyncio.run(monitor())
    except KeyboardInterrupt:
        print("\nStopped")