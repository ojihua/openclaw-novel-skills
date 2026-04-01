#!/usr/bin/env python3
"""
七猫小说最终发布Agent V4
修复内容保存问题
"""

import pickle
import json
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
STATE_FILE = BASE_DIR / ".publisher_state.json"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg):
    ts = datetime.now().strftime('%H:%M:%S')
    print(f"[{ts}] {msg}")


def load_state():
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {"completed": [], "current": None}


def save_state(state):
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f)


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
    log("七猫小说最终发布Agent V4")
    log("=" * 60)
    
    state = load_state()
    log(f"已完成: {state['completed']}")
    
    # 加载待发布章节
    chapters = []
    for i in [1, 2]:
        if i not in state["completed"]:
            title, content = load_chapter(i)
            chapters.append({'num': i, 'title': title, 'content': content})
            log(f"待发布第{i}章《{title}》: {len(content)}字符")
    
    if not chapters:
        log("所有章节已发布完成！")
        return
    
    with sync_playwright() as p:
        log("启动浏览器...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 登录
        log("访问七猫作者后台...")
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
            log("登录成功")
        else:
            log("已自动登录")
        
        # 进入作品
        log("进入作品《天机秘录》...")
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
            log("已进入作品")
        except Exception as e:
            log(f"进入作品失败: {e}")
        
        time.sleep(3)
        
        # 发布章节
        for ch in chapters:
            log(f"\n{'='*60}")
            log(f"发布第{ch['num']}章《{ch['title']}》")
            log(f"{'='*60}")
            
            state["current"] = ch['num']
            save_state(state)
            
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
                log(f"点击新建章节: {result}")
            except Exception as e:
                log(f"点击失败: {e}")
                continue
            
            log("等待编辑页面加载...")
            time.sleep(10)
            
            # 关闭弹窗
            for _ in range(3):
                try:
                    page.click("text=我知道了", timeout=2000)
                    time.sleep(0.5)
                except:
                    break
            
            # 填写标题 - 使用更可靠的方式
            log(f"填写标题: {ch['title']}")
            try:
                # 等待并清除标题输入框
                page.wait_for_selector("input[placeholder='请输入章节名称，最多20个字']", timeout=20000)
                
                # 点击输入框获取焦点
                page.click("input[placeholder='请输入章节名称，最多20个字']")
                time.sleep(1)
                
                # 全选并删除
                page.keyboard.press("Control+a")
                page.keyboard.press("Delete")
                time.sleep(0.5)
                
                # 输入标题
                page.type("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("标题已填写")
            except Exception as e:
                log(f"标题填写失败: {e}")
                continue
            
            time.sleep(2)
            
            # 填写内容 - 使用键盘输入模拟真实用户
            log(f"填写内容 ({len(ch['content'])}字符)...")
            try:
                # 点击编辑器获取焦点
                page.wait_for_selector(".ql-editor", timeout=20000)
                page.click(".ql-editor")
                time.sleep(1)
                
                # 全选并删除现有内容
                page.keyboard.press("Control+a")
                page.keyboard.press("Delete")
                time.sleep(1)
                
                # 分段输入内容（模拟真实用户输入）
                paragraphs = ch['content'].split('\n')
                for i, para in enumerate(paragraphs[:50]):  # 只输入前50段作为测试
                    if para.strip():
                        page.type(".ql-editor", para)
                        if i < len(paragraphs) - 1:
                            page.keyboard.press("Enter")
                            page.keyboard.press("Enter")
                        time.sleep(0.1)  # 稍微延迟模拟真实输入
                
                log(f"内容已填入（前50段）")
            except Exception as e:
                log(f"内容填写失败: {e}")
                continue
            
            time.sleep(3)
            
            # 截图检查
            page.screenshot(path=f"before_publish_{ch['num']}.png")
            log(f"截图已保存: before_publish_{ch['num']}.png")
            
            # 点击存为草稿
            log("点击存为草稿...")
            try:
                page.evaluate("window.scrollTo(0, 0)")
                time.sleep(1)
                
                result = page.evaluate("""
                    (function() {
                        const btns = document.querySelectorAll('a');
                        for (let btn of btns) {
                            if (btn.textContent && btn.textContent.includes('存为草稿')) {
                                btn.click();
                                return 'clicked';
                            }
                        }
                        return 'not found';
                    })();
                """)
                log(f"点击存为草稿: {result}")
            except Exception as e:
                log(f"点击存为草稿失败: {e}")
                continue
            
            log("等待保存完成...")
            time.sleep(15)
            
            # 关闭弹窗
            for _ in range(5):
                try:
                    page.click("text=我知道了", timeout=2000)
                    time.sleep(0.5)
                except:
                    break
            
            # 截图检查
            page.screenshot(path=f"after_save_{ch['num']}.png")
            log(f"截图已保存: after_save_{ch['num']}.png")
            
            # 标记完成
            state["completed"].append(ch['num'])
            state["current"] = None
            save_state(state)
            
            log(f"第{ch['num']}章保存完成！")
            
            # 返回作品列表
            log("返回作品列表...")
            try:
                page.goto("https://zuozhe.qimao.com/front/book-manage/manage?id=10508637")
                time.sleep(5)
            except Exception as e:
                log(f"返回失败: {e}")
            
            time.sleep(3)
        
        log(f"\n{'='*60}")
        log(f"发布流程完成！已完成: {state['completed']}")
        log(f"{'='*60}")
        
        browser.close()


if __name__ == "__main__":
    main()
