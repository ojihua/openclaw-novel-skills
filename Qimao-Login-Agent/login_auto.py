#!/usr/bin/env python3
"""
七猫小说自动化登录
使用Playwright自动完成登录流程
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
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "login.log"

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
logger = logging.getLogger('QimaoLogin')


class QimaoAutoLogin:
    """七猫小说自动化登录"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说自动化登录初始化完成")
    
    def login(self, phone: str, password: str) -> dict:
        """
        自动化登录七猫小说
        """
        try:
            from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
        except ImportError:
            return {
                'success': False,
                'message': '未安装playwright，请运行: pip install playwright'
            }
        
        logger.info(f"开始自动化登录，手机号: {phone}")
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                logger.info("启动Chromium浏览器...")
                browser = p.chromium.launch(
                    headless=False,  # 有头模式
                    slow_mo=100
                )
                
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                page = context.new_page()
                
                # 访问七猫小说
                logger.info("访问七猫小说...")
                page.goto("https://www.qimao.com/", wait_until='networkidle', timeout=60000)
                time.sleep(2)
                
                # 查找并点击登录按钮
                logger.info("查找登录按钮...")
                try:
                    # 尝试多种选择器
                    login_selectors = [
                        'text=登录',
                        'text=立即登录',
                        '.login-btn',
                        'a[href*="login"]',
                        '[data-testid="login"]',
                        '.header-login',
                    ]
                    
                    login_clicked = False
                    for selector in login_selectors:
                        try:
                            if page.locator(selector).first.is_visible(timeout=3000):
                                page.locator(selector).first.click()
                                logger.info(f"点击登录按钮: {selector}")
                                login_clicked = True
                                break
                        except:
                            continue
                    
                    if not login_clicked:
                        logger.warning("未找到登录按钮，可能需要手动点击")
                        # 截图查看页面
                        page.screenshot(path=str(self.skill_dir / "page_before_login.png"))
                except Exception as e:
                    logger.error(f"点击登录按钮失败: {e}")
                
                # 等待登录弹窗或页面
                time.sleep(3)
                
                # 查找手机号输入框
                logger.info("查找手机号输入框...")
                phone_input = None
                phone_selectors = [
                    'input[type="tel"]',
                    'input[placeholder*="手机号"]',
                    'input[name="phone"]',
                    'input[data-testid="phone"]',
                ]
                
                for selector in phone_selectors:
                    try:
                        if page.locator(selector).first.is_visible(timeout=3000):
                            phone_input = page.locator(selector).first
                            break
                    except:
                        continue
                
                if phone_input:
                    phone_input.fill(phone)
                    logger.info(f"已填写手机号: {phone}")
                else:
                    logger.warning("未找到手机号输入框")
                
                # 查找密码输入框
                logger.info("查找密码输入框...")
                password_input = None
                password_selectors = [
                    'input[type="password"]',
                    'input[placeholder*="密码"]',
                    'input[name="password"]',
                ]
                
                for selector in password_selectors:
                    try:
                        if page.locator(selector).first.is_visible(timeout=3000):
                            password_input = page.locator(selector).first
                            break
                    except:
                        continue
                
                if password_input:
                    password_input.fill(password)
                    logger.info("已填写密码")
                else:
                    logger.warning("未找到密码输入框")
                
                # 查找登录提交按钮
                logger.info("查找登录提交按钮...")
                submit_selectors = [
                    'button[type="submit"]',
                    'text=登录',
                    'text=立即登录',
                    '.submit-btn',
                ]
                
                for selector in submit_selectors:
                    try:
                        if page.locator(selector).first.is_visible(timeout=3000):
                            page.locator(selector).first.click()
                            logger.info(f"点击提交按钮: {selector}")
                            break
                    except:
                        continue
                
                # 等待登录完成
                logger.info("等待登录完成...")
                time.sleep(5)
                
                # 检查登录结果
                current_url = page.url
                logger.info(f"当前URL: {current_url}")
                
                # 截图
                screenshot_path = self.skill_dir / f"login_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"截图已保存: {screenshot_path}")
                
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
                    'login_type': 'auto',
                    'url': current_url,
                    'cookies_count': len(cookies)
                }
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                logger.info(f"配置已保存: {self.config_file}")
                
                # 关闭浏览器
                browser.close()
                
                # 判断是否登录成功
                if 'login' not in current_url or len(cookies) > 0:
                    return {
                        'success': True,
                        'platform': 'qimao',
                        'phone': phone,
                        'message': '登录成功',
                        'url': current_url,
                        'cookies_count': len(cookies),
                        'cookies_file': str(self.cookies_file),
                        'screenshot': str(screenshot_path)
                    }
                else:
                    return {
                        'success': False,
                        'platform': 'qimao',
                        'phone': phone,
                        'message': '登录可能失败，请检查截图',
                        'url': current_url,
                        'cookies_count': len(cookies),
                        'screenshot': str(screenshot_path)
                    }
                
        except Exception as e:
            logger.error(f"登录异常: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'platform': 'qimao',
                'phone': phone,
                'message': f'登录异常: {str(e)}'
            }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说自动化登录')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', required=True, help='密码')
    
    args = parser.parse_args()
    
    login = QimaoAutoLogin()
    result = login.login(args.phone, args.password)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
