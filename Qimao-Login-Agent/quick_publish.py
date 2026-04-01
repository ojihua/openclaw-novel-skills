#!/usr/bin/env python3
"""
七猫小说快速发布脚本
简化流程：加载Cookies -> 检查登录 -> 发布章节
"""

import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

COOKIES_FILE = Path(".qimao_cookies.pkl")
CHAPTER_FILE = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters/chapter_001.txt")

def main():
    print("="*60)
    print("七猫小说快速发布 - 第1章")
    print("="*60)
    
    # 读取章节内容
    with open(CHAPTER_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    title = lines[0].strip().replace("第1章 ", "")
    content = ''.join(lines[1:]).strip()
    
    print(f"章节: {title}")
    print(f"字数: {len(content)}字符")
    print("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 加载Cookies
        if COOKIES_FILE.exists():
            with open(COOKIES_FILE, 'rb') as f:
                cookies = pickle.load(f)
            context.add_cookies(cookies)
            print(f"✅ 已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问作者后台
        print("\n访问作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        page.wait_for_timeout(5000)
        
        # 检查是否需要登录
        if "login" in page.url:
            print("⚠️ 需要登录")
            print("请手动完成登录，然后按回车继续...")
            input()
            
            # 保存新Cookies
            cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            print("✅ Cookies已保存")
        else:
            print("✅ 已登录")
        
        # 进入《天机秘录》
        print("\n进入作品《天机秘录》...")
        try:
            page.click("text=天机秘录", timeout=10000)
            print("✅ 已进入作品")
        except:
            print("⚠️ 请手动点击《天机秘录》，然后按回车...")
            input()
        
        time.sleep(3)
        
        # 新建章节
        print("\n新建章节...")
        try:
            page.click("text=新建章节", timeout=10000)
            print("✅ 已进入编辑页面")
        except:
            print("⚠️ 请手动点击'新建章节'，然后按回车...")
            input()
        
        time.sleep(3)
        
        # 填写标题
        print("\n填写章节标题...")
        page.fill("input[placeholder*='章节名称']", title)
        print(f"✅ 标题: {title}")
        
        # 填写内容
        print("\n填写章节内容...")
        # 使用JavaScript注入内容
        escaped_content = content.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
        page.evaluate(f"""
            const editor = document.querySelector('div[contenteditable]') || 
                          document.querySelector('.ql-editor') ||
                          document.querySelector('textarea');
            if (editor) {{
                if (editor.tagName === 'TEXTAREA') {{
                    editor.value = '{escaped_content}';
                }} else {{
                    editor.innerText = '{escaped_content}';
                }}
                editor.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
        """)
        print(f"✅ 内容已填入 ({len(content)}字符)")
        
        # 等待用户确认发布
        print("\n" + "="*60)
        print("✅ 章节信息已填写完成！")
        print("="*60)
        print("请检查内容，然后点击'立即发布'按钮")
        print("="*60)
        
        input("\n按回车键关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    main()
