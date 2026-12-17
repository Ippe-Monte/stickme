import asyncio, json
from playwright.async_api import async_playwright
URL="file:///mnt/user-data/outputs/StickMe%20Mockup.html"
async def gen(pg, count, anim=False, frames=None):
    await pg.evaluate("S.coins=500")
    await pg.click("[data-act=newSticker]"); await pg.wait_for_timeout(120)
    await pg.click(f".kind-card[data-v={'anim' if anim else 'static'}]"); await pg.wait_for_timeout(120)
    if anim and frames: await pg.click(f"button[data-act=frames][data-v='{frames}']")
    await pg.click("button[data-act=sample]")
    await pg.click(f"button[data-act=count][data-v='{count}']")
    await pg.click("button[data-act=confirmGen]"); await pg.wait_for_timeout(3600)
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
        r["version_title"]=await pg.title()
        # community tab
        await pg.click(".nav-item[data-p=library]"); await pg.wait_for_timeout(120)
        await pg.click("button[data-act=libMode][data-v=comm]"); await pg.wait_for_timeout(120)
        r["community_cards"]=await pg.locator(".card.setrow").count()
        await pg.screenshot(path="/home/claude/qa/v6_community_360.png")
        r["comm_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        # open a community set and keep a copy
        await pg.click(".card.setrow >> nth=0"); await pg.wait_for_timeout(120)
        r["comm_sheet_has_copy"]=await pg.locator("button[data-act=copyComm]").count()
        await pg.click("button[data-act=copyComm]"); await pg.wait_for_timeout(150)
        r["sets_after_copy"]=await pg.evaluate("S.sets.length"); r["page_after_copy"]=await pg.evaluate("S.page+':'+S.libMode")
        # own set 8 static -> LINE ready
        await pg.evaluate("go('home',{replace:true})"); await pg.wait_for_timeout(100)
        await gen(pg,8)
        r["result_page"]=await pg.evaluate("S.page")
        r["line_btn_enabled_8"]=await pg.locator("button[data-act=exportLine]").is_enabled()
        # share before publish: no native button
        await pg.click("button[data-act=shareSheet]"); await pg.wait_for_timeout(120)
        r["share_private_native"]=await pg.locator("button[data-act=nativeShare]").count()
        r["share_private_notice"]=await pg.locator("text=ยังเป็นส่วนตัว").count()
        await pg.click("button[data-act=publish]"); await pg.wait_for_timeout(120)
        r["publish_confirm_cancel"]=await pg.locator("button[data-act=closeSheet]:has-text('ยกเลิก')").count()
        await pg.click("button[data-act=doConfirm]"); await pg.wait_for_timeout(150)
        r["own_shared"]=await pg.evaluate("S.sets[0].shared")
        await pg.click("button[data-act=shareSheet]"); await pg.wait_for_timeout(120)
        r["share_public_native"]=await pg.locator("button[data-act=nativeShare]").count()
        await pg.screenshot(path="/home/claude/qa/v6_share_360.png")
        await pg.click("button[data-act=closeSheet]:has-text('ปิด')"); await pg.wait_for_timeout(100)
        # LINE checklist sheet
        await pg.click("button[data-act=exportLine]"); await pg.wait_for_timeout(120)
        r["line_zip_enabled_8"]=await pg.locator("button[data-act=zipNow]").is_enabled()
        r["line_checks_ok"]=await pg.locator("text=✓").count()
        await pg.screenshot(path="/home/claude/qa/v6_line_360.png")
        await pg.click("button[data-act=closeSheet]:has-text('ปิด')"); await pg.wait_for_timeout(100)
        # unpublish with cancel present
        await pg.click("button[data-act=shareSheet]"); await pg.wait_for_timeout(120)
        await pg.click("button[data-act=unpublish]"); await pg.wait_for_timeout(120)
        r["unpub_cancel"]=await pg.locator("button[data-act=closeSheet]:has-text('ยกเลิก')").count()
        await pg.click("button[data-act=doConfirm]"); await pg.wait_for_timeout(150)
        r["own_shared_after_unpub"]=await pg.evaluate("S.sets[0].shared")
        # 4-count set cannot go to LINE
        await pg.evaluate("go('home',{replace:true})"); await pg.wait_for_timeout(100)
        await gen(pg,4)
        r["line_btn_enabled_4"]=await pg.locator("button[data-act=exportLine]").is_enabled()
        # animated 5 frames -> LINE-ready with 8 stickers
        await pg.evaluate("go('home',{replace:true})"); await pg.wait_for_timeout(100)
        await gen(pg,8,anim=True,frames=5)
        r["anim_line_enabled"]=await pg.locator("button[data-act=exportLine]").is_enabled()
        r["anim_cells"]=await pg.locator(".stk.mv").count()
        r["scrollW_result"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        await pg.set_viewport_size({"width":1200,"height":800}); await pg.wait_for_timeout(120)
        r["desktop_scrollW"]=await pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
        await b.close()
        print(json.dumps(r,ensure_ascii=False,indent=1)); print("ERR:",errs or "none")
asyncio.run(main())
