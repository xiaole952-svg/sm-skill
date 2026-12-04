---
name: smskill
description: >-
  全息三盘交叉合参命理深度解析技能。结合【子平八字】、【西洋占星】与【紫微斗数】三张排盘截图及出生地，先调用内置脚本自动核算真太阳时、凯龙星、宫头度数、最终定位星及法达/次限时间轴，再严格按五大模块与核心结论摘要表输出高精准度、去巴纳姆效应的客观论断与人生战略指导。当用户上传命盘图片请求算命、三盘合参、看盘解析或调用 smskill 时使用此技能。
---

# smskill：全息三盘交叉合参命理深度解析

## Overview

本技能将资深命理师的**【子平八字】、【西洋占星】、【紫微斗数】三盘交叉合参**工作流标准化：
1. **数学级前置校准**：通过内置零依赖 Python CLI 脚本 [astro_calc.py](./scripts/astro_calc.py) 自动补算排盘截图缺失的**真太阳时与跨时辰预警、凯龙星（Chiron）落点、Placidus 十二宫头精确度数、唯一最终定位星（Final Dispositor）、昼夜法达星限表及次限顺逆行拐点**。
2. **严密交叉验证输出**：严格遵循 [prompt_and_format_spec.md](./references/prompt_and_format_spec.md) 固化的**五大模块 +《核心结论摘要表》**，结合 [cross_verification_matrix.md](./references/cross_verification_matrix.md) 推演具体个人事项（气质印记、是否独生/几口之家、恋爱段数、5大流年事件等），全程透明附注三盘证据链，拒绝讨好恭维与巴纳姆万金油废话。

---

## Dependencies

* **`uv` 技能（必需前置依赖）**：执行 `./scripts/astro_calc.py` 前必须确保 `uv` 在 `PATH` 中可用，**严禁直接裸调 `python` 或 `python3`**（避免 Windows 应用商店空别名报错）。
  * Windows PowerShell 标准调用前缀：
    ```powershell
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { $env:PATH = "$HOME\.local\bin;$HOME\.cargo\bin;" + $env:PATH }
    uv --version
    ```
  * 若本地未安装 `uv`，请先读取并执行 `uv` 技能完成环境初始化。

---

## Quick Start

当用户上传齐备**三张排盘图（八字、西洋本命盘、紫微斗数）+ 出生地**后，在临时目录一键生成校准数据包（以下以项目根目录的相对路径为例；若安装在全局目录，请将路径前缀替换为对应全局技能目录）：

```powershell
# Windows PowerShell（macOS/Linux 直接使用 uv run 即可）
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { $env:PATH = "$HOME\.local\bin;$HOME\.cargo\bin;" + $env:PATH }

# 1. 解析出生地经纬度
uv run .agents/skills/smskill/scripts/astro_calc.py geocode `
  --place "北京市" `
  --limit 3 `
  --output "<ArtifactDir>/scratch/place.json"

# 2. 一键生成真太阳时、凯龙星、宫头、定位星链与法达/次限全量数据包
uv run .agents/skills/smskill/scripts/astro_calc.py audit `
  --birth-dt "2000-01-01 12:00" `
  --lon 116.4074 `
  --lat 39.9042 `
  --ref-date "2026-12-03" `
  --max-age 75 `
  --output "<ArtifactDir>/scratch/chart_audit.json"
```

---

## Utility Scripts

脚本路径：[./scripts/astro_calc.py](./scripts/astro_calc.py)。所有子命令均**强制将结构化结果写入 `--output` 指定的 JSON 文件**，终端仅输出一行状态确认，请用 `read_file` 读取生成的 JSON。

### 1. `geocode` — 解析出生地经纬度
优先匹配内置中国省市县经纬度字典（毫秒级离线返回）；未命中时自动调用限流保护的 OpenStreetMap Nominatim 接口。
```powershell
uv run .agents/skills/smskill/scripts/astro_calc.py geocode `
  --place "<省市县名称>" --limit 3 --output "<ArtifactDir>/scratch/place.json"
```

### 2. `calibrate` — 真太阳时、跨时辰预警与精确年龄
计算经度平太阳时差 + 均时差（Equation of Time），判定真太阳时是否跨时辰或距时辰交界 `<= 10` 分钟，并输出相对 `--ref-date` 的周岁与虚岁。
```powershell
uv run .agents/skills/smskill/scripts/astro_calc.py calibrate `
  --birth-dt "YYYY-MM-DD HH:MM" --lon 116.4074 --ref-date "YYYY-MM-DD" `
  --output "<ArtifactDir>/scratch/calibrate.json"
```

