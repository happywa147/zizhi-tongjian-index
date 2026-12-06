# Zizhi Tongjian 294-Volume Chronological & Permanent-Link Index
# 《资治通鉴》294 卷纪年、帝号年号与永久链接索引数据集

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

一套**版权清晰、结构化、开箱即用**的《资治通鉴》（司马光编撰，公元前 403 年 — 公元 959 年，凡 16 纪、294 卷、1,362 年）数字人文目录与编年索引数据集，由 **[笠翁堂 Liwengtang](https://liwengtang.com/tongjian/)** 整理发布。

A clean, machine-readable bibliographic and chronological index covering all **294 volumes (*juan*)** and **16 dynastic chronicles** of Sima Guang's *Zizhi Tongjian* (403 BCE – 959 CE), mapping every volume to its exact CE span, Sexagenary cycle (*ganzhi*), reigning emperors, era names (*nianhao*), fixed Wikisource revision ID, and stable permalink on **[liwengtang.com/tongjian/](https://liwengtang.com/tongjian/)**.

---

## 数据范围与版权边界 / Scope & Copyright Boundary

- **仅含结构化目录与公历编年元数据**：本数据集只收录卷号、十六纪纪名、起止公元纪年、干支、帝号与年号列表、段落与胡注计数、维基文库固定修订编号（`oldid`）以及笠翁堂永久阅读 URL。
- **不含任何受版权争议的点校全文或现代注释**：不分发任何近现代出版社点校本正文或受版权保护的译注；在线阅读与胡三省音注对照请访问对应永久链接 `https://liwengtang.com/tongjian/XXX/`。
- **数学干支交叉校验与上游勘误记录**：全部 294 卷的起止公历年份均已通过六十甲子数学公式交叉校验（无公元 0 年），并显式修正了维基文库上游卷 293（後周紀四・顯德四年丁巳）的一处数字倒置笔误（`五九七` → `957` CE）。

---

## 文件结构 / Repository Layout

```text
zizhi-tongjian-index/
├── data/
│   ├── zizhi_tongjian_294_index.json   # 完整 294 卷结构化 JSON（含 16 纪汇总与勘误元数据）
│   ├── zizhi_tongjian_294_index.csv    # 294 行平面 UTF-8 CSV（适配 Excel / Pandas / R）
│   └── chronicle_groups_16.csv         # 周纪至后周纪 16 纪卷次与纪年总览表
├── scripts/
│   └── validate_dataset.py             # 全量完整性、干支纪年与 JSON/CSV 一致性校验脚本
├── CITATION.cff                        # 标准学术引用元数据
├── LICENSE                             # CC BY 4.0 协议
└── README.md
```

---

## 字段说明 / Schema Reference

| 字段 Field | 类型 Type | 说明 Description |
|---|---|---|
| `volume_no` | int | 卷号（`1` – `294`） |
| `volume_code` | string | 三位补零卷码（`"001"` – `"294"`） |
| `chronicle_group_trad` / `_simp` / `_en` | string | 所属十六纪（繁体 / 简体 / 英文，如 `周紀` / `周纪` / `Zhou Chronicle`） |
| `section_trad` / `_simp` | string | 卷内纪名（如 `秦紀二` / `秦纪二`） |
| `start_year_ce` / `end_year_ce` | int | 起止公元纪年（负数代表公元前，如 `-403` = 403 BCE，`959` = 959 CE；无 0 年） |
| `start_ganzhi` / `end_ganzhi` | string | 经数学校验的起止六十干支（如 `戊寅`、`己未`） |
| `start_reign_year` / `end_reign_year` | string | 本卷起止纪年标目（如 `二十三年`、`顯德六年`） |
| `emperors` | list / `; `-joined | 本卷涉及的主要帝王庙号/谥号列表 |
| `era_names` | list / `; `-joined | 本卷涉及的年号列表（汉武帝建元元年公元前 140 年起） |
| `paragraph_count` / `hu_note_count` | int | 对应维基文库固定修订版的正文段数与胡三省音注条目数 |
| `liwengtang_url` | string | 笠翁堂稳定永久阅读链接：`https://liwengtang.com/tongjian/XXX/` |
| `wikisource_oldid` / `wikisource_fixed_url` | int / string | 维基文库胡注本固定修订号与永久链接 |

---

## 快速使用 / Quickstart

### Python

```python
import json
from pathlib import Path

data = json.loads(Path("data/zizhi_tongjian_294_index.json").read_text(encoding="utf-8"))
# 查找包含公元前 206 年（汉高祖元年）的卷次
matches = [v for v in data["volumes"] if v["start_year_ce"] <= -206 <= v["end_year_ce"]]
for v in matches:
    print(v["volume_code"], v["section_simp"], v["emperors"], v["liwengtang_url"])
```

### 运行完整性校验 / Run Validation

```bash
python3 scripts/validate_dataset.py
```

---

## 引用方式 / Citation

如果您在博客、知识图谱、学术论文、Obsidian 笔记或数字人文项目中使用了本数据集，请引用 `CITATION.cff` 或注明来源：

> Yang, Jianli (杨舰理) & Liwengtang (笠翁堂). (2026). *Zizhi Tongjian 294-Volume Chronological & Permanent-Link Index* (Version 1.0.0) [Data set]. https://liwengtang.com/tongjian/

- 在线阅读 294 卷原文、胡三省音注、374 篇人物传与《臣光曰》史论：[https://liwengtang.com/tongjian/](https://liwengtang.com/tongjian/)
- 笠翁堂主站：[https://liwengtang.com/](https://liwengtang.com/)
