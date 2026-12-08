# -*- coding: utf-8 -*-
"""Step table, status enum table and dunning rule table (markdown + xlsx)."""

import os

STEPS = [
    ("1", "出账日触发", "会员空间平台", "定时事件（每月 1 日，建议值）", "—",
     "平台按出账日生成当月出账任务，出账批次号唯一"),
    ("2", "生成账单草稿", "会员空间平台", "定时任务自动", "— → 草稿",
     "按合同计费规则 + 当期使用记录生成草稿：会员费/租金、会议室超额、打印等增值服务；金额 = 规则计算，以分为整数存储，非 AI 计算"),
    ("3", "计算并校验明细", "会员空间平台", "自动", "草稿", "逐项汇总费用明细并校验合计，生成审核单；金额字段为整数分"),
    ("4", "提交财务审核", "会员空间平台", "自动", "草稿 → 待审核", "生成审核单，附费用明细与逐项计算过程"),
    ("5", "财务审核（排他网关）", "财务", "人工", "待审核", "通过 → 发布账单；调整 → 调整金额"),
    ("6", "调整金额", "财务", "人工", "待审核（保持不变）", "原因必填并留痕：调整人、调整前后值、调整时间"),
    ("7", "重算后重提", "会员空间平台", "自动 + 人工", "待审核 → 待审核", "按调整结果重算金额与明细后重新提交审核"),
    ("8", "发布账单", "会员空间平台", "人工确认后自动", "待审核 → 已发布", "小程序 + 短信通知企业管理员，记录发布时间与操作人"),
    ("9", "企业查看账单", "企业管理员", "人工", "已发布", "查看费用明细、到期日（到期日 = 出账日 + 15 天，建议值）"),
    ("10", "是否有异议（排他网关）", "企业管理员", "人工", "已发布", "无异议 → 进入到期提醒与支付；有异议 → 财务核实"),
    ("11", "核实异议", "财务", "人工", "已发布 → 有异议", "核对合同与使用记录，判断调整或维持，书面回复企业"),
    ("12", "维持并回复", "财务", "人工", "有异议 → 已发布", "账单金额不变，书面答复后回到已发布，异议记录留痕"),
    ("13", "调整后重发", "财务 + 会员空间平台", "人工", "有异议 → 已发布", "按异议结论调整金额后重新发布，变更前后值留痕"),
    ("14", "作废账单", "财务", "人工", "已发布 → 已作废", "原因必填：重复出账、合同终止等；终态，不再计应收"),
    ("15", "到期前 3 天提醒", "会员空间平台", "定时事件（到期日 - 3 天，建议值）", "已发布（不变）", "小程序 + 短信提醒企业管理员即将到期"),
    ("16", "逾期 1 天提醒", "会员空间平台", "定时事件（到期日 + 1 天）", "已发布 → 逾期", "平台自动提醒并生成催缴任务，状态置逾期"),
    ("17", "逾期 7 天沟通", "会员经理", "定时事件触发人工", "逾期（不变）", "电话/线上沟通，记录承诺还款日，同步企业管理员"),
    ("18", "逾期 30 天处置", "管理层", "定时事件触发人工", "逾期（不变）", "决定是否限制部分权益；仍未回款继续跟踪"),
    ("19", "支付账单", "企业管理员", "人工", "已发布 / 逾期 / 部分支付", "线上支付或线下转账，按账单号支付，支持分次支付"),
    ("20", "线上支付回调确认", "会员空间平台", "自动", "—（入账）", "支付回调验签 + 幂等处理，回调金额以「分」入账"),
    ("21", "线下转账确认", "财务", "人工", "—（入账）", "核对银行流水后登记收款，保留流水号与凭证"),
    ("22", "收款是否足额（排他网关）", "财务", "人工 + 自动", "—", "足额 → 收款登记（已支付）；不足额 → 部分支付"),
    ("23", "部分支付", "财务", "人工 + 自动", "已发布 / 逾期 → 部分支付", "保留剩余应收，剩余金额继续按逾期分级催缴"),
    ("24", "收款登记", "财务", "人工 + 自动", "部分支付 / 逾期 → 已支付", "应收冲减至 0，平台自动取消后续催缴定时任务"),
    ("25", "开票申请", "企业管理员", "人工", "已支付 / 部分支付", "填写发票抬头、税号并提交开票信息"),
    ("26", "开具发票", "财务", "人工", "已支付", "按开票申请开票，发票号与开票时间回写账单"),
    ("27", "核销关闭", "财务 + 会员空间平台", "自动", "已支付 → 已核销", "收款与开票完成后核销，账单关闭（终态）"),
]

