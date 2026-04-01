#!/usr/bin/env python3
"""
七猫小说可恢复发布Agent
支持断点续传，从上一步继续
"""

import pickle
import json
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
STATE_FILE = BASE_DIR / ".publisher_state.json"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg, level="INFO"):
    ts = datetime.now().strftime('%H:%M:%S')
    icons = {"INFO": "ℹ️", "OK": "✅", "WARN": "⚠️", "ERROR": "❌"}
    print(f"[{ts}] {icons.get(level, 'ℹ️')} {msg}")


def load_state():
    """加载保存的状态"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"completed": [], "current": None, "last_action": None}


def save_state(state):
    """保存状态"""
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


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


def close_all_popups(page):
    """关闭所有弹窗"""
    try:
        for _ in range(3):
            try:
                page.click("text=我知道了", timeout=2000)
                time.sleep(0.5)
            except:
                break
        page.evaluate("""
            document.querySelectorAll('.el-dialog, .el-popover, .qm-pop, .modal, .driver-popover').forEach(el => el.remove());
            document.querySelectorAll('.el-overlay, .driver-overlay').forEach(el => el.style.display = 'none');
        """)
    except:
        pass


def main():
    log("=" * 60)
    log("七猫小说可恢复发布Agent")
    log("=" * 60)
    
    # 加载状态
    state = load_state()
    log(f"当前状态: 已完成{state['completed']}, 当前{state['current']}, 最后操作{state['last_action']}")
    
    # 加载章节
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
            save_cookies(context)
            log("登录成功")
        else:
            log("已自动登录")
        
        # 进入作品
        log("进入作品《天机秘录》...")
        time.sleep(3)
        close_all_popups(page)
        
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
            state["last_action"] = "start"
            save_state(state)
            
            close_all_popups(page)
            time.sleep(1)
            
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
            
            state["last_action"] = "clicked_new_chapter"
            save_state(state)
            
            log("等待编辑页面加载...")
            time.sleep(8)
            close_all_popups(page)
            
            # 填写标题
            log(f"填写标题: {ch['title']}")
            try:
                page.wait_for_selector("input[placeholder='请输入章节名称，最多20个字']", timeout=20000)
                page.fill("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("标题已填写")
            except Exception as e:
                log(f"标题填写失败: {e}")
                continue
            
            state["last_action"] = "filled_title"
            save_state(state)
            time.sleep(2)
            
            # 填写内容
            log(f"填写内容 ({len(ch['content'])}字符)...")
            try:
                page.wait_for_selector(".ql-editor", timeout=20000)
                escaped_content = ch['content'].replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
                result = page.evaluate(f"""
                    (function() {{
                        const editor = document.querySelector('.ql-editor');
                        if (editor) {{
                            editor.innerHTML = '';
                            const paragraphs = '{escaped_content}'.split('\\n').filter(p => p.trim());
                            paragraphs.forEach((text) => {{
                                const p = document.createElement('p');
                                p.innerText = text;
                                editor.appendChild(p);
                            }});
                            editor.dispatchEvent(new Event('input', {{bubbles: true}}));
                            return 'OK: ' + paragraphs.length + ' paragraphs';
                        }}
                        return 'FAIL';
                    }})();
                """)
                log(f"内容已填入: {result}")
            except Exception as e:
                log(f"内容填写失败: {e}")
                continue
            
            state["last_action"] = "filled_content"
            save_state(state)
            time.sleep(3)
            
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
            
            state["last_action"] = "clicked_save_draft"
            save_state(state)
            log("等待保存完成...")
            time.sleep(10)
            close_all_popups(page)
            
            # 点击立即发布
            log("点击立即发布...")
            try:
                page.evaluate("window.scrollTo(0, 0)")
                time.sleep(1)
                result = page.evaluate("""
                    (function() {
                        const btns = document.querySelectorAll('a');
                        for (let btn of btns) {
                            if (btn.textContent && btn.textContent.includes('立即发布')) {
                                btn.click();
                                return 'clicked';
                            }
                        }
                        return 'not found';
                    })();
                """)
                log(f"点击立即发布: {result}")
            except Exception as e:
                log(f"点击立即发布失败: {e}")
                continue
            
            state["last_action"] = "clicked_publish"
            save_state(state)
            log("等待发布完成...")
            time.sleep(10)
            close_all_popups(page)
            
            # 标记完成
            state["completed"].append(ch['num'])
            state["current"] = None
            state["last_action"] = "completed"
            save_state(state)
            
            log(f"第{ch['num']}章发布流程完成！")
            
            # 返回作品列表
            log("返回作品列表...")
            try:
                page.goto("https://zuozhe.qimao.com/front/book-manage/manage?id=10508637")
                time.sleep(5)
                close_all_popups(page)
            except Exception as e:
                log(f"返回失败: {e}")
            
            time.sleep(3)
        
        # 验证结果
        log("验证发布结果...")
        try:
            page.goto("https://zuozhe.qimao.com/front/book-manage/manage?id=10508637")
            time.sleep(5)
            close_all_popups(page)
            page.screenshot(path="final_result.png", full_page=True)
            log("截图已保存: final_result.png")
        except Exception as e:
            log(f"验证失败: {e}")
        
        log(f"\n{'='*60}")
        log(f"发布流程完成！已完成: {state['completed']}")
        log(f"{'='*60}")
        
        browser.close()


if __name__ == "__main__":
    main()
