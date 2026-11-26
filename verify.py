#!/usr/bin/env python3
import asyncio, json, sys
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width":1440,"height":900})
        errors=[]
        page.on("console", lambda m: errors.append(m.type+": "+m.text) if m.type=="error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: "+str(e)))
        await page.goto("http://localhost:8090/index.html", wait_until="networkidle")
        await page.wait_for_timeout(1200)

        # hero video state
        vid = await page.evaluate("""() => { const v=document.querySelector('.hero video'); 
            return {paused:v.paused, ready:v.readyState, wdt:document.documentElement.scrollWidth<=document.documentElement.clientWidth}; }""")

        # body + footer render
        body_text = await page.evaluate("() => document.body.innerText.length")
        footer = await page.evaluate("() => { const f=document.querySelector('footer'); const r=f.getBoundingClientRect(); return r.top>=0 && r.width>0; }")
        n_sections = await page.evaluate("() => document.querySelectorAll('section').length")

        # horizontal overflow both viewports
        overflow = {}
        for w,label in [(1440,1440),(390,390)]:
            await page.set_viewport_size({"width":w,"height":900})
            await page.wait_for_timeout(150)
            overflow[label]=await page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth")

        # scroll-reveal fires
        await page.set_viewport_size({"width":1440,"height":900})
        await page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(1200)
        visible = await page.evaluate("() => document.querySelectorAll('.reveal.visible').length")
        reveal_total = await page.evaluate("() => document.querySelectorAll('.reveal').length")

        print(json.dumps({
            "title": await page.title(),
            "video": vid,
            "body_text_chars": body_text,
            "footer_renders": footer,
            "sections": n_sections,
            "overflow": overflow,
            "reveal_visible": visible,
            "reveal_total": reveal_total,
            "console_errors": errors,
        }, indent=2))
        await browser.close()

asyncio.run(main())