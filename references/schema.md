# 字段与格式

## 条目行（profile/core.md、profile/norm/*.md、profile/project/*.md）
```
- [A012] **短标题（YYYY-MM-DD）**：一两句话的事实或偏好。（来源：原话片段或出处）
```
- 编号全局唯一、递增，永不改号、不重排；一条只说一件事；必须有日期与来源。
- 新编号 = 全库最大编号 + 1。写完运行 `check_kb.py --sync` 生成状态行与日志。

## 只读护栏（`readonly`）
| 对象 | 要求 | 说明 |
| --- | --- | --- |
| `profile/core.md` | 文件头必须有 `readonly: true` | 核心层只由本人确认后改动 |
| `profile/constraint/*.md` | 文件头必须有 `readonly: true` | 负向约束由本人确认后改动 |
| `calibration/labels.json` | 顶层必须有 `"readonly": true` | 标注样本只由本人反馈更新 |

缺失即报错（`check_kb.py` 直接红）。其余两级不强制：可追加（`profile/inbox.md`、`profile/hits.md`、`profile/observations.md`）与需确认（其余文件），只有规范、没有自动门。

## 状态表 profile/status.md
| 列 | 含义 | 示例 |
| --- | --- | --- |
| 编号 | A 编号 | A012 |
| 标题 | 条目前 20 字 | 结论必须带证据 |
| 类型 | 陈述 / 系统事实 / 整理摘要（本人文档）/ 推断经确认 | 陈述 |
| 位置 | 核心§章节、或 `norm/<topic>§章节`、 | 核心§红线与授权 |
| 日期 | 首次出现 | 2026-01-05 |
| 状态 | 现行 / 被取代 / 待确认 | 现行 |
| 备注 | 被取代写取代者编号；待确认写原因 | 被 `A030` 取代 |

## 分层文件头（`profile/norm|constraint|project|assets/*.md` 的 YAML）
| 字段 | 必填 | 取值 |
| --- | --- | --- |
| layer | 是 | 与所在目录同名：`norm` / `constraint` / `project` / `assets` |
| topic | 是 | 小写短横线 |
| load_when | 是 | 两种写法都合法：列表 `[标签, 标签]`，或单个纯字符串 `标签` |
| share | 是 | slice-ok（可切片给其他 agent）/ controller-only |
| budget_lines | 是 | 整数，文件行数上限 |
| expires | project 必填 | YYYY-MM-DD 或「项目结束」 |

## 其他文件
| 文件 | 行格式 |
| --- | --- |
| profile/inbox.md | - YYYY-MM-DD 类型 |「原话」| 已处理（去向）；类型：规则 / 陈述 / 纠错 / 批准 |
| profile/candidates.md | 表：日期 | 观察 | 出现任务 | 推测含义 | 次数 | 状态；库里已有等价条目时在「推测含义」写「已有：A012」，次数照实写（第二次就是 2） |
| profile/observations.md | 表：编号（O01）| 观察 | 次数 | 首次 | 最近 | 证据 | 反例 | 可收紧 |
| profile/hits.md | - YYYY-MM-DD A003 A005 |
| profile/CHANGELOG.md | - YYYY-MM-DD <新增/状态/结构>（理由） |
| errors/catalog.md | 表：编号 E01 | 现象 | 根因 | 预防（自动检查）| 复发 |
| calibration/labels.json | {"items": [{"id", "file", "expected": "行/不行", "labeled_by": "本人", "date", "standard_version"}]} |

## 预算
核心层软预算 120 行、硬上限 150 行；其他文件按 `budget_lines`。超出时**归位、降级或拆分，绝不删除**。
