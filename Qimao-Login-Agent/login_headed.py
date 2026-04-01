#!/usr/bin/env python3
"""
七猫小说有头浏览器登录
与发布的skill使用相同的浏览器环境
"""

import os
import sys
import json
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime

# 技能根目录（确保独立）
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

# 七猫小说配置
QIMAO_LOGIN_URL = "https://www.qimao.com/"
QIMAO_AUTHOR_URL = "https://www.qimao.com/"

# 导入playwright
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.error("未安装playwright，请运行: pip install playwright")


class QimaoHeadedLogin:
    """七猫小说有头浏览器登录"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说有头浏览器登录初始化完成")
        logger.info(f"技能目录: {self.skill_dir}")
        logger.info(f"Cookies文件: {self.cookies_file}")
    
    def login_with_password(self, phone: str, password: str, headed: bool = True) -> dict:
        """
        密码登录（有头浏览器）
        
        Args:
            phone: 手机号
            password: 密码
            headed: 是否使用有头浏览器
        """
        if not PLAYWRIGHT_AVAILABLE:
            return {
                'success': False,
                'platform': 'qimao',
                'message': '未安装playwright，请运行: pip install playwright'
            }
        
        logger.info(f"开始密码登录七猫小说，手机号: {phone}")
        logger.info(f"使用{'有头' if headed else '无头'}浏览器")
        
        try:
            with sync_playwright() as p:
                # 启动浏览器（有头模式）
                browser = p.chromium.launch(
                    headless=not headed,
                    slow_mo=100  # 减慢操作速度，便于观察
                )
                
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                page = context.new_page()
                
                # 访问登录页面
                logger.info(f"访问登录页面: {QIMAO_LOGIN_URL}")
                page.goto(QIMAO_LOGIN_URL, wait_until='networkidle', timeout=30000)
                
                # 等待页面加载
                time.sleep(2)
                
                logger.info("页面已加载，准备填写登录信息")
                
                # 截图查看页面状态
                if headed:
                    screenshot_path = self.skill_dir / "login_page.png"
                    page.screenshot(path=str(screenshot_path))
                    logger.info(f"页面截图已保存: {screenshot_path}")
                
                # 查找登录表单
                try:
                    # 等待登录表单加载
                    page.wait_for_selector('input[type="tel"], input[placeholder*="手机号"], input[name="phone"]', timeout=10000)
                    logger.info("找到手机号输入框")
                except PlaywrightTimeout:
                    logger.warning("未找到手机号输入框，尝试其他选择器")
                    # 尝试点击登录按钮
                    try:
                        login_btn = page.locator('text=登录, text=立即登录, .login-btn, a[href*="login"]').first
                        if login_btn:
                            login_btn.click()
                            time.sleep(2)
                    except:
                        pass
                
                # 填写手机号
                try:
                    phone_input = page.locator('input[type="tel"], input[placeholder*="手机号"], input[name="phone"]').first
                    phone_input.fill(phone)
                    logger.info(f"已填写手机号: {phone}")
                    time.sleep(1)
                except Exception as e:
                    logger.error(f"填写手机号失败: {e}")
                    if headed:
                        input("请手动填写手机号后按回车继续...")
                
                # 填写密码
                try:
                    password_input = page.locator('input[type="password"], input[placeholder*="密码"]').first
                    password_input.fill(password)
                    logger.info("已填写密码")
                    time.sleep(1)
                except Exception as e:
                    logger.error(f"填写密码失败: {e}")
                    if headed:
                        input("请手动填写密码后按回车继续...")
                
                # 点击登录按钮
                try:
                    submit_btn = page.locator('button[type="submit"], .login-submit, text=登录, text=立即登录').first
                    submit_btn.click()
                    logger.info("已点击登录按钮")
                except Exception as e:
                    logger.error(f"点击登录按钮失败: {e}")
                    if headed:
                        input("请手动点击登录按钮，登录成功后按回车继续...")
                
                # 等待登录完成
                logger.info("等待登录完成...")
                time.sleep(5)
                
                # 检查登录结果
                current_url = page.url
                logger.info(f"当前URL: {current_url}")
                
                # 截图保存
                screenshot_path = self.skill_dir / "login_result.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"登录结果截图已保存: {screenshot_path}")
                
                # 判断是否登录成功
                if 'login' not in current_url.lower() or 'author' in current_url:
                    # 登录成功
                    logger.info("登录成功！")
                    
                    # 获取cookies
                    cookies = context.cookies()
                    self.save_cookies(cookies)
                    
                    # 保存配置
                    self.save_config({
                        'phone': phone,
                        'login_time': datetime.now().isoformat(),
                        'login_type': 'password',
                        'login_url': current_url
                    })
                    
                    # 获取用户信息
                    user_info = {}
                    try:
                        # 尝试获取页面上的用户信息
                        user_name_elem = page.locator('.user-name, .author-name, .nickname').first
                        if user_name_elem:
                            user_info['name'] = user_name_elem.inner_text()
                    except:
                        pass
                    
                    browser.close()
                    
                    return {
                        'success': True,
                        'platform': 'qimao',
                        'phone': phone,
                        'message': '登录成功',
                        'url': current_url,
                        'user_info': user_info,
                        'cookies_file': str(self.cookies_file),
                        'screenshot': str(screenshot_path)
                    }
                else:
                    # 登录失败
                    logger.error("登录失败，仍在登录页面")
                    
                    # 检查错误信息
                    error_msg = ""
                    try:
                        error_elem = page.locator('.error-msg, .error-message, .toast, .alert').first
                        if error_elem:
                            error_msg = error_elem.inner_text()
                    except:
                        pass
                    
                    browser.close()
                    
                    return {
                        'success': False,
                        'platform': 'qimao',
                        'phone': phone,
                        'message': f'登录失败: {error_msg}' if error_msg else '登录失败，请检查账号密码',
                        'url': current_url,
                        'screenshot': str(screenshot_path)
                    }
                
        except Exception as e:
            logger.error(f"登录过程异常: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'platform': 'qimao',
                'phone': phone,
                'message': f'登录异常: {str(e)}'
            }
    
    def save_cookies(self, cookies: list):
        """保存cookies"""
        try:
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info(f"已保存cookies，共 {len(cookies)} 个")
        except Exception as e:
            logger.error(f"保存cookies失败: {e}")
    
    def save_config(self, config: dict):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
    
    def check_login_status(self) -> dict:
        """检查登录状态"""
        if not self.cookies_file.exists():
            return {
                'logged_in': False,
                'platform': 'qimao',
                'message': '未登录，未找到cookies文件'
            }
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            if not cookies:
                return {
                    'logged_in': False,
                    'platform': 'qimao',
                    'message': '未登录，cookies为空'
                }
            
            return {
                'logged_in': True,
                'platform': 'qimao',
                'message': '已登录',
                'cookies_count': len(cookies),
                'cookies_file': str(self.cookies_file)
            }
        except Exception as e:
            return {
                'logged_in': False,
                'platform': 'qimao',
                'message': f'检查失败: {str(e)}'
            }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说有头浏览器登录')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', required=True, help='密码')
    parser.add_argument('--headless', action='store_true', help='使用无头模式')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    
    args = parser.parse_args()
    
    login = QimaoHeadedLogin()
    
    if args.status:
        # 检查状态
        result = login.check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 登录
        result = login.login_with_password(
            phone=args.phone,
            password=args.password,
            headed=not args.headless
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
