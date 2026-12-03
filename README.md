<p align="center">
  <img src="docs/images/banner.png" alt="sm-skill 全息三盘交叉合参命理 Agent Skill" width="100%" />
</p>

<h1 align="center">sm-skill — 全息三盘交叉合参命理 Agent Skill</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Skill-Agent%20Skill-0ea5e9?style=flat-square" alt="Agent Skill" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20Stdlib%20Zero--Dep-3776ab?style=flat-square" alt="Python Zero Dependency" />
  <img src="https://img.shields.io/badge/Recommended%20Model-Gemini%204%20Carbon-f59e0b?style=flat-square" alt="Recommended Model: Gemini 4 Carbon" />
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square" alt="MIT License" />
</p>

---

## 一、这是一个什么项目？

**`sm-skill`** 是一个开箱即用的 **AI Agent 命理技能包（Skill）**，专为解决普通大模型算命“只会说恭维废话、套用巴纳姆效应、漏看盘面细节、不懂真太阳时与星历度数”的痛点而设计。

它把 **「子平八字 × 西洋占星 × 紫微斗数」三盘交叉合参体系** 封装成标准化执行规程，并内置一套**零第三方依赖的 Python 天文历法引擎（`astro_calc.py`）**：

* **三盘交叉印证**：每条核心论断均需经过八字 + 星盘 + 紫微三重互证，并在括号内透明写出依据，剔除单一体系的片面局限。
* **自动补算截图缺失数据**：根据你输入的**出生地经纬度**，脚本自动算出当地**真太阳时与跨时辰预警**、十大行星及**凯龙星（Chiron）**精确度数、**Placidus 十二宫头**、**唯一最终定位星（Final Dispositor）**，以及**昼夜法达星限与次限时间轴**。
* **拒绝恭维与巴纳姆效应**：严格按**五大模块 + 七大人生维度 +《核心结论摘要表》**输出，直断具体特征与风险盲点，算到什么说什么，不靠瞎猜。
* **严格输入门禁与隐私边界**：未提供完整「三张排盘图 + 出生地」时会主动提示补齐；严禁翻阅无关历史聊天记录。

---

## 二、模型选择说明（必读）

> [!IMPORTANT]
> **目前实测仅确认使用 `Gemini 4 Carbon` 模型的效果较为准确。**
>
> 本技能对高分辨率小字识图（如紫微十二宫庙陷与四化箭头、八字空亡神煞）及长程三盘逻辑交叉推理要求较高。实测中 **`Gemini 4 Carbon`** 表现最为稳定犀利；其他轻量化或弱视觉模型暂未充分验证，可能会漏看盘面细节或退化为泛泛心理安慰话术。欢迎社区提交其他顶级模型的实测反馈。

---

## 三、需要准备什么？（三张排盘截图 + 出生地）

使用本 Skill 前，需准备好 **3 张个人排盘截图** 与 **精确到省/市/县（区）的出生地文字**。

推荐直接使用移动端 App **「测测」**（iOS / 安卓应用商店均可免费下载）：新建本人档案时，准确填写性别、公历出生年月日时及**具体到县/区的出生地**（并在设置中开启真太阳时），随后分别在以下三个页面截屏上传即可。

> **三张排盘图样式示例**（以下采用虚拟示例档案 `2000.01.01 12:00`，仅展示界面样式，请自行在「测测」App 对应页面截取本人命盘）：

<table>
  <tr>
    <td align="center" width="33%">
      <strong>1. 子平八字（生辰 → 流盘）</strong><br /><br />
      <img src="docs/images/guide-1-bazi.png" alt="子平八字排盘样式（生辰-流盘）" width="260" /><br />
      <sub>包含四柱、藏干、神煞空亡、大运与流年</sub>
    </td>
    <td align="center" width="33%">
      <strong>2. 西洋占星（星盘 → 本命）</strong><br /><br />
      <img src="docs/images/guide-2-astro.png" alt="西洋占星本命盘样式（星盘-本命）" width="260" /><br />
      <sub>保留完整星盘圆盘（度数与凯龙星由脚本自动补算）</sub>
    </td>
    <td align="center" width="33%">
      <strong>3. 紫微斗数（紫微 → 本命）</strong><br /><br />
      <img src="docs/images/guide-3-ziwei.png" alt="紫微斗数排盘样式（紫微-本命）" width="260" /><br />
      <sub>包含中宫四柱五行局、十二宫主星四化与大限表</sub>
    </td>
  </tr>
</table>

* **没装「测测」也能用**：问真八字、爱星盘、文墨天机等同类专业排盘软件的清晰截图同样支持，只要包含上述同等核心字段即可。
* **为什么必须同步输入「出生地」？**
  1. 用于核算**真太阳时偏差**（中国统一采用东经 `120°` 北京时间，中西部地区存在数十分钟乃至两小时以上的经度时差，可能影响时辰交界判定）。
  2. 用于根据经纬度精密计算星盘**上升点（ASC）、中天（MC）、Placidus 宫头及凯龙星**。
  3. 辅助结合出生年代与地域背景做更贴近现实的交叉校准。

---

## 四、安装与使用教程

### 1. 安装前置运行环境 `uv`（仅需一次）

