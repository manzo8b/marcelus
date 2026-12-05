#!/usr/bin/env python3
"""Check the approved light portfolio at its new Pages base path in CI."""
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/portfolio"
ROUTES = ["/", "/it/", "/es/", "/it/projects/", "/it/resources/", "/it/lab/", "/it/library/", "/it/recruiter/", "/es/projects/"]
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    try:
        page = browser.new_page(viewport={"width":1440,"height":900})
        errors=[]
        page.on("pageerror",lambda error: errors.append(str(error)))
        for width in [1440,390]:
            page.set_viewport_size({"width":width,"height":900})
            for route in ROUTES:
                response=page.goto(BASE+route,wait_until="networkidle")
                assert response and response.status==200,route
                assert page.locator("h1").is_visible(),route
                assert page.locator(".site-header").count()==1,route
                assert "PORTFOLIO" in page.locator(".brand").inner_text(),route
                assert page.locator(".site-footer").is_visible() or page.locator(".site-footer").count()==1,route
                assert not page.evaluate("document.documentElement.scrollWidth>innerWidth+2"),route
        page.goto(BASE+"/it/links/",wait_until="networkidle")
        for target in ["https://marcelojfc.github.io/manzo-ai/it/","https://marcelojfc.github.io/risto-lab/","https://marcelojfc.github.io/s-comodo/","https://marcelojfc.github.io/Lune_X/"]:
            assert page.locator('a[href="'+target+'"]').count()>0,target
        page.evaluate("localStorage.setItem('marcelus-theme','dark')")
        page.reload(wait_until="networkidle")
        assert page.locator("html").get_attribute("data-theme")=="light"
        assert not errors,errors
        print("Portfolio: new base path, public name, linked projects and nine desktop/mobile routes PASS")
    finally:
        browser.close()
