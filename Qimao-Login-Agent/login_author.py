#!/usr/bin/env python3
"""
七猫作者后台登录
登录地址: https://zuozhe.qimao.com/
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
LOG_FILE = LOGS_DIR / "author_login.log"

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
logger = logging.getLogger('QimaoAuthorLogin')


class QimaoAuthorLogin:
    """七猫作者后台登录"""
    
    LOGIN_URL = "https://zuozhe.qimao.com/front/register-login/login?redirect=%2Ffront%2Findex"
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        logger.info("七猫作者后台登录初始化")
    
    def login(self, phone: str, password: str) -> dict:
        """登录七猫作者后台"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return {'success': False, 'message': '未安装playwright'}
        
        logger.info(f"开始登录，手机号: {phone}")
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                browser = p.chromium.launch(
                    headless=False,
                    slow_mo=100,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                page = context.new_page()
                
                # 访问登录页面
                print(f"\n访问登录页面: {self.LOGIN_URL}")
                page.goto(self.LOGIN_URL, wait_until='networkidle', timeout=60000)
                time.sleep(2)
                
                # 截图
                screenshot_path = SKILL_DIR / f"login_page_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"登录页面截图: {screenshot_path}")
                
                # 切换到账号密码登录
                print("\n切换到账号密码登录...")
                try:
                    # 点击"账号密码登录"标签
                    tab = page.locator('text=账号密码登录').first
                    if tab.is_visible(timeout=5000):
                        tab.click()
                        print("✓ 已切换到账号密码登录")
                        time.sleep(1)
                except Exception as e:
                    logger.warning(f"切换标签失败: {e}")
                
                # 填写手机号
                print(f"填写手机号: {phone}")
                try:
                    phone_input = page.locator('input[placeholder="手机号"]').first
                    phone_input.fill(phone)
                    print("✓ 手机号已填写")
                except Exception as e:
                    logger.error(f"填写手机号失败: {e}")
                
                # 填写密码
                print("填写密码...")
                try:
                    password_input = page.locator('input[placeholder="密码"]').first
                    password_input.fill(password)
                    print("✓ 密码已填写")
                except Exception as e:
                    logger.error(f"填写密码失败: {e}")
                
                # 勾选同意协议
                print("勾选同意协议...")
                try:
                    # 找到checkbox的父元素点击
                    checkbox = page.locator('.el-checkbox').first
                    if checkbox.is_visible(timeout=3000):
                        checkbox.click()
                        print("✓ 已勾选同意协议")
                        time.sleep(0.5)
                except Exception as e:
                    logger.warning(f"勾选协议失败: {e}")
                
                # 截图
                screenshot_path = SKILL_DIR / f"login_filled_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"填写后截图: {screenshot_path}")
                
                # 点击登录按钮
                print("\n点击登录按钮...")
                try:
                    login_btn = page.locator('a:has-text("登录")').first
                    if login_btn.is_visible(timeout=5000):
                        login_btn.click()
                        print("✓ 已点击登录")
                except Exception as e:
                    logger.error(f"点击登录失败: {e}")
                
                # 等待登录结果
                print("\n等待登录结果...")
                time.sleep(5)
                
                # 获取当前状态
                current_url = page.url
                title = page.title()
                
                print(f"\n当前URL: {current_url}")
                print(f"页面标题: {title}")
                
                # 检查是否登录成功
                if 'login' not in current_url.lower():
                    print("\n✓ 登录成功！")
                    
                    # 获取cookies
                    cookies = context.cookies()
                    logger.info(f"获取到 {len(cookies)} 个cookies")
                    
                    # 保存cookies
                    with open(self.cookies_file, 'wb') as f:
                        pickle.dump(cookies, f)
                    logger.info(f"Cookies已保存: {self.cookies_file}")
                    
                    # 保存配置
                    config = {
                        'phone': phone,
                        'login_time': datetime.now().isoformat(),
                        'url': current_url,
                        'title': title,
                        'cookies_count': len(cookies)
                    }
                    with open(self.config_file, 'w', encoding='utf-8') as f:
                        json.dump(config, f, ensure_ascii=False, indent=2)
                    logger.info(f"配置已保存: {self.config_file}")
                    
                    # 截图
                    screenshot_path = SKILL_DIR / f"login_success_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    logger.info(f"成功截图: {screenshot_path}")
                    
                    # 保持浏览器打开，让用户操作
                    print("\n" + "="*70)
                    print("登录成功！浏览器保持打开")
                    print("="*70)
                    input("\n按回车键关闭浏览器...")
                    
                    browser.close()
                    
                    return {
                        'success': True,
                        'phone': phone,
                        'url': current_url,
                        'cookies_count': len(cookies)
                    }
                else:
                    print("\n✗ 登录可能失败，仍在登录页面")
                    
                    # 截图
                    screenshot_path = SKILL_DIR / f"login_failed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    logger.info(f"失败截图: {screenshot_path}")
                    
                    # 检查是否有错误信息
                    error_text = page.locator('.el-form-item__error, .error-message, [class*="error"]').first
                    if error_text.is_visible(timeout=3000):
                        error_msg = error_text.inner_text(timeout=1000)
                        print(f"错误信息: {error_msg}")
                    
                    input("\n按回车键关闭浏览器...")
                    browser.close()
                    
                    return {
                        'success': False,
                        'message': '登录失败，仍在登录页面'
                    }
                
        except Exception as e:
            logger.error(f"登录异常: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'message': f'登录异常: {str(e)}'
            }
    
    def check_status(self) -> dict:
        """检查登录状态"""
        if not self.cookies_file.exists():
            return {'logged_in': False, 'message': '未登录'}
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            return {
                'logged_in': True,
                'phone': config.get('phone'),
                'login_time': config.get('login_time'),
                'cookies_count': len(cookies)
            }
        except Exception as e:
            return {'logged_in': False, 'message': f'检查失败: {e}'}


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫作者后台登录')
    parser.add_argument('--phone', default='15867209881', help='手机号')
    parser.add_argument('--password', default='lj164599', help='密码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    
    args = parser.parse_args()
    
    login = QimaoAuthorLogin()
    
    if args.status:
        result = login.check_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        result = login.login(args.phone, args.password)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
