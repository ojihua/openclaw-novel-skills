#!/usr/bin/env python3
"""
七猫小说综合登录方案
整合多种登录方法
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


class QimaoLoginManager:
    """七猫小说登录管理器"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说登录管理器初始化完成")
    
    def method_1_stealth_browser(self, phone: str, password: str) -> dict:
        """
        方法1：使用Stealth Browser登录
        """
        logger.info("尝试使用Stealth Browser登录...")
        
        try:
            # 导入Stealth Browser
            stealth_dir = Path("/app/working/workspaces/default/active_skills/Stealth Browser")
            sys.path.insert(0, str(stealth_dir / "scripts"))
            
            from login_session import login_and_save
            
            session_name = f"qimao_{phone}"
            result = login_and_save(
                url="https://www.qimao.com/",
                session_name=session_name,
                wait_url=None,
                timeout=120
            )
            
            return {
                'success': True,
                'method': 'stealth_browser',
                'message': 'Stealth Browser登录成功',
                'session_name': session_name,
                'result': result
            }
        except Exception as e:
            logger.error(f"Stealth Browser登录失败: {e}")
            return {
                'success': False,
                'method': 'stealth_browser',
                'message': f'Stealth Browser登录失败: {str(e)}'
            }
    
    def method_2_playwright_headed(self, phone: str, password: str) -> dict:
        """
        方法2：使用Playwright有头浏览器
        """
        logger.info("尝试使用Playwright有头浏览器登录...")
        
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=100)
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                page = context.new_page()
                
                # 访问七猫
                page.goto("https://www.qimao.com/", wait_until='networkidle', timeout=60000)
                
                print("\n" + "="*60)
                print("请手动完成登录")
                print("="*60)
                print(f"手机号: {phone}")
                print(f"密码: {'*' * len(password)}")
                print("\n请在浏览器中完成登录，然后按回车键...")
                
                input()
                
                # 等待并获取cookies
                time.sleep(3)
                cookies = context.cookies()
                
                # 保存cookies
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(cookies, f)
                
                # 保存配置
                config = {
                    'phone': phone,
                    'login_time': datetime.now().isoformat(),
                    'login_type': 'playwright_headed',
                    'cookies_count': len(cookies)
                }
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, ensure_ascii=False, indent=2)
                
                browser.close()
                
                return {
                    'success': True,
                    'method': 'playwright_headed',
                    'message': 'Playwright登录成功',
                    'cookies_count': len(cookies)
                }
        except Exception as e:
            logger.error(f"Playwright登录失败: {e}")
            return {
                'success': False,
                'method': 'playwright_headed',
                'message': f'Playwright登录失败: {str(e)}'
            }
    
    def method_3_manual_guide(self, phone: str, password: str) -> dict:
        """
        方法3：手动登录指南
        """
        logger.info("生成手动登录指南...")
        
        guide = f"""
╔══════════════════════════════════════════════════════════════╗
║              七猫小说手动登录指南                             ║
╚══════════════════════════════════════════════════════════════╝

📱 账号信息：
   手机号: {phone}
   密码: {'*' * len(password)}

🌐 登录步骤：

1. 在本地电脑上打开浏览器，访问：
   https://www.qimao.com/

2. 点击页面右上角的"登录"按钮

3. 选择"密码登录"

4. 输入：
   - 手机号: {phone}
   - 密码: {password}

5. 点击"登录"按钮

6. 登录成功后，导出cookies：
   
   方法A - 浏览器扩展：
   - 安装 "EditThisCookie" 扩展
   - 导出cookies为JSON格式
   
   方法B - 开发者工具：
   - 按 F12 打开开发者工具
   - 切换到 Application 标签
   - 找到 Cookies
   - 复制所有cookies

7. 将cookies保存到文件：
   {self.cookies_file}

💾 保存格式（pickle）：
   使用Python保存：
   ```python
   import pickle
   with open('{self.cookies_file}', 'wb') as f:
       pickle.dump(cookies, f)
   ```

✅ 验证登录：
   python login_all_methods.py --status

═══════════════════════════════════════════════════════════════
"""
        
        print(guide)
        
        # 保存配置
        config = {
            'phone': phone,
            'login_time': datetime.now().isoformat(),
            'login_type': 'manual_guide',
            'guide_generated': True
        }
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        return {
            'success': True,
            'method': 'manual_guide',
            'message': '手动登录指南已生成',
            'guide': guide
        }
    
    def check_login_status(self) -> dict:
        """检查登录状态"""
        if not self.cookies_file.exists():
            return {
                'logged_in': False,
                'message': '未登录，未找到cookies文件'
            }
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            if not cookies:
                return {
                    'logged_in': False,
                    'message': '未登录，cookies为空'
                }
            
            # 读取配置
            config = {}
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            return {
                'logged_in': True,
                'message': '已登录',
                'cookies_count': len(cookies),
                'phone': config.get('phone'),
                'login_time': config.get('login_time'),
                'login_type': config.get('login_type'),
                'cookies_file': str(self.cookies_file)
            }
        except Exception as e:
            return {
                'logged_in': False,
                'message': f'检查失败: {str(e)}'
            }
    
    def auto_login(self, phone: str, password: str) -> dict:
        """
        自动尝试所有登录方法
        """
        logger.info(f"开始自动登录，手机号: {phone}")
        
        results = []
        
        # 方法1: Stealth Browser
        result = self.method_1_stealth_browser(phone, password)
        results.append(result)
        if result['success']:
            return result
        
        # 方法2: Playwright有头浏览器
        result = self.method_2_playwright_headed(phone, password)
        results.append(result)
        if result['success']:
            return result
        
        # 方法3: 手动指南
        result = self.method_3_manual_guide(phone, password)
        results.append(result)
        
        return {
            'success': False,
            'message': '所有自动登录方法都失败了，请使用手动登录',
            'results': results
        }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说综合登录')
    parser.add_argument('--phone', help='手机号')
    parser.add_argument('--password', help='密码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    parser.add_argument('--method', choices=['stealth', 'playwright', 'manual', 'auto'], 
                       default='auto', help='登录方法')
    
    args = parser.parse_args()
    
    manager = QimaoLoginManager()
    
    if args.status:
        # 检查状态
        result = manager.check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.phone and args.password:
        # 登录
        if args.method == 'auto':
            result = manager.auto_login(args.phone, args.password)
        elif args.method == 'stealth':
            result = manager.method_1_stealth_browser(args.phone, args.password)
        elif args.method == 'playwright':
            result = manager.method_2_playwright_headed(args.phone, args.password)
        elif args.method == 'manual':
            result = manager.method_3_manual_guide(args.phone, args.password)
        
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("请提供手机号和密码，或使用 --status 检查登录状态")
        print("\n示例:")
        print(f"  python {__file__} --phone 15867209881 --password xxx")
        print(f"  python {__file__} --phone 15867209881 --password xxx --method stealth")
        print(f"  python {__file__} --phone 15867209881 --password xxx --method playwright")
        print(f"  python {__file__} --phone 15867209881 --password xxx --method manual")
        print(f"  python {__file__} --status")


if __name__ == '__main__':
    main()
