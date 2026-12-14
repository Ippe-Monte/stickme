import asyncio, json
from playwright.async_api import async_playwright
URL="file:///mnt/user-data/outputs/StickMe%20Mockup.html"
async def run(pg, errs, r, tag):
    pass
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        errs=[]; r={}
        pg=await b.new_page(viewport={"width":360,"height":800},device_scale_factor=2)
        pg.on("pageerror",lambda e: errs.append(str(e)))
        pg.on("console",lambda m: errs.append(m.text) if m.type=="error" and "fonts" not in m.text.lower() and "ERR_" not in m.text else None)
        await pg.goto(URL); await pg.wait_for_timeout(300)
        await pg.fill("input[data-k=email]","admin"); await pg.fill("input[data-k=pass]","admin123")
        await pg.click("button[data-act=loginSubmit]"); await pg.wait_for_timeout(200)
        await pg.click("text=เข้าใจแล้ว")
        r["title_version"]=await pg.title()
        r["version_in_page_ok"]=(await pg.locator("text=V.0.05.00").count())>=2
        r["old_version_gone"]=(await pg.content()).count("V.0.04.00")==0
        # + goes to category page
        await pg.click("[data-act=newSticker]"); await pg.wait_for_timeout(150)
        r["page_after_plus"]=await pg.evaluate("S.page")
        r["kind_cards"]=await pg.locator(".kind-card").count()
        r["kind_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        await pg.screenshot(path="/home/claude/qa/v5_kind_360.png")
        # animated path
        await pg.click(".kind-card[data-v=anim]"); await pg.wait_for_timeout(150)
        r["setup_kind"]=await pg.evaluate("S.draft.kind")
        r["motion_chips"]=await pg.locator("button[data-act=motion]").count()
        r["frame_btns"]=await pg.locator("button[data-act=frames]").count()
        await pg.click("button[data-act=motion][data-v=zoom]")
        await pg.click("button[data-act=frames][data-v='5']")
        r["motion_state"]=await pg.evaluate("[S.draft.motion,S.draft.frames]")
        await pg.click("button[data-act=sample]"); await pg.click("button[data-act=count][data-v='4']")
        await pg.wait_for_timeout(100)
        await pg.screenshot(path="/home/claude/qa/v5_setup_anim_360.png")
        r["setup_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        await pg.click("button[data-act=confirmGen]"); await pg.wait_for_timeout(3600)
        r["after_gen_page"]=await pg.evaluate("S.page")
        r["anim_sets"]=await pg.evaluate("S.sets.filter(s=>s.kind==='anim').length")
        r["mv_zoom_cells"]=await pg.locator(".stk.mv.mv-zoom").count()
        r["anim_name_running"]=await pg.evaluate("animationName=getComputedStyle(document.querySelector('.stk.mv .face')).animationName")
        r["result_btn"]=await pg.locator("button[data-act=savePng]").inner_text()
        r["export_btn"]=await pg.locator("button[data-act=exportLine]").inner_text()
        await pg.screenshot(path="/home/claude/qa/v5_result_anim_360.png", full_page=False)
        r["result_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        # static path from + button
        await pg.click("button[data-act=back]"); await pg.wait_for_timeout(120)
        await pg.click("button[data-act=back]"); await pg.wait_for_timeout(120)
        await pg.click(".nav-item[data-p=home]"); await pg.wait_for_timeout(120)
        await pg.click("[data-act=newSticker]"); await pg.wait_for_timeout(120)
        await pg.click(".kind-card[data-v=static]"); await pg.wait_for_timeout(120)
        r["static_kind"]=await pg.evaluate("S.draft.kind")
        r["static_motion_chips"]=await pg.locator("button[data-act=motion]").count()
        await pg.click("button[data-act=sample]"); await pg.click("button[data-act=confirmGen]"); await pg.wait_for_timeout(3600)
        r["static_mv_count"]=await pg.locator(".stk.mv").count()
        r["static_result_btn"]=await pg.locator("button[data-act=savePng]").inner_text()
        # 1200px desktop
        await pg.set_viewport_size({"width":1200,"height":800}); await pg.wait_for_timeout(150)
        r["desktop_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        await b.close()
        print(json.dumps(r,ensure_ascii=False,indent=1))
        print("ERR:", errs or "none")
asyncio.run(main())