### 3. `ephemeris` — 十大行星、凯龙星、宫头与定位星链
计算日月水金火木土天海冥、真/平南北交点、**凯龙星**黄道经度、顺逆行（`retrograde`）、Placidus 十二宫头（含上升 `ASC` 与中天 `MC`）、四元素比例、古典庙旺落陷、**古典/现代最终定位星链条**及核心相位矩阵。
```powershell
uv run .agents/skills/smskill/scripts/astro_calc.py ephemeris `
  --birth-dt "YYYY-MM-DD HH:MM" --lon 116.4074 --lat 39.9042 `
  --output "<ArtifactDir>/scratch/ephemeris.json"
```

### 4. `timeline` — 法达星限（Firdaria）与次限（Secondary Progressions）
自动判定昼生盘/夜生盘，生成法达主限与副限精确起止年月表，并扫描 `1..max_age` 岁次限太阳换座、水金火停滞顺逆行拐点及次限新月/满月年份。
```powershell
uv run .agents/skills/smskill/scripts/astro_calc.py timeline `
  --birth-dt "YYYY-MM-DD HH:MM" --lon 116.4074 --lat 39.9042 --max-age 75 `
  --output "<ArtifactDir>/scratch/timeline.json"
```

### 5. `audit` — 全量一键校准（推荐首选）
串联运行 `calibrate` + `ephemeris` + `timeline` 并合并输出单个 JSON 文件。
```powershell
uv run .agents/skills/smskill/scripts/astro_calc.py audit `
  --birth-dt "YYYY-MM-DD HH:MM" --lon 116.4074 --lat 39.9042 `
  --ref-date "YYYY-MM-DD" --max-age 75 `
  --output "<ArtifactDir>/scratch/chart_audit.json"
