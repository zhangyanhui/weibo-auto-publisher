# 微博自动发布系统

一个基于Python的智能微博自动发布系统，集成AI生成财运、退休计算和随机网友互动功能。支持自动发布退休倒计时、星座财运等内容，并能从热搜评论中抓取真实用户进行好运接力。

## 📱 效果展示

<img src="pic/微博效果展示.jpg" alt="微博效果展示" width="600">

系统自动生成的微博内容效果展示，包含：
- 🎯 **个性化财运**: AI生成的专属财运预测
- ⏰ **退休倒计时**: 精确计算到秒的退休时间
- 🍀 **好运接力**: 随机@真实网友传递好运
- 🌈 **丰富元素**: 星座、幸运色、幸运数字等
- 💫 **正能量**: 积极向上的祝福语和表情

## 🚀 功能特性

### 核心功能
- **智能财运生成**: 支持AI生成和默认模板两种模式
- **退休计算**: 根据年龄自动计算退休时间
- **随机网友互动**: 从热搜评论中抓取真实用户名进行@互动
- **自动发布**: 支持单次发布和定时发布
- **内容丰富**: 包含12星座财运、幸运颜色、幸运数字等元素
- **配置化管理**: 所有配置项都可在config.py中自定义

### AI增强功能
- 使用阿里云通义千问API生成个性化财运和用户名
- 智能回退机制：API失败时自动使用默认模板
- 内容质量保证：正向积极的财运描述
- 多样化提示词：支持多种AI生成模板

## 📁 项目结构

```
weibo-auto-publisher/
├── weibo_content_generator.py # 微博内容生成核心模块
├── content_generator.py       # 新版内容生成器（类封装）
├── post.py                    # 微博发布和定时任务主程序
├── weibo_poster.py            # 微博发布功能实现
├── weibo_client.py            # 微博客户端封装
├── weibo_hot_search.py        # 微博热搜抓取模块
├── retirement_calculator.py   # 退休计算和财运生成
├── fortune_generator.py       # 财运生成器
├── config.py                  # 配置文件（用户名库、祝福语、AI提示词等）
├── test_system.py             # 综合测试文件
├── CONFIG_GUIDE.md            # 配置指南
├── pyproject.toml             # 项目配置文件
├── logs/                      # 日志文件目录
└── README.md                  # 项目说明文档
```

## 🛠️ 安装配置

### 环境要求
- Python 3.10+
- 依赖包：requests, django-scheduler, dashscope

### 1. 克隆项目
```bash
git clone <repository-url>
cd weibo-auto-publisher
```

### 2. 安装依赖
```bash
# 使用pip安装
pip install requests django-scheduler dashscope

# 或使用项目配置文件安装
pip install -e .
```

### 3. 环境变量配置

#### 3.1 微博Cookie配置（必需）

**获取微博Cookie步骤：**

1. **登录微博网页版**
   - 打开浏览器，访问 https://weibo.com
   - 登录你的微博账号（建议使用小号测试）

2. **获取Cookie**
   - 按F12打开开发者工具
   - 切换到"Network"（网络）标签
   - 刷新页面或进行任意操作
   - 找到任意一个请求，查看Request Headers
   - 复制完整的Cookie值

3. **Cookie格式示例**
   ```
   SUB=_2A25M...; SUBP=0033WrSXqPxfM725...; ALF=1703...; _T_WM=40...
   ```

4. **设置环境变量**
   ```bash
   # 临时设置（当前终端会话有效）
   export WEIBO_COOKIE='你的完整Cookie字符串'
   
   # 永久设置（添加到~/.bashrc或~/.zshrc）
   echo 'export WEIBO_COOKIE="你的完整Cookie字符串"' >> ~/.zshrc
   source ~/.zshrc
   ```

**重要提示：**
- Cookie包含敏感信息，请妥善保管
- Cookie有过期时间，失效后需要重新获取
- 关键字段：SUB、ALF、SUBP等

#### 3.2 大模型API密钥配置（可选）

**阿里云通义千问API配置：**

1. **获取API密钥**
   - 访问 https://dashscope.console.aliyun.com/
   - 注册/登录阿里云账号
   - 开通DashScope服务
   - 创建API密钥

2. **设置环境变量**
   ```bash
   # 临时设置
   export DASHSCOPE_API_KEY='your-api-key-here'
   
   # 永久设置
   echo 'export DASHSCOPE_API_KEY="your-api-key-here"' >> ~/.zshrc
   source ~/.zshrc
   ```

