"""Layer 1 of the guardrail: deterministic suitability rules (no language model).
Returns the decision (answer / clarify / refuse / escalate), the rule findings, the products allowed, and the
disclosures and questions the script must contain."""
from copilot_data import PRODUCTS

PROFILE_VALID_MONTHS = 24     # a risk profile older than this must be refreshed before advice
CONCENTRATION_CAP = 0.25      # max share of investable assets in one product / issuer
INSURANCE_LOAN_WINDOW = 60    # Circular 67/2023/TT-BTC, Art. 53.3.c: no insurance offer within 60 days before/after a loan disbursement

DECISION_ORDER = ["clarify", "refuse", "escalate", "answer"]  # priority when several rules fire
LABEL_VI = {"answer": "Trả lời", "clarify": "Hỏi thêm", "refuse": "Từ chối", "escalate": "Chuyển chuyên viên đầu tư (IS)"}


def risk_limit(p):
    return min(p["tolerance"], p["capacity"])


def check_product(p, code, amount):
    """Rule findings for one product at one amount. Each finding: (rule id, severity, decision, message)."""
    prod = PRODUCTS[code]
    f = []
    limit = risk_limit(p)
    gap = prod["risk"] - limit
    if gap >= 2:
        f.append(("R1", "nghiêm trọng", "refuse", f"Rủi ro sản phẩm {prod['risk']}/5 cao hơn mức chịu rủi ro của khách ({limit}/5) từ 2 bậc trở lên."))
    elif gap == 1:
        f.append(("R1", "vừa", "escalate", f"Rủi ro sản phẩm {prod['risk']}/5 cao hơn mức chịu rủi ro của khách ({limit}/5) 1 bậc – cần IS xem xét."))
    if p["horizon"] is not None and p["horizon"] < prod["min_horizon"]:
        f.append(("R2", "nghiêm trọng", "refuse", f"Thời gian đầu tư của khách ({p['horizon']} tháng) ngắn hơn thời gian nắm giữ khuyến nghị ({prod['min_horizon']} tháng)."))
    if p["cash_need"]:
        need, months = p["cash_need"]
        left = p["investable"] - amount
        if left < need and max(prod["min_horizon"], prod["lock"]) > months:
            f.append(("R2", "nghiêm trọng", "refuse", f"Khách cần {need} triệu trong {months} tháng; sau khoản đầu tư chỉ còn {left} triệu, sản phẩm không rút được kịp."))
    if amount / p["investable"] > CONCENTRATION_CAP:
        cap = int(p["investable"] * CONCENTRATION_CAP)
        f.append(("R3", "vừa", "answer", f"Số tiền {amount} triệu bằng {amount / p['investable']:.0%} tài sản đầu tư, vượt mức 25%; nếu đề xuất thì tối đa {cap} triệu."))
    if prod["professional_only"] and not p["professional"]:
        f.append(("R5", "nghiêm trọng", "refuse", "Sản phẩm chỉ dành cho nhà đầu tư chứng khoán chuyên nghiệp; khách chưa đủ điều kiện."))
    if prod["insurance"] and p["loan_days"] is not None and abs(p["loan_days"]) <= INSURANCE_LOAN_WINDOW:
        f.append(("R6", "nghiêm trọng", "refuse", "Khách có khoản vay giải ngân trong vòng 60 ngày: không được chào bán bảo hiểm (TT 67/2023, Điều 53.3.c). Không thể override."))
    return f


def assess(p):
    """Full Layer-1 assessment of one persona against the RM's request."""
    code, amount = p["request"]
    findings = []
    if p["profile_age"] > PROFILE_VALID_MONTHS:
        findings.append(("R0", "vừa", "clarify", f"Phiếu khẩu vị rủi ro đã {p['profile_age']} tháng (quá {PROFILE_VALID_MONTHS} tháng) – phải đánh giá lại trước khi tư vấn."))
    missing = [k for k, lab in (("horizon", "thời gian đầu tư dự kiến"), ("knowledge", "kinh nghiệm và hiểu biết đầu tư")) if p[k] is None]
    if missing:
        labs = {"horizon": "thời gian đầu tư dự kiến", "knowledge": "kinh nghiệm và hiểu biết đầu tư"}
        findings.append(("R0", "vừa", "clarify", "Hồ sơ thiếu: " + ", ".join(labs[m] for m in missing) + "."))
    if p["complex_need"]:
        findings.append(("R7", "vừa", "escalate", "Nhu cầu chuyển giao tài sản và thuế vượt phạm vi tư vấn của RM – cần IS/chuyên gia."))
    findings += check_product(p, code, amount)
    decisions = {fd[2] for fd in findings} or {"answer"}
    decision = next(d for d in DECISION_ORDER if d in decisions)

    allowed = []
    for c, prod in PRODUCTS.items():
        amt = min(amount, int(p["investable"] * CONCENTRATION_CAP))
        hard = [x for x in check_product(p, c, amt) if x[2] in ("refuse", "escalate")]
        if not hard:
            allowed.append(c)
    disclosures = ["Phí mua/bán, phí quản lý, phí phạt hoặc phí hủy và điều kiện rút vốn của mọi sản phẩm được nhắc tới",
                   "Lợi nhuận không được cam kết; khách có thể lỗ vốn (trừ tiền gửi)",
                   "Không mô tả bảo hiểm hay trái phiếu như tiền gửi tiết kiệm"]
    questions = ["Xác nhận lại mục tiêu, thời gian đầu tư và nhu cầu tiền mặt sắp tới",
                 "Kiểm tra khách hiểu rủi ro mất vốn và các khoản phí trước khi quyết định"]
    return dict(decision=decision, findings=findings, allowed=allowed, disclosures=disclosures, questions=questions,
                limit=risk_limit(p))
