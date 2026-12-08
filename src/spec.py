# -*- coding: utf-8 -*-
"""Single source of truth for the S1-BP-016 billing / collection swimlane.

Coordinates are page units (1 unit = 1 pt in the PDF export, 2 px in the PNG
export).  Layout constants below are the only place geometry is defined; the
drawio file, the PNG and the PDF are all generated from this model.

This module holds data constants only: lane names, node and edge dicts, table
copy and legend text, plus the page geometry.  It contains no branching logic,
no I/O and no rendering code, so there is no hidden behaviour behind the
diagram beyond the constants listed below.
"""

# ---------------------------------------------------------------- page ----
PAGE_W = 2600
PAGE_H = 1500

LANE_X = 24
LANE_W = 2552
LANE_HEADER_W = 96
LANES_Y = 104
LANE_H = 244
CONTENT_X = LANE_X + LANE_HEADER_W + 16      # 136
COL_W = 204
NODE_W = 172
COLS = 12

TITLE = "会员空间平台 · 账单生成与逾期催缴流程泳道图"
SUBTITLE = ("S1-BP-016 ｜ 泳道到岗位：会员空间平台 / 财务 / 会员经理 / "
            "企业管理员（会员企业）/ 管理层 ｜ v1.0 ｜ 全部为虚构示意数据")
CHAIN = "出账日 → 生成草稿 → 财务审核 → 发布 → 企业查看 / 异议 → 到期提醒 → 逾期 1/7/30 天分级催缴 → 收款登记 → 开票 → 核销关闭"

# -------------------------------------------------------------- colours ----
INK = "#0f172a"
SUB = "#334155"
MUTED = "#64748b"
EDGE = "#475569"
LANE_BORDER = "#94a3b8"
LANE_HEAD_FILL = "#e2e8f0"
LANE_FILL_A = "#f8fafc"
LANE_FILL_B = "#f1f5f9"
TASK_FILL = "#eff6ff"
TASK_STROKE = "#2563eb"
GW_FILL = "#fef3c7"
GW_STROKE = "#d97706"
TIMER_STROKE = "#0f766e"
TIMER_FILL = "#ecfdf5"
END_STROKE = "#16a34a"
END_FILL = "#dcfce7"
NOTE_FILL = "#fffbeb"
NOTE_STROKE = "#d97706"
ACCENT = "#b45309"

LANES = [
    {"id": "PLATFORM", "name": "会员空间平台", "role": "平台系统与运营"},
    {"id": "FINANCE", "name": "财务", "role": "会员空间财务岗"},
    {"id": "MEMBER_MGR", "name": "会员经理", "role": "会员企业客户经理"},
    {"id": "ENTERPRISE", "name": "企业管理员（会员企业）", "role": "会员企业侧管理员"},
    {"id": "MGMT", "name": "管理层", "role": "会员空间管理层"},
]

