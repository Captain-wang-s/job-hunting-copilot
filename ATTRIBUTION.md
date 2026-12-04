# 来源与致谢（Attribution）

本项目不是从零开始的。它在多个开源项目、社区沉淀和官方规范之上搭建，
在此逐一声明来源、许可证和本项目所做的修改。

---

## 一、直接引用/改写的代码与规范

### 1. `ui-ux-pro-max-skill`（UI/UX 设计智能库）

- 来源：<https://github.com/nextlevelbuilder/ui-ux-pro-max-skill>
- 许可证：MIT
- 用到什么：
  - `styles.csv` 中的设计风格条目（Apple Liquid Glass、Bento Grid 等），作为站点改版时的风格参考；
  - README 中的设计变量与可访问性约束思路。
- 本项目做了什么：
  - **没有复制其代码库**，只把风格条目中的设计意图提炼成 `docs/05-站点设计与产品化.md` 里的规范表格；
  - 站点实现是独立编写的纯 HTML/CSS/JS 单文件。
- 上游许可证原文见 `THIRD_PARTY_LICENSES/ui-ux-pro-max-skill-LICENSE`（若仓库内已附）。

### 2. `apple-hig-designer`（Apple 人机界面指南 Skill）

- 来源：第三方 Claude Code Skill（本项目内保存副本于本地 `redesign/skills-src/apple-hig-designer/`，
  附 `README_CN.md`、`Skill.md`、`ui-patterns.md`、`REFERENCE.md`、`design-tokens.css`）；
  官方规范出处 <https://developer.apple.com/design/human-interface-guidelines/>。
- 许可证：该副本 README 标注 MIT；Apple HIG 官方文档版权归 Apple Inc. 所有，本项目仅参考其原则。
- 用到什么：
  - SF Pro 系统字体栈、紧字距大标题、Apple 蓝 `#0071E3`、胶囊按钮、
    毛玻璃 sticky 导航、`cubic-bezier(0.25, 0.1, 0.25, 1)` 缓动曲线。
- 本项目做了什么：
  - 与 `ui-ux-pro-max` 的条目合成一份 `Apple-style-spec.md`（见 docs）；
  - 站点从「宋体编辑式」改版为 Apple 风格，是独立重写，不是 fork。

### 3. `avoid-ai-writing-cn`（中文写作去 AI 味 Skill）

- 来源：知乎圈子「去AI味写作技巧」社区免费分享的 Skill（通过 DSH skill 目录安装使用）。
- 许可证：社区免费分享；无单独 LICENSE 文件。
- 用到什么：文档与站点文案写作时规避「首先/其次/综上所述/赋能/抓手」等 AI 腔的写法纪律。
- 本项目做了什么：只借鉴写作原则，`docs/` 里的文档均为本项目独立撰写。

---

## 二、运行时依赖（非复制代码，通过包管理引用）

| 依赖 | 用途 | 许可证 |
|---|---|---|
| Python 标准库 | CDP WebSocket 客户端（`cdp_mouse.py`）、文件/路径处理 | PSF License |
| Chrome DevTools Protocol | 控制已登录浏览器（读页面、注入输入事件） | Chromium/BSD 风格 |
| Google Chrome | 调试实例（复用本人已登录会话） | Google Chrome Terms |
| reportlab | Markdown → 2 页 A4 简历 PDF 生成 | BSD 3-Clause |
| pypdf | PDF 页数/文本提取校验 | BSD 3-Clause |
| DeepSeek Harness（DSH） | 运行 Agent、加载 skills、定时任务 | 专有运行时，本项目不捆绑 |

---

## 三、平台与数据说明

- 自动化目标平台为 **BOSS 直聘**（`www.zhipin.com`）。本项目**不属于** BOSS 直聘官方产品，
  与 BOSS 直聘无隶属、授权或背书关系。
- 使用本项目前请阅读平台用户协议。自动化操作可能违反服务条款并导致账号限制，
  **风险由使用者自行承担**；仓库内所有脚本默认只在工作时间低频运行，且优先使用平台自身的官方能力。
- 本项目采集的岗位数据来自公开搜索列表页；示例 JD 仅用于演示过滤逻辑，不含任何真实投递记录。

---

## 四、本项目自身

- 项目主体（自动化工具链、文档、脱敏样例）由本项目作者独立编写。
- 许可证：MIT（见 `LICENSE`）。第三方素材的许可证不因本项目 MIT 授权而改变，
  以其各自原始许可证为准。
