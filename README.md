# free-api-relay · 免费大模型 API 中转

> 国内直连 · 无需代理 · 多 Key 自动轮转 · 永不掉线

[![Stars](https://img.shields.io/github/stars/fast1188/free-api-relay)](https://github.com/fast1188/free-api-relay)
[![Status](https://img.shields.io/badge/status-online-brightgreen)](https://api.skillai.top/health)
[![Models](https://img.shields.io/badge/models-10+-blue)]()

---

## 为什么选择我们

| 对比 | 官方直连 | 其他中转站 | **free-api-relay** |
|---|---|---|---|
| 国内访问 | ❌ 需要代理 | ✅ | ✅ |
| 多 Key 轮转 | ❌ 单 Key 用完就停 | ❌ 大部分不支持 | ✅ **3 Key 自动切换** |
| 免费额度 | ❌ | ⚠️ 每天 5-30 次 | ✅ **每天 50 次** |
| 协议兼容 | OpenAI | OpenAI | OpenAI + Anthropic |
| 开源 | — | 部分 | ✅ **完全开源** |

---

## 快速开始

### 1. 获取免费 API Key

打开 [api.skillai.top](https://api.skillai.top) 注册，在控制台获取你的 Key。

### 2. 配置客户端

**ChatBox / NextChat / Lobe Chat：**

```
API 地址: https://api.skillai.top/v1
API Key:  sk-你的key
```

**Claude Code / Cursor：**

```bash
export ANTHROPIC_BASE_URL=https://api.skillai.top
export ANTHROPIC_API_KEY=sk-你的key
```

**Python：**

```python
import openai
client = openai.OpenAI(
    base_url="https://api.skillai.top/v1",
    api_key="sk-你的key"
)
```

---

## 支持的模型

| 模型 | 免费额度 | 付费价格 |
|---|---|---|
| deepseek-chat (V3) | 50次/天 | ¥1.2/百万token |
| deepseek-reasoner (R1) | 50次/天 | ¥1.2/百万token |
| deepseek-v4-pro | 30次/天 | ¥8.4/百万token |
| deepseek-v4-flash | 50次/天 | ¥0.8/百万token |
| gpt-4o-mini | 30次/天 | ¥1.5/百万token |
| claude-haiku-4.5 | 20次/天 | ¥0.8/百万token |
| claude-sonnet-4.6 | 10次/天 | ¥9/百万token |

> 💡 更多模型持续接入中

---

## 核心优势

### 多 Key 自动轮转

后台维护 3 个 DeepSeek Key 实时轮转，一个耗尽自动切下一个，你的请求永远不会因为"余额不足"中断。

### 国内动态加速

服务器部署在香港+杭州双节点，智能路由选择最优线路。

### 隐私保护

不记录对话内容、不存储 API Key、不收集用户数据。仅保留 24 小时请求次数用于限流统计。

---

## 自己部署

如果你也想自建中转站，看这里：

```bash
git clone https://github.com/fast1188/free-ai-router.git
cd free-ai-router
cp .env.example .env
npm install && npm start
```

一行命令启动你自己的 AI 路由器，支持 GitHub Models / Gemini / Groq / OpenRouter 四路并发。

---

## 生态项目

- [free-ai-router](https://github.com/fast1188/free-ai-router) — 多 AI 自动 Fallback 路由器
- [ai-agent-skills](https://github.com/fast1188/ai-agent-skills) — 11 个跨 IDE 通用 AI 技能
- [cc-switch](https://github.com/fast1188/cc-switch) — Windows AI 客户端一键切换工具
- [console](https://github.com/fast1188/console) — 全部项目统一入口

---

## 常见问题

**Q: 免费额度多久重置？**
A: 每天 00:00 (北京时间) 重置。

**Q: 免费和付费的区别？**
A: 免费有次数限制和速率限制。付费不限次数、不限速率、优先响应。

**Q: 怎么确认服务是否正常？**
A: 访问 [api.skillai.top/health](https://api.skillai.top/health) 查看实时状态。

---

> MIT License · [fast1188](https://github.com/fast1188)
