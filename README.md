# Skills

How I work with agents. A collection of skills, workflows, and engineering practices.

我把和 Agent 协作时反复用到的方法整理在这里。每个技能聚焦一个任务，写清楚什么时候用、怎么做，以及怎样验证结果。

## 目录

| 分类 | 用途 |
| --- | --- |
| [Engineering](skills/engineering/) | 开发、调试与代码审查 |
| [Design](skills/design/) | 界面设计、交互与视觉验收 |
| [Productivity](skills/productivity/) | 写作、资料整理与日常自动化 |

## 添加技能

每个技能放在 `skills/<分类>/<技能名>/SKILL.md`，目录名与 `name` 一致。例如，排查页面字体闪烁的技能可以写在 `skills/engineering/debug-font-flash/SKILL.md`。

```markdown
---
name: debug-font-flash
description: 页面首次打开或站内跳转时，排查文字短暂变形、换字或布局跳动的问题。
---

1. 分别在冷启动、站内跳转和浏览器后退时复现问题。
2. 对比首帧和稳定后的实际渲染字体、文字宽度与字体请求时间。
3. 修复后用慢网和含新字符的页面复测，记录前后差异。
```

脚本、参考资料和模板按需放在技能目录下的 `scripts/`、`references/` 和 `assets/` 中。详见 [Agent Skills 规范](https://agentskills.io/specification)。

---

[noctyl](https://www.noctylx.top/) · [博客](https://blog.noctylx.top/) · [@noctylx](https://github.com/noctylx)