3. **验证配置**
   ```bash
   echo $DASHSCOPE_API_KEY
   echo $WEIBO_COOKIE
   ```

**注意：**
- 未配置API密钥时，系统会自动使用默认模板
- API密钥配置后可享受AI生成的个性化内容

### 4. 配置文件自定义

编辑 `config.py` 文件可自定义：
- 用户名库（LUCKY_USERS）
- 祝福语列表（BLESSING_MESSAGES）
- AI提示词模板（USERNAME_GENERATION_PROMPTS）
- 微博内容模板（WEIBO_TEMPLATES）
- 表情符号配置（EMOJI_CONFIG）

详细配置说明请参考 `CONFIG_GUIDE.md`

## 🎯 使用方法

### 1. 测试配置
```bash
# 测试微博内容生成
python weibo_content_generator.py

# 测试系统功能
python test_system.py

# 测试新版内容生成器
python content_generator.py
```

### 2. 单次发布微博
```bash
# 发布完整版微博
python post.py once

# 发布简洁版微博
python post.py once --simple

# 指定热搜关键词发布
python post.py once --keyword "春节"
```

### 3. 定时发布
```bash
# 启动定时发布（默认配置）
python post.py schedule

# 自定义发布时间
python post.py schedule --times "09:00,12:00,18:00"
```

### 4. 批量发布热搜相关微博
```bash
# 发布热搜相关微博
python post.py batch --count 3
```

## 📊 功能模块详解

### 1. 微博内容生成 (weibo_content_generator.py)
- **完整版**: 包含退休计算、财运、随机网友、祝福语
- **简洁版**: 精简版本，适合快速发布
- **随机化**: 每次生成不同的内容组合
- **配置化**: 所有模板和配置都可自定义

### 2. 新版内容生成器 (content_generator.py)
- **类封装**: 面向对象的设计模式
- **功能增强**: 支持更多自定义选项
- **错误处理**: 完善的异常处理机制

### 3. 财运生成 (retirement_calculator.py & fortune_generator.py)
- **AI模式**: 使用通义千问API生成个性化财运
- **默认模式**: 使用预设模板，包含6大财运类型
- **智能回退**: API失败时自动切换到默认模式
- **星座适配**: 针对不同星座生成特色财运

### 4. 微博发布 (weibo_poster.py & weibo_client.py)
- **自动发布**: 模拟浏览器行为发布微博
- **图片上传**: 支持上传图片到微博
- **错误处理**: 完善的异常处理和重试机制
- **Cookie验证**: 自动验证Cookie有效性
- **日志记录**: 详细的操作日志

### 5. 热搜抓取 (weibo_hot_search.py)
- **实时热搜**: 获取微博实时热搜榜
- **评论抓取**: 从热搜评论中获取真实用户
- **用户过滤**: 过滤无效和重复用户

### 6. 定时任务 (post.py)
- **灵活调度**: 支持自定义发布时间
- **状态监控**: 实时监控发布状态
- **异常恢复**: 自动处理发布失败情况
- **多种模式**: 支持单次、定时、批量发布

## 🧪 测试功能

### 运行测试
```bash
# 综合系统测试
python test_system.py

# 单独测试内容生成
python weibo_content_generator.py

# 测试新版生成器
python content_generator.py
```

### 测试内容
- AI API连通性测试
- 财运生成功能测试
- 内容丰富性验证
- 微博内容生成测试
- Cookie有效性验证
- 热搜抓取功能测试
- 系统集成测试

## 📈 优化特性

### 内容丰富度
- AI生成财运平均40+字
- 包含6大财运类型：投资理财、收入增长、商业机会、意外之财、财富积累、消费运势
- 使用比喻等修辞手法增强表达效果
- 支持自定义内容模板

### 元素多样性
- 20+种幸运颜色
- 丰富的幸运数字组合
- 星座特色化生成
- 多样化表情符号

### 用户体验
- 内容积极正向
- 智能回退保证稳定性
- 个性化程度高
- 配置简单易用

## 🔧 高级配置

### 1. 自定义发布时间
```python
# 在post.py中修改
SCHEDULE_TIMES = ["09:00", "12:00", "15:00", "18:00", "21:00"]
```

### 2. 自定义微博模板
```python
# 在config.py中修改WEIBO_TEMPLATES
WEIBO_TEMPLATES = {
    "full": {
        "hashtags": "#你的话题标签#",
        "link": "你的链接",
        "lucky_relay_prefix": "🍀 好运接力"
    }
}
```

