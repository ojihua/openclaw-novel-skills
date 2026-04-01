#!/usr/bin/env python3
"""
七猫小说智能发布Agent V4
优化点：
1. 智能检测内容填入状态
2. 自动截图记录
3. 批量发布模式
4. 错误重试机制
5. 发布历史记录
6. 章节自动编号
"""

import json
import pickle
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = BASE_DIR / ".qimao_config.json"
HISTORY_FILE = BASE_DIR / ".publish_history.json"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

# 账号信息
PHONE = "15867209881"
PASSWORD = "lj164599"
BOOK_NAME = "天机秘录"

# 确保截图目录存在
SCREENSHOTS_DIR.mkdir(exist_ok=True)


class Logger:
    """日志记录器"""
    
    @staticmethod
    def info(msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ℹ️ {msg}")
    
    @staticmethod
    def success(msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ {msg}")
    
    @staticmethod
    def warning(msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ⚠️ {msg}")
    
    @staticmethod
    def error(msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ {msg}")
    
    @staticmethod
    def section(title):
        print(f"\n{'='*60}")
        print(f" {title}")
        print(f"{'='*60}")


class PublishHistory:
    """发布历史管理"""
    
    def __init__(self):
        self.history = self.load()
    
    def load(self):
        """加载历史记录"""
        if HISTORY_FILE.exists():
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {"chapters": [], "last_publish": None}
    
    def save(self):
        """保存历史记录"""
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def add(self, chapter_num, chapter_title, status, message=""):
        """添加发布记录"""
        record = {
            "chapter_num": chapter_num,
            "chapter_title": chapter_title,
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.history["chapters"].append(record)
        self.history["last_publish"] = datetime.now().isoformat()
        self.save()
    
    def is_published(self, chapter_num):
        """检查章节是否已发布"""
        for record in self.history["chapters"]:
            if record["chapter_num"] == chapter_num and record["status"] == "success":
                return True
        return False
    
    def get_stats(self):
        """获取发布统计"""
        total = len(self.history["chapters"])
        success = sum(1 for r in self.history["chapters"] if r["status"] == "success")
        failed = sum(1 for r in self.history["chapters"] if r["status"] == "failed")
        return {"total": total, "success": success, "failed": failed}


class QimaoAgentV4:
    """七猫小说发布Agent V4"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.history = PublishHistory()
        self.current_chapter = None
    
    def load_cookies(self):
        """加载Cookies"""
        if not COOKIES_FILE.exists():
            Logger.warning("Cookies文件不存在")
            return None
        
        try:
            with open(COOKIES_FILE, 'rb') as f:
                cookies = pickle.load(f)
            
            # 过滤过期Cookies
            now = datetime.now().timestamp()
            valid_cookies = []
            for cookie in cookies:
                expiry = cookie.get('expires', cookie.get('expiry'))
                if expiry and isinstance(expiry, (int, float)):
                    if expiry > now:
                        valid_cookies.append(cookie)
                else:
                    valid_cookies.append(cookie)
            
            Logger.success(f"加载Cookies: {len(valid_cookies)}个有效")
            return valid_cookies
        except Exception as e:
            Logger.error(f"加载Cookies失败: {e}")
            return None
    
    def save_cookies(self):
        """保存Cookies"""
        try:
            cookies = self.context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            Logger.success(f"Cookies已保存 ({len(cookies)}个)")
        except Exception as e:
            Logger.error(f"保存Cookies失败: {e}")
    
    def take_screenshot(self, name):
        """截图保存"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{name}.png"
            filepath = SCREENSHOTS_DIR / filename
            self.page.screenshot(path=str(filepath), full_page=True)
            Logger.info(f"截图已保存: {filename}")
            return str(filepath)
        except Exception as e:
            Logger.warning(f"截图失败: {e}")
            return None
    
    def check_login_status(self):
        """检查登录状态"""
        try:
            self.page.wait_for_load_state('networkidle', timeout=10000)
            url = self.page.url
            content = self.page.content()
            
            # 如果在登录页面
            if "login" in url or "register" in url:
                Logger.warning("检测到登录页面")
                return False
            
            # 检查登录特征
            indicators = ["作品管理", "新建章节", "作家交流区", "我的消息"]
            for indicator in indicators:
                if indicator in content:
                    Logger.success(f"登录有效，检测到: {indicator}")
                    return True
            
            # 检查用户元素
            try:
                if self.page.locator("text=与蝉对话").count() > 0:
                    Logger.success("登录有效，检测到用户元素")
                    return True
            except:
                pass
            
            Logger.warning("登录状态未知")
            return False
            
        except Exception as e:
            Logger.error(f"检查登录状态失败: {e}")
            return False
    
    def login(self, max_retries=3):
        """登录（带重试）"""
        for attempt in range(max_retries):
            Logger.section(f"登录尝试 {attempt + 1}/{max_retries}")
            
            try:
                self.page.goto("https://zuozhe.qimao.com/front/register-login/login")
                self.page.wait_for_load_state('networkidle', timeout=15000)
                
                # 切换到账号密码登录
                try:
                    self.page.click("text=账号密码登录", timeout=5000)
                    time.sleep(1)
                except:
                    pass
                
                # 填写账号密码
                Logger.info("填写账号密码...")
                self.page.fill("input[placeholder='手机号']", PHONE)
                self.page.fill("input[placeholder='密码']", PASSWORD)
                
                # 勾选协议
                try:
                    self.page.evaluate("document.querySelector('input[type=\"checkbox\"]').click()")
                except:
                    pass
                
                time.sleep(0.5)
                
                # 点击登录
                Logger.info("点击登录...")
                self.page.evaluate('document.querySelector("a.qm-btn.important.huge").click()')
                
                # 等待登录完成
                time.sleep(5)
                
                if self.check_login_status():
                    Logger.success("登录成功！")
                    self.save_cookies()
                    return True
                else:
                    Logger.warning("登录可能未完成，等待手动操作...")
                    self.take_screenshot("login_manual")
                    input("完成登录后按回车继续...")
                    
                    if self.check_login_status():
                        self.save_cookies()
                        return True
                
            except Exception as e:
                Logger.error(f"登录出错: {e}")
                self.take_screenshot(f"login_error_{attempt}")
        
        return False
    
    def find_book(self):
        """查找作品"""
        Logger.info(f"查找作品《{BOOK_NAME}》...")
        
        try:
            self.page.wait_for_timeout(3000)
            
            # 尝试多种选择器
            selectors = [
                f"text={BOOK_NAME}",
                f"a:has-text('{BOOK_NAME}')",
                f"[class*='work']:has-text('{BOOK_NAME}')"
            ]
            
            for selector in selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        self.page.click(selector)
                        Logger.success(f"找到作品《{BOOK_NAME}》")
                        time.sleep(3)
                        return True
                except:
                    continue
            
            Logger.warning("未自动找到作品，请手动点击")
            self.take_screenshot("book_not_found")
            input("点击作品后按回车继续...")
            return True
            
        except Exception as e:
            Logger.error(f"查找作品失败: {e}")
            return False
    
    def check_content_filled(self, expected_content):
        """检查内容是否成功填入"""
        try:
            # 获取编辑器内容
            actual_content = self.page.evaluate("""
                const editor = document.querySelector('div[contenteditable]') || 
                              document.querySelector('.ql-editor') ||
                              document.querySelector('textarea');
                return editor ? (editor.innerText || editor.value || '') : '';
            """)
            
            # 比较字数
            expected_len = len(expected_content)
            actual_len = len(actual_content)
            
            Logger.info(f"内容检查: 期望{expected_len}字符, 实际{actual_len}字符")
            
            # 如果实际字数达到期望的90%以上，认为成功
            if actual_len >= expected_len * 0.9:
                Logger.success("内容填入成功")
                return True
            else:
                Logger.warning(f"内容可能未完全填入 (仅{actual_len}/{expected_len})")
                return False
                
        except Exception as e:
            Logger.warning(f"内容检查失败: {e}")
            return False
    
    def fill_content(self, content, max_retries=3):
        """填写内容（带重试）"""
        for attempt in range(max_retries):
            Logger.info(f"填写内容尝试 {attempt + 1}/{max_retries}...")
            
            try:
                # 使用JavaScript注入内容
                escaped = content.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n')
                
                result = self.page.evaluate(f"""
                    (function() {{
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
                                    editor.value = '{escaped}';
                                }} else if (editor.contentEditable === 'true') {{
                                    editor.innerText = '{escaped}';
                                }} else {{
                                    editor.innerHTML = '<p>' + '{escaped}'.replace(/\\n/g, '</p><p>') + '</p>';
                                }}
                                
                                ['input', 'change', 'blur'].forEach(evt => {{
                                    editor.dispatchEvent(new Event(evt, {{ bubbles: true }}));
                                }});
                                
                                return 'Success: ' + editor.tagName;
                            }}
                        }}
                        return 'No editor found';
                    }})();
                """)
                
                Logger.info(f"注入结果: {result}")
                time.sleep(2)
                
                # 检查是否成功
                if self.check_content_filled(content):
                    return True
                
            except Exception as e:
                Logger.error(f"填写内容出错: {e}")
        
        return False
    
    def publish_chapter(self, chapter_num, chapter_title, chapter_content):
        """发布章节"""
        self.current_chapter = chapter_num
        
        Logger.section(f"发布第{chapter_num}章《{chapter_title}》")
        
        # 检查是否已发布
        if self.history.is_published(chapter_num):
            Logger.warning(f"第{chapter_num}章已发布过，跳过")
            return True
        
        try:
            # 点击新建章节
            Logger.info("点击新建章节...")
            try:
                self.page.click("text=新建章节", timeout=10000)
                Logger.success("进入编辑页面")
            except:
                Logger.warning("未找到新建章节按钮，请手动点击")
                self.take_screenshot("new_chapter_button")
                input("点击后按回车继续...")
            
            time.sleep(3)
            self.take_screenshot(f"chapter_{chapter_num}_editor")
            
            # 填写标题
            Logger.info(f"填写标题: {chapter_title}")
            try:
                self.page.fill("input[placeholder*='章节名称']", chapter_title)
            except:
                # 尝试其他选择器
                self.page.fill("input[type='text']", chapter_title)
            Logger.success("标题已填写")
            
            time.sleep(1)
            
            # 填写内容
            Logger.info(f"填写内容 ({len(chapter_content)}字符)...")
            if not self.fill_content(chapter_content):
                Logger.warning("自动填写内容可能失败，请手动检查")
                self.take_screenshot(f"chapter_{chapter_num}_content")
            
            time.sleep(2)
            self.take_screenshot(f"chapter_{chapter_num}_filled")
            
            # 等待用户确认
            Logger.section("准备发布")
            Logger.info(f"第{chapter_num}章《{chapter_title}》已准备就绪")
            Logger.info("请检查标题和内容，然后点击'立即发布'")
            
            input("\n发布完成后按回车继续...")
            
            # 记录发布历史
            self.history.add(chapter_num, chapter_title, "success")
            Logger.success(f"第{chapter_num}章发布完成")
            
            return True
            
        except Exception as e:
            Logger.error(f"发布章节失败: {e}")
            self.history.add(chapter_num, chapter_title, "failed", str(e))
            self.take_screenshot(f"chapter_{chapter_num}_error")
            return False
    
    def run(self, start_chapter=1, end_chapter=2):
        """运行发布流程"""
        Logger.section("七猫小说智能发布Agent V4")
        
        # 显示发布历史
        stats = self.history.get_stats()
        Logger.info(f"发布历史: 总计{stats['total']}章, 成功{stats['success']}章, 失败{stats['failed']}章")
        
        # 加载章节
        chapters = []
        for num in range(start_chapter, end_chapter + 1):
            chapter_file = CHAPTERS_DIR / f"chapter_{num:03d}.txt"
            if chapter_file.exists():
                with open(chapter_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                title_line = lines[0].strip()
                title = title_line.split(' ', 1)[1] if ' ' in title_line else title_line
                content = ''.join(lines[1:]).strip()
                
                chapters.append({
                    'num': num,
                    'title': title,
                    'content': content
                })
                Logger.info(f"加载第{num}章《{title}》: {len(content)}字符")
            else:
                Logger.warning(f"第{num}章文件不存在: {chapter_file}")
        
        if not chapters:
            Logger.error("没有可发布的章节")
            return
        
        # 启动浏览器
        with sync_playwright() as p:
            Logger.info("启动浏览器...")
            self.browser = p.chromium.launch(headless=False)
            self.context = self.browser.new_context(viewport={'width': 1400, 'height': 900})
            
            # 加载Cookies
            cookies = self.load_cookies()
            if cookies:
                self.context.add_cookies(cookies)
            
            self.page = self.context.new_page()
            
            # 访问作者后台
            Logger.info("访问七猫作者后台...")
            self.page.goto("https://zuozhe.qimao.com/")
            
            # 检查登录状态
            if not self.check_login_status():
                if not self.login():
                    Logger.error("登录失败，退出")
                    self.browser.close()
                    return
            
            # 进入作品
            if not self.find_book():
                Logger.error("未找到作品，退出")
                self.browser.close()
                return
            
            # 发布章节
            success_count = 0
            for ch in chapters:
                if self.publish_chapter(ch['num'], ch['title'], ch['content']):
                    success_count += 1
                time.sleep(2)
            
            # 总结
            Logger.section("发布完成")
            Logger.success(f"成功发布: {success_count}/{len(chapters)} 章")
            
            stats = self.history.get_stats()
            Logger.info(f"累计发布: {stats['success']}章成功, {stats['failed']}章失败")
            
            input("\n按回车键关闭浏览器...")
            self.browser.close()


def main():
    """主函数"""
    import sys
    
    # 解析命令行参数
    start_chapter = 1
    end_chapter = 2
    
    if len(sys.argv) >= 2:
        start_chapter = int(sys.argv[1])
    if len(sys.argv) >= 3:
        end_chapter = int(sys.argv[2])
    
    agent = QimaoAgentV4()
    agent.run(start_chapter, end_chapter)


if __name__ == "__main__":
    main()
