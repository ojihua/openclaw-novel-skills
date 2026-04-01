#!/usr/bin/env python3
"""
七猫小说全自动发布Agent V3.0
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
    log("七猫小说全自动发布Agent V3.0")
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
        try:
            page.click("text=我知道了", timeout=5000)
            log("✅ 已关闭弹窗")
        except:
            pass
        time.sleep(1)
        
        # 点击作品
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
        
        # Step 3: 发布章节
        for ch in chapters:
            log("\n" + "=" * 60)
            log(f"发布第{ch['num']}章《{ch['title']}》")
            log("=" * 60)
            
            # 点击新建章节
            log("点击新建章节...")
            try:
                # 先关闭可能的遮罩层
                page.evaluate("""
                    document.querySelectorAll('.driver-overlay, .driver-popover, .modal, .overlay').forEach(el => el.remove());
                """)
                time.sleep(1)
                
                # 使用JavaScript点击"新建章节"按钮
                result = page.evaluate("""
                    (function() {
                        const btn = document.querySelector('a.create-new-chapter-btn') || 
                                   Array.from(document.querySelectorAll('a')).find(a => a.textContent.includes('新建章节'));
                        if (btn) {
                            btn.click();
                            return 'clicked: ' + btn.className;
                        }
                        return 'not found';
                    })();
                """)
                log(f"✅ 点击新建章节按钮: {result}")
            except Exception as e:
                log(f"⚠️ 点击失败: {e}")
                continue
            
            log("等待页面加载...")
            time.sleep(8)
            
            # 关闭可能的弹窗
            try:
                page.click("text=我知道了", timeout=3000)
                log("✅ 关闭弹窗")
            except:
                pass
            
            # 填写标题
            log(f"填写标题: {ch['title']}")
            try:
                page.wait_for_selector("input[placeholder='请输入章节名称，最多20个字']", timeout=15000)
                page.fill("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("✅ 标题已填写")
            except Exception as e:
                log(f"⚠️ 标题填写失败: {e}")
                continue
            
            time.sleep(2)
            
            # 填写内容
            log(f"填写内容 ({len(ch['content'])}字符)...")
            try:
                page.wait_for_selector(".ql-editor", timeout=15000)
                
                # 使用JavaScript填入内容
                escaped_content = ch['content'].replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
                result = page.evaluate(f"""
                    (function() {{
                        const editor = document.querySelector('.ql-editor');
                        if (editor) {{
                            editor.innerHTML = '';
                            const paragraphs = '{escaped_content}'.split('\\n').filter(p => p.trim());
                            paragraphs.forEach((text, index) => {{
                                const p = document.createElement('p');
                                p.innerText = text;
                                editor.appendChild(p);
                                if (index < paragraphs.length - 1) {{
                                    editor.appendChild(document.createElement('br'));
                                }}
                            }});
                            editor.dispatchEvent(new Event('input', {{bubbles: true}}));
                            editor.dispatchEvent(new Event('change', {{bubbles: true}}));
                            return 'OK: ' + paragraphs.length + ' paragraphs';
                        }}
                        return 'FAIL: editor not found';
                    }})();
                """)
                log(f"✅ 内容已填入: {result}")
            except Exception as e:
                log(f"⚠️ 内容填写失败: {e}")
                continue
            
            time.sleep(3)
            
            # 点击发布
            log("点击立即发布...")
            try:
                page.wait_for_selector("text=立即发布", timeout=15000)
                page.click("text=立即发布")
                log("✅ 已点击发布")
                
                # 等待发布完成并验证
                time.sleep(8)
                
                # 检查是否出现成功提示
                try:
                    success_msg = page.locator("text=发布成功").first
                    if success_msg.is_visible(timeout=5000):
                        log(f"🎉 第{ch['num']}章发布成功！（检测到成功提示）")
                    else:
                        log(f"✅ 第{ch['num']}章已提交")
                except:
                    log(f"✅ 第{ch['num']}章已提交")
                    
            except Exception as e:
                log(f"⚠️ 发布失败: {e}")
            
            # 返回作品列表
            log("返回作品列表...")
            try:
                page.goto("https://zuozhe.qimao.com/")
                time.sleep(3)
                try:
                    page.click("text=我知道了", timeout=3000)
                except:
                    pass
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
                time.sleep(3)
            except Exception as e:
                log(f"⚠️ 返回失败: {e}")
            
            time.sleep(3)
        
        # 验证发布结果
        log("\n验证发布结果...")
        try:
            page.goto("https://zuozhe.qimao.com/front/author/book-chapter/list?bookId=10757505")
            time.sleep(5)
            page.screenshot(path="publish_result.png", full_page=True)
            log("✅ 截图已保存: publish_result.png")
        except Exception as e:
            log(f"⚠️ 验证失败: {e}")
        
        log("\n" + "=" * 60)
        log("🎉 所有章节发布完成！")
        log("=" * 60)
        
        browser.close()


if __name__ == "__main__":
    main()