STATUSES = [
    ("草稿", "账单已生成、尚未提交审核", "出账日定时任务生成 / 人工补录",
     "待审核", "会员空间平台", "未提交前可修改或删除；不计入应收"),
    ("待审核", "已提交财务审核", "草稿提交审核",
     "已发布 / 草稿（调整后重算）", "财务", "审核通过或调整均需留痕，调整必须填写原因"),
    ("已发布", "已推送企业，可查看、支付、提异议", "财务审核通过并发布",
     "有异议 / 逾期 / 部分支付 / 已支付 / 已作废", "财务", "到期日 = 出账日 + 15 天（建议值，待客户确认）"),
    ("有异议", "企业在异议期内提出异议", "企业管理员提交异议",
     "已发布（维持或调整后重发）/ 已作废", "财务", "异议必须书面回复；调整金额需记录前后值"),
    ("部分支付", "已收部分款项，仍有应收余额", "收款不足额（首次或多次）",
     "已支付（补齐剩余）/ 逾期（超过到期日仍未清）", "财务", "保留剩余应收；已收部分不重复催缴"),
    ("已支付", "应收已冲减至 0", "足额收款或财务线下收款登记",
     "已核销", "财务", "平台自动取消该账单后续催缴定时任务"),
    ("逾期", "超过到期日仍未足额付款", "到期未付（到期日 + 1 天定时任务）",
     "部分支付 / 已支付 / 已核销", "会员空间平台 / 会员经理 / 管理层", "按 1 / 7 / 30 天三级催缴，催缴不改变账单金额"),
    ("已核销", "收款与开票完成，账单关闭", "开票完成并核销",
     "—（终态）", "财务", "终态，不可再变更"),
    ("已作废", "账单作废，不再计入应收", "财务作废并填写原因（重复出账、合同终止等）",
     "—（终态）", "财务", "终态；需保留作废原因、操作人与时间"),
]

DUNNING = [
    ("到期前 3 天", "到期日 - 3 天", "定时事件（平台自动）", "会员空间平台",
     "小程序 + 短信发送到期提醒", "已发布（状态不变）", "建议值，待客户确认"),
    ("逾期 1 天", "到期日 + 1 天", "定时事件（平台自动）", "会员空间平台",
     "自动提醒 + 状态置逾期 + 生成催缴任务", "已发布 → 逾期", "首次提醒，不涉及人工沟通"),
    ("逾期 7 天", "到期日 + 7 天", "定时事件触发人工处理", "会员经理",
     "电话/线上沟通，记录承诺还款日，同步企业管理员", "逾期（状态不变）",
     "沟通记录留痕；承诺还款日可触发二次到期提醒"),
    ("逾期 30 天", "到期日 + 30 天", "定时事件触发人工处理", "管理层",
     "决定是否限制部分权益；仍未回款继续跟踪", "逾期（状态不变）",
     "限制权益范围与执行方式为建议值，待客户确认"),
]

