# 七猫作者后台管理系统

## 🔗 登录地址

**七猫原创作家专区**: https://zuozhe.qimao.com/front/register-login/login?redirect=%2Ffront%2Findex

## 📱 账号信息

- **手机号**: 15867209881
- **密码**: lj164599
- **状态**: 已尝试登录

## 📁 文件说明

```
Qimao-Login-Agent/
├── login_author.py          # 作者后台登录脚本
├── login_author_auto.py     # 自动登录脚本
├── author_manager.py        # 作者管理Agent
├── README_AUTHOR.md         # 本文档
├── .qimao_cookies.pkl       # 主站cookies
├── .qimao_config.json       # 主站配置
└── logs/                    # 日志目录
```

## 🚀 使用方法

### 方法1：使用浏览器直接访问

1. 打开浏览器访问: https://zuozhe.qimao.com/
2. 点击"账号密码登录"
3. 输入手机号: 15867209881
4. 输入密码: lj164599
5. 勾选同意协议
6. 点击登录按钮

### 方法2：使用自动化脚本

```bash
cd /app/working/workspaces/default/active_skills/Qimao-Login-Agent

# 运行自动登录
python login_author_auto.py
```

脚本会自动：
1. 打开浏览器
2. 访问登录页面
3. 填写账号密码
4. 勾选协议
5. 点击登录
6. 保存cookies

### 方法3：使用管理Agent

```bash
python author_manager.py
```

提供交互式菜单：
- 查看作品列表
- 发布章节
- 截图保存
- 刷新页面

## 📸 已生成的截图

| 截图文件 | 说明 |
|---------|------|
| `login_page_*.png` | 登录页面 |
| `login_filled_*.png` | 已填写信息的登录页面 |

## ⚠️ 注意事项

1. **验证码**: 如果遇到验证码，需要手动完成
2. **浏览器**: 需要安装 Chromium 浏览器
3. **网络**: 确保可以访问 zuozhe.qimao.com

## 🔍 登录流程

```
1. 访问 https://zuozhe.qimao.com/
   ↓
2. 点击"账号密码登录"标签
   ↓
3. 填写手机号: 15867209881
   ↓
4. 填写密码: lj164599
   ↓
5. 勾选"已阅读并同意"协议
   ↓
6. 点击黄色"登录"按钮
   ↓
7. 进入作者后台
```

## 📝 后续操作

登录成功后，可以在作者后台：
- 📚 查看作品列表
- ✍️ 创建新作品
- 📖 管理章节
- 📊 查看数据
- 💰 查看收益

## 🛠️ 故障排除

### 登录按钮无法点击
- 确保已勾选同意协议
- 检查手机号和密码是否正确

### 页面加载缓慢
- 检查网络连接
- 刷新页面重试

### 验证码问题
- 手动完成滑动验证码
- 或等待自动识别功能完善

## 📞 支持

如有问题，请查看日志：
```bash
tail -f logs/author_manager.log
tail -f logs/author_auto_login.log
```

## 🎯 功能规划

- [x] 自动登录
- [ ] 自动验证码识别
- [ ] 作品列表获取
- [ ] 自动章节发布
- [ ] 数据监控
- [ ] 批量操作
