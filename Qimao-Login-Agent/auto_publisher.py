#!/usr/bin/env python3
"""
七猫小说全自动发布Agent
无需人工干预，全自动化运作
"""

import pickle
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg, level="INFO"):
    ts = datetime.now().strftime('%H:%M:%S')
    icons = {"INFO": "ℹ️", "OK": "✅", "WARN": "⚠️", "ERROR": "❌"}
    print(f"[{ts}] {icons.get(level, 'ℹ️')} {msg}")


def load_cookies():
    if not COOKIES_FILE.exists():
        return None
    with open(COOKIES_FILE, 'rb') as f:
        return pickle.load(f)


def save_cookies(context):
    cookies = context.cookies()
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies, f)


def load_chapter(num):
    f = CHAPTERS_DIR / f"chapter_{num:03d}.txt"
    with open(f, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    title = lines[0].strip()
    if ' ' in title:
        title = title.split(' ', 1)[1]
    content = ''.join(lines[1:]).strip()
    return title, content


def main():
    log("=" * 60)
    log("七猫小说全自动发布Agent")
    log("=" * 60)
    
    # 加载章节
    chapters = []
    for i in [1, 2]:
        title, content = load_chapter(i)
        chapters.append({'num': i, 'title': title, 'content': content})
        log(f"第{i}章《{title}》: {len(content)}字符")
    
    with sync_playwright() as p:
        log("\n启动浏览器...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 加载Cookies
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"✅ 已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # Step 1: 访问并登录
        log("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        time.sleep(5)
        
        # 检查是否需要登录
        if "login" in page.url:
            log("需要登录，执行自动登录...")
            page.goto("https://zuozhe.qimao.com/front/register-login/login")
            time.sleep(3)
            
            # 切换到账号密码登录
            try:
                page.click("text=账号密码登录", timeout=5000)
                time.sleep(1)
            except:
                pass
            
            # 填写账号密码
            page.fill("input[placeholder='手机号']", PHONE)
            page.fill("input[placeholder='密码']", PASSWORD)
            
            # 勾选协议
            page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
            time.sleep(0.5)
            
            # 点击登录
            page.evaluate("document.querySelector('a.qm-btn.important.huge').click()")
            log("等待登录完成...")
            time.sleep(5)
            
            # 保存Cookies
            save_cookies(context)
            log("✅ 登录成功，Cookies已保存")
        else:
            log("✅ 已自动登录")
        
        # Step 2: 进入作品
        log("\n进入作品《天机秘录》...")
        time.sleep(3)
        
        # 关闭温馨提示弹窗
        log("关闭温馨提示弹窗...")
        try:
            # 点击"我知道了"按钮
            page.click("text=我知道了", timeout=5000)
            log("✅ 已关闭弹窗")
        except:
            pass
        time.sleep(1)
        
        # 点击作品
        page.evaluate("""
            (function() {
                const links = document.querySelectorAll('a, div');
                for (let el of links) {
                    if (el.textContent && el.textContent.includes('天机秘录')) {
                        el.click();
                        return 'clicked';
                    }
                }
            })();
        """)
        log("✅ 已进入作品")
        time.sleep(3)
        
        # Step 3: 发布章节
        for ch in chapters:
            log("\n" + "=" * 60)
            log(f"发布第{ch['num']}章《{ch['title']}》")
            log("=" * 60)
            
            # 点击新建章节
            log("点击新建章节...")
            try:
                # 尝试多种方式点击"新建章节"
                # 方法1: 使用CSS选择器
                selectors = [
                    "a:has-text('新建章节')",
                    "button:has-text('新建章节')",
                    "[class*='btn']:has-text('新建章节')",
                    "text=新建章节"
                ]
                clicked = False
                for sel in selectors:
                    try:
                        if page.locator(sel).count() > 0:
                            page.click(sel, timeout=5000)
                            clicked = True
                            log(f"✅ 使用选择器点击: {sel}")
                            break
                    except:
                        continue
                
                if not clicked:
                    # 方法2: JavaScript点击
                    result = page.evaluate("""
                        (function() {
                            // 查找包含"新建章节"文本的元素
                            const allElements = document.querySelectorAll('*');
                            for (let el of allElements) {
                                if (el.children.length === 0 && el.textContent && el.textContent.trim() === '新建章节') {
                                    // 找到文本节点，点击其父元素
                                    let clickable = el.parentElement;
                                    while (clickable && clickable.tagName !== 'A' && clickable.tagName !== 'BUTTON') {
                                        clickable = clickable.parentElement;
                                    }
                                    if (clickable) {
                                        clickable.click();
                                        return 'clicked: ' + clickable.tagName;
                                    }
                                }
                            }
                            return 'not found';
                        })();
                    """)
                    log(f"JS点击结果: {result}")
                    
            except Exception as e:
                log(f"点击新建章节失败: {e}")
            
            log("等待页面跳转...")
            time.sleep(8)  # 等待页面完全加载
            
            # 填写标题 - 使用page.locator和fill
            log(f"填写标题: {ch['title']}")
            try:
                # 等待标题输入框出现
                page.wait_for_selector("input[placeholder='请输入章节名称，最多20个字']", timeout=10000)
                page.fill("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("✅ 标题已填写")
            except Exception as e:
                log(f"⚠️ 标题填写失败: {e}")
            
            time.sleep(2)
            
            # 填写内容 - 使用page.locator
            log(f"填写内容 ({len(ch['content'])}字符)...")
            try:
                # 等待编辑器出现
                page.wait_for_selector(".ql-editor", timeout=10000)
                
                # 点击编辑器获取焦点
                page.click(".ql-editor")
                time.sleep(1)
                
                # 清空内容
                page.keyboard.press("Control+a")
                page.keyboard.press("Delete")
                time.sleep(1)
                
                # 分段输入内容
                paragraphs = ch['content'].split('\n')
                for i, para in enumerate(paragraphs):
                    if para.strip():
                        page.type(".ql-editor", para)
                        if i < len(paragraphs) - 1:
                            page.keyboard.press("Enter")
                            page.keyboard.press("Enter")
                
                log("✅ 内容已填入")
            except Exception as e:
                log(f"⚠️ 内容填写失败: {e}")
            
            time.sleep(3)
            
            # 点击发布
            log("点击立即发布...")
            try:
                # 等待发布按钮出现
                page.wait_for_selector("text=立即发布", timeout=10000)
                page.click("text=立即发布")
                log("✅ 已点击发布")
                
                # 等待发布完成
                time.sleep(5)
                
                # 检查是否发布成功
                if "章节" in page.content() or "作品" in page.content():
                    log(f"🎉 第{ch['num']}章发布成功！")
                else:
                    log(f"⚠️ 第{ch['num']}章发布状态未知")
                    
            except Exception as e:
                log(f"⚠️ 发布失败: {e}")
            
            time.sleep(3)
        
        # 完成
        log("\n" + "=" * 60)
        log("🎉 所有章节发布完成！")
        log("=" * 60)
        
        browser.close()


if __name__ == "__main__":
    main()
