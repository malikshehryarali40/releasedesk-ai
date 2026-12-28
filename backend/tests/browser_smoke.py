"""Local end-to-end browser smoke test; requires playwright and chromium."""
import os, subprocess, sys, time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
env={**os.environ,"ENABLE_GEMINI":"false","ADMIN_KEY":""}
ps=[subprocess.Popen([sys.executable,"-m","uvicorn","main:app","--port","8000"],cwd=root/"backend",env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL),
    subprocess.Popen([sys.executable,"-m","http.server","5500","--bind","127.0.0.1"],cwd=root/"frontend",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)]
try:
    for url in ["http://127.0.0.1:8000/health","http://127.0.0.1:5500"]:
        for i in range(60):
            try:
                with urlopen(url,timeout=1) as r: assert r.status==200
                break
            except Exception: time.sleep(.1)
        else: raise RuntimeError("Server not ready: "+url)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
        for label,width,height in [("desktop",1440,1060),("mobile",390,844)]:
            page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1)
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto("http://127.0.0.1:5500")
            page.get_by_text("Backend connected",exact=True).wait_for()
            page.get_by_role("button",name="When should we roll back a release?").click()
            page.get_by_role("button",name="Ask policy assistant →").click()
            page.locator("#answer").get_by_text("Roll back if the HTTP 5xx error rate exceeds 2%",exact=False).wait_for()
            assert page.locator("#sources").get_by_text("1. Rollback conditions",exact=True).count()==1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors,errors
            page.screenshot(path=str(root/"evidence"/f"frontend_{label}.png"),full_page=True)
            page.locator("#question").fill("What is the weather in Lahore?")
            page.get_by_role("button",name="Ask policy assistant →").click()
            page.get_by_text("Insufficient evidence",exact=True).wait_for()
            assert "don't know" in page.locator("#answer").inner_text()
            page.close()
        browser.close()
    print("Desktop and mobile: backend connected; actual POST /ask; evidence; abstention; no horizontal overflow or JS errors.")
finally:
    for proc in ps:
        proc.terminate();proc.wait(timeout=5)
