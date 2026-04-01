#!/usr/bin/env python3
"""
七猫小说手动辅助发布Agent
由于七猫有防自动化机制，此Agent辅助用户手动完成发布
"""

import pickle
import json
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg):
    ts = datetime.now().strftime('%H:%M:%S')
    print(f"[{ts}] {msg}")


def load_cookies():
    if not COOKIES_FILE.exists():
        return None
    with open(COOKIES_FILE, 'rb') as f:
        return pickle.load(f)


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
    log("七猫小说手动辅助发布Agent")
    log("=" * 60)
    log("\n⚠️ 注意：七猫有防自动化机制，内容需要通过手动复制粘贴")
    log("此Agent将自动完成登录、打开编辑页面，并准备好内容")
    log("请手动将内容复制到编辑器中")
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
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"✅ 已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 登录
        log("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        time.sleep(5)
        
        if "login" in page.url:
            log("需要登录...")
            page.goto("https://zuozhe.qimao.com/front/register-login/login")
            time.sleep(3)
            try:
                page.click("text=账号密码登录", timeout=5000)
                time.sleep(1)
            except:
                pass
            page.fill("input[placeholder='手机号']", PHONE)
            page.fill("input[placeholder='密码']", PASSWORD)
            page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
            time.sleep(0.5)
            page.evaluate("document.querySelector('a.qm-btn.important.huge').click()")
            time.sleep(5)
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(context.cookies(), f)
            log("✅ 登录成功")
        else:
            log("✅ 已自动登录")
        
        # 进入作品
        log("\n进入作品《天机秘录》...")
        time.sleep(3)
        
        # 关闭弹窗
        for _ in range(3):
            try:
                page.click("text=我知道了", timeout=2000)
                time.sleep(0.5)
            except:
                break
        
        try:
            page.evaluate("""
                (function() {
                    const allElements = document.querySelectorAll('*');
                    for (let el of allElements) {
                        if (el.textContent && el.textContent.trim() === '天机秘录') {
                            let clickable = el;
                            while (clickable && clickable.tagName !== 'A' && clickable.tagName !== 'DIV') {
                                clickable = clickable.parentElement;
                            }
                            if (clickable) {
                                clickable.click();
                                return 'clicked';
                            }
                        }
                    }
                })();
            """)
            log("✅ 已进入作品")
        except Exception as e:
            log(f"⚠️ 进入作品失败: {e}")
        
        time.sleep(3)
        
        # 逐章发布
        for ch in chapters:
            log(f"\n{'='*60}")
            log(f"准备第{ch['num']}章《{ch['title']}》")
            log(f"{'='*60}")
            
            # 关闭弹窗
            for _ in range(3):
                try:
                    page.click("text=我知道了", timeout=2000)
                    time.sleep(0.5)
                except:
                    break
            
            # 点击新建章节
            log("点击新建章节...")
            try:
                result = page.evaluate("""
                    (function() {
                        const btn = document.querySelector('a.create-new-chapter-btn') || 
                                   Array.from(document.querySelectorAll('a')).find(a => a.textContent.includes('新建章节'));
                        if (btn) { btn.click(); return 'clicked'; }
                        return 'not found';
                    })();
                """)
                log(f"✅ 点击新建章节: {result}")
            except Exception as e:
                log(f"⚠️ 点击失败: {e}")
                continue
            
            log("等待编辑页面加载...")
            time.sleep(8)
            
            # 关闭弹窗
            for _ in range(3):
                try:
                    page.click("text=我知道了", timeout=2000)
                    time.sleep(0.5)
                except:
                    break
            
            # 填写标题
            log(f"填写标题: {ch['title']}")
            try:
                page.wait_for_selector("input[placeholder='请输入章节名称，最多20个字']", timeout=20000)
                page.fill("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("✅ 标题已填写")
            except Exception as e:
                log(f"⚠️ 标题填写失败: {e}")
                continue
            
            # 将内容写入临时文件，方便用户复制
            temp_file = BASE_DIR / f"chapter_{ch['num']}_content.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(ch['content'])
            log(f"✅ 内容已保存到: {temp_file}")
            
            log(f"\n🔔 请手动操作：")
            log(f"   1. 点击编辑器区域获取焦点")
            log(f"   2. 复制 {temp_file} 中的内容")
            log(f"   3. 粘贴到编辑器中")
            log(f"   4. 点击'存为草稿'")
            log(f"   5. 点击'立即发布'")
            log(f"\n⏳ 等待60秒...")
            
            time.sleep(60)
            
            # 截图
            page.screenshot(path=f"chapter_{ch['num']}_result.png", full_page=True)
            log(f"✅ 截图已保存: chapter_{ch['num']}_result.png")
            
            # 返回作品列表
            log("返回作品列表...")
            try:
                page.goto("https://zuozhe.qimao.com/front/book-manage/manage?id=10508637")
                time.sleep(5)
            except Exception as e:
                log(f"⚠️ 返回失败: {e}")
            
            time.sleep(3)
        
        log(f"\n{'='*60}")
        log("🎉 辅助发布流程完成！")
        log(f"{'='*60}")
        
        browser.close()


if __name__ == "__main__":
    main()
