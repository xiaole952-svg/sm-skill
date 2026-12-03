<p align="center">
  <img src="docs/images/banner.png" alt="sm-skill" width="100%" />
</p>

# sm-skill

这是一个给 AI 用的**综合看盘算命 Skill（技能插件）**。

你只需要把自己的**三张排盘截图**（八字、星盘、紫微）和**出生地**发给 AI，它就会把三张盘结合起来交叉分析，从性格、过往经历、事业、感情到未来走势，给出一份直白客观的参考报告——不刻意吹捧，也不讲放之四海皆准的空话。

> [!IMPORTANT]
> **模型建议**：目前只测过使用 **`Gemini 4 Carbon`** 模型的效果比较准，其他模型暂不确定效果，建议优先切换到该模型使用。

---

## 第一步：获取三张排盘截图

打开手机应用商店免费下载 **「测测」App**，新建自己的档案，填好**性别、出生年月日时、出生地（尽量精确到县/区）**，然后照着下面三张图的样子，在对应页面分别截屏保存即可。

> 以下三张图是虚构的样式示例，用来告诉你每一张盘长什么样，请自行在「测测」App 里截取你自己的盘面：

<table>
  <tr>
    <td align="center" width="33%">
      <strong>图 1：八字图</strong><br />
      <sub>底部点【生辰】→ 顶部点【流盘】</sub><br /><br />
      <img src="docs/images/guide-1-bazi.png" alt="八字排盘样式" width="250" />
    </td>
    <td align="center" width="33%">
      <strong>图 2：星盘图</strong><br />
      <sub>底部点【星盘】→ 顶部点【本命】</sub><br /><br />
      <img src="docs/images/guide-2-astro.png" alt="西洋星盘样式" width="250" />
    </td>
    <td align="center" width="33%">
      <strong>图 3：紫微图</strong><br />
      <sub>底部点【紫微】→ 下面点【本命】</sub><br /><br />
      <img src="docs/images/guide-3-ziwei.png" alt="紫微斗数样式" width="250" />
    </td>
  </tr>
</table>

* **注意**：发图时**一定要顺手打字写上你的出生地**（精确到省、市、县/区），插件内置的脚本会用出生地自动帮你校准时间和经纬度误差。
* 如果没装「测测」，用其他排盘软件截同样内容的 3 张清晰图也可以。

---

## 第二步：安装与使用

### 1. 安装 `uv`（装一次就行）
用来自动运行内置的计算脚本：
* **Windows（PowerShell）**：
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
* **macOS / Linux**：
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### 2. 导入 Skill
```bash
git clone https://github.com/xiaole952-svg/sm-skill.git
```
* **Antigravity**：直接打开 `sm-skill` 文件夹就能直接用（想在任意窗口全局使用，把 `.agents/skills/smskill` 复制到 `~/.gemini/config/skills/smskill/` 即可）。
* **Claude Code / Codex / Gemini CLI**：把 `.agents/skills/smskill` 文件夹复制到对应工具的 `skills/` 目录即可。

### 3. 发图开算
把模型切换为 **`Gemini 4 Carbon`**，新开一个对话窗口，**一次性上传刚才截好的 3 张图**，再发下面这句话（把出生地改成你自己的）：

```text
出生地：XX省XX市XX县（区）
帮我用 smskill 看一下这三张盘
```

> **小提示**：AI 输出完第一轮结果后，你可以直接告诉它前面哪些说准了、哪些不对，它会根据你的真实反馈继续帮你调整细聊。

---

## 写在最后

> [!WARNING]
> **请千万不要以算命为准！**

* 本项目只是一份结合传统文化与 AI 的娱乐参考小工具，用来换个角度复盘自己、找找盲点可以，**绝对不要把算出来的结果当成人生标准或命运定论**。
* 算得好，不努力依然什么都不会发生；算得不好，更没必要焦虑内耗或自我设限。
* 遇到看病就医、花钱投资、升学求职、婚姻感情等人生大事，请始终相信科学事实、专业意见和你自己的独立判断——**命盘只是参考，人生永远掌握在你自己手里。**
* **隐私提醒**：如果克隆或分享本项目，请不要把你本人的真实命盘截图上传到公开仓库。
