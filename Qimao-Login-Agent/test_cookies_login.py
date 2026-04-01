#!/usr/bin/env python3
"""
测试Cookies登录功能
"""

import pickle
from pathlib import Path
from playwright.sync_api import sync_playwright

COOKIES_FILE = Path(".qimao_cookies.pkl")

def main():
    print("=" * 60)
    print("测试Cookies自动登录")
    print("=" * 60)
    
    # 加载Cookies
    with open(COOKIES_FILE, 'rb') as f:
        cookies = pickle.load(f)
    
    print(f"\n加载Cookies: {len(cookies)}个")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 添加Cookies
        context.add_cookies(cookies)
        print("✅ Cookies已添加到浏览器")
        
        page = context.new_page()
        
        # 访问作者后台
        print("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        page.wait_for_timeout(5000)
        
        url = page.url
        content = page.content()
        
        print(f"当前URL: {url}")
        
        if "login" in url:
            print("❌ Cookies已失效，需要重新登录")
            print("\n请手动完成登录...")
            input("登录完成后按回车...")
            
            # 保存新Cookies
            new_cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(new_cookies, f)
            print(f"✅ 新Cookies已保存 ({len(new_cookies)}个)")
        else:
            print("✅ Cookies有效，已自动登录！")
            
            # 检查页面元素
            if "作品管理" in content:
                print("  - 找到: 作品管理")
            if "新建章节" in content:
                print("  - 找到: 新建章节")
            if "天机秘录" in content:
                print("  - 找到: 天机秘录")
            
            # 尝试点击作品
            try:
                print("\n尝试点击《天机秘录》...")
                page.click("text=天机秘录")
                page.wait_for_timeout(3000)
                print("✅ 已进入作品页面")
                
                # 尝试点击新建章节
                print("\n尝试点击'新建章节'...")
                page.click("text=新建章节")
                page.wait_for_timeout(3000)
                print("✅ 已进入章节编辑页面")
                
                print("\n" + "=" * 60)
                print("✅ 自动流程测试成功！")
                print("=" * 60)
                print("\n现在您可以：")
                print("1. 填写章节标题")
                print("2. 粘贴章节内容")
                print("3. 点击'立即发布'")
                
            except Exception as e:
                print(f"⚠️ 自动点击失败: {e}")
        
        input("\n按回车关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    main()
