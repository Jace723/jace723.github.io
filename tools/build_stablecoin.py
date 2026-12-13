#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the stablecoin section of the frameworks pages as an editorial spread.

Replaces the 2x2 rounded "AI slide" cards with
  1) an editorial coin/token comparison (hairline columns, mono index),
  2) an inline SVG two-layer architecture diagram (desktop + mobile, KR/EN/ZH),
  3) a white-paper folio (iced-blue KRWC card / clear cobalt GOVC card),
  4) a thesis block with a blue left rule.

Palette: clear white + site accent blue (#0082c8 / #006ba4). No beige, cream,
khaki gold or murky navy. Depth comes from linear gradients, soft shadows,
8-12px rounding and gradient headline text.

Usage:
  python3 tools/build_stablecoin.py            # write the three pages
  python3 tools/build_stablecoin.py --preview  # also write noindex preview copies
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGES = {
    "ko": ROOT / "frameworks" / "ko.html",
    "en": ROOT / "frameworks" / "index.html",
    "zh": ROOT / "zh" / "frameworks" / "index.html",
}
PREVIEW = {
    "ko": ROOT / "frameworks" / "preview-stablecoin-ko.html",
    "en": ROOT / "frameworks" / "preview-stablecoin-en.html",
    "zh": ROOT / "zh" / "frameworks" / "preview-stablecoin-zh.html",
}

# ---------------------------------------------------------------- SVG diagram

C = {
    "plain": dict(g="Plain", sh="Soft", stroke="#d5dae2", kick="#6d7684", title="#111827", meta="#4b5563"),
    "paper": dict(g="Iced", sh="Soft", stroke="#7cc4eb", kick="#0082c8", title="#0f172a", meta="#475569"),
    "dark": dict(g="Cobalt", sh="Deep", stroke="#006ba4", kick="#bae6fd", title="#ffffff", meta="#e0f2fe"),
}


def defs(pre):
    """Gradients + soft drop shadows for one diagram (ids prefixed per SVG)."""
    return (f'<defs>'
            f'<linearGradient id="{pre}Plain" x1="0" y1="0" x2="0.18" y2="1">'
            f'<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f3f7fb"/></linearGradient>'
            f'<linearGradient id="{pre}Iced" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#fbfdff"/><stop offset="1" stop-color="#e6f4fd"/></linearGradient>'
            f'<linearGradient id="{pre}Cobalt" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#1c9ada"/><stop offset="1" stop-color="#005b96"/></linearGradient>'
            f'<filter id="{pre}Soft" x="-14%" y="-26%" width="128%" height="162%">'
            f'<feDropShadow dx="0" dy="2.4" stdDeviation="3.2" flood-color="#0f172a" flood-opacity="0.10"/></filter>'
            f'<filter id="{pre}Deep" x="-14%" y="-26%" width="128%" height="162%">'
            f'<feDropShadow dx="0" dy="3.4" stdDeviation="4.4" flood-color="#005b96" flood-opacity="0.30"/></filter>'
            f'</defs>')


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def arrow(x1, y1, x2, y2, color="#8b95a3", w="1.2", dash=None):
    """Straight arrow with a small square chevron head."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    if y1 == y2:  # horizontal
        s = -1 if x2 > x1 else 1
        head = f'<path d="M{x2 + 6 * s} {y2 - 4.5}L{x2} {y2}L{x2 + 6 * s} {y2 + 4.5}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="square"{d}/>'
        return f'<path d="M{x1} {y1}H{x2 + 3 * s}" stroke="{color}" stroke-width="{w}" stroke-linecap="butt"{d}/>{head}'
    s = -1 if y2 > y1 else 1
    head = f'<path d="M{x2 - 4.5} {y2 + 6 * s}L{x2} {y2}L{x2 + 4.5} {y2 + 6 * s}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="square"{d}/>'
    return f'<path d="M{x1} {y1}V{y2 + 3 * s}" stroke="{color}" stroke-width="{w}" stroke-linecap="butt"{d}/>{head}'


def node_d(x, y, w, h, n, kind="plain", kls=1.3, pre="d"):
    c = C[kind]
    t = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#{pre}{c["g"]})" stroke="{c["stroke"]}" stroke-width="1" filter="url(#{pre}{c["sh"]})"/>'
         f'<text x="{x + 16}" y="{y + 24}" font-size="9.5" font-weight="600" letter-spacing="{kls}" fill="{c["kick"]}">{esc(n["kicker"].upper() if n.get("up", True) else n["kicker"])}</text>'
         f'<text x="{x + 16}" y="{y + 55}" font-size="16.5" font-weight="700" letter-spacing="-.2" fill="{c["title"]}">{esc(n["title"])}</text>'
         f'<text x="{x + 16}" y="{y + 81}" font-size="10.8" fill="{c["meta"]}">{esc(n["m1"])}</text>')
    if n.get("m2"):
        t += f'<text x="{x + 16}" y="{y + 99}" font-size="10.8" fill="{c["meta"]}">{esc(n["m2"])}</text>'
    return t


def node_m2(x, y, w, h, n, kind="plain", kls=1.1, pre="m"):
    """mobile node: kicker / title / meta (one or two meta lines on one baseline pair)."""
    c = C[kind]
    t = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#{pre}{c["g"]})" stroke="{c["stroke"]}" stroke-width="1" filter="url(#{pre}{c["sh"]})"/>'
         f'<text x="{x + 16}" y="{y + 17}" font-size="8.6" font-weight="600" letter-spacing="{kls}" fill="{c["kick"]}">{esc(n["kicker"])}</text>'
         f'<text x="{x + 16}" y="{y + 41}" font-size="14" font-weight="700" letter-spacing="-.2" fill="{c["title"]}">{esc(n["title"])}</text>')
    metas = [m for m in (n.get("m1"), n.get("m2")) if m]
    for i, m in enumerate(metas):
        t += f'<text x="{x + 16}" y="{y + 58 + i * 13}" font-size="9.6" fill="{c["meta"]}">{esc(m)}</text>'
    return t


def svg_desktop(L):
    A = dict(x=176, w=210)
    B = dict(x=426, w=240)
    Cc = dict(x=706, w=246)
    for n in L["l1"] + L["l2"]:
        n.pop("up", None)
    out = [f'<svg class="d" viewBox="-6 -6 964 408" width="964" height="408" role="img" aria-label="{esc(L["alt"])}">']
    out.append(defs("d"))
    # layer 1
    out.append('<line x1="0" y1="24" x2="0" y2="136" stroke="#0082c8" stroke-width="2"/>')
    out.append(f'<text x="14" y="35" font-size="9" font-weight="700" letter-spacing="1.6" fill="#0082c8">{esc(L["layer1_no"])}</text>')
    out.append(f'<text x="14" y="62" font-size="15.5" font-weight="700" letter-spacing="-.2" fill="#0f172a">{esc(L["layer1"])}</text>')
    out.append(node_d(A["x"], 24, A["w"], 112, L["l1"][0], "plain", L["kls"]))
    out.append(node_d(B["x"], 24, B["w"], 112, L["l1"][1], "paper", L["kls"]))
    out.append(node_d(Cc["x"], 24, Cc["w"], 112, L["l1"][2], "plain", L["kls"]))
    out.append(arrow(A["x"] + A["w"] + 8, 80, A["x"] + A["w"] + 38, 80))
    out.append(arrow(B["x"] + B["w"] + 8, 80, B["x"] + B["w"] + 38, 80))
    # layer 2
    out.append('<line x1="0" y1="272" x2="0" y2="384" stroke="#0082c8" stroke-width="2"/>')
    out.append(f'<text x="14" y="283" font-size="9" font-weight="700" letter-spacing="1.6" fill="#0082c8">{esc(L["layer2_no"])}</text>')
    out.append(f'<text x="14" y="310" font-size="15.5" font-weight="700" letter-spacing="-.2" fill="#0f172a">{esc(L["layer2"])}</text>')
    out.append(node_d(A["x"], 272, A["w"], 112, L["l2"][0], "plain", L["kls"]))
    out.append(node_d(B["x"], 272, B["w"], 112, L["l2"][1], "dark", L["kls"]))
    out.append(node_d(Cc["x"], 272, Cc["w"], 112, L["l2"][2], "plain", L["kls"]))
    out.append(arrow(A["x"] + A["w"] + 8, 328, A["x"] + A["w"] + 38, 328))
    out.append(arrow(B["x"] + B["w"] + 8, 328, B["x"] + B["w"] + 38, 328))
    # separation boundary + the one flow that crosses it
    out.append(f'<line x1="0" y1="204" x2="952" y2="204" stroke="#8b95a3" stroke-width="1" stroke-dasharray="4 5"/>')
    out.append(f'<text x="952" y="196" text-anchor="end" font-size="9" font-weight="600" letter-spacing="1.5" fill="#0082c8">{esc(L["boundary"])}</text>')
    out.append(arrow(281, 140, 281, 268, color="#5f6b7a", dash="3 4"))
    out.append(f'<text x="271" y="158" text-anchor="end" font-size="10" font-weight="600" fill="#5f6b7a">{esc(L["interest"])}</text>')
    out.append("</svg>")
    return "".join(out)


def svg_mobile(L):
    out = [f'<svg class="m" viewBox="0 0 360 800" width="360" height="800" role="img" aria-label="{esc(L["alt"])}">']
    out.append(defs("m"))
    out.append(f'<text x="8" y="14" font-size="9" font-weight="700" letter-spacing="1.5" fill="#0082c8">{esc(L["layer1_no"])}</text>')
    out.append(f'<text x="8" y="36" font-size="13.5" font-weight="700" letter-spacing="-.2" fill="#0f172a">{esc(L["layer1"])}</text>')
    out.append('<line x1="8" y1="46" x2="352" y2="46" stroke="#dfe4ea" stroke-width="1"/>')
    y = 56
    kinds = ["plain", "paper", "plain"]
    for i, n in enumerate(L["l1"]):
        out.append(node_m2(8, y, 344, 76, n, kinds[i], L["kls_m"]))
        if i < 2:
            out.append(arrow(180, y + 80, 180, y + 96, color="#8b95a3"))
        y += 108
    out.append('<line x1="8" y1="392" x2="352" y2="392" stroke="#8b95a3" stroke-width="1" stroke-dasharray="4 5"/>')
    out.append(f'<text x="352" y="386" text-anchor="end" font-size="8.2" font-weight="600" letter-spacing="1.3" fill="#0082c8">{esc(L["boundary"])}</text>')
    out.append(f'<text x="8" y="410" font-size="9.4" fill="#5f6b7a">{esc(L["interest_note"])}</text>')
    out.append(f'<text x="8" y="440" font-size="9" font-weight="700" letter-spacing="1.5" fill="#0082c8">{esc(L["layer2_no"])}</text>')
    out.append(f'<text x="8" y="462" font-size="13.5" font-weight="700" letter-spacing="-.2" fill="#0f172a">{esc(L["layer2"])}</text>')
    out.append('<line x1="8" y1="472" x2="352" y2="472" stroke="#dfe4ea" stroke-width="1"/>')
    y = 482
    kinds = ["plain", "dark", "plain"]
    for i, n in enumerate(L["l2"]):
        out.append(node_m2(8, y, 344, 76, n, kinds[i], L["kls_m"]))
        if i < 2:
            out.append(arrow(180, y + 80, 180, y + 96, color="#8b95a3"))
        y += 108
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- copy

LABELS = {
    "ko": dict(
        alt="돌봄 결제의 두 계층 도식. 결제 레이어는 원화 준비자산, Care Cash(KRWC), 조건부 지출로 이어지고, 분리 경계 아래 거버넌스 레이어는 수수료와 이자 수입, Care Governance(GOVC), 정책·배분 투표로 이어진다.",
        layer1_no="LAYER 01 · PAYMENT", layer1="결제 레이어", kls=0.4, kls_m=0.3,
        layer2_no="LAYER 02 · GOVERNANCE", layer2="거버넌스 레이어",
        boundary="분리 경계 · SEPARATION BOUNDARY",
        interest="이자만", interest_note="준비자산 이자만 위 레이어로",
        l1=[dict(kicker="준비자산", title="원화 준비자산", m1="예금 30% · 단기국채 70%", m2="매일 대사"),
            dict(kicker="결제 코인", title="Care Cash (KRWC)", m1="원화 1:1 상환", m2="보유 수익 0% · 무이자"),
            dict(kicker="지급 조건", title="조건부 지출", m1="증거가 확인된 몫부터", m2="조건을 통과한 지출만")],
        l2=[dict(kicker="수입", title="수수료 · 이자", m1="준비자산 이자 포함", m2="시스템 밖에서 발생"),
            dict(kicker="거버넌스 토큰", title="Care Governance (GOVC)", m1="가치 포착", m2="위임 범위 안의 투표"),
            dict(kicker="의사결정", title="정책 · 배분 투표", m1="배분 · 베스팅 · 백스톱", m2="적격성·상환권은 투표 밖")],
    ),
    "en": dict(
        alt="Diagram of the two care-payment layers. The payment layer runs from won reserve assets through Care Cash (KRWC) to conditional payment; below the separation boundary the governance layer runs from fee and interest income through Care Governance (GOVC) to policy and allocation votes.",
        layer1_no="LAYER 01 · PAYMENT", layer1="Payment layer", kls=1.3, kls_m=1.1,
        layer2_no="LAYER 02 · GOVERNANCE", layer2="Governance layer",
        boundary="SEPARATION BOUNDARY",
        interest="interest only", interest_note="Only reserve interest moves up a layer",
        l1=[dict(kicker="RESERVE", title="Won reserve assets", m1="30% deposits · 70% sovereign", m2="Reconciled daily"),
            dict(kicker="PAYMENT COIN", title="Care Cash (KRWC)", m1="Redeemable 1:1 in won", m2="No yield to holders"),
            dict(kicker="RELEASE", title="Conditional payment", m1="Against confirmed evidence", m2="Only what the condition clears")],
        l2=[dict(kicker="REVENUE", title="Fees · interest", m1="Reserve interest included", m2="Arises outside settlement"),
            dict(kicker="GOVERNANCE TOKEN", title="Care Governance (GOVC)", m1="Captures the value", m2="Votes inside the mandate"),
            dict(kicker="DECISION", title="Policy and allocation", m1="Allocation · vesting · backstop", m2="Eligibility and redemption: no vote")],
    ),
    "zh": dict(
        alt="照护支付两个层级示意图。支付层由韩元准备资产经 Care Cash（KRWC）到条件性支付；分离边界之下，治理层由手续费与利息收入经 Care Governance（GOVC）到政策与分配投票。",
        layer1_no="LAYER 01 · PAYMENT", layer1="支付层", kls=0.4, kls_m=0.3,
        layer2_no="LAYER 02 · GOVERNANCE", layer2="治理层",
        boundary="分离边界 · SEPARATION BOUNDARY",
        interest="只有利息", interest_note="只有准备资产利息上升到上层",
        l1=[dict(kicker="准备资产", title="韩元准备资产", m1="存款30% · 短期国债70%", m2="每日核对"),
            dict(kicker="支付货币", title="Care Cash（KRWC）", m1="按1:1兑回韩元", m2="不计收益"),
            dict(kicker="支付条件", title="条件性支付", m1="以已确认证据为限", m2="通过条件才结算")],
        l2=[dict(kicker="收入", title="手续费 · 利息", m1="含准备资产利息", m2="产生于结算之外"),
            dict(kicker="治理代币", title="Care Governance（GOVC）", m1="捕获价值", m2="授权范围内投票"),
            dict(kicker="决策", title="政策与分配投票", m1="分配 · 归属 · 后备", m2="适格性与赎回权除外")],
    ),
}

TEXT = {
    "ko": dict(
        lead_anchor="코인과 토큰은 무엇이 다른가", lead_en="Coin and token",
        idx1="화폐 · 결제 레이어", idx2="자본 · 거버넌스 레이어",
        h1="코인", h1en="Coin", h2="토큰", h2en="Token",
        p1="현금과 1:1로 가치를 고정해 실제 돌봄·목적 결제에 쓰는 화폐입니다. 이자나 변동성을 붙이지 않아 결제 수단으로서의 안정성을 지킵니다. Care Cash(KRWC)가 이 자리에 있습니다.",
        p2="결제 수단이 아니라, 시스템 밖에서 생기는 수수료와 준비자산 수익을 포착하고 검증·정책 규칙을 결정하는 자본·거버넌스 수단입니다. GOVC가 이 자리에 있습니다.",
        fig="Fig. 01", fig_title="돌봄 결제의 두 계층 — 결제 코인과 거버넌스 토큰",
        cap="점선이 분리 경계입니다. 준비자산에서 생기는 이자만 위 레이어로 올라가고, 위 레이어의 투표는 코인의 상환권, 준비자산 적격성, 민감 기록 접근에 닿지 않습니다. 결제는 증거에 조건부로 묶여 있고, 투표는 위임 범위 안에 머뭅니다.",
        wp01="결제 코인", wp02="거버넌스 토큰",
        n1="Care Cash", n1sub="(KRWC)", s1="원화 연동 결제용 스테이블코인 · 기술·규제 설계 백서",
        src1="《타겟 머니》 15장 · DOI 10.5281/zenodo.24612001",
        q1="돌봄비는 무엇을 증거로 지급되는가?",
        b1="원화에 1:1로 가치를 고정하도록 설계한 결제용 스테이블코인입니다. 실제 돌봄비를 조건에 맞춰 정산하며, 발행과 상환, 준비자산 구성과 매일 대사, 조건부 지급 절차, 도입 전에 통과해야 할 관문을 설계합니다.",
        spec1=[("기준", "1:1 원화 참조"), ("준비자산", "원화 예금 30% · 단기 국채 70%, 매일 대사"),
               ("보유 수익", "0% · 이자와 수익을 지급하지 않음"), ("지급", "증거가 확인된 몫부터 조건부 지급")],
        n2="Care Governance Token", n2sub="(GOVC)", s2="결제와 분리된 거버넌스 토큰 · 기술·자본 설계 백서",
        src2="《타겟 머니》 16장 · DOI 10.5281/zenodo.24612003",
        q2="돌봄 결제 시스템의 가치는 누가 가져가는가?",
        b2="결제 수단이 아닌 거버넌스 토큰입니다. 플랫폼 수수료와 준비자산 이자에서 생기는 가치를 포착하고, 정해진 위임 범위 안의 정책과 배분을 검증합니다.",
        spec2=[("가치 포착", "플랫폼 수수료 · 준비자산 이자"), ("투표", "배분 · 베스팅 · 백스톱 검증"),
               ("투표 밖", "준비자산 적격성 · 상환권 · 민감 기록 접근")],
        read="백서 읽기",
        th_k="왜 두 토큰인가",
        th_p="결제 코인의 안정성과 거버넌스 토큰의 가치 포착을 한 자산에 겹치면, 상환이 발행을 부르고 두 가치가 함께 흔들립니다. 테라–루나가 그 사례입니다. 결제 코인과 거버넌스 토큰을 나눠야 규제, 회계, 유인 설계가 동시에 성립합니다.",
        href="../stablecoin/",
    ),
    "en": dict(
        lead_anchor="What is the difference between a coin and a token?", lead_en="Coin and token",
        idx1="Money · payment layer", idx2="Capital · governance layer",
        h1="Coin", h1en="Coin", h2="Token", h2en="Token",
        p1="A coin is money whose value is fixed 1:1 to cash and used to pay for actual care and other purpose-bound purchases. It carries no interest and no price volatility, so it stays reliable as a means of payment. Care Cash (KRWC) sits here.",
        p2="A token here is not a means of payment. It captures fee and reserve income that arises outside settlement and decides verification and policy rules: the capital and governance layer. GOVC sits here.",
        fig="Fig. 01", fig_title="Two layers of care payment — the payment coin and the governance token",
        cap="The dashed line is the separation boundary. Only the interest the reserve earns moves up to the governance layer, and the vote there never reaches the coin's redemption rights, reserve eligibility or access to sensitive records. Payment is conditional on evidence; the vote stays inside its mandate.",
        wp01="payment coin", wp02="governance token",
        n1="Care Cash", n1sub="(KRWC)", s1="Won-pegged stablecoin for payment · Technical and regulatory design white paper",
        src1="Target Money, Chapter 15 · DOI 10.5281/zenodo.24612001",
        q1="What evidence releases payment for care?",
        b1="A payment stablecoin designed to hold its value 1:1 against the won. It settles care payments against conditions, and the white paper designs issuance and redemption, a reserve mix with daily reconciliation, conditional release, and the gates an implementation must pass.",
        spec1=[("Reference", "1:1 to the won"), ("Reserve", "30% won deposits · 70% short-dated sovereign, reconciled daily"),
               ("Yield to holders", "0% — no interest or yield"), ("Release", "The confirmed portion first, against evidence")],
        n2="Care Governance Token", n2sub="(GOVC)", s2="Governance token separate from payment · Technical and capital-engineering design white paper",
        src2="Target Money, Chapter 16 · DOI 10.5281/zenodo.24612003",
        q2="Who captures the value the care payment system creates?",
        b2="A governance token, not a means of payment. It captures value from platform fees and interest on reserve assets, and verifies the policy and allocation decisions made inside a defined mandate.",
        spec2=[("Value capture", "Platform fees · reserve interest"), ("Vote", "Allocation · vesting · backstop"),
               ("Outside the vote", "Reserve eligibility · redemption rights · sensitive records")],
        read="Read the white paper",
        th_k="Why two tokens",
        th_p="If the stability of payment and the value capture of the system sit in one asset, redemptions call for new issuance and both values fall together. Terra–Luna is the case. Separating the payment coin from the governance token is what lets regulation, accounting and incentives hold at once.",
        href="../stablecoin/",
    ),
    "zh": dict(
        lead_anchor="货币与代币有什么不同", lead_en="Coin and token",
        idx1="货币 · 支付层", idx2="资本 · 治理层",
        h1="货币", h1en="Coin", h2="代币", h2en="Token",
        p1="与现金按1:1固定价值、用于实际照护与目的性支付的货币。不附加利息与价格波动，保持支付手段的可靠性。Care Cash（KRWC）在这一位置。",
        p2="这里的代币不是支付手段，而是获取结算之外产生的手续费与准备资产收益、并决定验证与政策规则的资本与治理工具。GOVC在这一位置。",
        fig="Fig. 01", fig_title="照护支付的两个层级 —— 支付货币与治理代币",
        cap="虚线是分离边界。准备资产产生的利息只上升到治理层，治理层的投票不会触及货币的赎回权、准备资产适格性与敏感记录的访问。支付以证据为条件，投票限制在授权范围内。",
        wp01="支付货币", wp02="治理代币",
        n1="Care Cash", n1sub="(KRWC)", s1="与韩元联动的支付用稳定币 · 技术与监管设计白皮书",
        src1="《Target Money》第15章 · DOI 10.5281/zenodo.24612001",
        q1="照护费用以什么证据支付？",
        b1="设计为与韩元按1:1固定价值的支付用稳定币。按条件结算实际照护费用，白皮书设计发行与赎回、准备资产构成与每日核对、条件性支付流程，以及实施前必须通过的关口。",
        spec1=[("基准", "1:1韩元参照"), ("准备资产", "韩元存款30% · 短期国债70%，每日核对"),
               ("持有收益", "0%，不支付利息与收益"), ("支付", "对已确认证据的部分先行条件性支付")],
        n2="Care Governance Token", n2sub="(GOVC)", s2="与支付分离的治理代币 · 技术与资本设计白皮书",
        src2="《Target Money》第16章 · DOI 10.5281/zenodo.24612003",
        q2="照护支付系统创造的价值由谁获取？",
        b2="不是支付手段的治理代币。获取平台手续费与准备资产利息产生的价值，并在限定授权范围内验证政策与分配决定。",
        spec2=[("价值捕获", "平台手续费 · 准备资产利息"), ("投票", "分配 · 归属 · 后备安排"),
               ("投票之外", "准备资产适格性 · 赎回权 · 敏感记录访问")],
        read="阅读白皮书",
        th_k="为什么是两个代币",
        th_p="若把支付的稳定性与系统的价值获取重叠在同一资产上，赎回会引发增发，两种价值一起动摇。Terra–Luna就是例子。把支付货币与治理代币分开，监管、会计与激励设计才能同时成立。",
        href="/stablecoin/",
    ),
}

MARK = "/* stablecoin — two-layer figure"
MARK_END = ".folio-spec div{grid-template-columns:1fr;gap:.15rem}\n}\n"

CSS = """/* stablecoin — two-layer figure, comparison columns, white-paper folio ---- */
#stablecoin>h2{width:max-content;max-width:100%;background:linear-gradient(118deg,#0f172a 8%,#0b6ea8 62%,#0082c8 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 2px 6px rgba(0,130,200,.14))}
.sb-mono{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace!important;font-variant-ligatures:none;font-feature-settings:"tnum" 1}
.cmp{display:grid;grid-template-columns:1fr 1fr;margin-top:1.7rem;background:linear-gradient(90deg,#0f172a 0%,#0f172a 26%,#0082c8 72%,rgba(0,130,200,0) 100%) top left/100% 2px no-repeat}
.cmp-col{padding:1.15rem 2.1rem 1.2rem 0}
.cmp-col + .cmp-col{border-left:1px solid #dfe4ea;padding-left:2.2rem;padding-right:0}
.cmp-idx{display:flex;align-items:baseline;gap:.55rem;margin:0;font-size:.65rem;font-weight:600;letter-spacing:.02em;color:#6d7684}
.cmp-idx b{font-weight:700;font-size:.76rem;letter-spacing:.06em;color:#0082c8}
.cmp-idx span{letter-spacing:.16em;text-transform:uppercase}
.cmp-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:.5rem;width:max-content;max-width:100%;margin:.7rem 0 0;font-size:clamp(1.5rem,2.7vw,1.95rem);font-weight:700;letter-spacing:-.045em;line-height:1.12;background:linear-gradient(118deg,#0f172a 6%,#0b6ea8 60%,#0089d4 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 2px 6px rgba(0,130,200,.14))}
.cmp-h em{font-style:normal;font-size:.4em;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:#96a0ae;-webkit-text-fill-color:#96a0ae;filter:none}
.cmp-p{margin:.8rem 0 0;font-size:.94rem;line-height:1.85;color:#2b3444}
.layers{margin:2.2rem 0 0;padding-top:1rem;border-top:1px solid #dfe4ea}
.layers-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:.75rem}
.layers-fig{margin:0;font-size:.65rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#0082c8}
.layers-title{margin:0;padding-bottom:.3rem;font-size:.95rem;font-weight:650;letter-spacing:-.02em;color:#0f172a;background:linear-gradient(90deg,rgba(0,130,200,.5) 0%,rgba(0,130,200,0) 62%) bottom left/100% 2px no-repeat;text-shadow:0 1px 0 rgba(255,255,255,.9)}
.layers-art{margin-top:1.1rem;padding:1.1rem 1.2rem;border:1px solid #e2eef8;border-radius:12px;background:linear-gradient(180deg,#ffffff 0%,#f7fbfe 100%);box-shadow:0 14px 32px -24px rgba(15,23,42,.4),0 2px 6px rgba(15,23,42,.03)}
.layers-art svg{display:block;width:100%;height:auto}
.layers-art .m{display:none}
.layers-cap{margin:1rem 0 0;padding-left:.95rem;border-left:2px solid #bcdcf1;font-size:.82rem;line-height:1.78;color:#4b5563;max-width:74ch}
.folio{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem;margin-top:2.2rem;border:0}
.folio-panel{display:flex;flex-direction:column;padding:1.7rem 1.85rem 1.6rem;text-decoration:none;border-radius:12px;transition:transform .28s var(--ease),box-shadow .28s var(--ease),border-color .22s var(--ease)}
.folio-krwc{background:linear-gradient(155deg,#ffffff 0%,#f1f8fe 100%);border:1px solid #cbe4f5;color:#111827;box-shadow:0 10px 28px -10px rgba(0,130,200,.14),0 2px 6px rgba(15,23,42,.04)}
.folio-govc{background:linear-gradient(145deg,#0284c7 0%,#005b96 100%);border:1px solid rgba(255,255,255,.16);color:#f0f9ff;box-shadow:0 16px 36px -12px rgba(2,132,199,.36),0 4px 10px rgba(0,91,150,.16)}
.folio-krwc.folio-panel:hover{transform:translateY(-3px);border-color:#a9d6ef;box-shadow:0 20px 40px -12px rgba(0,130,200,.26),0 4px 10px rgba(15,23,42,.06)}
.folio-govc.folio-panel:hover{transform:translateY(-3px);border-color:rgba(255,255,255,.3);box-shadow:0 26px 50px -14px rgba(2,132,199,.46),0 6px 14px rgba(0,91,150,.24)}
.folio-kicker{display:flex;flex-wrap:wrap;align-items:baseline;gap:.5rem;margin:0;padding-bottom:.6rem;border-bottom:1px solid rgba(15,23,42,.12);font-size:.63rem;font-weight:600;letter-spacing:.02em;color:#5f6b7a}
.folio-cat{letter-spacing:.16em;text-transform:uppercase}
.folio-govc .folio-kicker{border-bottom-color:rgba(255,255,255,.24);color:#cde9fb}
.folio-no{font-weight:700;letter-spacing:.06em;color:#0082c8}
.folio-govc .folio-no{padding:.05rem .48rem;border-radius:999px;background:rgba(255,255,255,.18);color:#f0fbff;box-shadow:inset 0 1px 0 rgba(255,255,255,.28)}
.folio-name{margin:1rem 0 0;font-size:clamp(1.18rem,2vw,1.42rem);font-weight:700;letter-spacing:-.04em;line-height:1.24;color:#111827}
.folio-krwc .folio-name{background:linear-gradient(118deg,#0f172a 8%,#0b6ea8 58%,#0089d4 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 2px 5px rgba(0,130,200,.13))}
.folio-name span{font-size:.66em;font-weight:500;letter-spacing:.02em;color:#5f6b7a}
.folio-krwc .folio-name span{-webkit-text-fill-color:#5f6b7a;color:#5f6b7a;filter:none}
.folio-govc .folio-name{color:#ffffff;text-shadow:0 2px 10px rgba(0,35,70,.28)}
.folio-govc .folio-name span{color:#bfe1f7;text-shadow:none}
.folio-sub{margin:.5rem 0 0;font-size:.82rem;line-height:1.7;color:#4b5563}
.folio-govc .folio-sub{color:#d6ecfa}
.folio-src{margin:.45rem 0 0;font-size:.72rem;line-height:1.7;letter-spacing:.01em;color:#77808d}
.folio-src .sb-mono{font-size:.95em;letter-spacing:0;white-space:nowrap}
.folio-govc .folio-src{color:#a7d3ea}
.folio-q{margin:1.3rem 0 0;padding-top:1.1rem;border-top:1px solid rgba(15,23,42,.11);font-size:1.05rem;font-weight:650;line-height:1.55;letter-spacing:-.022em;color:#0f172a}
.folio-govc .folio-q{border-top-color:rgba(255,255,255,.2);color:#ffffff}
.folio-body{margin:.55rem 0 0;font-size:.9rem;line-height:1.8;color:#2b3444}
.folio-govc .folio-body{color:#d7e9f7}
.folio-spec{margin:1.2rem 0 0;border-top:1px solid rgba(15,23,42,.12)}
.folio-spec div{display:grid;grid-template-columns:6.4em 1fr;gap:.85rem;padding:.55rem 0;border-bottom:1px solid rgba(15,23,42,.08)}
.folio-spec dt{margin:0;padding-top:.1rem;font-size:.68rem;font-weight:600;letter-spacing:.02em;color:#5f6b7a}
.folio-spec dd{margin:0;font-size:.83rem;line-height:1.65;color:#0f172a}
.folio-govc .folio-spec{border-top-color:rgba(255,255,255,.24)}
.folio-govc .folio-spec div{border-bottom-color:rgba(255,255,255,.14)}
.folio-govc .folio-spec dt{color:#a7d3ea}
.folio-govc .folio-spec dd{color:#eaf6fd}
.folio-link{display:inline-flex;align-items:center;gap:.45rem;align-self:flex-start;margin-top:auto;padding-top:1.5rem;font-size:.79rem;font-weight:700;letter-spacing:.01em;color:#006ba4}
.folio-govc .folio-link{color:#e0f2fe;text-shadow:0 1px 6px rgba(0,35,70,.3)}
.folio-panel:hover .folio-link{text-decoration:underline;text-underline-offset:.34em;text-decoration-thickness:1px}
.thesis{margin:2.2rem 0 0;padding:1.05rem 1.4rem 1.15rem 1.5rem;border-left:3px solid #0082c8;border-radius:0 12px 12px 0;background:linear-gradient(105deg,rgba(233,245,252,.92) 0%,rgba(255,255,255,0) 74%);max-width:72ch;box-shadow:0 14px 30px -26px rgba(0,130,200,.55)}
.thesis-kicker{margin:0;font-size:.65rem;font-weight:700;letter-spacing:.02em;color:#0082c8}
.thesis-p{margin:.6rem 0 0;font-size:1.05rem;line-height:1.92;letter-spacing:-.012em;color:#0f172a}
@supports not ((-webkit-background-clip:text) or (background-clip:text)){
#stablecoin>h2,.cmp-h,.folio-krwc .folio-name{-webkit-text-fill-color:#0f172a;color:#0f172a;background:none;filter:none}
}
@media print, (forced-colors:active){
#stablecoin>h2,.cmp-h,.folio-krwc .folio-name{background:none!important;-webkit-text-fill-color:inherit!important;color:#0f172a!important;filter:none!important}
}
@media(max-width:860px){
.cmp{grid-template-columns:1fr}
.cmp-col{padding:1.1rem 0}
.cmp-col + .cmp-col{margin-top:1.3rem;border-left:0;border-top:1px solid #dfe4ea;padding:1.3rem 0 0}
.folio{grid-template-columns:1fr;gap:1rem}
.folio-panel{padding:1.45rem 1.25rem 1.4rem}
.layers-art{padding:.9rem .8rem;border-radius:10px}
.folio-spec div{grid-template-columns:5.6em 1fr;gap:.7rem}
}
@media(max-width:760px){
.layers-art .d{display:none}
.layers-art .m{display:block}
.cmp-h{font-size:1.55rem}
.thesis{padding-left:1.05rem}
.thesis-p{font-size:1rem;line-height:1.85}
.folio-spec div{grid-template-columns:1fr;gap:.15rem}
}
"""


def src_line(text):
    if " · DOI " in text:
        pre, doi = text.split(" · DOI ")
        return f'{pre} · <span class="sb-mono">DOI {doi}</span>'
    return text


def spec_rows(rows):
    return "".join(f"<div><dt>{dt}</dt><dd>{dd}</dd></div>" for dt, dd in rows)


def section_body(lang):
    t = TEXT[lang]
    L = LABELS[lang]
    return f"""<section id="stablecoin"><h2>{{h2}}</h2>
{{lead}}

<h3 class="fw-sub">{t['lead_anchor']} <span class="en">{t['lead_en']}</span></h3>
<div class="cmp">
  <div class="cmp-col">
    <p class="cmp-idx"><b>01</b>{t['idx1']}</p>
    <h4 class="cmp-h">{t['h1']} <em>{t['h1en']}</em></h4>
    <p class="cmp-p">{t['p1']}</p>
  </div>
  <div class="cmp-col">
    <p class="cmp-idx"><b>02</b>{t['idx2']}</p>
    <h4 class="cmp-h">{t['h2']} <em>{t['h2en']}</em></h4>
    <p class="cmp-p">{t['p2']}</p>
  </div>
</div>

<figure class="layers">
  <div class="layers-head"><span class="layers-fig">{t['fig']}</span><p class="layers-title">{t['fig_title']}</p></div>
  <div class="layers-art">{svg_desktop(L)}{svg_mobile(L)}</div>
  <figcaption class="layers-cap">{t['cap']}</figcaption>
</figure>

<div class="folio">
  <a class="folio-panel folio-krwc" href="{t['href']}care-cash-krwc.html">
    <p class="folio-kicker"><span class="folio-no">01</span><span class="folio-cat">Design white paper</span>·  {t['wp01']}</p>
    <h4 class="folio-name">{t['n1']} <span>{t['n1sub']}</span></h4>
    <p class="folio-sub">{t['s1']}</p>
    <p class="folio-src">{src_line(t['src1'])}</p>
    <p class="folio-q">{t['q1']}</p>
    <p class="folio-body">{t['b1']}</p>
    <dl class="folio-spec">{spec_rows(t['spec1'])}</dl>
    <span class="folio-link">{t['read']} <i aria-hidden="true">→</i></span>
  </a>
  <a class="folio-panel folio-govc" href="{t['href']}care-governance-token-govc.html">
    <p class="folio-kicker"><span class="folio-no">02</span><span class="folio-cat">Design white paper</span>·  {t['wp02']}</p>
    <h4 class="folio-name">{t['n2']} <span>{t['n2sub']}</span></h4>
    <p class="folio-sub">{t['s2']}</p>
    <p class="folio-src">{src_line(t['src2'])}</p>
    <p class="folio-q">{t['q2']}</p>
    <p class="folio-body">{t['b2']}</p>
    <dl class="folio-spec">{spec_rows(t['spec2'])}</dl>
    <span class="folio-link">{t['read']} <i aria-hidden="true">→</i></span>
  </a>
</div>

<div class="thesis">
  <p class="thesis-kicker">{t['th_k']}</p>
  <p class="thesis-p">{t['th_p']}</p>
</div>

{{rest}}"""


def rebuild(lang, path, preview=False):
    html = path.read_text(encoding="utf-8")
    start = html.index('<section id="stablecoin">')
    end_tag = "</section>"
    esg = html.index('<section id="esg">')
    end = html.rindex(end_tag, start, esg) + len(end_tag)
    old = html[start:end]
    h2 = old[old.index("<h2>") + 4:old.index("</h2>")]
    lead_line = old[old.index('<p class="fw-lead">'):]
    lead = lead_line[:lead_line.index("</p>") + 4]
    anchor = '<p class="coin-bridge">' if '<p class="coin-bridge">' in old else '<div class="thesis">'
    rest_start = old.index('<h3 class="fw-sub">', old.index(anchor))
    rest = old[rest_start:]

    new = section_body(lang).format(h2=h2, lead=lead, rest=rest)
    html = html[:start] + new + html[end:]

    # swap the old card CSS for the new block (only on the first, un-migrated run)
    if ".coin-duo{display:grid;" in html:
        cs = html.index(".coin-duo{display:grid;")
        ce = html.index(".coin-bridge b{")
        ce = html.index("\n", ce) + 1
        html = html[:cs] + CSS + html[ce:]
    else:
        # already migrated: swap the previous stablecoin CSS block for the new one
        cs = html.find(MARK)
        ce = html.find(MARK_END, cs)
        if cs != -1 and ce != -1:
            html = html[:cs] + CSS + html[ce + len(MARK_END):]

    # media queries no longer mention the old classes
    html = html.replace(
        "@media(max-width:900px){.coin-duo,.coin-defs{grid-template-columns:1fr}.fw-grid.three{grid-template-columns:1fr 1fr}}",
        "@media(max-width:900px){.fw-grid.three{grid-template-columns:1fr 1fr}}")
    html = html.replace(
        "@media(max-width:700px){.fw-grid,.fw-grid.three{grid-template-columns:1fr}.fw-feature{padding:1.15rem 1.2rem}.coin-card{padding:1.3rem 1.25rem 1.15rem}.coin-q{font-size:.98rem}}",
        "@media(max-width:700px){.fw-grid,.fw-grid.three{grid-template-columns:1fr}.fw-feature{padding:1.15rem 1.2rem}}")

    path.write_text(html, encoding="utf-8")
    print(f"rebuilt {path.relative_to(ROOT)}  ({len(new)} chars section)")

    if preview:
        pv = PREVIEW[lang]
        pv.write_text(html.replace('<meta name="viewport"',
                                   '<meta name="robots" content="noindex,nofollow"><meta name="viewport"', 1),
                      encoding="utf-8")
        print(f"preview {pv.relative_to(ROOT)}")


def main():
    for lang, path in PAGES.items():
        rebuild(lang, path, preview="--preview" in sys.argv)


if __name__ == "__main__":
    main()
