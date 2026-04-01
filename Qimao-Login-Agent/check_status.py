#!/usr/bin/env python3
"""
检查七猫作者后台状态
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from login import QimaoLoginAgent, load_cookies


def main():
    from playwright.sync_api import sync_playwright
    
    print("="*60)
    print("检查七猫作者后台状态")
    print("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            print(f"已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问作者后台
        print("\n访问七猫作者后台...")
        page.goto("https://www.qimao.com/author")
        time.sleep(5)
        
        print(f"当前URL: {page.url}")
        
        # 截图
        page.screenshot(path="author_status.png", full_page=True)
        print("已保存截图: author_status.png")
        
        # 检查页面内容
        content = page.content()
        if "天机秘录" in content:
            print("✅ 找到作品《天机秘录》")
        else:
            print("⚠️ 未找到作品《天机秘录》")
            print("\n页面文本预览:")
            text = page.inner_text("body")
            print(text[:500])
        
        browser.close()
    
    print("\n" + "="*60)
    print("检查完成")
    print("="*60)


if __name__ == "__main__":
    main()