RULES = [
    "金额口径：账单金额由平台计费规则计算并以「分」存整数，不由 AI 计算；AI 仅可用于生成说明文案，不得改动金额与明细。",
    "催缴终止：足额收款后平台自动取消该账单后续催缴定时任务；部分支付只关闭已收部分，剩余应收继续按逾期分级催缴。",
    "催缴不改金额：催缴动作只改变提醒与处理岗位，不改变账单金额与费用明细；如需调整金额必须走财务调整并留痕。",
    "建议值：出账日每月 1 日、到期日 = 出账日 + 15 天、到期前 3 天提醒、逾期 1 / 7 / 30 天分级，均为建议值，待客户确认后修订。",
]


def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join([" --- "] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |")
    return "\n".join(out)


def write_markdown(docs_dir):
    os.makedirs(docs_dir, exist_ok=True)
    files = {}

    steps_md = ["# 步骤说明表（S1-BP-016 账单生成与逾期催缴）", "",
                "全部数据为虚构示意；「建议值」均待客户确认。", "",
                _md_table(["序号", "步骤", "处理岗位", "触发方式", "状态变化", "说明 / 规则"],
                          STEPS), ""]
    files["steps.md"] = "\n".join(steps_md)

    status_md = ["# 账单状态枚举表（9 态）", "",
                 "状态取自同一份 spec，与泳道图中的节点一一对应。", "",
                 _md_table(["状态", "含义", "进入条件", "可流转到", "责任岗位", "备注"],
                           STATUSES), ""]
    files["status-enum.md"] = "\n".join(status_md)

    dunning_md = ["# 逾期分级催缴规则表（到期前 3 天 / 逾期 1 · 7 · 30 天）", "",
                  _md_table(["级别", "触发时点", "触发方式", "处理岗位", "动作", "状态结果", "备注"],
                            DUNNING), "",
                  "## 通用规则", ""]
    dunning_md += ["%d. %s" % (i + 1, r) for i, r in enumerate(RULES)]
    dunning_md.append("")
    files["dunning-rules.md"] = "\n".join(dunning_md)

    for name, text in files.items():
        with open(os.path.join(docs_dir, name), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write(text)
    return list(files)


def write_xlsx(path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="E2E8F0")
    head_font = Font(name="Microsoft YaHei", bold=True, size=10)
    body_font = Font(name="Microsoft YaHei", size=10)
    thin = Side(style="thin", color="94A3B8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def sheet(ws, title, headers, rows, widths):
        ws.title = title
        ws.append(headers)
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=c)
            cell.fill = head_fill
            cell.font = head_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center",
                                       wrap_text=True)
        for row in rows:
            ws.append(list(row))
        for r in range(2, ws.max_row + 1):
            for c in range(1, len(headers) + 1):
                cell = ws.cell(row=r, column=c)
                cell.font = body_font
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True,
                                           horizontal="left")
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"

    sheet(wb.active, "步骤说明表",
          ["序号", "步骤", "处理岗位", "触发方式", "状态变化", "说明 / 规则"],
          STEPS, [6, 22, 20, 26, 24, 62])
    sheet(wb.create_sheet(), "账单状态枚举",
          ["状态", "含义", "进入条件", "可流转到", "责任岗位", "备注"],
          STATUSES, [12, 26, 34, 34, 26, 44])
    sheet(wb.create_sheet(), "逾期催缴规则",
          ["级别", "触发时点", "触发方式", "处理岗位", "动作", "状态结果", "备注"],
          DUNNING, [14, 16, 20, 16, 44, 20, 34])

    ws = wb.create_sheet("通用规则")
    ws.title = "通用规则"
    ws.column_dimensions["A"].width = 120
    for i, rule in enumerate(RULES, start=1):
        cell = ws.cell(row=i, column=1, value=rule)
        cell.font = body_font
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    wb.properties.title = "S1-BP-016 账单流程步骤与规则表"
    wb.properties.creator = "ClawHunt delivery"
    wb.save(path)
    return path


if __name__ == "__main__":
    import sys
    docs = sys.argv[1] if len(sys.argv) > 1 else "docs"
    print(write_markdown(docs))
    print(write_xlsx(os.path.join(docs, "tables.xlsx")))