# ---------------------------------------------------------------- nodes ----
# kind: task | gateway | timer | end | note
# pos : single | top | bottom | gw | gw_bottom
NODES = [
    # -- 会员空间平台 ------------------------------------------------
    dict(id="T_BILL", lane=0, col=0, kind="timer", pos="single",
         title="出账日", body=["每月 1 日（建议值）", "待客户确认"]),
    dict(id="P_RULE", lane=0, col=1, kind="task", pos="bottom",
         title="按合同规则生成草稿",
         body=["合同计费规则 + 使用记录", "金额 = 规则计算",
               "以分为整数存储", "非 AI 计算"]),
    dict(id="P_DRAFT", lane=0, col=1, kind="task", pos="top",
         title="汇总费用项",
         body=["会员费/租金、会议室超额、", "打印等增值服务"]),
    dict(id="P_CALC", lane=0, col=2, kind="task", pos="top",
         title="校验合计与明细",
         body=["核对费用项与合计", "生成审核单"]),
    dict(id="N_MONEY", lane=0, col=2, kind="note", pos="bottom",
         title="金额口径",
         body=["平台规则计算，以「分」存整数；", "不由 AI 计算，AI 仅生成说明",
               "文案，不改金额。"]),
    dict(id="P_PUB", lane=0, col=4, kind="task", pos="single",
         title="发布账单", body=["状态：已发布", "小程序 + 短信通知企业"]),
    dict(id="T_3D", lane=0, col=6, kind="timer", pos="single",
         title="到期前 3 天", body=["平台自动发送提醒", "（建议值，待客户确认）"]),
    dict(id="P_CALLBACK", lane=0, col=7, kind="task", pos="single",
         title="线上支付回调确认", body=["验签 + 幂等处理", "回调金额入账（分）"]),
    dict(id="T_1D", lane=0, col=8, kind="timer", pos="single",
         title="逾期 1 天", body=["平台自动提醒", "（建议值，待客户确认）"]),
    dict(id="N_STOP", lane=0, col=10, kind="note", pos="single",
         title="说明",
         body=["足额收款后自动取消", "后续催缴定时任务", "（支付可在发布后", "任意时点发生）"]),

    # -- 财务 --------------------------------------------------------
    dict(id="G_REVIEW", lane=1, col=3, kind="gateway", pos="gw",
         title="财务审核", body=["排他网关"]),
    dict(id="F_ADJUST", lane=1, col=3, kind="task", pos="bottom",
         title="调整金额", body=["原因必填并留痕", "调整人/前后值/时间"]),
    dict(id="F_VERIFY", lane=1, col=5, kind="task", pos="single",
         title="核实异议", body=["核对合同与使用记录", "调整或维持，书面回复"]),
    dict(id="F_VOID", lane=1, col=6, kind="task", pos="top",
         title="作废账单", body=["原因必填并留痕", "重复出账/合同终止"]),
    dict(id="E_VOID", lane=1, col=6, kind="end", pos="bottom",
         title="已作废（终态）", body=[]),
    dict(id="F_OFFLINE", lane=1, col=7, kind="task", pos="single",
         title="线下转账确认", body=["核对银行流水", "财务登记收款"]),
    dict(id="G_PAID", lane=1, col=8, kind="gateway", pos="gw",
         title="收款是否足额", body=["排他网关"]),
    dict(id="F_PARTIAL", lane=1, col=8, kind="task", pos="bottom",
         title="部分支付", body=["保留剩余应收", "状态→部分支付"]),
    dict(id="F_PAID", lane=1, col=9, kind="task", pos="single",
         title="收款登记", body=["状态→已支付", "应收冲减至 0"]),
    dict(id="F_INVOICE", lane=1, col=10, kind="task", pos="single",
         title="开具发票", body=["按开票申请开票", "发票号回写账单"]),
    dict(id="E_CLOSE", lane=1, col=11, kind="end", pos="single",
         title="核销关闭（已核销）", body=[]),

    # -- 会员经理 ----------------------------------------------------
    dict(id="T_7D", lane=2, col=9, kind="timer", pos="top",
         title="逾期 7 天", body=["会员经理沟通", "（建议值，待客户确认）"]),
    dict(id="M_LOG", lane=2, col=9, kind="task", pos="bottom",
         title="沟通并记录", body=["记录承诺还款日", "同步企业管理员"]),
    dict(id="N_ESCALATE", lane=2, col=3, kind="note", pos="single",
         title="催缴分级与处理岗位",
         body=["1 天：平台自动提醒", "7 天：会员经理沟通", "30 天：管理层决策"]),

    # -- 企业管理员 --------------------------------------------------
    dict(id="E_VIEW", lane=3, col=4, kind="task", pos="single",
         title="小程序查看账单", body=["明细、到期日", "在线支付 / 线下转账"]),
    dict(id="G_DISPUTE", lane=3, col=5, kind="gateway", pos="gw",
         title="是否有异议", body=["排他网关"]),
    dict(id="E_PAY", lane=3, col=7, kind="task", pos="single",
         title="支付账单", body=["线上支付 / 线下转账", "按账单号支付"]),
    dict(id="E_INVOICE_REQ", lane=3, col=9, kind="task", pos="single",
         title="开票申请", body=["填写抬头、税号", "提交开票信息"]),

    # -- 管理层 ------------------------------------------------------
    dict(id="T_30D", lane=4, col=10, kind="timer", pos="top",
         title="逾期 30 天", body=["管理层决定是否", "限制部分权益"]),
    dict(id="G_DECIDE", lane=4, col=10, kind="gateway", pos="gw_bottom",
         title="是否限制权益", body=["排他网关"]),
    dict(id="E_MGMT_END", lane=4, col=11, kind="end", pos="single",
         title="进入管理层处置", body=[]),
]