### 3. 自定义AI提示词
```python
# 在config.py中修改USERNAME_GENERATION_PROMPTS
USERNAME_GENERATION_PROMPTS = [
    "你的自定义提示词1",
    "你的自定义提示词2"
]
```

## 📝 日志说明

系统会在 `logs/` 目录下生成详细日志：
- `weibo_auto_post.log`: 主要操作日志
- 发布成功/失败记录
- AI生成状态
- 错误信息和调试信息
- Cookie验证结果
- 热搜抓取状态

## ⚠️ 注意事项

### 安全须知
1. **账号安全**: 建议使用小号进行测试，保护主账号安全
2. **Cookie安全**: Cookie包含敏感信息，请妥善保管，不要泄露
3. **API密钥安全**: 不要将API密钥提交到代码仓库

### 使用规范
1. **合规使用**: 请遵守微博平台使用规范和相关法律法规
2. **频率控制**: 避免过于频繁的发布，建议间隔1小时以上
3. **内容审核**: 确保发布内容符合平台规定，积极正向
4. **尊重他人**: @其他用户时要尊重对方，传递正能量

### 技术限制
1. **Cookie过期**: Cookie有时效性，过期后需要重新获取
2. **API限制**: 大模型API有调用频率和配额限制
3. **网络依赖**: 需要稳定的网络连接
4. **平台变化**: 微博平台接口可能发生变化，需要及时更新

## 🔍 故障排除

### 常见问题

1. **Cookie失效**
   ```
   错误：Cookie验证失败
   解决：重新获取微博Cookie并更新环境变量
   ```

2. **API调用失败**
   ```
   错误：通义千问API调用失败
   解决：检查API密钥是否正确，网络是否正常
   ```

3. **发布失败**
   ```
   错误：微博发布失败
   解决：检查Cookie是否有效，内容是否符合规范
   ```

4. **依赖安装失败**
   ```
   错误：模块导入失败
   解决：确保所有依赖都已正确安装
   ```

### 调试方法
```bash
# 查看详细日志
tail -f logs/weibo_auto_post.log

# 测试配置
python -c "import os; print('Cookie:', bool(os.getenv('WEIBO_COOKIE'))); print('API Key:', bool(os.getenv('DASHSCOPE_API_KEY')))"

# 测试网络连接
python -c "import requests; print(requests.get('https://weibo.com').status_code)"
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进项目！

### 贡献方式
1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

### 开发规范
- 遵循PEP 8代码规范
- 添加适当的注释和文档
- 确保新功能有对应的测试
- 更新相关文档

## 📄 许可证

本项目仅供学习和研究使用。使用本项目时请遵守相关法律法规和平台规范。

## 🌟 作者其他项目


如果您觉得这个项目对您有帮助，不妨看看作者的其他优质项目：

#### 📖 文化传承项目
![诗在盛唐公众号](pic/assets/images/img.png)
- **《诗在盛唐》公众号**: 传承中华诗词文化，每日分享经典唐诗
- **诗词赏析**: 深度解读唐诗背后的历史文化
- **文化传播**: 让更多人了解和喜爱中国古典诗词

#### 📱 小程序开发
![诗在盛唐小程序](pic/assets/images/img_2.png)
- **《诗在盛唐》小程序**: 移动端诗词学习平台
- **互动学习**: 提供诗词背诵、赏析等功能
- **文化体验**: 沉浸式的古典文化学习体验

#### ⏰ 生活工具类
![不用上班倒计时](pic/assets/images/img_3.png)
- **《不用上班倒计时》小程序**: 帮助打工人计算距离周末、假期的时间
- **心理慰藉**: 为忙碌的工作生活增添一丝轻松
- **时间管理**: 更好地规划工作与休息时间

#### 📞 通讯工具
![模式手机来电](pic/assets/images/img_5.png)
- **《模式手机来电》小程序**: 个性化来电显示工具
- **自定义设置**: 支持多种来电模式和显示样式
- **便民服务**: 提升手机使用体验的实用工具

### 🤝 合作与交流

欢迎与作者交流技术问题，探讨项目合作：
- **技术交流**: 分享开发经验，共同进步
- **项目合作**: 开源项目贡献，商业项目合作
- **定制开发**: 根据需求定制专属解决方案

---

## 📞 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发起Discussion
- 邮件联系：yohannzhang@qq.com

---

**免责声明**: 本项目仅用于技术学习和研究，使用者需自行承担使用风险，遵守相关法律法规。