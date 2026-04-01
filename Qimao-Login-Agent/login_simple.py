#!/usr/bin/env python3
"""
七猫小说简化登录脚本
使用requests实现，无需浏览器
"""

import os
import sys
import json
import time
import pickle
import logging
import requests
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


class QimaoSimpleLogin:
    """七猫小说简化登录"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://author.qimao.com/',
        })
        
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说简化登录初始化完成")
    
    def send_sms_code(self, phone: str) -> dict:
        """发送验证码"""
        url = "https://author.qimao.com/api/author/sms/send"
        
        data = {
            "phone": phone,
            "type": "login"
        }
        
        try:
            response = self.session.post(url, json=data, timeout=30)
            result = response.json()
            
            if result.get('code') == 0:
                logger.info(f"验证码发送成功: {phone}")
                return {
                    "success": True,
                    "message": "验证码发送成功",
                    "phone": phone
                }
            else:
                logger.error(f"验证码发送失败: {result}")
                return {
                    "success": False,
                    "message": result.get('message', '发送失败'),
                    "phone": phone
                }
        except Exception as e:
            logger.error(f"发送验证码异常: {e}")
            return {
                "success": False,
                "message": f"异常: {str(e)}",
                "phone": phone
            }
    
    def login_with_sms(self, phone: str, sms_code: str) -> dict:
        """验证码登录"""
        url = "https://author.qimao.com/api/author/login"
        
        data = {
            "phone": phone,
            "code": sms_code,
            "loginType": "sms"
        }
        
        try:
            response = self.session.post(url, json=data, timeout=30)
            result = response.json()
            
            if result.get('code') == 0:
                # 登录成功
                logger.info(f"登录成功: {phone}")
                
                # 保存cookies
                self.save_cookies()
                
                # 保存配置
                self.save_config({
                    "phone": phone,
                    "login_time": datetime.now().isoformat(),
                    "login_type": "sms"
                })
                
                return {
                    "success": True,
                    "message": "登录成功",
                    "phone": phone,
                    "data": result.get('data', {})
                }
            else:
                logger.error(f"登录失败: {result}")
                return {
                    "success": False,
                    "message": result.get('message', '登录失败'),
                    "phone": phone
                }
        except Exception as e:
            logger.error(f"登录异常: {e}")
            return {
                "success": False,
                "message": f"异常: {str(e)}",
                "phone": phone
            }
    
    def login_with_password(self, phone: str, password: str) -> dict:
        """密码登录"""
        url = "https://author.qimao.com/api/author/login"
        
        data = {
            "phone": phone,
            "password": password,
            "loginType": "password"
        }
        
        try:
            response = self.session.post(url, json=data, timeout=30)
            result = response.json()
            
            if result.get('code') == 0:
                # 登录成功
                logger.info(f"密码登录成功: {phone}")
                
                # 保存cookies
                self.save_cookies()
                
                # 保存配置
                self.save_config({
                    "phone": phone,
                    "login_time": datetime.now().isoformat(),
                    "login_type": "password"
                })
                
                return {
                    "success": True,
                    "message": "登录成功",
                    "phone": phone,
                    "data": result.get('data', {})
                }
            else:
                logger.error(f"登录失败: {result}")
                return {
                    "success": False,
                    "message": result.get('message', '登录失败'),
                    "phone": phone
                }
        except Exception as e:
            logger.error(f"登录异常: {e}")
            return {
                "success": False,
                "message": f"异常: {str(e)}",
                "phone": phone
            }
    
    def check_login_status(self) -> dict:
        """检查登录状态"""
        url = "https://author.qimao.com/api/author/info"
        
        try:
            response = self.session.get(url, timeout=30)
            result = response.json()
            
            if result.get('code') == 0:
                return {
                    "logged_in": True,
                    "message": "已登录",
                    "data": result.get('data', {})
                }
            else:
                return {
                    "logged_in": False,
                    "message": result.get('message', '未登录'),
                    "code": result.get('code')
                }
        except Exception as e:
            return {
                "logged_in": False,
                "message": f"检查失败: {str(e)}"
            }
    
    def save_cookies(self):
        """保存cookies"""
        try:
            cookies = self.session.cookies.get_dict()
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info(f"Cookies已保存: {len(cookies)} 个")
        except Exception as e:
            logger.error(f"保存cookies失败: {e}")
    
    def load_cookies(self) -> bool:
        """加载cookies"""
        if not self.cookies_file.exists():
            return False
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            for key, value in cookies.items():
                self.session.cookies.set(key, value)
            
            logger.info(f"Cookies已加载: {len(cookies)} 个")
            return True
        except Exception as e:
            logger.error(f"加载cookies失败: {e}")
            return False
    
    def save_config(self, config: dict):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说登录')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', help='密码')
    parser.add_argument('--sms-code', help='验证码')
    parser.add_argument('--send-sms', action='store_true', help='发送验证码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    
    args = parser.parse_args()
    
    login = QimaoSimpleLogin()
    
    if args.status:
        # 检查状态
        login.load_cookies()
        result = login.check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.send_sms:
        # 发送验证码
        result = login.send_sms_code(args.phone)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.sms_code:
        # 验证码登录
        result = login.login_with_sms(args.phone, args.sms_code)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.password:
        # 密码登录
        result = login.login_with_password(args.phone, args.password)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    else:
        print("请指定登录方式：")
        print("  --password <密码>    密码登录")
        print("  --sms-code <验证码> 验证码登录")
        print("  --send-sms          发送验证码")
        print("  --status            检查登录状态")


if __name__ == '__main__':
    main()
