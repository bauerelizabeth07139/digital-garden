# digital-garden

*数字花园引擎* —— 一个零依赖的静态站点生成器：笔记带**成熟度标签**（种子 → 幼苗 → 常青树），并**自动生成知识图谱**。

A dependency-free static site generator for note-takers. Markdown notes carry a **maturity level** (seed -> sprout -> evergreen) and reference each other through `[[wiki links]]`; the engine renders a static, self-hosted site with automatic **backlinks** and a **knowledge graph** — no build tooling, no JavaScript frameworks, pure Python standard library output.

![python](https://img.shields.io/badge/python-3.8%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![zero-deps](https://img.shields.io/badge/deps-zero-brightgreen)

## 特性 Features

- **成熟度标签 Maturity badges**：每篇笔记标记 `seed`（种子）/ `sprout`（成长）/ `evergreen`（常青树），索引页按成熟度分组、着色，直观反映知识生长状态。
- **自动知识图谱 Knowledge graph**：引擎从 `[[ wiki links ]]` 自动抽取关系，生成可交互力导向图（拖拽、过滤、悬停），并用虚线节点标出“被引用但尚未书写”的笔记 —— 告诉你下一步该种什么。
- **反向链接 Backlinks**：每页自动列出“链接到此笔记”的所有笔记，孤儿笔记（无任何反向链接）在首页显式标注。
- 内置轻量 Markdown 渲染器（代码块、列表、引用、emphasis、链接、图片）。
- 零第三方依赖，纯 Python 标准库；`--serve` 一键本地预览。

## 安装 Install

```bash
pip install .            # 在仓库目录内
# 或免安装直接使用
python -m garden --help
```

## 快速上手 Quick start

```bash
# 1. 初始化示例花园（生成 notes/ + garden.json）
garden init my-garden

# 2. 构建静态站点并本地预览
garden build -n my-garden/notes -o my-garden/output --serve 8000

# 浏览器打开 http://127.0.0.1:8000/
```

## 笔记格式 Note format

每篇笔记是一个带 frontmatter 的 Markdown 文件：

```markdown
---
title: 常青树为何常青
date: 2026-08-27
maturity: evergreen
tags:
  - gardening
  - writing
---

常青树是被充分链接、持续修订、彼此印证的知识。
参见 [[What is a digital garden]]，以及 [[知识图谱]]。
```

`maturity` 取值：

| key        | 含义                       | 颜色     |
| ---------- | -------------------------- | -------- |
| `seed`     | 刚种下的粗糙想法           | 琥珀     |
| `sprout`   | 在成长、正在打磨           | 绿色     |
| `evergreen`| 稳定、彼此印证的知识       | 青绿     |

链接用 `[[笔记标题]]` 或 `[[笔记标题|显示文本]]`；指向不存在笔记的链接会以灰色虚线样式渲染，并作为“缺失节点”出现在知识图谱中。

站点配置（可选）写在 notes 目录旁的 `garden.json`：

```json
{ "title": "My Digital Garden", "subtitle": "notes growing in public" }
```

## 命令行 Command line

```bash
garden init [dir]                                        # 新建花园骨架
garden build -n notes/ -o output/ [--title T] [--subtitle S] [--serve 8000]
```

## 生成产物 Output

```
output/
├── index.html     # 首页：按成熟度分组的笔记卡片 + 统计
├── graph.html     # 交互式知识图谱（内联 JS，无外部依赖/CDN）
├── graph.json     # 知识图谱原始数据（供二次开发）
├── style.css      # 独立样式表
└── <slug>.html    # 每篇笔记的独立页面（含正文 + 反向链接）
```

## 测试 Tests

```bash
python -m unittest discover -s tests
```

## License

[MIT](LICENSE)