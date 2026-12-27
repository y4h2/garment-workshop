# skill 和仓库怎么分工

现状：`sewn-garments` skill 有两份，都带着一整套代码：本机的 `~/.claude/skills/sewn-garments/` 和公开的 `y4h2/public-skills`。两份内容已经不一样，也都没有公主线、连衣裙工作台和跑步穿模修复。

建议以后这样分：

| 放哪 | 放什么 |
| --- | --- |
| 本仓库 | 全部代码、参数、图案、测试、许可说明。改代码只改这里。 |
| skill | 什么时候用、怎么一步步做、打版笔记（`pattern-notes.md`）、症状对照表（`troubleshooting.md`）、审美要求、交活前检查什么。不放代码。 |

skill 要改的地方（还没改，等用户同意）：

1. 删掉 `assets/workshop/`，`new_workshop.sh` 改成 clone 本仓库，再跑 `pipeline/people.sh` 和 `serve.sh`。
2. SKILL.md 里的路径换成新名字，见下表。
3. 加一节连衣裙工作台。
4. skill 里写明对应本仓库的哪个版本（tag 或提交号），免得说明和代码对不上。

本仓库公开之前，公开的 skill 不能这样改，否则别人拿不到代码。

## 新旧路径

| 旧 | 新 |
| --- | --- |
| `src/` | `pipeline/` |
| `src/tailor/原画尺寸.json` | `pipeline/tailor/concept_measurements.json` |
| `art/` | `pipeline/art/` |
| `编辑器/` | `coat-editor/` |
| `编辑器/版本`、`缓存`、`.工作` | `coat-editor/versions`、`cache`、`.work` |
| `编辑器/data/m_sim.glb` | `people/m_sim.glb` |
| `公主裙/` | `dress-workbench/` |
| `公主裙/成品`、`.工作` | `dress-workbench/out`、`.work` |
| `公主裙/data/f_show.glb` | `dress-workbench/data/body.glb`（静态、没有骨架） |
| `工作/` | `work/` |

旧版本可以接着用：把 `编辑器/版本/` 里的文件夹复制到 `coat-editor/versions/`，编辑器就能列出来。
