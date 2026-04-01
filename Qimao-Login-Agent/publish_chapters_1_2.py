#!/usr/bin/env python3
"""
七猫小说批量发布脚本 - 第1章和第2章
"""

import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

COOKIES_FILE = Path(".qimao_cookies.pkl")
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

def load_chapter(chapter_num):
    """加载章节内容"""
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    with open(chapter_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    title_line = lines[0].strip()
    if ' ' in title_line:
        title = title_line.split(' ', 1)[1]
    else:
        title = title_line
    
    content = ''.join(lines[1:]).strip()
    return {'title': title, 'content': content}

def publish_chapter(page, chapter_num, chapter_data):
    """发布单个章节"""
    log(f"\n{'='*60}")
    log(f"发布第{chapter_num}章《{chapter_data['title']}》")
    log(f"{'='*60}")
    
    # 点击新建章节
    log("[1/3] 点击新建章节...")
    try:
        page.click("text=新建章节", timeout=10000)
        log("✅ 已进入编辑页面")
    except:
        log("⚠️ 请手动点击'新建章节'按钮")
        input("点击后按回车继续...")
    
    time.sleep(3)
    
    # 填写标题
    log(f"[2/3] 填写标题: {chapter_data['title']}")
    try:
        page.fill("input[placeholder*='章节名称']", chapter_data['title'])
        log("✅ 标题已填写")
    except Exception as e:
        log(f"⚠️ 填写标题失败: {e}")
    
    time.sleep(1)
    
    # 填写内容
    log(f"[3/3] 填写内容 ({len(chapter_data['content'])}字符)...")
    try:
        escaped_content = chapter_data['content'].replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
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
        log("✅ 内容已填入")
    except Exception as e:
        log(f"⚠️ 填写内容失败: {e}")
    
    time.sleep(2)
    
    # 等待用户确认发布
    log("\n" + "="*60)
    log("✅ 第{}章《{}》已准备就绪！".format(chapter_num, chapter_data['title']))
    log("="*60)
    log("请检查内容，然后点击'立即发布'按钮")
    log("="*60)
    
    input("\n发布完成后按回车继续下一章...")

def main():
    log("="*60)
    log("七猫小说批量发布 - 第1章和第2章")
    log("="*60)
    
    # 加载章节
    chapters = {
        1: load_chapter(1),
        2: load_chapter(2)
    }
    
    log(f"\n📖 第1章《{chapters[1]['title']}》: {len(chapters[1]['content'])}字符")
    log(f"📖 第2章《{chapters[2]['title']}》: {len(chapters[2]['content'])}字符")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 加载Cookies
        if COOKIES_FILE.exists():
            with open(COOKIES_FILE, 'rb') as f:
                cookies = pickle.load(f)
            context.add_cookies(cookies)
            log(f"\n✅ 已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问作者后台
        log("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        page.wait_for_timeout(5000)
        
        # 检查登录状态
        if "login" in page.url:
            log("⚠️ 需要登录")
            log("账号: 15867209881")
            log("密码: lj164599")
            input("\n请手动完成登录，然后按回车继续...")
            
            # 保存新Cookies
            cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            log("✅ Cookies已保存")
        else:
            log("✅ 已自动登录")
        
        # 进入《天机秘录》
        log("\n进入作品《天机秘录》...")
        try:
            page.click("text=天机秘录", timeout=10000)
            log("✅ 已进入作品")
        except:
            log("⚠️ 请手动点击《天机秘录》")
            input("点击后按回车继续...")
        
        time.sleep(3)
        
        # 发布第1章
        publish_chapter(page, 1, chapters[1])
        
        # 发布第2章
        publish_chapter(page, 2, chapters[2])
        
        log("\n" + "="*60)
        log("🎉 第1章和第2章发布完成！")
        log("="*60)
        
        input("\n按回车键关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    main()
