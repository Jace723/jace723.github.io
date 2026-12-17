#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the Korean and Chinese essays pages as channel archives with
comments. Run from the repository root:  python3 tools/build_essays.py
"""
import re
from pathlib import Path

INSIGHT = "https://tscbgroup.com/insight-b"
RC = "https://connect.rememberapp.co.kr"
LI = "https://www.linkedin.com"

# Per-post tweaks: a different source label, or an extra link beside the source
INSIGHT_B_META = {
    ("2026.12.17", "krw-stablecoin-law-faq-2026"): {"label": "원문 전체 보기"},
    ("2026.12.16", "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-공간을-수익으로-바꾸는-구조"): {
        "extra": [("https://www.linkedin.com/feed/update/urn:li:share:7538750079441088512/?actorCompanyId=5275978", "링크드인")],
    },
}


def ko_entry(date, cat, title, href, kind, note, src_label, src_href=None, extra=None):
    """One archive row. `note` may hold several paragraphs split by a blank line;
    `extra` adds further links (href, label) after the source link."""
    src = src_href or href
    paras = "".join("<p>%s</p>" % p.strip() for p in note.split("\n\n") if p.strip())
    tail = ""
    for extra_href, extra_label in (extra or []):
        tail += ' · <a href="%s" target="_blank" rel="noopener">%s ↗</a>' % (extra_href, extra_label)
    parts = [
        '      <article class="pub two" data-cat="%s">' % cat,
        '        <div class="yr">%s</div>' % date,
        "        <div>",
        "          <h3><a href=\"%s\"%s>%s</a></h3>" % (href, ' target="_blank" rel="noopener"' if href.startswith("http") else "", title),
        "          <p class=\"venue\"><span class=\"kind\">%s</span></p>" % kind,
        '          <div class="note">%s</div>' % paras,
        '          <p class="src"><a href="%s" target="_blank" rel="noopener">%s ↗</a>%s</p>' % (src, src_label, tail),
        "        </div>",
        "      </article>",
    ]
    return "\n".join(parts)


def zh_entry(date, cat, title, href, kind, note, src_label, src_href=None):
    return ko_entry(date, cat, title, href, kind, note, src_label, src_href)


INSIGHT_B_KO = [
    # 2026-12-17 stablecoin FAQ — two paragraphs and a full-text label
    ("2026.12.17", "stablecoin", "원화 스테이블코인 법제화 FAQ, 은행 과반 컨소시엄과 15% 출자 한도를 실무 관점에서 정리하다", "krw-stablecoin-law-faq-2026",
     "금융위원회 제정안(2026.11.24)과 유동수 의원 대표 발의안(11.26)이 원화 스테이블코인을 '디지털지급토큰'이라는 이름으로 규율한다. 발행은 금융위원회 인가와 자기자본 50억 원 이상이 조건이고, 제도 도입 초기에는 은행 지분 합계가 과반인 컨소시엄만 허용된다. 은행법의 15% 출자 한도 탓에 과반을 채우려면 은행 네 곳 이상의 참여가 필요하다. 준비자산 100% 이상 예치·신탁, 보유자의 상환 청구권, 이자 지급 금지가 함께 담겼고, 12월 17일 현재 정무위 법안심사소위 문턱을 넘지 못해 연내 통과는 어려운 상황이다.\n\n제도의 출발점은 누가 발행하느냐지만, 실제 경쟁은 어디서 쓰이느냐에서 갈린다. 이자를 줄 수 없고 준비자산을 100% 이상 쌓아야 하는 구조에서 발행사의 수익은 운용 수익과 결제 수수료뿐이므로, 지분 계산보다 결제 접점과 정산 흐름의 설계가 먼저다."),
    ("2026.12.16", "esg", "[심준규의 ESG 모델링42] 멈춰 있는 자원의 재발견 下 — 비어 있는 주차 공간을 수익으로 바꾸는 구조", "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-공간을-수익으로-바꾸는-구조",
     "평일 낮 만차와 주말 공차를 오가는 오피스 주차장에서 출발한다. 도심 주차난은 공간이 아니라 시간의 연결 문제이고, 비어 있는 시간을 예약으로 연결하면 새 땅을 사지 않고도 매출이 생긴다."),
    ("2026.12.14", "bizmodel", "고과 한 등급에 수억 원, 왜 성과급이 클수록 조직은 시끄러워질까", "year-end-bonus-gap-kpi-transparency-2026",
     "성과급 격차가 커질수록 조직의 논쟁은 금액에서 기준으로 옮겨간다. 등급을 가르는 근거가 공개되지 않으면 같은 성과도 사람마다 다른 점수로 돌아온다."),
    ("2026.12.12", "ai", "AI를 막았더니 절반이 0점, 자소서까지 없앤 기업들의 속내", "ai-hiring-zero-score-verification-2026",
     "AI를 금지한 회사와 적극 쓰게 한 회사가 같은 결론에 도달한다. 도구의 사용 여부가 아니라 검증력의 유무가 변별점이다."),
    ("2026.12.10", "bizmodel", "매출은 늘었는데 비상경영, 주 4일제를 꺼낸 1조 기업의 선택", "daedong-temporary-4day-workweek-2026",
     "매출이 늘어도 비상경영에 들어갈 수 있다는 뜻이다. 해고 대신 고용유지를 택한 근로시간 단축이 이 글의 핵심이다."),
    ("2026.12.07", "ai", "직원 6명의 역설, 1인당 몇 개의 AI를 고용하고 있는가", "agentic-ai-multiplier-year-end",
     "조직의 규모보다 1인당 몇 개의 AI를 두었는가가 먼저 읽힌다. 올해가 가기 전 자기 업무에 AI를 직접 엮어 볼 이유다."),
    ("2026.12.03", "ai", "클릭 없는 AI 검색 시대, 언론과 기업 콘텐츠의 생존 전략", "business-insider-traffic-shift",
     "방문자를 모아 광고로 바꾸던 공식이 끝났다. 콘텐츠의 목적지가 트래픽에서 신뢰로 옮겨가는 과정을 짚는다."),
    ("2026.11.24", "bizmodel", "부동산 불패신화의 종언과 기업·자산가의 자본 배분 전환", "end-of-real-estate-myth-capital-allocation",
     "공짜 재건축의 시대가 끝나면 감가상각이 자본 배분의 기본값이 된다. 기업과 자산가 모두의 전제가 바뀌는 자리다."),
    ("2026.11.23", "bizmodel", "인구 소멸과 2030년 기업 경영의 변곡점 — 인구 구조가 바꾸는 기업 전략", "population-decline-2030-business-inflection",
     "일시적 침체로 읽으면 시기만 흘러간다. 인구 구조의 전환으로 읽으면 지금 해야 할 일이 달라진다."),
    ("2026.11.12", "ai", "AEO 실전 가이드: 인용 격차를 없애는 4대 전략 프레임워크", "aeo-geo-frameworks-practical-guide",
     "인용 격차를 3C-AI·VRIO-D·STQP·E-E-A-T-C 네 모형으로 진단하고 실무 진단표로 옮긴 리포트다."),
    ("2026.11.11", "ai", "STQP 모형이란? 고객의 질문으로 포지셔닝하는 법", "stqp-model-story",
     "포지셔닝은 문장의 표현이 아니라 고객이 던지는 질문의 선택에서 시작된다."),
    ("2026.11.11", "ai", "VRIO-D 모형이란? 내 강점이 고객 눈에 보이게 만드는 법", "vrio-d-model-story",
     "강한 자원도 밖에서 발견되지 않으면 전략이 아니다. 접근·이해·확인의 세 층으로 점검한다."),
    ("2026.11.11", "ai", "3C-AI 모형이란? AI 시대 경쟁자를 다시 찾는 법", "3c-ai-model-story",
     "AI가 정보를 고르는 시장에서는 경쟁자 목록 자체가 질문마다 다시 그려진다."),
    ("2026.11.11", "ai", "E-E-A-T-C 모형이란? AI가 요약해도 무너지지 않는 글쓰기", "eeat-c-model-story",
     "문장이 떼어 쓰여도 조건과 출처가 함께 가는지가 인용의 자격을 가른다."),
    ("2026.10.30", "ai", "브런치 칼럼으로 읽는 GEO 전략 모델 — 네 기업 사례로 본 3C-AI·VRIO-D·STQP·E-E-A-T-C", "geo-strategy-models-cases-brunch",
     "Chegg·Patagonia·Airbnb·Air Canada 네 사례를 고전 이론과 새 모형으로 나란히 읽은 해설이다."),
    ("2026.10.16", "ai", "GEO 전략 총정리 — 인용 격차를 줄이는 AI 승자독식 프레임워크와 4가지 모델", "geo-strategy-framework-ai-winner-takes-the-answer",
     "네 모형과 순환 구조를 비교표로 묶은 요약판이다."),
    ("2026.07.27", "esg", "[심준규의 ESG 모델링47] 유산을 사회에 남기는 방법 上 — 프리윌이 없앤 유언장의 문턱", "심준규의-esg-모델링47-유산을-사회에-남기는-방법上-프리윌이-없앤-유언장의-문턱",
     "축적된 자산이 사회로 흐를지 여부는 유언장의 문턱을 얼마나 낮추느냐에서 갈린다."),
    ("2026.07.20", "esg", "[심준규의 ESG 모델링46] 고용의 재구성 下 — 슈나이더 일렉트릭이 사내에 만든 인재 시장", "심준규의-esg-모델링46-고용의-재구성下-슈나이더-일렉트릭이-사내에-만든-인재-시장",
     "사람이 떠나지 않는 회사가 아니라 사람이 안에서 옮겨 다니는 회사를 설계한 사례다."),
    ("2026.07.14", "esg", "[심준규의 ESG 모델링45] 고용의 재구성 上 — 업워크가 설계한 독립노동자 안전망", "심준규의-esg-모델링45-고용의-재구성上-업워크가-설계한-독립노동자-안전망",
     "독립노동자의 안전망을 감정이 아니라 시스템으로 설계해 시장 전체를 키운 경우다."),
    ("2026.07.06", "esg", "[심준규의 ESG 모델링44] 부의 사다리를 재설계 下 — 프랑스 개인활동계좌(CPA)가 증명하는 역량이 곧 자산인 시대", "심준규의-esg-모델링44-부의-사다리를-재설계下-프랑스-개인활동계좌-cpa-가-증명하는-역량이-곧-자산인-시대",
     "역량이 곧 자산이 되는 시장에서는 계좌의 설계가 곧 기회의 설계다."),
    ("2026.06.29", "esg", "[심준규의 ESG 모델링43] 부의 사다리를 재설계 上 — 청년미래적금과 영국 Lifetime ISA가 보여주는 자산 형성의 두 얼굴", "심준규의-esg-모델링43-부의-사다리를-재설계上-청년미래적금과-영국-lifetime-isa가-보여주는-자산-형성의-두-얼굴",
     "얼마를 지원하느냐보다 그 자산이 이후 어떻게 운용될 수 있는지가 두 제도를 가른다."),
    ("2026.06.22", "esg", "[심준규의 ESG 모델링42] 멈춰 있는 자원의 재발견 下 — 비어 있는 주차 공간을 수익으로 바꾸는 구조", "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-공간을-수익으로-바꾸는-구조",
     "한 영역에서 작동하는 유휴 자원의 수익화는 같은 논리로 다음 영역으로 옮겨간다."),
    ("2026.06.08", "esg", "[심준규의 ESG 모델링40] 브랜드가 이념의 링 위에 설 때 下 — 나이키, 트럼프의 SNS 공격에도 굴하지 않은 정체성", "심준규의-esg-모델링40-브랜드가-이념의-링-위에-설-때下-나이키-트럼프의-sns-공격에도-굴하지-않은-정체성",
     "브랜드의 입장을 지키는 것은 선언이 아니라 그 앞에 쌓인 신뢰다."),
]

RC_KO = [
    ("2026.12.14", "bizmodel", "삼성전자 고과 격차·삼성카드 첫 노조", "/feed/29715",
     "성과급이 커질수록 커지는 것은 격자가 아니라 기준 공개의 필요성이다. 보상 설계의 다음 과제가 여기서 나온다."),
    ("2026.12.12", "ai", "AI를 막았더니 절반이 0점, 자소서까지 없앤 기업들의 속내", "/feed/29455",
     "채용의 변별점이 작성 비용에서 검증 비용으로 옮겨가고 있다."),
    ("2026.12.10", "bizmodel", "매출은 늘었는데 비상경영, 주 4일제를 꺼낸 1조 기업의 선택", "/feed/29082",
     "1조 매출의 회사가 꺼낸 주 4일제는 비용 절감이 아니라 고용유지의 설계다."),
    ("2026.12.09", "bizmodel", "AI 비서를 막은 플랫폼, 싸이월드와 블랙베리의 교훈", "/feed/28845",
     "승부를 가르는 것은 문을 닫는 기술이 아니라 문을 여는 규칙이다."),
    ("2026.12.08", "ai", "사내 AI만 쓰라던 회사가 일주일 만에 사과문을 올린 이유", "/feed/28667",
     "도입 속도를 규제로 막으려 한 정책이 일주일 만에 철회된 과정이 이행의 실험장을 보여준다."),
    ("2026.12.07", "ai", "직원 6명의 역설: 당신은 몇 개의 AI를 고용하고 있는가", "/feed/28525",
     "사람 수가 아니라 사람당 AI 수가 먼저 읽히는 조직으로 옮겨가고 있다."),
    ("2026.12.06", "bizmodel", "임원 자리는 20% 줄었는데, 왜 30대 상무는 더 빨리 나올까", "/feed/28338",
     "피라미드가 낮아진 조직에서 승진의 의미가 재협의되고 있다."),
    ("2026.12.04", "ai", "AI가 보고서를 10초 만에 쓰는데, 왜 회사는 여전히 사흘이 걸릴까", "/feed/28145",
     "작성 비용은 0에 수렴하는데 결재는 여전히 사흘이다. 남는 격차는 조직 구조의 몫이다."),
]

LI_KO = [
    ("2026.10.30", "ai", "브런치 칼럼으로 읽는 GEO 전략 모델 — 네 기업 사례로 본 3C-AI·VRIO-D·STQP·E-E-A-T-C",
     "https://www.linkedin.com/posts/jaceshim_%EB%B8%8C%EB%9F%B0%EC%B9%98-%EC%B9%BC%EB%9F%BC%EC%9C%BC%EB%A1%9C-%EC%9D%BD%EB%8A%94-geo-%EC%A0%84%EB%9E%B5-%EB%AA%A8%EB%8D%B8-%EB%84%A4-%EA%B8%B0%EC%97%85-%EC%82%AC%EB%A1%80%EB%A1%9C-%EB%B3%B8-3c-ai-activity-7521796959968342016-ypw0",
     "네 기업 사례를 고전 이론과 새 모형으로 짝지어 읽은 칼럼 연재의 안내 게시물이다."),
    ("2026.07.27", "esg", "[심준규의 ESG 모델링47] 유산을 사회에 남기는 방법 上",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링47-유산을-사회에-남기는-방법上-프리윌이-없앤-activity-7487335655640014848-zIkn",
     "초고령화 사회에서 상속의 문턱을 낮추는 것이 사회 기부의 조건이라는 관점이다."),
    ("2026.07.20", "esg", "[심준규의 ESG 모델링46] 고용의 재구성 下 — 슈나이더 일렉트릭",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링46-고용의-재구성下-슈나이더-일렉트릭이-사내에-activity-7484856373164335104-Ct-G",
     "사람을 붙잡아 두는 것에서 사람이 스스로 남고 싶어지는 조직으로 옮겨간 설계다."),
    ("2026.07.14", "esg", "[심준규의 ESG 모델링45] 고용의 재구성 上 — 업워크",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링45-고용의-재구성上-업워크가-설계한-독립노동자-activity-7482677332785225730-35Pj",
     "회사 밖에서 일하는 사람의 대우가 인재 확보의 결과를 가른다는 판단이다."),
    ("2026.07.06", "esg", "[심준규의 ESG 모델링44] 부의 사다리를 재설계 下 — 프랑스 개인활동계좌",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링44-부의-사다리를-재설계下-프랑스-개인활동계좌-activity-7479709788377858048-V1PZ",
     "자산 형성의 다음 단계는 지원 금액이 아니라 운용 경로의 설계다."),
    ("2026.06.29", "esg", "[심준규의 ESG 모델링43] 부의 사다리를 재설계 上 — 청년미래적금과 영국 Lifetime ISA",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링43-부의-사다리를-재설계上-청년미래적금과-영국-activity-7477165013707673600-9MWt",
     "같은 목적의 두 제도가 자본 시장 연결의 유무로 다른 결말을 맞는다."),
    ("2026.06.22", "esg", "[심준규의 ESG 모델링42] 멈춰 있는 자원의 재발견 下 — 주차 공간",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-activity-7474618871857979392--LIa",
     "제도 안에서 작동하는 수익화는 규제의 벽만 넘으면 다음 영역으로 옮겨간다."),
    ("2026.06.08", "esg", "[심준규의 ESG 모델링40] 브랜드가 이념의 링 위에 설 때 下 — 나이키",
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링40-브랜드가-이념의-링-위에-설-때下-나이키-트럼프의-sns-공격에도-굴하지-않은-정체성-activity-7469631828430192640-VYu1",
     "소비자가 묻는 것은 편이 아니라 설 자격이다."),
]


def build_ko():
    parts = []
    parts.append('<div class="filters" data-filters="#essays-list" data-unit="편" role="group" aria-label="에세이 분류">')
    parts.append('      <button class="filter" type="button" data-filter="all" aria-pressed="true">전체</button>')
    for key, label in [("esg", "ESG"), ("ai", "AI"), ("stablecoin", "스테이블코인"), ("bizmodel", "비즈니스 모델")]:
        parts.append('      <button class="filter" type="button" data-filter="%s" aria-pressed="false">%s</button>' % (key, label))
    parts.append('      <span class="filter-status" aria-live="polite"></span>')
    parts.append("    </div>")
    parts.append('    <div id="essays-list">')

    parts.append('      <section class="shelf-group" id="ch-insight-b">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>INSIGHT B 칼럼</h2>")
    parts.append("          <p>(주)더솔루션컴퍼니비 인사이트 아카이브에 실린 칼럼 최신분. 각 글의 핵심을 짚은 코멘트와 원문 링크를 함께 남깁니다. 전체 아카이브는 <a href=\"https://tscbgroup.com/insight-b?lang=ko\" target=\"_blank\" rel=\"noopener\">tscbgroup.com/insight-b ↗</a>에 있습니다.</p>")
    parts.append("        </header>")
    for date, cat, title, slug, note in INSIGHT_B_KO:
        href = "%s?post=%s&lang=ko" % (INSIGHT, slug)
        meta = INSIGHT_B_META.get((date, slug), {})
        parts.append(ko_entry(date, cat, title, href, "칼럼 · INSIGHT B", note,
                              meta.get("label", "원문 보기"), extra=meta.get("extra")))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-remember">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>리멤버 커넥트 경영 인사이트</h2>")
    parts.append("          <p>격주로 내는 경영 인사이트 시리즈. 같은 소재를 반복하지 않고 그 주의 이슈에서 성찰로 이어지게 씁니다. <a href=\"https://connect.rememberapp.co.kr/profile/1958620\" target=\"_blank\" rel=\"noopener\">프로필 ↗</a></p>")
    parts.append("        </header>")
    for date, cat, title, path, note in RC_KO:
        parts.append(ko_entry(date, cat, title, RC + path, "인사이트 · 리멤버 커넥트", note, "원문 보기"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-linkedin">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>링크드인 게시물</h2>")
    parts.append("          <p>칼럼과 인사이트를 링크드인(<a href=\"https://www.linkedin.com/in/jaceshim/\" target=\"_blank\" rel=\"noopener\">심준규 (Jace Shim) ↗</a>)에 게시할 때의 기록입니다. ESG 모델링 시리즈의 원문은 위 INSIGHT B 섹션과 같은 글이고, 게시물은 아래에서 확인할 수 있습니다. 주간 뉴스레터 <a href=\"https://www.linkedin.com/newsletters/7536640029289328641/\" target=\"_blank\" rel=\"noopener\">비즈니스 모델과 ESG 인사이트 ↗</a>도 같은 자리에서 이어집니다.</p>")
    parts.append("        </header>")
    for date, cat, title, href, note in LI_KO:
        parts.append(ko_entry(date, cat, title, href, "게시물 · 링크드인", note, "게시물 보기"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-concepts">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>개념 · 연구 노트</h2>")
    parts.append("          <p>짧은 칼럼에서 출발한 생각이 개념이 되고, 그 개념이 연구와 책으로 이어진 자리입니다. 이 사이트에 원문을 남깁니다.</p>")
    parts.append("        </header>")
    concepts = [
        ("2026.12.07", "esg ai", "앤서워싱, 생성형 AI는 ESG 정보를 어떻게 왜곡하는가 <span class=\"lg\">영문</span>", "../esg/answer-washing.html", "개념 · 정의", "기업의 의도와 무관하게 AI 답변 과정에서 ESG 정보가 어긋나는 현상을 여섯 유형으로 나누고 탐지 절차를 제안합니다."),
        ("2026.12.07", "esg ai", "A²C² — AI 답변 속 ESG 정보의 네 가지 조건 <span class=\"lg\">영문</span>", "../esg/a2c2-model.html", "개념 · 모형", "진정성, 검증, 일관성, 최신성. 네 조건이 순서대로 갖춰질 때 ESG 정보가 AI 답변에서도 견딥니다."),
        ("2026.11.30", "esg", "한국 지속가능성 공시와 제3자 검증시장의 제도 설계", "../esg/sustainability-assurance-korea-ko.html", "연구 노트", "공시 의무화를 앞둔 시장에서 검증기관의 진입 조건과 증거의 재사용을 어떻게 설계할지 다룹니다."),
        ("", "stablecoin", "불신의 세금 <span class=\"lg\">영문</span>", "../stablecoin/tax-of-distrust.html", "개념 · 모형", "조건부 결제가 모든 참여자에게 남기는 숨은 비용을 어떻게 측정할지 다룹니다."),
        ("", "stablecoin", "4대 신뢰 벡터 — 신뢰가 비쌀 때 결제를 묶는 네 가지 방식 <span class=\"lg\">영문</span>", "../stablecoin/four-vectors-of-trust.html", "개념 · 모형", "『타겟 머니』에서 제안한 모형으로, 검증된 증거에 지급을 묶는 네 갈래를 비교합니다."),
        ("", "stablecoin esg", "외생 가치 화폐화 — 값이 없던 가치를 정산하는 일 <span class=\"lg\">영문</span>", "../stablecoin/exogenous-value-monetization.html", "개념 · 모형", "탄소와 생물다양성처럼 시장 밖에 있던 가치를 검증해 지급 가능한 형태로 바꿉니다."),
        ("", "stablecoin", "사이드-밸류 캐처 토크노믹스 <span class=\"lg\">영문</span>", "../stablecoin/side-value-catcher.html", "개념 · 모형", "결제 토큰과 수익을 담는 토큰을 나누는 설계, 그리고 그 분리가 실제로 위험을 나누는지를 살핍니다."),
        ("", "stablecoin", "준비금–유통 피드백 모델 <span class=\"lg\">영문</span>", "../stablecoin/reserve-distribution-feedback-model.html", "개념 · 모형", "결제망의 수요가 국채 시장으로 전달되고, 그 수익이 다시 유통을 밀어 올리는 경로를 다룹니다."),
    ]
    for date, cat, title, href, kind, note in concepts:
        label = "이 사이트의 원문"
        if "sustainability-assurance-korea-ko" not in href:
            label = "이 사이트의 원문 (영문)"
        parts.append(ko_entry(date, cat, title, href, kind, note, label))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-english">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>영문 에세이</h2>")
    parts.append("          <p>영문 에세이는 <a href=\"en.html\">Essays</a>에 따로 모아 둡니다. Substack(<a href=\"https://jaceshim.substack.com/\" target=\"_blank\" rel=\"noopener\">jaceshim.substack.com ↗</a>)과 Medium(<a href=\"https://medium.com/@junkyushim\" target=\"_blank\" rel=\"noopener\">@junkyushim ↗</a>)에 먼저 올라갑니다.</p>")
    parts.append("        </header>")
    parts.append(ko_entry("2026.12.08", "ai", "Seoul’s Digital Gatekeepers Have a New Enemy: Your AI Assistant", "seoul-digital-gatekeepers-ai-assistant.html",
                          "영문 에세이", "플랫폼이 외부 AI 비서를 막는 이유를 검색 광고의 지대와 싸이월드·블랙베리의 실패에 견주어 읽습니다.", "이 사이트의 원문 (영문)"))
    parts.append("      </section>")

    parts.append("    </div>")

    parts.append('<p class="sec-note">새 글은 브런치(<a href="https://brunch.co.kr/@jaceshim" target="_blank" rel="noopener">@jaceshim</a>), 티스토리(<a href="https://jaceshim.tistory.com" target="_blank" rel="noopener">jaceshim.tistory.com</a>), 구글 블로그(<a href="https://jaceshim-insight.blogspot.com/" target="_blank" rel="noopener">INSIGHT B</a>), 링크드인 뉴스레터에 먼저 올라가고, 영문 글은 <a href="https://jaceshim.substack.com" target="_blank" rel="noopener">Substack</a>과 <a href="https://medium.com/@junkyushim" target="_blank" rel="noopener">Medium</a>에 따로 씁니다. 개념으로 정리한 글은 이 사이트에 남깁니다.</p>')
    parts.append('    <div class="contact-line">')
    parts.append("      <p>글에 대한 질문이나 인용, 인터뷰 요청은 메일로 주시면 회신드립니다.</p>")
    parts.append('      <a href="../contact.html">문의하기 →</a>')
    parts.append("    </div>")
    parts.append("  </div>")
    return "\n".join(parts)


ZH_INSIGHT = [
    ("2026.12.14", "bizmodel", "绩效一个等级差数亿元：绩效工资越大，组织为何越吵", "year-end-bonus-gap-kpi-transparency-2026",
     "绩效工资的差距越大，争论就越从金额转向依据。评级标准不公开的组织里，同样的业绩会换来不同的分数。"),
    ("2026.12.12", "ai", "禁用AI后一半人得了零分：这些企业取消简历的用意", "ai-hiring-zero-score-verification-2026",
     "禁用AI的公司和放开AI的公司得出同一个结论：区分度不在于是否使用工具，而在于是否具备验证能力。"),
    ("2026.12.10", "bizmodel", "营收增长却进入紧急经营：一家万亿收入企业启用四天工作制", "daedong-temporary-4day-workweek-2026",
     "缩短工时却选择保就业而不是裁员，是这个案例里真正的判断。"),
    ("2026.12.07", "ai", "六名员工的悖论：你雇用了几个AI", "agentic-ai-multiplier-year-end",
     "组织的规模不再是第一眼看到的数字，每人带动的AI数量才是。"),
    ("2026.12.03", "ai", "没有点击的AI搜索时代：媒体与企业内容的生存策略", "business-insider-traffic-shift",
     "把流量换成广告的公式结束了，内容的目的地正从流量转向信任。"),
    ("2026.11.24", "bizmodel", "房地产不败神话的终结与企业·资产者的资本配置转换", "end-of-real-estate-myth-capital-allocation",
     "免费重建的时代结束后，折旧成为资本配置的默认前提。"),
    ("2026.11.23", "bizmodel", "人口消失与2030年企业经营的转折点", "population-decline-2030-business-inflection",
     "把它读作周期性衰退只会错过时机；读作人口结构的转换，现在要做的事就不同了。"),
    ("2026.11.12", "ai", "AEO实战指南：用四大战略框架消除引用差距", "aeo-geo-frameworks-practical-guide",
     "用3C-AI·VRIO-D·STQP·E-E-A-T-C四个模型诊断引用差距，并整理成实务检查表。"),
]

ZH_RC = [
    ("2026.12.14", "bizmodel", "三星电子绩效差距·三星卡首个工会", "/feed/29715",
     "绩效工资越大，需要公开的不是金额而是评级依据。"),
    ("2026.12.12", "ai", "禁用AI后一半人得了零分，企业取消简历的用意", "/feed/29455",
     "招聘的分辨点正从写作成本转向验证成本。"),
    ("2026.12.10", "bizmodel", "营收增长却进入紧急经营：万亿收入企业的四天工作制", "/feed/29082",
     "万亿营收的公司启用四天工作制，是为了保就业而不是降成本。"),
    ("2026.12.09", "bizmodel", "挡住AI助理的平台：Cyworld与BlackBerry的教训", "/feed/28845",
     "决定胜负的不是把门关上的技术，而是把门打开的规则。"),
    ("2026.12.08", "ai", "只许用公司内部AI的公司，一周后为何发道歉信", "/feed/28667",
     "用管制拖慢采用的尝试，一周内就被撤回——一场执行的实验。"),
    ("2026.12.07", "ai", "六名员工的悖论：你雇用了几个AI", "/feed/28525",
     "组织正在转向先看每人带动的AI数量的评价方式。"),
    ("2026.12.06", "bizmodel", "高管岗位少了20%，三十岁理事为何升得更快", "/feed/28338",
     "金字塔变矮之后，晋升的意义正在被重新协商。"),
    ("2026.12.04", "ai", "AI十分钟写完报告，公司为何还要等三天", "/feed/28145",
     "写作成本趋近于零，审批却仍是三天——剩下的差距属于组织结构。"),
]

ZH_LI = [
    ("2026.10.30", "ai", "从Brunch专栏读GEO战略模型——四个企业案例看3C-AI·VRIO-D·STQP·E-E-A-T-C",
     "https://www.linkedin.com/posts/jaceshim_%EB%B8%8C%EB%9F%B0%EC%B9%98-%EC%B9%BC%EB%9F%BC%EC%9C%BC%EB%A1%9C-%EC%9D%BD%EB%8A%94-geo-%EC%A0%84%EB%9E%B5-%EB%AA%A8%EB%8D%B8-%EB%84%A4-%EA%B8%B0%EC%97%85-%EC%82%AC%EB%A1%80%EB%A1%9C-%EB%B3%B8-3c-ai-activity-7521796959968342016-ypw0",
     "把四个企业案例与经典理论和新型模型对照阅读的专栏导读。"),
    ("2026.07.27", "esg", "[沈俊圭的ESG建模47] 把遗产留给社会的方法（上）", 
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링47-유산을-사회에-남기는-방법上-프리윌이-없앤-activity-7487335655640014848-zIkn",
     "在超老龄社会里，降低遗嘱的门槛是社会捐赠的前提。"),
    ("2026.07.20", "esg", "[沈俊圭的ESG建模46] 就业的重构（下）：施耐德电气", 
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링46-고용의-재구성下-슈나이더-일렉트릭이-사내에-activity-7484856373164335104-Ct-G",
     "从留住人转向设计让人愿意留下的组织。"),
    ("2026.07.14", "esg", "[沈俊圭的ESG建模45] 就业的重构（上）：Upwork", 
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링45-고용의-재구성上-업워크가-설계한-독립노동자-activity-7482677332785225730-35Pj",
     "把独立劳动者的安全网设计成制度，而不是善意。"),
    ("2026.06.29", "esg", "[沈俊圭的ESG建模43] 重构财富阶梯（上）：青年未来储蓄与英国Lifetime ISA", 
     "https://www.linkedin.com/posts/jaceshim_심준규의-esg-모델링43-부의-사다리를-재설계上-청년미래적금과-영국-activity-7477165013707673600-9MWt",
     "同样的目标，是否连接资本市场决定了两种制度的不同结局。"),
]


def build_zh():
    parts = []
    parts.append('    <div id="essays-list">')

    parts.append('      <section class="shelf-group" id="ch-insight-b">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>INSIGHT B 专栏</h2>")
    parts.append("          <p>（株）The Solution Company B 网站洞察档案中的最新专栏，附要点评论与原文链接。全部档案见 <a href=\"https://tscbgroup.com/insight-b?lang=zh\" target=\"_blank\" rel=\"noopener\">tscbgroup.com/insight-b ↗</a>。（韩文原文）</p>")
    parts.append("        </header>")
    for date, cat, title, slug, note in ZH_INSIGHT:
        parts.append(zh_entry(date, cat, title, "%s?post=%s&lang=zh" % (INSIGHT, slug), "专栏 · INSIGHT B", note, "阅读原文（韩文）"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-remember">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>Remember Connect 经营洞察</h2>")
    parts.append("          <p>隔周发布的经营洞察系列，每次换不同的素材与视角。<a href=\"https://connect.rememberapp.co.kr/profile/1958620\" target=\"_blank\" rel=\"noopener\">个人主页 ↗</a>（韩文原文）</p>")
    parts.append("        </header>")
    for date, cat, title, path, note in ZH_RC:
        parts.append(zh_entry(date, cat, title, RC + path, "洞察 · Remember Connect", note, "阅读原文（韩文）"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-linkedin">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>LinkedIn 帖子</h2>")
    parts.append("          <p>专栏与洞察发布到 LinkedIn（<a href=\"https://www.linkedin.com/in/jaceshim/\" target=\"_blank\" rel=\"noopener\">Jace Shim ↗</a>）的记录。ESG 建模系列的原文与上面 INSIGHT B 一栏相同；周刊通讯见 <a href=\"https://www.linkedin.com/newsletters/7536640029289328641/\" target=\"_blank\" rel=\"noopener\">商业模式与ESG洞察 ↗</a>。（韩文原文）</p>")
    parts.append("        </header>")
    for date, cat, title, href, note in ZH_LI:
        parts.append(zh_entry(date, cat, title, href, "帖子 · LinkedIn", note, "查看帖子"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-concepts">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>概念 · 研究笔记</h2>")
    parts.append("          <p>从短专栏起步的想法成为概念，概念又回到研究与书中。这一类原文保留在本站。</p>")
    parts.append("        </header>")
    concepts = [
        ("2026.12.07", "esg ai", "答案洗白：生成式AI如何扭曲ESG信息", "/esg/answer-washing.html", "概念 · 定义", "把与企业意图无关、在生成答案过程中出现的ESG信息偏离分为六种类型，并提出检测流程。"),
        ("2026.12.07", "esg ai", "A²C² — AI答案中ESG信息的四个条件", "/esg/a2c2-model.html", "概念 · 模型", "真实性、验证、一致性、时效性。四个条件依次具备时，ESG信息在AI答案里也站得住。"),
        ("2026.11.30", "esg", "韩国可持续披露与第三方验证市场的制度设计", "/esg/sustainability-assurance-korea-ko.html", "研究笔记", "在披露义务化之前的市场里，如何设计验证机构的进入条件与证据复用。"),
        ("", "stablecoin", "不信任税", "/stablecoin/tax-of-distrust.html", "概念 · 模型", "如何衡量条件性支付留给所有参与者的隐性成本。"),
        ("", "stablecoin", "四大信任向量 — 信任很贵时绑定支付的四种方式", "/stablecoin/four-vectors-of-trust.html", "概念 · 模型", "《Target Money》提出的模型。比较把支付绑定到已验证证据的四条路径。"),
        ("", "stablecoin esg", "外生价值货币化 — 为原本没有价格的价值结算", "/stablecoin/exogenous-value-monetization.html", "概念 · 模型", "把碳与生物多样性这类市场之外的价值验证为可支付的形式。"),
        ("", "stablecoin", "侧价值捕获代币经济学", "/stablecoin/side-value-catcher.html", "概念 · 模型", "把支付代币与承载收益的代币分开的设计，以及这种分离是否真的分担了风险。"),
        ("", "stablecoin", "准备金–流通反馈模型", "/stablecoin/reserve-distribution-feedback-model.html", "概念 · 模型", "支付网络的需求如何传导到国债市场，其收益又如何反过来推高流通。"),
    ]
    for date, cat, title, href, kind, note in concepts:
        parts.append(zh_entry(date, cat, title, "https://jaceshim.com" + href, kind, note, "本站原文"))
    parts.append("      </section>")

    parts.append('      <section class="shelf-group" id="ch-english">')
    parts.append('        <header class="group-head">')
    parts.append("          <h2>英文随笔</h2>")
    parts.append("          <p>英文随笔另见 <a href=\"/essays/en.html\">Essays</a>，先发布在 <a href=\"https://jaceshim.substack.com/\" target=\"_blank\" rel=\"noopener\">Substack ↗</a> 与 <a href=\"https://medium.com/@junkyushim\" target=\"_blank\" rel=\"noopener\">Medium ↗</a>。</p>")
    parts.append("        </header>")
    parts.append(zh_entry("2026.12.08", "ai", "Seoul’s Digital Gatekeepers Have a New Enemy: Your AI Assistant", "/essays/seoul-digital-gatekeepers-ai-assistant.html",
                          "英文随笔", "平台为什么阻止外部AI助理——与搜索广告的地租、Cyworld与BlackBerry的失败相比较。", "本站原文（英文）"))
    parts.append("      </section>")

    parts.append("    </div>")

    parts.append('<p class="sec-note">新文章先发布在 Brunch（<a href="https://brunch.co.kr/@jaceshim" target="_blank" rel="noopener">@jaceshim</a>）、Tistory（<a href="https://jaceshim.tistory.com" target="_blank" rel="noopener">jaceshim.tistory.com</a>）、Google 博客（<a href="https://jaceshim-insight.blogspot.com/" target="_blank" rel="noopener">INSIGHT B</a>）与 LinkedIn 通讯，英文文章另发在 <a href="https://jaceshim.substack.com" target="_blank" rel="noopener">Substack</a> 和 <a href="https://medium.com/@junkyushim" target="_blank" rel="noopener">Medium</a>。整理成概念的文章保留在本站。</p>')
    parts.append('    <div class="contact-line">')
    parts.append("      <p>对文章的提问、引用与访谈请求，请来信，确认后回复。</p>")
    parts.append('      <a href="/zh/contact.html">联系我们 →</a>')
    parts.append("    </div>")
    parts.append("  </div>")
    return "\n".join(parts)


HEAD_KO = """  <div class="wrap">
    <section class="page-head">
      <h1>Essays</h1>
      <p class="lead">기술과 시장에서 벌어지는 일을 분석하며 기업 전략과 정책의 방향을 정리한 글입니다. INSIGHT B 칼럼과 리멤버 커넥트 인사이트, 링크드인 게시물을 채널별로 모으고, 각 글마다 핵심을 짚은 코멘트와 원문 링크를 남깁니다. 짧은 칼럼에서 출발한 생각이 개념이 되고, 그 개념이 다시 연구와 책으로 이어지는 과정을 기록하고 있습니다.</p>
    </section>
"""

HEAD_ZH = """  <div class="wrap">
    <section class="page-head">
      <h1>Essays</h1>
      <p class="lead">分析技术与市场的变化，梳理企业战略与政策方向的文字。这里按渠道汇集 INSIGHT B 专栏、Remember Connect 经营洞察与 LinkedIn 帖子，每篇附要点评论与原文链接。从短专栏起步的想法成为概念，概念又回到研究与书中，这个过程在被持续记录。</p>
    </section>
"""


def replace_main(path, head, body, old_head_start='<section class="page-head">'):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    start = s.index("<main id=\"main\">") + len("<main id=\"main\">")
    end = s.index("</main>")
    s = s[:start] + "\n" + head + "\n" + body + "\n" + s[end:]
    p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    replace_main("essays/index.html", HEAD_KO, build_ko())
    replace_main("zh/essays/index.html", HEAD_ZH, build_zh())
    print("rebuilt essays/index.html and zh/essays/index.html")