# ---------------------------------------------------------------- edges ----
# exit / entry : side of the source / target cell the connector leaves from.
# via          : orthogonal waypoints, list of ("x", value) / ("y", value).
# style        : flow | alt | exception
# kind         : "normal" (solid) | "dashed"
EDGES = [
    dict(id="e01", src="T_BILL", dst="P_DRAFT", label="",
         exit="r", entry="l", via=[("x", 330), ("y", 168)]),
    dict(id="e01b", src="P_DRAFT", dst="P_RULE", label="",
         exit="b", entry="t", via=[]),
    dict(id="e02", src="P_RULE", dst="P_CALC", label="",
         exit="r", entry="l", via=[("x", 544), ("y", 168)]),
    dict(id="e03", src="P_CALC", dst="G_REVIEW", label="提交审核",
         exit="r", entry="t", exit_frac=0.78,
         via=[("x", 772), ("y", 330), ("x", 850)], label_at=(806, 330)),
    dict(id="e04", src="G_REVIEW", dst="P_PUB", label="通过",
         exit="r", entry="b", entry_frac=0.244,
         via=[("x", 932), ("y", 300), ("x", 1010)], label_at=(971, 292)),
    dict(id="e05", src="G_REVIEW", dst="F_ADJUST", label="调整",
         exit="b", entry="t", via=[], label_at=(876, 478)),
    dict(id="e06", src="F_ADJUST", dst="P_CALC", label="重算后重提",
         exit="l", entry="r", via=[("x", 748), ("y", 168)],
         label_at=(748, 450)),
    dict(id="e07", src="P_PUB", dst="E_VIEW", label="已发布",
         exit="r", entry="t",
         via=[("x", 1156), ("y", 880), ("x", 1054)], label_at=(1190, 252)),
    dict(id="e08", src="E_VIEW", dst="G_DISPUTE", label="",
         exit="r", entry="l", via=[("x", 1166), ("y", 904)]),
    dict(id="e09", src="G_DISPUTE", dst="F_VERIFY", label="有异议",
         exit="l", entry="t",
         via=[("x", 1180), ("y", 400), ("x", 1258)], label_at=(1215, 393)),
    dict(id="e10", src="G_DISPUTE", dst="T_3D", label="无异议",
         exit="r", entry="t",
         via=[("x", 1368), ("y", 150), ("x", 1404)], label_at=(1386, 138)),
    dict(id="e11", src="F_VERIFY", dst="P_PUB", label="调整后重发",
         exit="t", entry="b", entry_frac=0.78,
         via=[("y", 304), ("x", 1102)], label_at=(1210, 296)),
    dict(id="e12", src="F_VERIFY", dst="G_DISPUTE", label="维持并回复",
         exit="b", entry="t", via=[], label_at=(1222, 690)),
    dict(id="e13", src="P_PUB", dst="F_VOID", label="作废",
         exit="b", entry="t",
         via=[("y", 336), ("x", 1462)], label_at=(1420, 328)),
    dict(id="e14", src="F_VOID", dst="E_VOID", label="",
         exit="b", entry="t", via=[("y", 480), ("x", 1402)]),
    dict(id="e15", src="T_3D", dst="T_1D", label="到期未付",
         exit="t", entry="t",
         via=[("y", 112), ("x", 1812)], label_at=(1620, 126)),
    dict(id="e16", src="T_3D", dst="E_PAY", label="到期支付",
         exit="b", entry="t",
         via=[("y", 300), ("x", 1768), ("y", 880), ("x", 1666)],
         label_at=(1596, 292)),
    dict(id="e17", src="E_PAY", dst="P_CALLBACK", label="线上支付",
         exit="l", entry="t",
         via=[("x", 1564), ("y", 150), ("x", 1666)], label_at=(1538, 902)),
    dict(id="e18", src="E_PAY", dst="F_OFFLINE", label="线下转账",
         exit="t", entry="b", via=[], label_at=(1666, 800)),
    dict(id="e19", src="P_CALLBACK", dst="G_PAID", label="回调入账",
         exit="b", entry="t",
         via=[("y", 330), ("x", 1870)], label_at=(1806, 322)),
    dict(id="e20", src="F_OFFLINE", dst="G_PAID", label="到账确认",
         exit="r", entry="l",
         via=[("x", 1780), ("y", 416)], label_at=(1778, 442)),
    dict(id="e21", src="G_PAID", dst="F_PAID", label="足额",
         exit="r", entry="l",
         via=[("x", 1962), ("y", 470)], label_at=(1962, 441)),
    dict(id="e22", src="G_PAID", dst="F_PARTIAL", label="不足额",
         exit="b", entry="t", via=[], label_at=(1900, 478)),
    dict(id="e23", src="F_PARTIAL", dst="T_7D", label="差额继续催缴",
         exit="b", entry="t",
         via=[("y", 600), ("x", 2016)], label_at=(1928, 592)),
    dict(id="e24", src="T_1D", dst="T_7D", label="逾期未付",
         exit="r", entry="l",
         via=[("x", 1972), ("y", 658)], label_at=(1972, 588)),
    dict(id="e25", src="T_7D", dst="M_LOG", label="",
         exit="b", entry="t", via=[("y", 706), ("x", 2074)]),
    dict(id="e26", src="M_LOG", dst="T_30D", label="仍未回款",
         exit="r", entry="t",
         via=[("x", 2176), ("y", 1060), ("x", 2220)], label_at=(2220, 1078)),
    dict(id="e27", src="T_30D", dst="G_DECIDE", label="",
         exit="b", entry="t",
         via=[("y", 1190), ("x", 2278)]),
    dict(id="e28", src="G_DECIDE", dst="E_MGMT_END", label="是：限制权益",
         exit="r", entry="l",
         via=[("x", 2370), ("y", 1202)], label_at=(2360, 1236)),
    dict(id="e29", src="G_DECIDE", dst="F_PAID", label="否：继续跟踪",
         exit="l", entry="b",
         via=[("x", 2184), ("y", 540), ("x", 2074)], style="dashed",
         label_at=(2116, 1204)),
    dict(id="e30", src="F_PAID", dst="E_INVOICE_REQ", label="开票申请",
         exit="r", entry="t",
         via=[("x", 2166), ("y", 890), ("x", 2074)], label_at=(2122, 880)),
    dict(id="e31", src="E_INVOICE_REQ", dst="F_INVOICE", label="提交开票",
         exit="r", entry="b",
         via=[("x", 2278)], label_at=(2220, 950)),
    dict(id="e32", src="F_INVOICE", dst="E_CLOSE", label="开票完成",
         exit="r", entry="l", via=[], label_at=(2383, 418)),
]

LEGEND_SHAPES = [
    ("task", "任务 / 操作步骤"),
    ("gateway", "排他网关（二选一）"),
    ("timer", "定时事件（时间触发）"),
    ("end", "结束状态"),
    ("note", "注释 / 口径说明"),
]

LEGEND_LINES = [
    "建议值（均待客户确认）：出账日每月 1 日；到期日 = 出账日 + 15 天；到期前 3 天提醒；逾期 1 / 7 / 30 天分级催缴。"
    "如核心团队提供访谈纪要或 SOP 卡片，以纪要为准修订并在下版标注修订来源。",
    "金额口径：账单金额由平台计费规则计算并以「分」存整数，不由 AI 计算；AI 仅可用于生成说明文案，不得改动金额与明细。",
    "催缴终止：足额收款后，平台自动取消该账单后续催缴定时任务；部分支付仅关闭当期已收部分，剩余应收继续按逾期分级催缴。",
]
