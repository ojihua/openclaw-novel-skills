#!/usr/bin/env python3
"""
七猫小说智能发布系统 V2
支持Cookies自动加载和保存，实现无缝登录发布
"""

import json
import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# 配置
BASE_DIR = Path(__file__).parent
COOKIES_FILE = BASE_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = BASE_DIR / ".qimao_config.json"
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

# 账号信息
PHONE = "15867209881"
PASSWORD = "lj164599"

class QimaoPublisher:
    """七猫小说发布器"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.is_logged_in = False
    
    def load_cookies(self):
        """加载保存的cookies"""
        if COOKIES_FILE.exists():
            try:
                with open(COOKIES_FILE, 'rb') as f:
                    cookies = pickle.load(f)
                print(f"✅ 已加载Cookies: {len(cookies)}个")
                return cookies
            except Exception as e:
                print(f"⚠️ 加载Cookies失败: {e}")
        return None
    
    def save_cookies(self, cookies):
        """保存cookies"""
        try:
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            print(f"✅ Cookies已保存: {COOKIES_FILE}")
        except Exception as e:
            print(f"⚠️ 保存Cookies失败: {e}")
    
    def save_config(self, config):
        """保存配置"""
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            print(f"✅ 配置已保存: {CONFIG_FILE}")
        except Exception as e:
            print(f"⚠️ 保存配置失败: {e}")
    
    def check_login_status(self):
        """检查登录状态"""
        try:
            # 访问作者后台
            self.page.goto("https://zuozhe.qimao.com/")
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            # 检查页面内容
            page_content = self.page.content()
            
            # 如果页面包含登录相关元素，说明未登录
            if "登录" in page_content and "register-login" in self.page.url:
                print("⚠️ Cookies已失效，需要重新登录")
                return False
            
            # 如果页面包含作品管理相关元素，说明已登录
            if "作品管理" in page_content or "天机秘录" in page_content:
                print("✅ Cookies有效，已登录")
                return True
            
            print("⚠️ 登录状态未知，尝试重新登录")
            return False
            
        except Exception as e:
            print(f"⚠️ 检查登录状态失败: {e}")
            return False
    
    def do_login(self):
        """执行账号密码登录"""
        print("\n" + "="*60)
        print("开始账号密码登录")
        print("="*60)
        
        try:
            # 访问登录页面
            self.page.goto("https://zuozhe.qimao.com/front/register-login/login")
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            # 切换到账号密码登录
            print("[1/4] 切换到账号密码登录...")
            try:
                self.page.click("text=账号密码登录", timeout=5000)
                time.sleep(1)
            except:
                pass  # 可能已经在账号密码登录页面
            
            # 填写手机号
            print(f"[2/4] 填写手机号: {PHONE}")
            self.page.fill("input[placeholder='手机号']", PHONE, timeout=10000)
            time.sleep(0.5)
            
            # 填写密码
            print("[3/4] 填写密码...")
            self.page.fill("input[placeholder='密码']", PASSWORD, timeout=10000)
            time.sleep(0.5)
            
            # 勾选协议
            print("[4/4] 勾选协议并登录...")
            try:
                self.page.click("input[type='checkbox']", timeout=3000)
            except:
                pass
            
            # 点击登录
            self.page.click("a.qm-btn.important.huge", timeout=10000)
            
            # 等待登录完成
            print("等待登录完成...")
            time.sleep(3)
            
            # 检查是否登录成功
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            if "login" not in self.page.url and "register" not in self.page.url:
                print("✅ 登录成功！")
                
                # 保存cookies
                cookies = self.context.cookies()
                self.save_cookies(cookies)
                
                # 保存配置
                config = {
                    "phone": PHONE,
                    "login_time": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "cookies_count": len(cookies)
                }
                self.save_config(config)
                
                return True
            else:
                print("❌ 登录失败，可能需要手动完成验证码")
                return False
                
        except Exception as e:
            print(f"❌ 登录过程出错: {e}")
            return False
    
    def find_and_enter_book(self, book_name="天机秘录"):
        """找到并进入作品"""
        print(f"\n查找作品《{book_name}》...")
        
        try:
            # 等待作品列表加载
            self.page.wait_for_selector(".work-item, .book-item, [class*='work']", timeout=10000)
            
            # 查找作品
            if self.page.locator(f"text={book_name}").count() > 0:
                self.page.click(f"text={book_name}")
                print(f"✅ 找到并进入作品《{book_name}》")
                time.sleep(2)
                return True
            else:
                print(f"⚠️ 未找到作品《{book_name}》")
                return False
                
        except Exception as e:
            print(f"⚠️ 查找作品失败: {e}")
            return False
    
    def create_new_chapter(self, chapter_num, chapter_title, chapter_content):
        """创建新章节"""
        print(f"\n" + "="*60)
        print(f"发布第{chapter_num}章《{chapter_title}》")
        print("="*60)
        
        try:
            # 点击新建章节
            print("[1/4] 点击新建章节...")
            self.page.click("text=新建章节", timeout=10000)
            time.sleep(2)
            
            # 填写章节标题
            print(f"[2/4] 填写章节标题: {chapter_title}")
            self.page.fill("input[placeholder*='章节名称']", chapter_title, timeout=10000)
            time.sleep(1)
            
            # 填写章节内容
            print(f"[3/4] 填写章节内容: {len(chapter_content)}字符")
            
            # 找到编辑器并输入内容
            # 尝试多种编辑器选择器
            editor_selectors = [
                'div[contenteditable="true"]',
                '.ql-editor',
                '.ProseMirror',
                'textarea',
                '.editor-content'
            ]
            
            content_filled = False
            for selector in editor_selectors:
                try:
                    if self.page.locator(selector).count() > 0:
                        # 点击编辑器获取焦点
                        self.page.click(selector, timeout=5000)
                        time.sleep(0.5)
                        
                        # 输入内容
                        self.page.fill(selector, chapter_content, timeout=10000)
                        content_filled = True
                        print(f"  ✅ 使用编辑器: {selector}")
                        break
                except Exception as e:
                    continue
            
            if not content_filled:
                print("⚠️ 未能找到编辑器，尝试JavaScript注入...")
                self.page.evaluate(f"""
                    const editor = document.querySelector('div[contenteditable]') || 
                                   document.querySelector('.ql-editor') ||
                                   document.querySelector('.ProseMirror');
                    if (editor) {{
                        editor.innerHTML = '<p>' + {json.dumps(chapter_content)}.replace(/\\n/g, '</p><p>') + '</p>';
                        return 'Content set';
                    }}
                    return 'Editor not found';
                """)
            
            time.sleep(2)
            
            # 点击发布
            print("[4/4] 点击立即发布...")
            self.page.click("text=立即发布", timeout=10000)
            
            # 等待发布完成
            time.sleep(3)
            
            print(f"✅ 第{chapter_num}章《{chapter_title}》发布成功！")
            return True
            
        except Exception as e:
            print(f"❌ 发布章节失败: {e}")
            return False
    
    def publish_chapters(self, chapters_to_publish):
        """批量发布章节"""
        print("\n" + "="*60)
        print("七猫小说智能发布系统 V2")
        print("="*60)
        
        with sync_playwright() as p:
            # 启动浏览器
            print("\n启动浏览器...")
            self.browser = p.chromium.launch(headless=False)
            self.context = self.browser.new_context(viewport={'width': 1280, 'height': 800})
            self.page = self.context.new_page()
            
            # 加载cookies
            cookies = self.load_cookies()
            if cookies:
                self.context.add_cookies(cookies)
                print("✅ 已加载历史Cookies")
            
            # 检查登录状态
            print("\n检查登录状态...")
            if not self.check_login_status():
                # 需要重新登录
                if not self.do_login():
                    print("❌ 登录失败，请手动完成登录")
                    input("按回车键关闭浏览器...")
                    self.browser.close()
                    return
            
            # 进入作品《天机秘录》
            if not self.find_and_enter_book("天机秘录"):
                print("⚠️ 未找到作品，请检查作品名称")
                input("按回车键关闭浏览器...")
                self.browser.close()
                return
            
            # 发布章节
            success_count = 0
            for chapter_info in chapters_to_publish:
                chapter_num = chapter_info['num']
                chapter_title = chapter_info['title']
                chapter_content = chapter_info['content']
                
                if self.create_new_chapter(chapter_num, chapter_title, chapter_content):
                    success_count += 1
                
                time.sleep(2)
            
            # 总结
            print("\n" + "="*60)
            print(f"发布完成: {success_count}/{len(chapters_to_publish)} 章")
            print("="*60)
            
            # 保持浏览器打开
            input("\n按回车键关闭浏览器...")
            self.browser.close()
    
    def publish_single_chapter(self, chapter_file):
        """发布单个章节"""
        # 读取章节内容
        if not chapter_file.exists():
            print(f"❌ 章节文件不存在: {chapter_file}")
            return
        
        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 解析章节信息
        lines = content.split('\n')
        title_line = lines[0].strip()
        
        # 提取章节号和标题
        if ' ' in title_line:
            parts = title_line.split(' ', 1)
            chapter_num = parts[0].replace('第', '').replace('章', '')
            chapter_title = parts[1]
        else:
            chapter_num = "1"
            chapter_title = title_line
        
        chapter_content = '\n'.join(lines[1:]).strip()
        
        # 发布
        chapters = [{
            'num': chapter_num,
            'title': chapter_title,
            'content': chapter_content
        }]
        
        self.publish_chapters(chapters)


def main():
    """主函数"""
    publisher = QimaoPublisher()
    
    # 发布第1章
    chapter_file = CHAPTERS_DIR / "chapter_001.txt"
    publisher.publish_single_chapter(chapter_file)


if __name__ == "__main__":
    main()
