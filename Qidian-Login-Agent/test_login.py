#!/usr/bin/env python3
"""
起点中文网登录测试脚本
"""

import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from login import QidianLoginAgent, load_cookies, load_config

def test_status():
    """测试登录状态检查"""
    print("=" * 60)
    print("测试登录状态检查")
    print("=" * 60)
    
    agent = QidianLoginAgent()
    with agent:
        is_logged_in = agent.check_login_status()
        if is_logged_in:
            print("✅ 已登录")
        else:
            print("❌ 未登录")
    
    return is_logged_in

def test_config():
    """测试配置加载"""
    print("\n" + "=" * 60)
    print("测试配置加载")
    print("=" * 60)
    
    config = load_config()
    print(f"配置: {config}")
    
    cookies = load_cookies()
    if cookies:
        print(f"✅ Cookies已加载 ({len(cookies)}个)")
    else:
        print("❌ 无Cookies")

def main():
    print("起点中文网登录Agent测试")
    print("=" * 60)
    
    # 测试配置加载
    test_config()
    
    # 测试登录状态
    test_status()
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
    print("\n使用方式:")
    print("  1. 账号密码登录: python login.py -u 账号 -p 密码")
    print("  2. 扫码登录: python login.py --qr")
    print("  3. 检查状态: python login.py --status")
    print("  4. 登出: python login.py --logout")

if __name__ == "__main__":
    main()
