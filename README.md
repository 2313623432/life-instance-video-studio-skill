# Life Instance Video Studio Skill（基于 `mobixiong/rensheng-fuben` 的 Antigravity 开箱即用 Skill）

完整复用 [mobixiong/rensheng-fuben](https://github.com/mobixiong/rensheng-fuben) 的**全部 16 份原始提示词与全套核心功能**，改造为可在 **Antigravity** 中开箱即用的**极简大白脸「带你体验100种人生副本」图文转视频全自动 Skill**。

## 完整还原原项目全部功能 + Antigravity 增强

- **100% 原样复用全部 16 份提示词（`prompts/`）**：
  - 自动选题策划（`theme_ideas.md` + `theme_plan.md`）：支持空输入自动出 6 条高冲突方向，或把抽象想法收敛为主题 + 主题介绍
  - **10 套沉浸式第二人称剧本提示词**：默认现实 8 关卡（`prompt.txt`），以及现实破局 / 倦怠互助 / 止损 / 赛博朋克 / 异世界 / 规则怪谈 / 武侠 / 末日丧尸 / 仙侠（`copy_*.md`），**支持多轮二次修改**
  - 口播自动拆分镜（`copy_to_story.md` / `story_shots.md`）：支持粗 / 平衡 / 细三种分镜粒度与自然 `subtitle_chunks` 断句
  - **极简大白脸画风锚定与提示词优化**（`image_style.md` + `image_prompt_improve.md`）：赛璐璐粗黑描边、无脸圆形白色光头、禁止人物大特写、中景全景+空镜穿插
- **纯图文分镜转视频（Image-to-Video）**：
  - **首选 Google Flow MCP（Nano Banana 3，0 积分免费 2K 生图）**，结合极简大白脸参考图 + `reference_previous` 保持全片画风一致，支持单张重抽与失败自动重试
  - 无 Flow MCP 时支持：**一键自动下载安装 `flow-mcp`** / **自动下载免版权配图**（Pexels / Pixabay / Wikimedia Commons 零 Key 兜底）/ **接入自己的生图 API**（OpenAI 兼容 / Gemini Imagen / 自定义 API）
- **完整还原 5 种开头快切模板**：翻页快切（`page_flip`）、展开快切（`unfold`）、横向羽化快闪（`horizontal_feather`）、纵向羽化快闪（`vertical_feather`）、阶梯遮罩接力（`staircase_mask`）
- **画幅与音画标准**：默认 `9:16`（1080×1920，支持 `16:9` 与 `1:1`），Edge TTS WordBoundary 毫秒级配音对齐，Freesound CC0 音效 + `-14 LUFS` 混音
- **强制交付三个独立成品文件（永不覆盖旧文件）**：
  1. `<主题>_有声字幕版.mp4`（白字厚黑描边字幕 + 精修音轨）
  2. `<主题>_无字幕版.mp4`（无内嵌字幕纯净版）
  3. `<主题>.srt`（毫秒级精准 UTF-8 字幕文件）

## 快速安装（Antigravity 开箱即用）

```bash
# 安装到当前工作区
git clone https://github.com/2313623432/life-instance-video-studio-skill.git .agents/skills/life-instance-video-studio

# 或安装到 Antigravity 全局目录（所有项目通用）
git clone https://github.com/2313623432/life-instance-video-studio-skill.git ~/.gemini/config/skills/life-instance-video-studio
```

## 目录结构

```text
life-instance-video-studio-skill/
├── SKILL.md                                # Antigravity 主规范（6 阶段 SOP）
├── README.md
├── prompts/                                # 100% 原样复用的 mobixiong/rensheng-fuben 全部 16 份提示词
│   ├── prompt.txt                          # 默认现实 8 关卡口播文案提示词
│   ├── copy_reality_*.md                   # 3 套现实向变体剧本提示词
│   ├── copy_fantasy_*.md / copy_xianxia.md # 6 套幻想/赛博/怪谈/武侠/末日/仙侠剧本提示词
│   ├── theme_ideas.md / theme_plan.md      # 选题策划与主题收敛提示词
│   ├── copy_to_story.md / story_shots.md   # 口播拆分镜 / 主题直出分镜提示词
│   └── image_style.md / image_prompt_improve.md  # 极简大白脸画风锚定与生图优化提示词
├── assets/
│   ├── references/protagonist-dabailian-ref.jpg  # 极简大白脸视觉参考图
│   └── template/                           # Remotion 4 合成模板（含 5 种开头快切模板与白字黑描边字幕）
├── references/
│   └── google-flow-and-fallbacks.md        # Google Flow MCP 0积分生图与三级回退指南
└── scripts/
    ├── init_project.py                     # 初始化 Remotion 工程
    ├── setup_flow_mcp.py                   # 一键安装并注册 Google Flow MCP
    ├── fetch_assets.py                     # 图片回退引擎（stock / api / local + 单张重抽）
    ├── gen_voiceover_and_srt.py            # Edge TTS WordBoundary 毫秒级配音 + SRT + timeline.json
    ├── sfx.py                              # Freesound CC0 音效下载
    └── master_and_export.py                # -14 LUFS 混音 + 双版 MP4 无损封装 + 三文件校验
```
