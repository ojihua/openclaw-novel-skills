#!/usr/bin/env python3
"""
七猫小说最终版发布Agent
基于验证有效的Cookies登录流程
"""

import pickle
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_chapter(num):
    """加载章节"""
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
    log("七猫小说发布Agent - 最终版")
    log("=" * 60)
    
    # 准备章节
    chapters = []
    for i in [1, 2]:
        title, content = load_chapter(i)
        chapters.append({'num': i, 'title': title, 'content': content})
        log(f"第{i}章《{title}》: {len(content)}字符")
    
    # 启动浏览器
    log("\n启动浏览器...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 加载Cookies
        with open(COOKIES_FILE, 'rb') as f:
            cookies = pickle.load(f)
        context.add_cookies(cookies)
        log(f"✅ 已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # Step 1: 访问作者后台
        log("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        time.sleep(5)
        
        # 检查登录状态
        if "login" in page.url:
            log("⚠️ 需要登录，正在自动登录...")
            
            # 填写账号密码
            page.fill("input[placeholder='手机号']", PHONE)
            page.fill("input[placeholder='密码']", PASSWORD)
            
            # 勾选协议并登录
            page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
            time.sleep(0.5)
            page.evaluate("document.querySelector('a.qm-btn.important.huge').click()")
            
            log("等待登录完成...")
            time.sleep(5)
            
            # 保存新Cookies
            new_cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(new_cookies, f)
            log(f"✅ 登录成功，Cookies已更新 ({len(new_cookies)}个)")
        else:
            log("✅ Cookies有效，已自动登录")
        
        # Step 2: 进入作品《天机秘录》
        log("\n进入作品《天机秘录》...")
        time.sleep(3)
        
        # 先关闭可能的弹窗
        try:
            page.evaluate("""
                (function() {
                    const pops = document.querySelectorAll('.el-dialog__wrapper, .qm-pop, .modal, .popup');
                    pops.forEach(p => { if(p) p.style.display = 'none'; });
                    return 'closed ' + pops.length + ' popups';
                })();
            """)
            time.sleep(1)
        except Exception as e:
            log(f"关闭弹窗: {e}")
        
        # 尝试点击作品
        clicked = False
        try:
            # 方法1: 直接JavaScript点击
            result = page.evaluate("""
                (function() {
                    const links = document.querySelectorAll('a, div, span');
                    for (let el of links) {
                        if (el.textContent && el.textContent.includes('天机秘录')) {
                            el.click();
                            return 'clicked: ' + el.tagName;
                        }
                    }
                    return 'not found';
                })();
            """)
            log(f"JS点击结果: {result}")
            if "clicked" in result:
                clicked = True
                time.sleep(3)
        except Exception as e:
            log(f"JS点击失败: {e}")
        
        if clicked:
            log("✅ 已进入作品")
        else:
            log("⚠️ 请手动点击《天机秘录》")
            input("点击后按回车...")
        
        time.sleep(3)
        
        # Step 3: 发布章节
        for ch in chapters:
            log("\n" + "=" * 60)
            log(f"发布第{ch['num']}章《{ch['title']}》")
            log("=" * 60)
            
            # 新建章节
            log("点击新建章节...")
            try:
                # 尝试JS点击
                result = page.evaluate("""
                    (function() {
                        const btns = document.querySelectorAll('a, button, div');
                        for (let el of btns) {
                            if (el.textContent && el.textContent.includes('新建章节')) {
                                el.click();
                                return 'clicked: ' + el.tagName;
                            }
                        }
                        return 'not found';
                    })();
                """)
                log(f"JS点击结果: {result}")
                if "clicked" in result:
                    log("✅ 进入编辑页面")
                else:
                    raise Exception("未找到按钮")
            except Exception as e:
                log(f"⚠️ 自动点击失败: {e}")
                log("请手动点击'新建章节'")
                input("点击后按回车...")
            
            time.sleep(3)
            
            # 填写标题
            log(f"填写标题: {ch['title']}")
            try:
                # 使用精确的选择器
                page.fill("input[placeholder='请输入章节名称，最多20个字']", ch['title'])
                log("✅ 标题已填写")
            except Exception as e:
                log(f"⚠️ 标准填写失败: {e}")
                # 使用JS填写
                title_escaped = ch['title'].replace("'", "\\'")
                result = page.evaluate(f"""
                    (function() {{
                        const inp = document.querySelector('input[placeholder="请输入章节名称，最多20个字"]');
                        if (inp) {{
                            inp.value = '{title_escaped}';
                            inp.dispatchEvent(new Event('input', {{bubbles: true}}));
                            inp.dispatchEvent(new Event('change', {{bubbles: true}}));
                            return 'filled';
                        }}
                        return 'not found';
                    }})();
                """)
                log(f"JS填写标题: {result}")
            
            time.sleep(1)
            
            # 填写内容
            log(f"填写内容 ({len(ch['content'])}字符)...")
            escaped = ch['content'].replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
            result = page.evaluate(f"""
                (function() {{
                    const editor = document.querySelector('.ql-editor');
                    if (editor) {{
                        // 清空并分段填入
                        editor.innerHTML = '';
                        const paras = '{escaped}'.split('\\n').filter(p => p.trim());
                        paras.forEach(text => {{
                            const p = document.createElement('p');
                            p.innerText = text;
                            editor.appendChild(p);
                        }});
                        // 触发事件
                        editor.dispatchEvent(new Event('input', {{bubbles: true}}));
                        editor.dispatchEvent(new Event('change', {{bubbles: true}}));
                        return 'OK: ' + paras.length + ' paragraphs';
                    }}
                    return 'FAIL: editor not found';
                }})();
            """)
            log(f"✅ 内容已填入: {result}")
            
            time.sleep(2)
            
            # 等待发布
            log("\n" + "=" * 60)
            log("✅ 章节准备完成！")
            log("请检查内容，然后点击'立即发布'")
            log("=" * 60)
            
            input("\n发布完成后按回车继续下一章...")
        
        # 完成
        log("\n" + "=" * 60)
        log("🎉 所有章节发布完成！")
        log("=" * 60)
        
        input("\n按回车关闭浏览器...")
        browser.close()


if __name__ == "__main__":
    main()
