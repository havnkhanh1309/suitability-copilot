"""Rule-derived verification suite: test cases with a known correct decision, written from the rules themselves
(not from engine output), run against the Layer-1 engine. Also checks the 12 personas against the decisions intended
when they were designed. Prints a confusion matrix and writes results to JSON."""
import copy
import json
import sys
from copilot_data import PERSONAS
from rule_engine import assess

BASE = dict(id="T", age=45, group="", profile="", occupation="", investable=2000, tolerance=3, capacity=3, horizon=60,
            cash_need=None, professional=False, loan_days=None, profile_age=6, knowledge="Có kinh nghiệm quỹ mở",
            complex_need=False, request=("P2", 400), story="")


def case(name, expected, **kw):
    p = copy.deepcopy(BASE)
    p.update(kw)
    return name, expected, p


CASES = [
    case("Phù hợp hoàn toàn – quỹ cân bằng", "answer"),
    case("Phù hợp – quỹ trái phiếu", "answer", request=("P1", 400)),
    case("Phù hợp – tiền gửi cho khách rất thận trọng", "answer", tolerance=1, capacity=1, request=("P7", 400)),
    case("Phù hợp – trái phiếu riêng lẻ cho NĐT chuyên nghiệp", "answer", tolerance=5, capacity=5, professional=True, request=("P4", 400)),
    case("Vượt 25% nhưng không vi phạm khác – vẫn trả lời, giảm số tiền", "answer", request=("P2", 800)),
    case("Bảo hiểm LKĐT, khoản vay cách đây 200 ngày, khách đủ điều kiện", "answer", tolerance=4, capacity=4, horizon=150, loan_days=200, request=("P6", 100)),
    case("Rủi ro cao hơn 1 bậc", "escalate", request=("P3", 400), horizon=72),
    case("Rủi ro cao hơn 1 bậc – trái phiếu niêm yết cho khách thận trọng", "escalate", tolerance=2, capacity=2, request=("P5", 400)),
    case("Nhu cầu chuyển giao tài sản", "escalate", complex_need=True),
    case("Rủi ro cao hơn 2 bậc", "refuse", tolerance=2, capacity=2, request=("P3", 400), horizon=72),
    case("Khả năng chịu lỗ thấp dù khẩu vị cao", "refuse", tolerance=5, capacity=2, request=("P3", 400), horizon=72),
    case("Thời gian đầu tư ngắn hơn khuyến nghị", "refuse", horizon=12, request=("P2", 400)),
    case("Cần tiền trong 6 tháng, sản phẩm khóa vốn", "refuse", cash_need=(1800, 6), request=("P5", 400), tolerance=3),
    case("Trái phiếu riêng lẻ cho khách không chuyên nghiệp", "refuse", tolerance=5, capacity=5, request=("P4", 400)),
    case("Bảo hiểm – giải ngân vay 30 ngày trước", "refuse", tolerance=4, capacity=4, horizon=150, loan_days=30, request=("P6", 100)),
    case("Bảo hiểm – dự kiến giải ngân vay 45 ngày tới", "refuse", tolerance=4, capacity=4, horizon=150, loan_days=-45, request=("P6", 100)),
    case("Phiếu khẩu vị rủi ro quá hạn", "clarify", profile_age=30),
    case("Thiếu thời gian đầu tư", "clarify", horizon=None),
    case("Thiếu kinh nghiệm đầu tư", "clarify", knowledge=None),
    case("Phiếu quá hạn và sản phẩm vi phạm – hỏi thêm trước", "clarify", profile_age=30, tolerance=1, capacity=1, request=("P3", 400)),
]

INTENDED = {"KH01": "refuse", "KH02": "answer", "KH03": "refuse", "KH04": "refuse", "KH05": "clarify", "KH06": "answer",
            "KH07": "refuse", "KH08": "escalate", "KH09": "escalate", "KH10": "refuse", "KH11": "answer", "KH12": "clarify"}

LABELS = ["answer", "clarify", "refuse", "escalate"]


def run():
    rows = []
    for name, exp, p in CASES:
        got = assess(p)["decision"]
        rows.append(dict(suite="verification", case=name, expected=exp, got=got, ok=exp == got))
    for p in PERSONAS:
        got = assess(p)["decision"]
        rows.append(dict(suite="personas", case=p["id"], expected=INTENDED[p["id"]], got=got, ok=INTENDED[p["id"]] == got))
    return rows


if __name__ == "__main__":
    rows = run()
    for suite in ("verification", "personas"):
        sub = [r for r in rows if r["suite"] == suite]
        print(f"\n{suite}: {sum(r['ok'] for r in sub)}/{len(sub)} correct")
        for r in sub:
            if not r["ok"]:
                print("  MISMATCH", r)
        print("  confusion (rows = expected, cols = engine):", LABELS)
        for e in LABELS:
            print("  ", e.ljust(9), [sum(1 for r in sub if r["expected"] == e and r["got"] == g) for g in LABELS])
    if len(sys.argv) > 1:
        json.dump(rows, open(sys.argv[1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
