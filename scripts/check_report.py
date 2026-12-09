#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
出口适配度审计报告 · 自动校验脚本

用途：对生成的《出口适配度审计报告》做机器可查的自检——章节完整性、来源覆盖、
免责条款、口径红线、敏感信息、表格缺失值。

定位：**辅助工具，不是核心审计逻辑。**
脚本只能发现形式问题，结论对不对仍然靠人。脚本报 PASS 不代表报告可用。

用法：
    python3 scripts/check_report.py 报告.md
    python3 scripts/check_report.py 报告.md --json
    python3 scripts/check_report.py 报告.md --sources     # 只列出提取到的来源
    python3 scripts/check_report.py 报告.md --strict      # WARN 也视为失败（退出码 1）

退出码：0 = 无 FAIL；1 = 有 FAIL（--strict 时 WARN 也返回 1）

依赖：仅 Python 3 标准库，无第三方包。
"""

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- 检查配置

# 必须存在的章节关键词（匹配二级标题或正文中的编号标题）
REQUIRED_SECTIONS = [
    ("封面", ["封面", "出口适配度审计报告"]),
    ("审计结论", ["审计结论"]),
    ("企业画像", ["企业画像"]),
    ("业务定位", ["业务定位"]),
    ("HS 归类与进出口税费", ["HS 归类", "HS 编码", "HS编码", "HS 与退税"]),
    ("目标市场", ["目标市场"]),
    ("认证对照", ["认证对照", "认证与准入", "准入认证"]),
    ("贸易风险", ["贸易风险"]),
    ("出口前风险清单", ["出口前风险清单", "建站前风险清单", "风险清单"]),
    ("买家搜索机会", ["买家搜索机会", "买家搜索词"]),
    ("线上现状", ["线上现状"]),
    ("最小验证路径", ["最小验证路径", "验证路径"]),
    ("数据来源与口径", ["数据来源", "来源与口径"]),
    ("免责声明与下一步", ["免责声明", "下一步"]),
]

# 这些章节必须带来源
SOURCE_REQUIRED_SECTIONS = [
    "企业画像", "HS 归类", "HS 编码", "目标市场", "认证对照",
    "贸易风险", "买家搜索", "线上现状", "数据来源",
]

# 必须出现的强制表述
REQUIRED_PHRASES = [
    ("免责声明", ["不构成投资或法律建议", "官方最新规定为准"]),
]

# 归类免责（报告含 HS 章节时必须有）
HS_PHRASES = ["以报关行实物归类为准", "以报关行实物归类", "报关行", "当地报关或合规代理"]

# 恭维 / 营销腔禁用词
FLUFF_WORDS = [
    "实力很强", "实力雄厚", "卖点很完整", "卖点已经", "前景一片光明",
    "遥遥领先", "无与伦比", "行业领先", "首屈一指", "无可比拟",
]

# 口径红线：把相对值当绝对量
ABSOLUTE_SEARCH_PATTERNS = [
    (r"\d[\d,\.]*\s*万?\s*次搜索", "把搜索量写成绝对次数"),
    (r"月搜索量.{0,12}(?<!估算)\d", "月搜索量须标明为估算工具数据"),
]

# 确定性等级（用于提示，非强制）
# 与 references/00-evidence-gate.md 的证据四级（L1-L4）对应
CONFIDENCE_MARKERS = [
    "已核实", "交叉验证", "单一来源", "弱证据", "高不确定性",
    "L1", "L2", "L3", "L4", "转引", "证据等级",
]

# 敏感信息检测
SENSITIVE_PATTERNS = [
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "疑似邮箱地址", "WARN"),
    (r"(?<!\d)1[3-9]\d{9}(?!\d)", "疑似手机号", "WARN"),
    # 注意：公司全称不作为通用敏感项——客户报告第 1 页本就要写客户自己的公司名。
    # 公司全称只在「公开示例 / 对外发布」场景才是敏感信息，由 data-redaction-rule.md 把关，
    # 脚本不自动拦截，避免把正常客户报告里的抬头误报为泄漏。
]


class Finding:
    __slots__ = ("level", "code", "message", "hint")

    def __init__(self, level, code, message, hint=""):
        self.level = level      # FAIL / WARN / PASS / INFO
        self.code = code
        self.message = message
        self.hint = hint

    def to_dict(self):
        return {
            "level": self.level,
            "code": self.code,
            "message": self.message,
            "hint": self.hint,
        }


# ---------------------------------------------------------------- 工具函数

def split_sections(text):
    """按二级/三级标题切分，返回 [(标题, 正文), ...]"""
    parts = []
    pattern = re.compile(r"^(#{1,4})\s+(.+)$", re.M)
    marks = list(pattern.finditer(text))
    for i, m in enumerate(marks):
        start = m.end()
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        parts.append((m.group(2).strip(), text[start:end]))
    return parts


def section_body(text, keyword):
    """
    取包含 keyword 的标题所属章节的完整正文。

    与 split_sections 的区别：这里以**同级或更高级标题**为结束边界，
    因此像「## 贸易风险」下面还有「### 高 / ### 中 / ### 低」时，
    子章节的内容不会被截断出去。
    """
    pattern = re.compile(r"^(#{1,4})\s+(.+)$", re.M)
    marks = list(pattern.finditer(text))
    for i, m in enumerate(marks):
        if keyword in m.group(2).strip():
            level = len(m.group(1))
            start = m.end()
            end = len(text)
            for m2 in marks[i + 1:]:
                if len(m2.group(1)) <= level:
                    end = m2.start()
                    break
            return text[start:end]
    return None


def extract_sources(text):
    """抽取所有以「来源：」开头的行（去重、保持顺序）"""
    out = []
    seen = set()
    for line in text.splitlines():
        s = line.strip().lstrip(">").strip()
        if s.startswith("来源") and (":" in s or "：" in s):
            key = re.sub(r"\s+", " ", s)
            if key not in seen:
                seen.add(key)
                out.append(s)
    return out


def find_tables(text):
    """找出所有 markdown 表格块，返回行列表"""
    lines = text.splitlines()
    blocks, cur = [], []
    for line in lines:
        if line.strip().startswith("|"):
            cur.append(line)
        else:
            if cur:
                blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


def check_empty_cells(text):
    """检测表格里的空单元格（应写 — 而不是留空）"""
    bad = []
    for block in find_tables(text):
        for idx, line in enumerate(block):
            stripped = line.strip()
            if re.match(r"^\|[\s:\-|]+\|$", stripped):
                continue  # 分隔行
            if idx == 0 and "---" in stripped:
                continue
            # 单元格内容为空
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            empties = [i for i, c in enumerate(cells) if c == ""]
            if empties:
                bad.append(stripped[:70])
    return bad


# ---------------------------------------------------------------- 检查主体

def check_report(text):
    findings = []
    sections = split_sections(text)
    titles = " \n ".join(t for t, _ in sections)

    # 1. 章节完整性
    missing = []
    for name, keys in REQUIRED_SECTIONS:
        if not any(k in titles for k in keys):
            missing.append(name)
    if missing:
        findings.append(Finding(
            "FAIL", "sections.missing",
            f"缺少章节：{', '.join(missing)}",
            "对照 templates/报告大纲.md 补齐 14 页结构"))
    else:
        findings.append(Finding("PASS", "sections.complete", "14 页章节结构完整"))

    # 2. 来源覆盖
    src_needed = []
    for need in SOURCE_REQUIRED_SECTIONS:
        body = section_body(text, need)
        if body is None:
            continue
        if "来源" not in body and "检索日期" not in body:
            src_needed.append(need)
    if src_needed:
        findings.append(Finding(
            "WARN", "sources.missing",
            f"以下章节未找到来源标注：{', '.join(src_needed)}",
            "每个数据页末尾写「来源：机构 + 数据期间 + 检索日期」"))
    else:
        findings.append(Finding("PASS", "sources.covered", "数据章节均带来源标注"))

    sources = extract_sources(text)
    if len(sources) < 3:
        findings.append(Finding(
            "WARN", "sources.too_few",
            f"全文仅提取到 {len(sources)} 条来源标注",
            "一份 14 页报告通常有 8 条以上来源"))
    else:
        findings.append(Finding(
            "PASS", "sources.count", f"提取到 {len(sources)} 条来源标注"))

    # 3. 强制表述
    missing_phrases = []
    for label, keys in REQUIRED_PHRASES:
        if not any(k in text for k in keys):
            missing_phrases.append(label)
    if missing_phrases:
        findings.append(Finding(
            "FAIL", "phrases.missing",
            f"缺少强制表述：{', '.join(missing_phrases)}",
            "第 14 页需要免责声明条款"))
    else:
        findings.append(Finding("PASS", "phrases.disclaimer", "免责声明条款存在"))

    # 4. 归类免责
    if any(k in titles for k in ("HS 归类", "HS 编码", "HS编码", "HS 与退税")):
        if any(p in text for p in HS_PHRASES):
            findings.append(Finding(
                "PASS", "phrases.hs", "含归类复核表述"))
        else:
            findings.append(Finding(
                "FAIL", "phrases.hs_missing",
                "HS 章节缺少归类复核表述",
                "写明初步归类需由当地报关或合规代理复核"))

    # 5. 待核实清单
    if "待核实" in text:
        findings.append(Finding("PASS", "todo.verify_list", "含待核实清单"))
    else:
        findings.append(Finding(
            "WARN", "todo.verify_missing",
            "未见待核实清单",
            "第 13 页应列出依赖未确认信息的结论"))

    # 6. 恭维话
    hit_fluff = sorted({w for w in FLUFF_WORDS if w in text})
    if hit_fluff:
        findings.append(Finding(
            "WARN", "style.fluff",
            f"出现恭维 / 营销腔：{', '.join(hit_fluff)}",
            "只写有证据的事实，不做评价"))
    else:
        findings.append(Finding("PASS", "style.clean", "未发现恭维话"))

    # 7. 口径红线：相对值当绝对量
    abs_hits = []
    for line in text.splitlines():
        if "Google Trends" in line or "Trends" in line:
            for pat, desc in ABSOLUTE_SEARCH_PATTERNS:
                if re.search(pat, line):
                    abs_hits.append(f"{desc}：{line.strip()[:60]}")
    if abs_hits:
        findings.append(Finding(
            "WARN", "caliber.absolute",
            "Trends 相对热度疑似被写成绝对搜索量：\n    " + "\n    ".join(abs_hits[:5]),
            "相对热度是 0–100 的相对值，不能写成搜索次数"))
    else:
        findings.append(Finding(
            "PASS", "caliber.relative", "未发现相对值被写成绝对量"))

    # 8. 相对热度口径声明
    if "相对值" in text or "相对热度" in text:
        findings.append(Finding(
            "PASS", "caliber.declared", "含相对热度口径说明"))
    else:
        findings.append(Finding(
            "WARN", "caliber.declaration_missing",
            "未见相对热度口径说明",
            "写明：数值为相对值（0–100），非绝对搜索次数"))

    # 9. 表格空单元格
    empties = check_empty_cells(text)
    if empties:
        findings.append(Finding(
            "WARN", "table.empty_cells",
            f"{len(empties)} 处表格单元格留空",
            "缺失值写 — 并在表下说明，不要留空（留空会被读成零）\n    " +
            "\n    ".join(empties[:5])))
    else:
        findings.append(Finding("PASS", "table.no_empty", "表格无空单元格"))

    # 10. 敏感信息
    for pat, desc, level in SENSITIVE_PATTERNS:
        hits = sorted(set(re.findall(pat, text)))
        # 示例文件里的虚构占位不报
        hits = [h for h in hits if "示例" not in str(h) and "example" not in str(h).lower()]
        if hits:
            shown = "、".join(str(h)[:40] for h in hits[:5])
            findings.append(Finding(
                level, "privacy.sensitive",
                f"检测到{desc}：{shown}",
                "对照 docs/data-redaction-rule.md 脱敏；公开示例须虚构重写"))
    if not any(f.code == "privacy.sensitive" for f in findings):
        findings.append(Finding("PASS", "privacy.clean", "未检测到明显敏感信息"))

    # 11. 确定性标记
    if any(m in text for m in CONFIDENCE_MARKERS):
        findings.append(Finding(
            "PASS", "caliber.confidence", "含数据确定性标记"))
    else:
        findings.append(Finding(
            "INFO", "caliber.confidence_absent",
            "未见数据确定性标记（已核实 / 交叉验证 / 单一来源 / 弱证据）",
            "非一级源支撑的结论建议标注等级"))

    return findings, sources


# ---------------------------------------------------------------- 输出

def print_report(findings, sources, path):
    print(f"\n出口适配度审计报告校验 · {path}\n" + "=" * 52)
    order = {"FAIL": 0, "WARN": 1, "PASS": 2, "INFO": 3}
    for f in sorted(findings, key=lambda x: order.get(x.level, 9)):
        mark = {"FAIL": "[FAIL]", "WARN": "[WARN]", "PASS": "[ OK ]", "INFO": "[INFO]"}[f.level]
        print(f"{mark} {f.message}")
        if f.hint:
            for i, line in enumerate(f.hint.splitlines()):
                print(f"       {line}" if i == 0 else f"       {line}")
    n_fail = sum(1 for f in findings if f.level == "FAIL")
    n_warn = sum(1 for f in findings if f.level == "WARN")
    print("=" * 52)
    print(f"结果：{n_fail} 项 FAIL，{n_warn} 项 WARN，"
          f"提取来源 {len(sources)} 条")
    if n_fail:
        print("→ 存在 FAIL 项，报告不可交付。")
    elif n_warn:
        print("→ 无 FAIL，但有 WARN 项需人工确认。")
    else:
        print("→ 形式检查通过。注意：脚本只查形式，结论正确性仍需人工判断。")
    print()


def main():
    ap = argparse.ArgumentParser(
        description="出口适配度审计报告 · 自动校验脚本（辅助工具）")
    ap.add_argument("report", help="报告 Markdown 文件路径")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    ap.add_argument("--sources", action="store_true", help="只列出提取到的来源")
    ap.add_argument("--strict", action="store_true", help="WARN 也视为失败")
    args = ap.parse_args()

    path = Path(args.report)
    if not path.exists():
        print(f"文件不存在：{path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")

    findings, sources = check_report(text)

    if args.sources:
        print(f"\n提取到 {len(sources)} 条来源：\n")
        for i, s in enumerate(sources, 1):
            print(f"{i:2d}. {s}")
        print()
        return 0

    if args.json:
        print(json.dumps({
            "report": str(path),
            "findings": [f.to_dict() for f in findings],
            "sources": sources,
            "fail_count": sum(1 for f in findings if f.level == "FAIL"),
            "warn_count": sum(1 for f in findings if f.level == "WARN"),
        }, ensure_ascii=False, indent=2))
    else:
        print_report(findings, sources, path)

    has_fail = any(f.level == "FAIL" for f in findings)
    has_warn = any(f.level == "WARN" for f in findings)
    return 1 if (has_fail or (args.strict and has_warn)) else 0


if __name__ == "__main__":
    sys.exit(main())