内置天文引擎 `astro_calc.py` 为纯 Python 标准库编写，通过 [`uv`](https://docs.astral.sh/uv/) 零配置运行：

* **Windows（PowerShell）**：
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
* **macOS / Linux**：
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### 2. 安装 Skill 到你的 AI Agent

* **Antigravity IDE / CLI（推荐）**：
  ```bash
  git clone https://github.com/xiaole952-svg/sm-skill.git
  ```
  直接用 Antigravity 打开 `sm-skill` 文件夹即可自动加载；若想在任意窗口全局使用，可将 `.agents/skills/smskill` 复制到 `~/.gemini/config/skills/smskill/`。
* **其他 Agent 工具兼容路径**：将仓库内的 `.agents/skills/smskill` 文件夹复制到对应目录即可：
  * **Codex**：`.agents/skills/smskill/` 或 `~/.agents/skills/smskill/`
  * **Claude Code**：`.claude/skills/smskill/` 或 `~/.claude/skills/smskill/`
  * **Gemini CLI**：`.gemini/skills/smskill/` 或 `~/.gemini/skills/smskill/`

### 3. 上传三张图并发送提问词

将模型切换为 **`Gemini 4 Carbon`**，新建对话窗口，一次性上传你的 3 张排盘截图，并发送如下文字（替换为你本人的真实出生地）：

```text
出生地：XX省XX市XX县（区）
请使用 smskill 技能，严格结合这三张命盘截图和我的出生地，为我做一次完整的全息三盘交叉合参解析。
```

### 4. 建议采用“两轮交互”体验更佳

1. **第一轮**：等待脚本校准并输出完整五大模块报告与《核心结论摘要表》。
2. **第二轮**：对照【模块一】中的体貌、性格、家庭及 5 件过往关键事件，把真实情况反馈给 AI，让它做二次精准定盘和针对性深挖。

---

## 五、输出报告全景一览

1. **排盘基准校准说明**：经纬度、真太阳时与跨时辰预警、三盘核心锚点与最终定位星。
2. **模块一 · 三盘交叉验证**：体貌特征与特殊印记、核心性格与“表里不一”反差、**5 件精确到流年的重大关键事件推测**。
3. **模块二 · 命局核心架构**：身强弱定性定量比例、三盘统一喜忌神（含方位与色系）、十神体用平衡模式。
4. **模块三 · 格局判定、核心天赋与风险规避**：成格纯度与层次、核心天赋与技能赛道建议、性格/财务/法务排雷制度。
5. **模块四 · 大运走势与阶段性战略（以 10 年为单位）**：对齐八字大运 + 星盘法达/次限 + 紫微大限四化，明确每十年进退策略与风险预警。
6. **模块五 · 七大人生维度精解**：原生家庭、事业财富（含前 5 职业推荐）、婚恋情缘、个人特质、健康养生（结合凯龙星与疾厄宫）、子女与子息、宠物缘分（每项均含结论 + 三盘依据 + 落地建议）。
7. **《核心结论摘要表》**：一表汇总身强弱/格局层次、核心喜忌神、最大天赋优势、最致命风险点、当前大运主题与未来三年行动指南。

---

## 六、项目目录与脚本独立验证

```text
sm-skill/
├── .agents/skills/smskill/
│   ├── SKILL.md                             # 主技能执行规程与输入门禁
│   ├── scripts/astro_calc.py                # 零依赖 Python 天文历法与法达/次限引擎
│   └── references/
│       ├── prompt_and_format_spec.md        # 五大模块与输出格式约束规范
│       └── cross_verification_matrix.md     # 三盘底层映射词典与合参法则
├── docs/images/                             # 项目封面与三张样式预览图
├── .gitignore
├── LICENSE
└── README.md
```

**脚本独立运行测试示例：**
```bash
uv run .agents/skills/smskill/scripts/astro_calc.py audit \
  --birth-dt "2000-01-01 12:00" --lon 116.4074 --lat 39.9042 \
  --ref-date "2026-12-03" --max-age 75 --output chart_audit.json
```

---

## 七、隐私提醒

本仓库不包含任何真实个人命盘或隐私信息，`.gitignore` 已默认忽略临时审计 JSON 与 `personal_charts/` 目录。如果你克隆或 Fork 本仓库，**请勿将本人真实排盘截图误提交到公开仓库**。

---

## 八、写在最后：请勿以算命为准，人生由你自己掌舵

> [!WARNING]
> **本项目的所有推演与分析仅供文化交流、自我复盘与娱乐参考，绝对不要以算命结果为准！**

* **不要迷信，更不要被标签困住**：命理与占星本质上是古人总结的符号语言和概率模型，它充其量是一面帮助你审视性格盲点、提醒潜在风险的镜子，**绝不是决定你命运的判决书**。
* **算到“好”别躺平，算到“差”别内耗**：好运气离不开脚踏实地的积累，坏流年也完全可以通过提前规避风险、提升认知与行动力去化解。切忌因为一句断语就盲目冒险，更切忌因此自我设限、陷入焦虑或宿命论。
* **重大决策请回归现实与专业**：涉及健康就医、法律纠纷、大额财务投资、学业求职与婚姻选择等人生大事时，请始终相信科学事实、咨询专业人士并坚持独立思考。
* **记住**：星辰与干支只是背景参考，**真正决定你未来走向的，永远是当下清醒的选择与一步步走出来的行动。**
