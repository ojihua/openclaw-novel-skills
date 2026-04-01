#!/usr/bin/env python3
"""
七猫作者后台自动登录
自动填写信息并点击登录
"""

import os
import sys
import json
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / ".qimao_author_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_author_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "author_auto_login.log"

# 确保日志目录存在
LOGS_DIR.mkdir(exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('QimaoAuthorAutoLogin')


class QimaoAuthorAutoLogin:
    """七猫作者后台自动登录"""
    
    LOGIN_URL = "https://zuozhe.qimao.com/front/register-login/login?redirect=%2Ffront%2Findex"
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        logger.info("初始化完成")
    
    def login(self, phone: str, password: str) -> dict:
        """自动登录"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return {'success': False, 'message': '未安装playwright'}
        
        logger.info(f"开始登录: {phone}")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    slow_mo=50,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                page = context.new_page()
                
                print("="*70)
                print(" "*20 + "七猫作者后台登录")
                print("="*70)
                
                # 访问登录页
                print(f"\n访问: {self.LOGIN_URL}")
                page.goto(self.LOGIN_URL, wait_until='networkidle', timeout=60000)
                time.sleep(2)
                
                # 1. 点击"账号密码登录"
                print("\n[1/5] 切换到账号密码登录...")
                try:
                    tab = page.locator('.login-tab:has-text("账号密码登录"), text="账号密码登录"').first
                    tab.click()
                    print("✓ 已切换")
                    time.sleep(1)
                except Exception as e:
                    logger.warning(f"切换标签失败: {e}")
                
                # 2. 填写手机号
                print(f"\n[2/5] 填写手机号: {phone}")
                try:
                    phone_input = page.locator('input[placeholder="手机号"]').first
                    phone_input.fill(phone)
                    print("✓ 已填写")
                except Exception as e:
                    logger.error(f"填写手机号失败: {e}")
                    return {'success': False, 'message': '填写手机号失败'}
                
                # 3. 填写密码
                print(f"\n[3/5] 填写密码...")
                try:
                    password_input = page.locator('input[placeholder="密码"]').first
                    password_input.fill(password)
                    print("✓ 已填写")
                except Exception as e:
                    logger.error(f"填写密码失败: {e}")
                    return {'success': False, 'message': '填写密码失败'}
                
                # 4. 勾选协议
                print(f"\n[4/5] 勾选同意协议...")
                try:
                    # 点击checkbox的父元素
                    checkbox = page.locator('.el-checkbox__input').first
                    checkbox.click()
                    print("✓ 已勾选")
                    time.sleep(0.5)
                except Exception as e:
                    logger.warning(f"勾选协议失败: {e}")
                
                # 截图
                screenshot_path = SKILL_DIR / f"before_login_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"\n截图已保存: {screenshot_path}")
                
                # 5. 点击登录
                print(f"\n[5/5] 点击登录按钮...")
                try:
                    # 使用JavaScript点击
                    page.evaluate('''() => {
                        const btn = document.querySelector('.qm-btn.important.huge');
                        if (btn) btn.click();
                    }''')
                    print("✓ 已点击")
                except Exception as e:
                    logger.error(f"点击登录失败: {e}")
                
                # 等待登录结果
                print("\n等待登录结果...")
                time.sleep(5)
                
                # 检查登录状态
                current_url = page.url
                print(f"\n当前URL: {current_url}")
                
                if 'login' not in current_url.lower():
                    print("\n" + "="*70)
                    print("✓✓✓ 登录成功！ ✓✓✓")
                    print("="*70)
                    
                    # 获取cookies
                    cookies = context.cookies()
                    
                    # 保存cookies
                    with open(self.cookies_file, 'wb') as f:
                        pickle.dump(cookies, f)
                    
                    # 保存配置
                    config = {
                        'phone': phone,
                        'login_time': datetime.now().isoformat(),
                        'url': current_url,
                        'cookies_count': len(cookies)
                    }
                    with open(self.config_file, 'w', encoding='utf-8') as f:
                        json.dump(config, f, ensure_ascii=False, indent=2)
                    
                    # 截图
                    screenshot_path = SKILL_DIR / f"login_success_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    
                    print(f"\nCookies: {len(cookies)} 个")
                    print(f"Cookies文件: {self.cookies_file}")
                    print(f"截图: {screenshot_path}")
                    
                    # 保持浏览器打开
                    print("\n浏览器保持打开，您可以继续操作...")
                    print("按回车键关闭浏览器")
                    input()
                    
                    browser.close()
                    
                    return {
                        'success': True,
                        'phone': phone,
                        'url': current_url,
                        'cookies_count': len(cookies)
                    }
                else:
                    print("\n" + "="*70)
                    print("✗ 登录失败")
                    print("="*70)
                    
                    # 检查错误信息
                    try:
                        error = page.locator('.el-message__content, .error-msg').first.inner_text(timeout=3000)
                        print(f"错误信息: {error}")
                    except:
                        pass
                    
                    # 截图
                    screenshot_path = SKILL_DIR / f"login_failed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    
                    input("\n按回车键关闭浏览器...")
                    browser.close()
                    
                    return {'success': False, 'message': '登录失败'}
                
        except Exception as e:
            logger.error(f"登录异常: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'message': str(e)}


def main():
    login = QimaoAuthorAutoLogin()
    result = login.login('15867209881', 'lj164599')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
