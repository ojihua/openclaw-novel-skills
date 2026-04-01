#!/usr/bin/env python3
"""
七猫小说第1章发布脚本
自动发布《天机秘录》第1章到七猫小说平台
"""

import json
import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# 配置
COOKIES_FILE = Path(__file__).parent / ".qimao_cookies.pkl"
CHAPTER_FILE = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters/chapter_001.txt")

def load_chapter_content():
    """加载第1章内容"""
    if not CHAPTER_FILE.exists():
        print(f"❌ 章节文件不存在: {CHAPTER_FILE}")
        return None
    
    with open(CHAPTER_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取标题和内容
    lines = content.split('\n')
    title_line = lines[0].strip()
    
    # 提取章节标题（去掉"第1章"前缀）
    if ' ' in title_line:
        chapter_title = title_line.split(' ', 1)[1]
    else:
        chapter_title = title_line
    
    # 内容从第二行开始
    chapter_content = '\n'.join(lines[1:]).strip()
    
    return {
        'title': chapter_title,
        'content': chapter_content,
        'full_title': title_line
    }

def publish_chapter_1():
    """发布第1章"""
    
    # 加载章节内容
    chapter = load_chapter_content()
    if not chapter:
        return
    
    print("=" * 70)
    print("🚀 七猫小说第1章发布")
    print("=" * 70)
    print(f"📖 章节: {chapter['full_title']}")
    print(f"📝 字数: {len(chapter['content'])}字符")
    print("=" * 70)
    print()
    
    with sync_playwright() as p:
        # 启动浏览器（有头模式，方便手动操作）
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        try:
            # 访问七猫作者平台登录页
            print("正在访问七猫作者平台...")
            page.goto("https://zuozhe.qimao.com/front/register-login/login")
            time.sleep(2)
            
            # 等待页面加载
            page.wait_for_load_state('networkidle')
            
            print("\n📱 请手动完成登录:")
            print("  1. 输入手机号: 15867209881")
            print("  2. 输入密码")
            print("  3. 完成滑动验证码")
            print("  4. 点击登录按钮")
            print()
            
            # 等待用户手动登录
            input("完成登录后，请按回车键继续...")
            
            # 等待登录完成
            time.sleep(3)
            
            # 检查是否登录成功
            if "login" in page.url or "register" in page.url:
                print("❌ 登录未完成，请重新运行脚本")
                browser.close()
                return
            
            print("✅ 登录成功！")
            print()
            
            # 保存cookies
            cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            print(f"🍪 Cookies已保存")
            
            # 查找作品《天机秘录》
            print("\n正在查找作品《天机秘录》...")
            
            # 等待作品列表加载
            page.wait_for_selector(".work-item, .book-item, [class*='work'], [class*='book']", timeout=10000)
            
            # 查找《天机秘录》
            if page.locator("text=天机秘录").count() > 0:
                page.click("text=天机秘录")
                print("✅ 找到作品《天机秘录》")
            else:
                print("⚠️ 未找到《天机秘录》，请手动选择作品")
                input("选择作品后，按回车键继续...")
            
            time.sleep(2)
            
            # 点击新建章节
            print("\n正在新建章节...")
            
            # 查找新建章节按钮
            new_chapter_selectors = [
                "text=新建章节",
                "text=写新章节",
                "text=发布章节",
                "button:has-text('新建')",
                "button:has-text('发布')",
                "a:has-text('新建章节')"
            ]
            
            clicked = False
            for selector in new_chapter_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.click(selector)
                        clicked = True
                        print(f"✅ 点击: {selector}")
                        break
                except:
                    continue
            
            if not clicked:
                print("⚠️ 未找到新建章节按钮，请手动点击")
                input("点击新建章节按钮后，按回车键继续...")
            
            time.sleep(2)
            
            # 填写章节标题
            print("\n正在填写章节标题...")
            
            title_selectors = [
                "input[placeholder*='标题']",
                "input[name*='title']",
                "input[name*='chapter']",
                "input[type='text']"
            ]
            
            filled = False
            for selector in title_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.fill(selector, chapter['full_title'])
                        filled = True
                        print(f"✅ 填写标题: {chapter['full_title']}")
                        break
                except:
                    continue
            
            if not filled:
                print("⚠️ 未找到标题输入框，请手动填写")
                print(f"  标题: {chapter['full_title']}")
            
            time.sleep(1)
            
            # 填写章节内容
            print("\n正在填写章节内容...")
            
            content_selectors = [
                "textarea[placeholder*='内容']",
                "textarea[placeholder*='正文']",
                "textarea[name*='content']",
                "textarea",
                "div[contenteditable='true']"
            ]
            
            filled = False
            for selector in content_selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.fill(selector, chapter['content'])
                        filled = True
                        print(f"✅ 填写内容: {len(chapter['content'])}字符")
                        break
                except Exception as e:
                    print(f"  尝试 {selector}: {e}")
                    continue
            
            if not filled:
                print("⚠️ 未找到内容输入框，请手动粘贴")
                print(f"  文件位置: {CHAPTER_FILE}")
            
            time.sleep(1)
            
            # 点击发布
            print("\n准备发布...")
            print("请检查标题和内容是否正确，然后点击发布按钮")
            
            publish_selectors = [
                "text=发布",
                "text=保存",
                "text=提交",
                "button:has-text('发布')",
                "button:has-text('保存')"
            ]
            
            print("\n可点击的发布按钮:")
            for selector in publish_selectors:
                try:
                    count = page.locator(selector).count()
                    if count > 0:
                        print(f"  - {selector}: {count}个")
                except:
                    pass
            
            input("\n确认无误后，按回车键完成发布（或手动点击发布按钮）...")
            
            print("\n" + "=" * 70)
            print("🎉 第1章发布流程完成！")
            print("=" * 70)
            print(f"📖 章节: {chapter['full_title']}")
            print(f"📝 字数: {len(chapter['content'])}字符")
            print("=" * 70)
            
            # 保持浏览器打开
            input("\n按回车键关闭浏览器...")
            
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            import traceback
            traceback.print_exc()
            input("\n按回车键关闭浏览器...")
        
        finally:
            browser.close()

if __name__ == "__main__":
    publish_chapter_1()
