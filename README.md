<p align="center">
  <img src="docs/images/banner.png" alt="sm-skill" width="100%" />
</p>

# sm-skill

这是一个结合**八字命理学、西洋星盘、紫微斗数**，让 AI 帮忙综合算命的 Skill。

## 使用前需要准备什么？（共 4 项，缺一不可）

发给 AI 时，只需一次性提供下面 **3 张排盘截图 + 1 句出生地**：

1. **八字图**（1 张）
2. **星盘图**（1 张）
3. **紫微图**（1 张）
4. **出生地**（直接打字写清楚省、市、县/区，用来自动校准时间误差）

> [!IMPORTANT]
> 目前只测过使用 **`Gemini 4 Carbon`** 模型的效果比较准，其他模型暂不确定效果，建议优先切换到该模型使用。

---

## 三张图怎么截？（「测测」App 示例）

手机应用商店免费下载 **「测测」App**，新建本人档案（填好出生时间和出生地，精确到县/区），照着下面三张图的页面样子分别截屏保存即可（下图为虚构样式示例）：

<table>
  <tr>
    <td align="center" width="33%">
      <strong>1. 八字图</strong><br />
      <sub>底部点【生辰】→ 顶部点【流盘】</sub><br /><br />
      <img src="docs/images/guide-1-bazi.png" alt="八字图样式" width="250" />
    </td>
    <td align="center" width="33%">
      <strong>2. 星盘图</strong><br />
      <sub>底部点【星盘】→ 顶部点【本命】</sub><br /><br />
      <img src="docs/images/guide-2-astro.png" alt="星盘图样式" width="250" />
    </td>
    <td align="center" width="33%">
      <strong>3. 紫微图</strong><br />
      <sub>底部点【紫微】→ 下面点【本命】</sub><br /><br />
      <img src="docs/images/guide-3-ziwei.png" alt="紫微图样式" width="250" />
    </td>
  </tr>
</table>

*(未安装「测测」也可以用其他排盘软件截同样内容的清晰图。)*

---

## 怎么安装和使用？

1. **安装 `uv`**（装一次就行，用来运行内置脚本）：
   * **Windows（PowerShell）**：`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   * **macOS / Linux**：`curl -LsSf https://astral.sh/uv/install.sh | sh`
2. **下载导入 Skill**：
   ```bash
   git clone https://github.com/xiaole952-svg/sm-skill.git
   ```
   * **Antigravity**：直接打开 `sm-skill` 文件夹即可使用（想全局通用，把 `.agents/skills/smskill` 复制到 `~/.gemini/config/skills/smskill/`）。
   * **Claude Code / Codex / Gemini CLI**：把 `.agents/skills/smskill` 复制到对应工具的 `skills/` 目录。
3. **发图开算**：切换 **`Gemini 4 Carbon`** 模型，新开对话上传 3 张图，再发送：
   ```text
   出生地：XX省XX市XX县（区）
   帮我用 smskill 看一下这三张盘
   ```

---

## 写在最后

> [!WARNING]
> **请千万不要以算命为准！**

* 本项目仅供娱乐和自我参考，**绝不要把算出来的结果当成人生铁律或决定命运的依据**。
* 算得好不努力一样白搭，算得不好也别焦虑内耗或自我设限；涉及健康、投资、工作、感情等大事，请相信科学和自己的判断——**人生永远掌握在你自己手里**。
* **隐私提醒**：不要把个人真实命盘截图上传到公开仓库。
