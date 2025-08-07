# 配置文件使用指南

## 概述

本项目已将硬编码的配置数据重构到独立的配置文件中，提高了代码的可维护性和可扩展性。

## 配置文件结构

### `config.py` - 主配置文件

包含以下配置项：

#### 1. 用户名库配置
```python
LUCKY_USERS = [...]  # 备用用户名列表
```

#### 2. 祝福语配置
```python
BLESSING_MESSAGES = [...]  # 随机祝福语列表
```

#### 3. AI提示词配置
```python
USERNAME_GENERATION_PROMPTS = [...]  # AI生成用户名的提示词模板
```

#### 4. AI参数配置
```python
AI_CONFIG = {
    "qwen": {
        "model": "qwen-turbo",
        "max_tokens": 30,
        "temperature_range": (0.8, 1.0),
        "top_p_range": (0.85, 0.95),
        "timeout": 15
    }
}
```

#### 5. 微博模板配置
```python
WEIBO_TEMPLATES = {
    "full": {...},    # 完整版模板
    "simple": {...}   # 简洁版模板
}
```

#### 6. 表情符号配置
```python
EMOJI_CONFIG = {
    "retirement": "⏰",
    "weekend": "📆",
    "payday": "💰",
    "fortune": "🔮",
    "lucky_relay": "🍀"
}
```

#### 7. 用户名验证配置
```python
USERNAME_VALIDATION = {
    "min_length": 2,
    "max_length": 10,
    "forbidden_chars": [...]
}
```

## 自定义配置

### 修改用户名库

在 `config.py` 中修改 `LUCKY_USERS` 列表：

```python
LUCKY_USERS = [
    "你的自定义用户名1",
    "你的自定义用户名2",
    # 添加更多用户名...
]
```

### 修改祝福语

在 `config.py` 中修改 `BLESSING_MESSAGES` 列表：

```python
BLESSING_MESSAGES = [
    "你的自定义祝福语1",
    "你的自定义祝福语2",
    # 添加更多祝福语...
]
```

### 调整AI参数

修改 `AI_CONFIG` 中的参数来调整AI生成效果：

```python
AI_CONFIG = {
    "qwen": {
        "temperature_range": (0.7, 0.9),  # 降低创造性
        "top_p_range": (0.8, 0.9),        # 调整多样性
        "timeout": 20                      # 增加超时时间
    }
}
```

### 自定义微博模板

修改 `WEIBO_TEMPLATES` 来自定义微博格式：

```python
WEIBO_TEMPLATES = {
    "full": {
        "hashtags": "#你的话题标签#",
        "link": "你的自定义链接",
        "lucky_relay_prefix": "🎉 好运传递"
    }
}
```

### 更换表情符号

在 `EMOJI_CONFIG` 中修改表情符号：

```python
EMOJI_CONFIG = {
    "retirement": "🕐",  # 使用不同的时钟表情
    "weekend": "🎉",     # 使用庆祝表情
    # ...
}
```

## 添加新的AI提示词

在 `USERNAME_GENERATION_PROMPTS` 中添加新的提示词模板：

```python
USERNAME_GENERATION_PROMPTS = [
    # 现有提示词...
    
    """你的新提示词模板：
要求：具体要求
风格：具体风格
请直接输出用户名："""
]
```

## 配置验证

运行以下命令测试配置是否正确：

```bash
python weibo_content_generator.py
```

成功输出表示配置正确加载。

## 注意事项

1. **编码格式**：确保 `config.py` 文件使用 UTF-8 编码
2. **语法检查**：修改配置后，运行测试确保没有语法错误
3. **备份配置**：修改前建议备份原始配置文件
4. **重启应用**：修改配置后需要重启应用程序才能生效

## 故障排除

### 常见问题

1. **导入错误**：检查 `config.py` 文件是否存在语法错误
2. **编码问题**：确保文件使用 UTF-8 编码保存
3. **路径问题**：确保 `config.py` 在正确的目录中

### 调试方法

```python
# 在 Python 中测试配置导入
try:
    from config import LUCKY_USERS, BLESSING_MESSAGES
    print("配置导入成功")
except ImportError as e:
    print(f"配置导入失败: {e}")
```

## 扩展功能

### 添加新的配置类别

可以在 `config.py` 中添加新的配置类别：

```python
# 新增配置类别示例
CUSTOM_CONFIG = {
    "feature_enabled": True,
    "custom_parameter": "value"
}
```

然后在代码中导入使用：

```python
from config import CUSTOM_CONFIG

if CUSTOM_CONFIG["feature_enabled"]:
    # 执行相关功能
    pass
```

---

通过这种配置文件系统，您可以轻松地自定义微博内容生成的各个方面，而无需修改核心代码逻辑。