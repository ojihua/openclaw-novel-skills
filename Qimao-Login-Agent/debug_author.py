#!/usr/bin/env python3
"""
调试脚本 - 查看作者后台内容
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies
from slider_solver import solve_captcha
from playwright.sync_api import sync_playwright


def main():
    print("="*60)
    print("调试作者后台")
    print("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            print(f"已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问七猫
        print("\n访问七猫...")
        page.goto("https://www.qimao.com")
        time.sleep(3)
        
        # 处理验证码
        if "verify" in page.content().lower():
            print("处理验证码...")
            solve_captcha(page)
            time.sleep(3)
        
        # 访问作者后台
        print("访问作者后台...")
        page.goto("https://www.qimao.com/author")
        time.sleep(5)
        
        # 处理验证码
        if "verify" in page.content().lower():
            print("处理验证码...")
            solve_captcha(page)
            time.sleep(3)
        
        print(f"\n当前URL: {page.url}")
        
        # 截图
        page.screenshot(path="debug_author.png", full_page=True)
        print("已保存截图: debug_author.png")
        
        # 获取所有文本
        text = page.inner_text("body")
        print("\n页面文本内容:")
        print("-"*60)
        print(text[:2000])
        print("-"*60)
        
        # 查找所有链接
        links = page.locator("a").all()
        print(f"\n找到 {len(links)} 个链接:")
        for link in links[:20]:
            try:
                text = link.text_content()
                href = link.get_attribute("href")
                if text and text.strip():
                    print(f"  - {text.strip()[:50]}: {href}")
            except:
                pass
        
        # 查找所有按钮
        buttons = page.locator("button").all()
        print(f"\n找到 {len(buttons)} 个按钮:")
        for btn in buttons[:10]:
            try:
                text = btn.text_content()
                if text and text.strip():
                    print(f"  - {text.strip()[:50]}")
            except:
                pass
        
        browser.close()
    
    print("\n" + "="*60)
    print("调试完成")
    print("="*60)


if __name__ == "__main__":
    main()
