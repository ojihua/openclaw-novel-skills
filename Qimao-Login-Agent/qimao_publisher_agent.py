#!/usr/bin/env python3
"""
七猫小说智能发布Agent V3
修复Cookies管理问题，实现无缝登录发布
"""

import json
import pickle
import time
from pathlib import Path
from datetime import datetime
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


class QimaoPublisherAgent:
    """七猫小说智能发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.cookies_loaded = False
    
    def log(self, msg, level="INFO"):
        """打印日志"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        prefix = {"INFO": "ℹ️", "SUCCESS": "✅", "WARNING": "⚠️", "ERROR": "❌"}.get(level, "ℹ️")
        print(f"[{timestamp}] {prefix} {msg}")
    
    def load_cookies(self):
        """加载Cookies"""
        if not COOKIES_FILE.exists():
            self.log("Cookies文件不存在", "WARNING")
            return None
        
        try:
            with open(COOKIES_FILE, 'rb') as f:
                cookies = pickle.load(f)
            
            # 验证Cookies有效性
            now = datetime.now().timestamp()
            valid_cookies = []
            expired_count = 0
            
            for cookie in cookies:
                expiry = cookie.get('expires', cookie.get('expiry', None))
                if expiry and isinstance(expiry, (int, float)):
                    if expiry > now:
                        valid_cookies.append(cookie)
                    else:
                        expired_count += 1
                else:
                    # 没有过期时间的Cookie视为有效
                    valid_cookies.append(cookie)
            
            self.log(f"加载Cookies: {len(valid_cookies)}个有效, {expired_count}个过期", "SUCCESS")
            
            # 检查关键Token
            has_token = any(
                cookie.get('name', '').endswith('-token') 
                for cookie in valid_cookies
            )
            if has_token:
                self.log("找到认证Token", "SUCCESS")
            
            return valid_cookies
            
        except Exception as e:
            self.log(f"加载Cookies失败: {e}", "ERROR")
            return None
    
    def save_cookies(self, cookies):
        """保存Cookies"""
        try:
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            self.log(f"Cookies已保存 ({len(cookies)}个)", "SUCCESS")
        except Exception as e:
            self.log(f"保存Cookies失败: {e}", "ERROR")
    
    def check_login_status(self):
        """检查登录状态 - 通过检查页面元素"""
        try:
            # 等待页面加载
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            # 获取当前URL
            current_url = self.page.url
            self.log(f"当前URL: {current_url}")
            
            # 检查是否在登录页面
            if "login" in current_url or "register" in current_url:
                self.log("检测到登录页面，需要登录", "WARNING")
                return False
            
            # 检查页面内容 - 查找已登录的特征元素
            page_content = self.page.content()
            
            # 已登录的特征
            logged_in_indicators = [
                "作品管理",
                "新建章节",
                "作家交流区",
                "我的消息",
                "天机秘录"
            ]
            
            for indicator in logged_in_indicators:
                if indicator in page_content:
                    self.log(f"检测到登录特征: {indicator}", "SUCCESS")
                    return True
            
            # 检查是否有用户相关元素
            try:
                # 尝试查找用户头像或用户名
                if self.page.locator("text=与蝉对话").count() > 0:
                    self.log("检测到用户元素", "SUCCESS")
                    return True
            except:
                pass
            
            self.log("未检测到登录特征，可能需要登录", "WARNING")
            return False
            
        except Exception as e:
            self.log(f"检查登录状态失败: {e}", "ERROR")
            return False
    
    def do_login(self):
        """执行登录"""
        self.log("=" * 60)
        self.log("开始账号密码登录")
        self.log("=" * 60)
        
        try:
            # 访问登录页面
            self.page.goto("https://zuozhe.qimao.com/front/register-login/login")
            self.page.wait_for_load_state('networkidle', timeout=15000)
            
            # 切换到账号密码登录
            self.log("[1/5] 切换到账号密码登录...")
            try:
                # 尝试多种选择器
                selectors = [
                    "text=账号密码登录",
                    "tab:has-text('账号密码登录')",
                    "[role='tab']:has-text('账号密码登录')"
                ]
                for selector in selectors:
                    try:
                        if self.page.locator(selector).count() > 0:
                            self.page.click(selector, timeout=5000)
                            self.log(f"  使用选择器: {selector}")
                            break
                    except:
                        continue
            except Exception as e:
                self.log(f"  切换标签可能失败(可能已在该页面): {e}")
            
            time.sleep(1)
            
            # 填写手机号
            self.log(f"[2/5] 填写手机号: {PHONE}")
            self.page.fill("input[placeholder='手机号']", PHONE, timeout=10000)
            
            # 填写密码
            self.log("[3/5] 填写密码...")
            self.page.fill("input[placeholder='密码']", PASSWORD, timeout=10000)
            
            # 勾选协议
            self.log("[4/5] 勾选协议...")
            try:
                # 使用JavaScript点击checkbox
                self.page.evaluate("""
                    const checkbox = document.querySelector('input[type="checkbox"]');
                    if (checkbox && !checkbox.checked) {
                        checkbox.click();
                        return 'checked';
                    }
                    return 'already checked or not found';
                """)
            except Exception as e:
                self.log(f"  勾选协议可能失败: {e}")
            
            time.sleep(0.5)
            
            # 点击登录
            self.log("[5/5] 点击登录...")
            self.page.evaluate("""
                const loginBtn = document.querySelector('a.qm-btn.important.huge') ||
                                document.querySelector('button:has-text("登录")') ||
                                document.querySelector('[type="submit"]');
                if (loginBtn) {
                    loginBtn.click();
                    return 'clicked';
                }
                return 'not found';
            """)
            
            # 等待登录完成
            self.log("等待登录完成...")
            time.sleep(5)
            
            # 检查登录结果
            if self.check_login_status():
                self.log("登录成功！", "SUCCESS")
                
                # 保存新的Cookies
                cookies = self.context.cookies()
                self.save_cookies(cookies)
                
                # 更新配置
                config = {
                    "phone": PHONE,
                    "login_time": datetime.now().isoformat(),
                    "login_type": "auto",
                    "cookies_count": len(cookies)
                }
                with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                
                return True
            else:
                self.log("登录可能未完成，请手动完成", "WARNING")
                input("完成登录后按回车继续...")
                
                # 再次检查
                if self.check_login_status():
                    cookies = self.context.cookies()
                    self.save_cookies(cookies)
                    return True
                return False
                
        except Exception as e:
            self.log(f"登录过程出错: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return False
    
    def find_book(self, book_name):
        """查找作品"""
        self.log(f"\n查找作品《{book_name}》...")
        
        try:
            # 等待页面加载
            self.page.wait_for_timeout(3000)
            
            # 尝试多种方式查找
            selectors = [
                f"text={book_name}",
                f"a:has-text('{book_name}')",
                f"[class*='work']:has-text('{book_name}')",
                f"[class*='book']:has-text('{book_name}')",
                f"//a[contains(text(), '{book_name}')]"
            ]
            
            for selector in selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        self.page.click(selector, timeout=5000)
                        self.log(f"✅ 找到并点击作品《{book_name}》")
                        time.sleep(3)
                        return True
                except:
                    continue
            
            self.log("未自动找到作品，请手动点击", "WARNING")
            input("点击作品后按回车继续...")
            return True
            
        except Exception as e:
            self.log(f"查找作品出错: {e}", "ERROR")
            return False
    
    def publish_chapter(self, chapter_num, chapter_title, chapter_content):
        """发布章节"""
        self.log("\n" + "=" * 60)
        self.log(f"发布第{chapter_num}章《{chapter_title}》")
        self.log("=" * 60)
        
        try:
            # 点击新建章节
            self.log("[1/4] 点击新建章节...")
            try:
                self.page.click("text=新建章节", timeout=10000)
                self.log("✅ 已进入编辑页面")
            except:
                self.log("⚠️ 未找到新建章节按钮，请手动点击")
                input("点击后按回车继续...")
            
            time.sleep(3)
            
            # 填写标题
            self.log(f"[2/4] 填写标题: {chapter_title}")
            try:
                # 尝试多种标题输入框选择器
                title_selectors = [
                    "input[placeholder*='章节名称']",
                    "input[placeholder*='标题']",
                    "input[type='text']"
                ]
                for selector in title_selectors:
                    try:
                        if self.page.locator(selector).count() > 0:
                            self.page.fill(selector, chapter_title)
                            self.log(f"  ✅ 使用选择器: {selector}")
                            break
                    except:
                        continue
            except Exception as e:
                self.log(f"⚠️ 填写标题失败: {e}")
            
            time.sleep(1)
            
            # 填写内容
            self.log(f"[3/4] 填写内容 ({len(chapter_content)}字符)...")
            try:
                # 使用JavaScript直接设置编辑器内容
                escaped_content = chapter_content.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
                result = self.page.evaluate(f"""
                    (function() {{
                        // 尝试多种编辑器选择器
                        const editors = [
                            document.querySelector('div[contenteditable="true"]'),
                            document.querySelector('.ql-editor'),
                            document.querySelector('.ProseMirror'),
                            document.querySelector('textarea'),
                            document.querySelector('[class*="editor"]')
                        ];
                        
                        for (let editor of editors) {{
                            if (editor) {{
                                if (editor.tagName === 'TEXTAREA') {{
                                    editor.value = '{escaped_content}';
                                }} else if (editor.contentEditable === 'true') {{
                                    editor.innerText = '{escaped_content}';
                                }} else {{
                                    editor.innerHTML = '<p>' + '{escaped_content}'.replace(/\\n/g, '</p><p>') + '</p>';
                                }}
                                
                                // 触发事件
                                editor.dispatchEvent(new Event('input', {{ bubbles: true }}));
                                editor.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                
                                return 'Content set using: ' + editor.tagName;
                            }}
                        }}
                        return 'No editor found';
                    }})();
                """)
                self.log(f"  ✅ {result}")
            except Exception as e:
                self.log(f"⚠️ 填写内容失败: {e}")
            
            time.sleep(2)
            
            # 等待用户确认发布
            self.log("[4/4] 等待发布确认...")
            self.log("\n" + "=" * 60)
            self.log("✅ 第{}章《{}》已准备就绪！".format(chapter_num, chapter_title))
            self.log("=" * 60)
            self.log("请检查内容，然后点击'立即发布'按钮")
            self.log("=" * 60)
            
            input("\n发布完成后按回车继续...")
            return True
            
        except Exception as e:
            self.log(f"发布章节失败: {e}", "ERROR")
            return False
    
    def run(self, chapters_to_publish):
        """运行发布流程"""
        self.log("=" * 60)
        self.log("七猫小说智能发布Agent V3")
        self.log("=" * 60)
        
        with sync_playwright() as p:
            # 启动浏览器
            self.log("\n启动浏览器...")
            self.browser = p.chromium.launch(headless=False)
            self.context = self.browser.new_context(viewport={'width': 1400, 'height': 900})
            self.page = self.context.new_page()
            
            # 加载Cookies（在访问页面之前）
            cookies = self.load_cookies()
            if cookies:
                self.context.add_cookies(cookies)
                self.cookies_loaded = True
            
            # 访问作者后台
            self.log("\n访问七猫作者后台...")
            self.page.goto("https://zuozhe.qimao.com/")
            
            # 检查登录状态
            if not self.check_login_status():
                if not self.do_login():
                    self.log("登录失败，退出", "ERROR")
                    self.browser.close()
                    return
            
            # 进入作品
            if not self.find_book(BOOK_NAME):
                self.log("未找到作品，退出", "ERROR")
                self.browser.close()
                return
            
            # 发布章节
            success_count = 0
            for ch in chapters_to_publish:
                if self.publish_chapter(ch['num'], ch['title'], ch['content']):
                    success_count += 1
                time.sleep(2)
            
            # 总结
            self.log("\n" + "=" * 60)
            self.log(f"🎉 发布完成: {success_count}/{len(chapters_to_publish)} 章")
            self.log("=" * 60)
            
            input("\n按回车键关闭浏览器...")
            self.browser.close()


def load_chapter_data(chapter_num):
    """加载章节数据"""
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    with open(chapter_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    title_line = lines[0].strip()
    if ' ' in title_line:
        title = title_line.split(' ', 1)[1]
    else:
        title = title_line
    
    content = ''.join(lines[1:]).strip()
    
    return {'num': chapter_num, 'title': title, 'content': content}


def main():
    """主函数"""
    # 准备章节数据
    chapters = [
        load_chapter_data(1),
        load_chapter_data(2)
    ]
    
    # 运行发布Agent
    agent = QimaoPublisherAgent()
    agent.run(chapters)


if __name__ == "__main__":
    main()
