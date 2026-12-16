# Life Instance Video Studio Skill（极简大白脸「人生副本」全自动视频 Skill）

一个可在 **Antigravity**（以及 Claude Code / Codex / Cursor）中**开箱即用**的**极简大白脸「人生副本」全自动视频制作 Skill**。

只需输入一个主题，Agent 即可自动完成：
1. **自动生成「人生副本」剧本与分镜（支持多轮二次修改确认）**
2. **100% 复用参考项目（`directing-stickman-videos`）全套提示词规范**（含极简大白脸主角 DNA 锁、B4/Style 4/Style 5 风格锁、12 段式分镜提示词、防抽搐动作节拍、声音连续性契约、完整负向约束）
3. **三级智能素材引擎**：
   - 首选调用 **Google Flow MCP**（自动锁定极简大白脸主角形象 + 生成高一致性视频/关键帧）
   - 未安装 Flow MCP 时，可选择**一键自动下载安装 `flow-mcp`**、**自动下载免版权高清素材**（Pexels / Pixabay / Wikimedia Commons 零 Key 兜底），或**接入自己的 API**（OpenAI 兼容 / Gemini Imagen / 自定义 API）
4. **精准配音 + 毫秒级 SRT 对齐 + Remotion 合成 + `-14 LUFS` 广播级混音**
5. **一次性输出三个独立成品文件（永不覆盖旧文件）**：
   - **`<主题>_有声字幕版.mp4`** — 含极简大白脸同款白字黑描边字幕 + 精修配音/音效/BGM
   - **`<主题>_无字幕版.mp4`** — 无内嵌字幕纯净成片（方便上传软字幕或剪映二次加花字；支持 `--mute-clean` 导出纯静音版）
   - **`<主题>.srt`** — 基于 `edge-tts` WordBoundary 事件对齐的毫秒级 UTF-8 字幕文件

---

## 快速安装（Antigravity 开箱即用）

### 方式一：直接克隆到 Antigravity 工作区 Skills 目录
```bash
git clone https://github.com/2313623432/life-instance-video-studio-skill.git .agents/skills/life-instance-video-studio
```

### 方式二：安装到 Antigravity 全局 Skills 目录（所有项目通用）
```bash
# macOS / Linux
git clone https://github.com/2313623432/life-instance-video-studio-skill.git ~/.gemini/config/skills/life-instance-video-studio

# Windows PowerShell
git clone https://github.com/2313623432/life-instance-video-studio-skill.git "$env:USERPROFILE\.gemini\config\skills\life-instance-video-studio"
```

---

## 使用示例

安装后在 Antigravity 中直接说：

```text
使用 life-instance-video-studio skill，以「30岁跑网约车：从每天爆单到副业觉醒」为主题，
帮我生成一个人生副本视频，先给我看剧本让我二次修改，确认后再生成素材并输出有字幕版、无字幕版和 srt 字幕。
```

---

## 目录结构

```text
life-instance-video-studio-skill/
├── SKILL.md                                  # Antigravity 主规范（6 阶段 SOP）
├── README.md                                 # 使用与安装文档
├── assets/
│   ├── references/
│   │   ├── protagonist-dabailian-ref.jpg     # 极简大白脸主角视觉参考图
│   │   └── b4-driver-style-ref.png           # B4 2D 赛璐璐写实场景风格参考图
│   └── template/                             # Remotion 4 + TypeScript 合成模板（16:9 & 9:16 自适应）
├── references/
│   ├── google-flow-and-fallbacks.md          # Google Flow MCP 调用与三级回退指南
│   └── prompt-library/                       # 100% 完整复用的参考项目全套提示词库
│       ├── b4-style-lock.txt                 # B4 绘图风格锁 v3
│       ├── cozy-storytelling.md              # Style 4 治愈故事风与四域分离规范
│       ├── historical-cartoon.md             # Style 5 角色服装与厚黑描边规范
│       ├── style-catalog.md                  # A1–A5 全风格 DNA 与色板契约
│       ├── omni-flash-prompt-contract.md     # 12 段式独立生成提示词与负向契约
│       ├── storyboard-template.md            # 5 阶段高完播心跳引擎与分镜模板
│       ├── voice-continuity.md               # 声音连续性契约
│       └── a1-a5-direction.md                # 导演规划与修改规则
└── scripts/
    ├── init_project.py                       # 一键初始化 Remotion 工程
    ├── setup_flow_mcp.py                     # 一键自动克隆、构建并注册 Google Flow MCP
    ├── fetch_assets.py                       # 三模式素材回退引擎（stock / api / local）
    ├── gen_voiceover_and_srt.py              # edge-tts WordBoundary 毫秒级配音 + SRT + timeline.json
    ├── sfx.py                                # Freesound CC0 真实音效检索与并行下载
    └── master_and_export.py                  # -14 LUFS 混音 + 无损双版导出 + 三文件 ffprobe 质检
```

---

## 环境依赖

- **Node.js 18+**（如使用 `flow-mcp` 建议 Node.js 22+）与 `pnpm` / `npm`
- **Python 3.10+** 与 `pip install edge-tts`
- **`ffmpeg` / `ffprobe`**（已加入系统 PATH）
- **本地 Chrome / Chromium**（供 Remotion 渲染及可选的 Google Flow MCP 使用）
