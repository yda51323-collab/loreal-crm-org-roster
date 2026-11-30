# -*- coding: utf-8 -*-
"""欧莱雅会员 CRM 运营团队名录导出与校验。"""
import csv
import sys

BRAND = "欧莱雅"
SNAPSHOT = "2026-11"

GROUP_MAP = {
    "CRM-会员增长": "会员增长组",
    "CRM-内容运营": "内容运营组",
    "CRM-私域触达": "私域触达组",
}


class LorealRosterExporter(object):
    """加载 HR 快照，按事业部口径归一后输出。"""

    def __init__(self, path):
        self.path = path
        self.rows = []

    def load(self):
        with open(self.path, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                r["小组"] = GROUP_MAP.get(r["小组"], r["小组"])
                self.rows.append(r)
        return self.rows

    def check_settle(self):
        bad = []
        for i, r in enumerate(self.rows, start=2):
            card = r.get("工资卡号", "")
            if not (16 <= len(card) <= 19) or not card.isdigit():
                bad.append((i, r.get("工号"), "卡号位数异常"))
        return bad

    def summary(self):
        out = {}
        for r in self.rows:
            out[r["小组"]] = out.get(r["小组"], 0) + 1
        return out


if __name__ == "__main__":
    p = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else "data/crm_org_roster.csv"
    ex = LorealRosterExporter(p)
    ex.load()
    print("%s %s 名录 %d 人" % (BRAND, SNAPSHOT, len(ex.rows)))
    for k, v in sorted(ex.summary().items()):
        print("  %-12s %d" % (k, v))
    for row in ex.check_settle():
        print("  异常 行%d 工号%s %s" % row)
