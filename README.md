# anime-collab-creative-skill

> Claude Code Skill：动漫 × 品牌联动物料设计创意生成器

当你在 Claude Code 中说「帮《咒术回战》和喜茶联动设计海报」，这个 Skill 会引导你完成从品牌采集 → 创意生成 → JSON 导出 → **自动调用 AI 生成图片**的全流程。

---

## 能做什么

| 物料类型 | 支持 |
|----------|------|
| 海报 | ✅ |
| 包装盒 | ✅ |
| 帆布袋 | ✅ |
| 易拉宝 | ✅ |
| 更多... | 可扩展 |

## 怎么用

### 1. 安装 Skill

将本仓库克隆到你的 Claude Code 项目的 `.claude/skills/` 目录下：

```bash
git clone https://github.com/<your-username>/anime-collab-creative-skill.git .claude/skills/anime-collab-creative
```

### 2. 触发 Skill

在 Claude Code 中直接说，例如：

> 「帮《恋如雨止》和 ihei 联动设计一把雨伞的宣传海报」

Skill 会自动激活，依次引导你确认：
- 动漫 IP、联动品牌、物料类型
- 参与角色、每个角色的风格 / 主色 / Slogan

### 3. 创意输出 & 自动生图

确认终稿后，Skill 会：
1. 输出四板块设计创意（创意主题 / 视觉风格 / 画面构成 / 细节建议）
2. 保存为 JSON 终稿
3. **自动调用智谱 CogView API 生成物料图片**

### 4. 手动生图

也可以手动运行脚本：

```bash
# 安装依赖
pip install openai requests

# 设置 API Key
$env:ZHIPU_API_KEY="你的智谱key"   # PowerShell
export ZHIPU_API_KEY="你的智谱key"  # Bash

# 从 JSON 生成图片
python scripts/generate_material.py --input output/creative_brief.json

# 指定物料类型
python scripts/generate_material.py --input output/creative_brief.json --materials 海报 包装盒

# 切换模型（默认免费 cogview-3-flash）
python scripts/generate_material.py --input output/creative_brief.json --model cogview-3-plus

# 连通性测试
python scripts/generate_material.py --test
```

---

## 文件结构

```
.claude/skills/anime-collab-creative/
├── SKILL.md                          # Skill 定义文件
├── scripts/
│   └── generate_material.py          # 生图脚本（支持 --input --test 等）
├── output/
│   ├── creative_brief_sample.json    # 示例终稿 JSON（恋如雨止 × 雨伞）
│   └── materials/                    # 生成图片输出目录
└── references/
    └── poster.md                     # 海报物料参考模板
```

---

## 依赖

| 依赖 | 用途 |
|------|------|
| Python 3.10+ | 运行生图脚本 |
| `openai` | 调用智谱 CogView API（兼容 OpenAI SDK） |
| `requests` | 下载生成的图片到本地 |
| 智谱 API Key | [open.bigmodel.cn](https://open.bigmodel.cn) 免费注册 |

## 生图模型

| 模型 | 价格 | 适用 |
|------|------|------|
| `cogview-3-flash` | 免费 | 测试学习 |
| `cogview-3-plus` | ¥0.1/张 | 日常使用 |
| `cogview-4` | 付费 | 高质量需求 |

---

## 示例：恋如雨止 × ihei 雨伞联动海报

**橘晶（女主）** — 雨后追光者，浅蓝透明伞，年轻活力

**近藤正己（店长）** — 沉默的庇护所，深灰沉稳伞，深沉克制

两把伞的伞柄印花可拼合成完整画面：她靠在他肩头，他撑着伞。材料/颜色/情绪形成「光与影」的对照。

---

## License

MIT
