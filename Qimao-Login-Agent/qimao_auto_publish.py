#!/usr/bin/env python3
"""
七猫小说自动发布系统
智能Cookies管理 + 自动登录 + 章节发布
"""

import json
import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = BASE_DIR / ".qimao_config.json"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

# 账号信息
PHONE = "15867209881"
PASSWORD = "lj164599"
BOOK_NAME = "天机秘录"


def log(msg):
    """打印日志"""
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


def load_cookies():
    """加载cookies"""
    if COOKIES_FILE.exists():
        try:
            with open(COOKIES_FILE, 'rb') as f:
                return pickle.load(f)
        except:
            pass
    return None


def save_cookies(cookies):
    """保存cookies"""
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies, f)
    log(f"✅ Cookies已保存")


def load_chapter(chapter_file):
    """加载章节内容"""
    with open(chapter_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    title_line = lines[0].strip()
    
    # 解析标题
    if ' ' in title_line:
        parts = title_line.split(' ', 1)
        chapter_title = parts[1]
    else:
        chapter_title = title_line
    
    chapter_content = '\n'.join(lines[1:]).strip()
    
    return {
        'title': chapter_title,
        'content': chapter_content
    }


def main():
    """主函数"""
    log("=" * 60)
    log("七猫小说自动发布系统")
    log("=" * 60)
    
    # 加载第1章
    chapter_file = CHAPTERS_DIR / "chapter_001.txt"
    if not chapter_file.exists():
        log(f"❌ 章节文件不存在: {chapter_file}")
        return
    
    chapter = load_chapter(chapter_file)
    log(f"📖 加载章节: 《{chapter['title']}》")
    log(f"📝 字数: {len(chapter['content'])}字符")
    
    with sync_playwright() as p:
        # 启动浏览器
        log("\n启动浏览器...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        page = context.new_page()
        
        # 加载cookies
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"✅ 已加载历史Cookies ({len(cookies)}个)")
        
        # Step 1: 尝试使用Cookies登录
        log("\n步骤1: 尝试使用Cookies登录...")
        page.goto("https://zuozhe.qimao.com/")
        page.wait_for_load_state('networkidle', timeout=15000)
        
        # 检查是否已登录
        if "login" in page.url or "register" in page.url:
            log("⚠️ Cookies已失效，需要重新登录")
            
            # Step 2: 账号密码登录
            log("\n步骤2: 账号密码登录...")
            page.goto("https://zuozhe.qimao.com/front/register-login/login")
            page.wait_for_load_state('networkidle', timeout=15000)
            
            # 切换到账号密码登录
            try:
                page.click("text=账号密码登录", timeout=5000)
                time.sleep(1)
            except:
                pass
            
            # 填写账号密码
            log("  填写手机号...")
            page.fill("input[placeholder='手机号']", PHONE)
            time.sleep(0.5)
            
            log("  填写密码...")
            page.fill("input[placeholder='密码']", PASSWORD)
            time.sleep(0.5)
            
            # 勾选协议 - 使用JavaScript点击
            log("  勾选协议...")
            try:
                page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
                time.sleep(0.5)
            except:
                pass
            
            # 点击登录 - 使用JavaScript点击避免遮挡
            log("  点击登录...")
            page.evaluate("document.querySelector('a.qm-btn.important.huge').click()")
            
            # 等待登录完成
            time.sleep(5)
            page.wait_for_load_state('networkidle', timeout=15000)
            
            # 保存新的cookies
            new_cookies = context.cookies()
            save_cookies(new_cookies)
            
            log("✅ 登录成功，Cookies已保存")
        else:
            log("✅ Cookies有效，已自动登录")
        
        # Step 3: 进入作品《天机秘录》
        log(f"\n步骤3: 查找作品《{BOOK_NAME}》...")
        
        # 等待页面加载
        page.wait_for_timeout(3000)
        
        # 查找作品
        try:
            # 尝试多种方式查找作品
            selectors = [
                f"text={BOOK_NAME}",
                f"a:has-text('{BOOK_NAME}')",
                f"[class*='work']:has-text('{BOOK_NAME}')",
                f"[class*='book']:has-text('{BOOK_NAME}')"
            ]
            
            found = False
            for selector in selectors:
                try:
                    if page.locator(selector).count() > 0:
                        page.click(selector)
                        found = True
                        log(f"✅ 找到作品《{BOOK_NAME}》")
                        break
                except:
                    continue
            
            if not found:
                log("⚠️ 未找到作品，请手动选择")
                input("选择作品后按回车继续...")
                
        except Exception as e:
            log(f"⚠️ 查找作品出错: {e}")
            input("按回车继续...")
        
        time.sleep(3)
        
        # Step 4: 新建章节
        log("\n步骤4: 新建章节...")
        
        try:
            page.click("text=新建章节", timeout=10000)
            log("✅ 已进入章节编辑页面")
        except:
            log("⚠️ 未找到新建章节按钮，请手动点击")
            input("点击新建章节后按回车继续...")
        
        time.sleep(3)
        
        # Step 5: 填写章节信息
        log("\n步骤5: 填写章节信息...")
        
        # 填写标题
        try:
            page.fill("input[placeholder*='章节名称']", chapter['title'])
            log(f"✅ 已填写标题: {chapter['title']}")
        except Exception as e:
            log(f"⚠️ 填写标题失败: {e}")
        
        time.sleep(1)
        
        # 填写内容
        log("  正在填写正文内容...")
        
        # 尝试多种编辑器
        editor_selectors = [
            ('css', 'div[contenteditable="true"]'),
            ('css', '.ql-editor'),
            ('css', '.ProseMirror'),
            ('css', 'textarea'),
        ]
        
        content_filled = False
        for selector_type, selector in editor_selectors:
            try:
                if page.locator(selector).count() > 0:
                    # 点击获取焦点
                    page.click(selector, timeout=5000)
                    time.sleep(0.5)
                    
                    # 清空现有内容
                    page.keyboard.press("Control+a")
                    page.keyboard.press("Delete")
                    time.sleep(0.5)
                    
                    # 输入内容（分段输入避免超时）
                    content = chapter['content']
                    # 使用JavaScript直接设置内容
                    escaped_content = content.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
                    page.evaluate(f"""
                        const editor = document.querySelector('{selector}');
                        if (editor) {{
                            if (editor.tagName === 'TEXTAREA') {{
                                editor.value = '{escaped_content}';
                            }} else {{
                                editor.innerText = '{escaped_content}';
                            }}
                            editor.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        }}
                    """)
                    
                    content_filled = True
                    log(f"✅ 已填写正文 ({len(content)}字符)")
                    break
            except Exception as e:
                continue
        
        if not content_filled:
            log("⚠️ 自动填写内容失败，请手动粘贴")
            log(f"  文件位置: {chapter_file}")
        
        time.sleep(2)
        
        # Step 6: 发布
        log("\n步骤6: 发布章节...")
        log('请检查标题和内容是否正确，然后点击"立即发布"按钮')
        
        try:
            # 等待用户确认
            input("\n确认无误后按回车键发布（或手动点击发布按钮）...")
            
            # 尝试点击发布
            page.click("text=立即发布", timeout=5000)
            log("✅ 已点击发布按钮")
            
            time.sleep(3)
            log("🎉 第1章发布完成！")
            
        except Exception as e:
            log(f"⚠️ 发布操作: {e}")
        
        # 结束
        log("\n" + "=" * 60)
        log("发布流程结束")
        log("=" * 60)
        
        input("\n按回车键关闭浏览器...")
        browser.close()


if __name__ == "__main__":
    main()
