#!/usr/bin/env python3
"""
七猫小说发布Agent - 调试专用版
专注于解决登录和发布问题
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
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

PHONE = "15867209881"
PASSWORD = "lj164599"


def log(msg, level="INFO"):
    """打印日志"""
    ts = datetime.now().strftime('%H:%M:%S')
    icons = {"INFO": "ℹ️", "OK": "✅", "WARN": "⚠️", "ERROR": "❌"}
    print(f"[{ts}] {icons.get(level, 'ℹ️')} {msg}")


def load_cookies():
    """加载Cookies"""
    if not COOKIES_FILE.exists():
        log("Cookies文件不存在", "WARN")
        return None
    
    with open(COOKIES_FILE, 'rb') as f:
        cookies = pickle.load(f)
    
    # 检查有效期
    now = datetime.now().timestamp()
    valid = [c for c in cookies if not (c.get('expires') and c['expires'] < now)]
    
    log(f"加载Cookies: {len(valid)}/{len(cookies)}个有效", "OK")
    return valid


def save_cookies(context):
    """保存Cookies"""
    cookies = context.cookies()
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies, f)
    log(f"Cookies已保存: {len(cookies)}个", "OK")


def check_login(page):
    """检查是否已登录"""
    url = page.url
    content = page.content()
    
    # 如果在登录页面
    if "login" in url or "register-login" in url:
        return False
    
    # 检查已登录特征
    indicators = ["作品管理", "新建章节", "天机秘录", "作家交流区"]
    for ind in indicators:
        if ind in content:
            log(f"检测到登录特征: {ind}", "OK")
            return True
    
    return False


def do_login(page):
    """执行登录"""
    log("=" * 50)
    log("开始登录流程")
    log("=" * 50)
    
    # 访问登录页
    page.goto("https://zuozhe.qimao.com/front/register-login/login")
    page.wait_for_timeout(3000)
    
    # 切换到账号密码登录
    try:
        page.click("text=账号密码登录", timeout=5000)
        log("切换到账号密码登录")
    except:
        log("可能已在账号密码页面")
    
    time.sleep(1)
    
    # 填写账号
    log(f"填写手机号: {PHONE}")
    page.fill("input[placeholder='手机号']", PHONE)
    time.sleep(0.5)
    
    # 填写密码
    log("填写密码")
    page.fill("input[placeholder='密码']", PASSWORD)
    time.sleep(0.5)
    
    # 勾选协议
    try:
        page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
        log("勾选协议")
    except:
        pass
    
    time.sleep(0.5)
    
    # 点击登录
    log("点击登录按钮")
    page.evaluate("document.querySelector('a.qm-btn.important.huge').click()")
    
    # 等待登录完成
    log("等待登录完成...")
    time.sleep(5)
    
    # 检查结果
    if check_login(page):
        log("登录成功！", "OK")
        return True
    else:
        log("登录可能未完成，请手动操作", "WARN")
        input("完成登录后按回车继续...")
        return check_login(page)


def find_book(page):
    """查找作品"""
    log(f"查找作品《天机秘录》...")
    
    page.wait_for_timeout(3000)
    
    # 尝试点击
    try:
        page.click("text=天机秘录", timeout=10000)
        log("找到并点击作品", "OK")
        time.sleep(3)
        return True
    except:
        log("未自动找到，请手动点击", "WARN")
        input("点击作品后按回车...")
        return True


def publish_chapter(page, num, title, content):
    """发布章节"""
    log("=" * 50)
    log(f"发布第{num}章《{title}》")
    log("=" * 50)
    
    # 点击新建章节
    log("点击新建章节...")
    try:
        page.click("text=新建章节", timeout=10000)
        log("进入编辑页面", "OK")
    except:
        log("请手动点击'新建章节'", "WARN")
        input("点击后按回车...")
    
    time.sleep(3)
    
    # 填写标题
    log(f"填写标题: {title}")
    try:
        page.fill("input[placeholder*='章节名称']", title)
    except:
        page.fill("input[type='text']", title)
    log("标题已填写", "OK")
    
    time.sleep(1)
    
    # 填写内容
    log(f"填写内容 ({len(content)}字符)...")
    
    # 使用JavaScript注入
    escaped = content.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
    result = page.evaluate(f"""
        (function() {{
            const editors = [
                document.querySelector('div[contenteditable="true"]'),
                document.querySelector('.ql-editor'),
                document.querySelector('textarea')
            ];
            for (let ed of editors) {{
                if (ed) {{
                    if (ed.tagName === 'TEXTAREA') ed.value = '{escaped}';
                    else ed.innerText = '{escaped}';
                    ed.dispatchEvent(new Event('input', {{bubbles:true}}));
                    return 'OK: ' + ed.tagName;
                }}
            }}
            return 'Not found';
        }})();
    """)
    log(f"注入结果: {result}")
    
    time.sleep(2)
    
    # 等待发布
    log("=" * 50)
    log("✅ 章节已准备就绪")
    log("请检查并点击'立即发布'")
    log("=" * 50)
    
    input("发布完成后按回车...")
    return True


def main():
    """主函数"""
    log("=" * 50)
    log("七猫小说发布Agent - 调试版")
    log("=" * 50)
    
    # 加载章节
    chapters = []
    for i in [1, 2]:
        f = CHAPTERS_DIR / f"chapter_{i:03d}.txt"
        if f.exists():
            with open(f, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            title = lines[0].strip().split(' ', 1)[1] if ' ' in lines[0] else lines[0].strip()
            content = ''.join(lines[1:]).strip()
            chapters.append({'num': i, 'title': title, 'content': content})
            log(f"加载第{i}章: {len(content)}字符")
    
    # 启动浏览器
    log("\n启动浏览器...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        
        # 加载Cookies
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log("Cookies已加载")
        
        page = context.new_page()
        
        # 访问并检查登录
        log("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        page.wait_for_timeout(5000)
        
        if not check_login(page):
            log("需要登录")
            if do_login(page):
                save_cookies(context)
        else:
            log("已自动登录", "OK")
        
        # 进入作品
        find_book(page)
        
        # 发布章节
        for ch in chapters:
            publish_chapter(page, ch['num'], ch['title'], ch['content'])
            time.sleep(2)
        
        log("\n" + "=" * 50)
        log("发布完成！")
        log("=" * 50)
        
        input("\n按回车关闭浏览器...")
        browser.close()


if __name__ == "__main__":
    main()