```

---

## Execution Workflow

每次触发本技能时，必须严格按以下 6 步顺序执行：

### Step 1：严苛输入门禁与反作弊自检（强制阻断项）
1. **反作弊铁律**：**绝对禁止读取 `transcript.jsonl` 历史会话记录、其他聊天窗口记录或工作区无关文件**。所有论断必须 100% 源自当次输入。
2. **四要素完整性检查**：核查当次对话是否同时具备：
   * ① **子平八字排盘图**
   * ② **西洋占星本命盘图**
   * ③ **紫微斗数排盘图**
   * ④ **明确出生地（精确到市/县/区）**
   * **缺任何一项时**：**立即停止推演**，明确告知用户当前缺少哪张排盘图或出生地信息，请用户补齐上传后再启动分析（严禁在缺图情况下自行排盘硬算替代）。
3. **三盘生辰一致性核查**：从紫微图或八字图中提取公历/农历出生年月日时与性别。若发现三张图明显属于不同生辰或性别冲突，先暂停向用户确认图片是否传错。

### Step 2：运行 `astro_calc.py` 获取精密星历校准数据
1. 调用 `geocode` 获取出生地经纬度（若脚本报错或国外冷门地点无返回，可用 `search_web` 查询该地经纬度作为兜底）。
2. 调用 `audit`（传入当前系统日期作为 `--ref-date`，`--max-age 75`），并用 `read_file` 读取生成的 `chart_audit.json`。
3. **临界值复核**：检查 `chart_audit.json` 中各星体 `cusp_warning` 字段；若某核心星体处于 `00°00'–00°20'` 或 `29°40'–29°59'` 换座临界区，使用 `search_web` 检索当日 Swiss Ephemeris 星历表二次确认星座归属。
4. **跨时辰边界处理**：若 `shichen_boundary_warning` 为 `true`（真太阳时跨入相邻时辰或距交界 `<= 10` 分钟），**仍以用户上传截图中的排盘作为主推演基准**，但在报告开头【排盘基准校准说明】醒目提示跨时辰可能性，并在【模块一】给出相邻时辰盘的关键性格/过往事件核验差异点供用户反馈确认。

### Step 3：加载排版规范与三盘映射矩阵（必读参考文件）
在动笔撰写分析前，**必须使用 `read_file` 读取以下两份核心参考文件**：
1. [./references/prompt_and_format_spec.md](./references/prompt_and_format_spec.md) —— 核对五大模块全部必填细项、《核心结论摘要表》固定 6 字段及括号依据格式。
2. [./references/cross_verification_matrix.md](./references/cross_verification_matrix.md) —— 提取三盘防漏识图清单（旬空、童子驿马神煞、紫微生年四化与自化/对宫化入箭头、身宫位置、星盘唯一最终定位星、凯龙星相位）及家庭人口/恋爱段数/特殊印记锁定公式。

### Step 4：三盘交叉合参逻辑裁决
* 整合三盘图片视觉细节与 `chart_audit.json` 精确度数，对每个结论执行交叉核验：
  * 三盘一致或两盘强共振 → 直接下定论，写清定量区间与概率权重。
  * 单一体系局部矛盾 → 优先采信一致度最高的主线结论，在括号依据中阐明取舍逻辑。
  * 盘面完全无征验的细枝末节 → 坦诚不提，严禁套用巴纳姆万金油话术或凭空瞎猜。

### Step 5：直接在对话框输出完整报告
* 默认**直接在聊天窗口输出完整 Markdown 报告**（除非用户主动要求导出本地 `.md` 归档文件，否则不在工作区生成报告文件）。
* 输出严格包含：
  1. **排盘基准校准说明**
  2. **模块一：三盘交叉验证（外在气质与特殊印记、核心性格与 5 件重大关键事件推测；严禁输出五官视力细节与身材身高区间）**
  3. **模块二：命局核心架构（强弱定性定量、统一喜忌定调、十神与体用平衡）**
  4. **模块三：格局判定、核心天赋与风险规避**
  5. **模块四：大运走势与阶段性战略（以 10 年为单位，对齐八字大运 + 星盘法达/次限 + 紫微大限四化）**
  6. **模块五：七大人生维度精解（原生家庭、事业财富、婚恋情缘、个人特质、健康养生、子女与子息、宠物缘分——每项必含明确结论+三盘依据+落地建议）**
  7. **《核心结论摘要表》（6 大固定维度）+ 迭代核验邀请**

### Step 6：真实反馈毫米级微调（多轮交互阶段）
当用户针对【模块一】反馈真实情况（如确认手足情况、修正某年具体事件或核准跨时辰特征）后：
* 根据实证反馈反推命局实际应验重心（例如确认印星得力程度或修正交界时辰），针对用户追问的特定模块或流年进行二次深挖。

---

## Rate Limiting

* `calibrate`、`ephemeris`、`timeline`、`audit` 四大计算命令为 **100% 本地离线标准库计算**，无外部网络请求与限流限制。
* `geocode` 命令在内置省市县坐标表未命中时调用 OpenStreetMap Nominatim API（官方文档限流上限为 **1 request / second**）。脚本已内置 `CrossProcessRateLimiter`（跨进程文件锁 + `time.monotonic()` 强制间隔 `>= 1.11s`）、`HTTP 429` 专用 `RateLimitError` 及 `5xx` 指数退避重试，多代理并发调用亦安全合规。

---

## Common Mistakes

1. **跳过门禁在缺图时强行推演**：用户未传齐三张排盘图或未给出生地时，绝不可自行排盘凑数，必须先提示补齐四要素。
2. **遗漏图片隐藏符号**：看紫微图漏看宫位右下角的**本宫自化环状箭头（`↺`）与对宫化入斜箭头（`↗`）**及星曜**落陷**标记；看八字图漏看地支底部的**空亡**与**童子/驿马**神煞。
3. **犯巴纳姆效应与讨好病**：使用“你外表坚强内心柔软、有时纠结有时果断”等废话，或对破格、早婚必败、投资破财等凶象避而不谈。必须算到什么直说什么，具体到几口之家、几段感情、哪年冲合、体表印记与具体事件。
4. **遗漏括号三盘证据链或摘要表缺列**：每个核心论断后必须带括号简述八字+星盘+紫微三重推导过程，文末《核心结论摘要表》6 个指定字段一个都不能少。
5. **在模块一违规输出已移除项**：模块一外在部分仅保留「整体外在气质」与「特殊印记」，**严禁再输出「五官与视力细节」（脸型/眉眼鼻唇/近视散光/左右眼差/牙齿）和「身材比例与身高区间」（骨架/具体身高 cm/高矮胖瘦）**。
