#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the English essays page (essays/en.html) as a one-for-one mirror of the
Korean archive (essays/index.html): same page head, same category filter bar,
same channel shelves, same share row and footer, with the entries written in
English and every category, date and link kept in step with the Korean page.

The Korean page is the source of the shared chrome (head, header, share row,
footer). This script rewrites the language-specific strings in that chrome and
replaces the <main> block with the English list, so the two pages cannot drift
in layout or markup.

Run from the repository root:  python3 tools/build_essays_en.py
"""
import re
import sys
from pathlib import Path

SRC = Path("essays/index.html")
OUT = Path("essays/en.html")

INSIGHT = "https://tscbgroup.com/insight-b"
RC = "https://connect.rememberapp.co.kr"

KIND_INSIGHT = "Column · INSIGHT B"
KIND_RC = "Insight · Remember Connect"
KIND_LI = "Post · LinkedIn"
KIND_ESSAY = "Essay (English)"

SRC_KO = "Read the original (Korean)"
SRC_POST = "View post"
SRC_EN = "Read it here (English)"


def ins(date, cat, title, slug, note, label=SRC_KO, extra=None):
    """INSIGHT B column: the slug is shared with the Korean page, link opens English UI."""
    return (date, cat, title, "%s?post=%s&lang=en" % (INSIGHT, slug), KIND_INSIGHT, note, label, extra or [])


def rc(date, cat, title, feed_id, note):
    return (date, cat, title, "%s/feed/%s" % (RC, feed_id), KIND_RC, note, SRC_KO, [])


def li(date, cat, title, expr, note):
    return (date, cat, title, "https://www.linkedin.com/posts/jaceshim_" + expr, KIND_LI, note, SRC_POST, [])


def page(date, cat, title, href, kind, note, label, extra=None):
    return (date, cat, title, href, kind, note, label, extra or [])


# --- channels, in the same order as the Korean page -------------------------

INSIGHT_B = [
    ins("2026.12.17", "stablecoin",
        "The Won Stablecoin Bill in Eight Questions: Bank-Majority Consortia and the 15% Stake Ceiling",
        "krw-stablecoin-law-faq-2026",
        "The Financial Services Commission's bill (24 November 2026) and a draft from twelve lawmakers two days later both "
        "regulate the won stablecoin under the name “digital payment token”. An issuer needs FSC approval and KRW 5 billion "
        "in capital, and in the first phase only consortia where banks hold more than half of the equity may issue. Because "
        "the Banking Act caps one bank at 15% of another company's voting shares, that majority takes four banks or more. The "
        "drafts also require reserves of 100% or more held in deposit or trust, a holder's right to redeem, and a ban on "
        "paying interest. As of 17 December the bill has not cleared the subcommittee on legislative review, so passage this "
        "year looks unlikely.\n\n"
        "The bill begins with who may issue, but the competition will be decided by where the token is spent. With no "
        "interest and reserves of 100%, an issuer earns only reserve income and settlement fees, so payment touchpoints and "
        "settlement flows matter before the equity arithmetic.",
        label="Read the full column (Korean)"),
    ins("2026.12.16", "esg",
        "[ESG Modeling 42] Idle Assets, Revisited (Part 2): Turning Empty Parking Bays into Revenue",
        "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-공간을-수익으로-바꾸는-구조",
        "It starts in an office car park that is full on weekday afternoons and empty at weekends. The city's parking shortage "
        "is a problem of connecting hours, not of space: book the empty hours and revenue appears without buying new land.",
        extra=[("https://www.linkedin.com/feed/update/urn:li:share:7538750079441088512/?actorCompanyId=5275978", "LinkedIn")]),
    ins("2026.12.14", "bizmodel",
        "One Grade, Hundreds of Millions of Won: Why Bigger Bonuses Make Louder Organizations",
        "year-end-bonus-gap-kpi-transparency-2026",
        "The wider the bonus gap, the further the argument moves from amounts to criteria. When the basis for a grade is not "
        "published, the same performance comes back as a different score for each person."),
    ins("2026.12.12", "ai",
        "Banning AI Left Half the Applicants at Zero: What Firms That Dropped Résumés Are Really Doing",
        "ai-hiring-zero-score-verification-2026",
        "Companies that banned AI and companies that encouraged it reach the same conclusion. The differentiator is not "
        "whether a tool was used but whether the firm can verify the work."),
    ins("2026.12.10", "bizmodel",
        "Revenue Up, Emergency Management Declared: Why a Trillion-Won Company Chose a Four-Day Week",
        "daedong-temporary-4day-workweek-2026",
        "Revenue can rise and a company can still declare emergency management. The point of this case is shorter hours "
        "chosen to keep people employed instead of laying them off."),
    ins("2026.12.07", "ai",
        "The Six-Employee Paradox: How Many AIs Do You Employ per Person?",
        "agentic-ai-multiplier-year-end",
        "The AI count per person reads before the headcount does. It is a reason to wire AI into your own work before the "
        "year turns."),
    ins("2026.12.03", "ai",
        "The Clickless Search Era: How Media and Corporate Content Survive",
        "business-insider-traffic-shift",
        "The formula that gathered visitors and sold them to advertisers has ended. The piece follows content's destination "
        "moving from traffic to trust."),
    ins("2026.11.24", "bizmodel",
        "The End of the Real-Estate Myth: How Firms and Asset Holders Reprice Capital",
        "end-of-real-estate-myth-capital-allocation",
        "Once free redevelopment ends, depreciation becomes the default in capital allocation. The premise changes for "
        "companies and for individual holders at the same time."),
    ins("2026.11.23", "bizmodel",
        "Population Collapse and the 2030 Inflection: Strategy Set by Demographics",
        "population-decline-2030-business-inflection",
        "Read it as a temporary downturn and the years simply pass. Read it as a demographic shift and the list of things to "
        "do right now changes."),
    ins("2026.11.12", "ai",
        "A Practical AEO Guide: Four Frameworks for Closing the Citation Gap",
        "aeo-geo-frameworks-practical-guide",
        "A report that diagnoses the citation gap with four models — 3C-AI, VRIO-D, STQP and E-E-A-T-C — and turns them into "
        "a working checklist."),
    ins("2026.11.11", "ai",
        "What Is the STQP Model? Positioning Through the Questions Customers Ask",
        "stqp-model-story",
        "Positioning starts not with a better sentence but with the choice of question a customer arrives with."),
    ins("2026.11.11", "ai",
        "What Is the VRIO-D Model? Making Your Strengths Visible from Outside",
        "vrio-d-model-story",
        "A strong resource is not yet a strategy until it is found from outside. The model checks three layers: access, "
        "comprehension and confirmation."),
    ins("2026.11.11", "ai",
        "What Is the 3C-AI Model? Finding Your Competitors Again in the AI Era",
        "3c-ai-model-story",
        "In a market where AI chooses the information, the competitor list is redrawn question by question."),
    ins("2026.11.11", "ai",
        "What Is the E-E-A-T-C Model? Writing That Survives an AI Summary",
        "eeat-c-model-story",
        "When a sentence is lifted out of its text, whether its conditions and sources travel with it decides whether it can "
        "be cited."),
    ins("2026.10.30", "ai",
        "GEO Strategy Through a Brunch Column: 3C-AI, VRIO-D, STQP and E-E-A-T-C in Four Company Cases",
        "geo-strategy-models-cases-brunch",
        "Four cases — Chegg, Patagonia, Airbnb and Air Canada — read side by side through classical theory and the newer "
        "models."),
    ins("2026.10.16", "ai",
        "GEO Strategy in Full: The AI Winner-Takes-the-Answer Framework and Its Four Models",
        "geo-strategy-framework-ai-winner-takes-the-answer",
        "A summary edition that puts the four models and their loop into a single comparison table."),
    ins("2026.07.27", "esg",
        "[ESG Modeling 47] Leaving Wealth to Society (Part 1): How Free Wills Lower the Threshold",
        "심준규의-esg-모델링47-유산을-사회에-남기는-방법上-프리윌이-없앤-유언장의-문턱",
        "Whether accumulated assets flow to society depends on how low the threshold of a will can be set."),
    ins("2026.07.20", "esg",
        "[ESG Modeling 46] Rebuilding Employment (Part 2): The Internal Talent Market Schneider Electric Built",
        "심준규의-esg-모델링46-고용의-재구성下-슈나이더-일렉트릭이-사내에-만든-인재-시장",
        "The case is not a company people do not leave but one designed so that people move inside it."),
    ins("2026.07.14", "esg",
        "[ESG Modeling 45] Rebuilding Employment (Part 1): The Safety Net Upwork Designed for Independent Workers",
        "심준규의-esg-모델링45-고용의-재구성上-업워크가-설계한-독립노동자-안전망",
        "A safety net for independent workers designed as a system rather than a sentiment, and a market that grew as a "
        "result."),
    ins("2026.07.06", "esg",
        "[ESG Modeling 44] Redesigning the Wealth Ladder (Part 2): France's CPA and an Era When Skills Are Assets",
        "심준규의-esg-모델링44-부의-사다리를-재설계下-프랑스-개인활동계좌-cpa-가-증명하는-역량이-곧-자산인-시대",
        "In a market where skills become assets, the design of the account is the design of opportunity."),
    ins("2026.06.29", "esg",
        "[ESG Modeling 43] Redesigning the Wealth Ladder (Part 1): Youth Savings and the UK's Lifetime ISA",
        "심준규의-esg-모델링43-부의-사다리를-재설계上-청년미래적금과-영국-lifetime-isa가-보여주는-자산-형성의-두-얼굴",
        "What separates the two schemes is less how much they grant than how the asset can be invested afterwards."),
    ins("2026.06.22", "esg",
        "[ESG Modeling 42] Idle Assets, Revisited (Part 2): Turning Empty Parking Bays into Revenue",
        "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-공간을-수익으로-바꾸는-구조",
        "Monetising idle assets in one domain moves to the next by the same logic once it works once."),
    ins("2026.06.08", "esg",
        "[ESG Modeling 40] When a Brand Stands in the Ideological Ring (Part 2): Nike's Identity Under Attack",
        "심준규의-esg-모델링40-브랜드가-이념의-링-위에-설-때下-나이키-트럼프의-sns-공격에도-굴하지-않은-정체성",
        "Holding a position is not the statement but the trust accumulated in front of it."),
]

REMEMBER = [
    rc("2026.12.14", "bizmodel", "Samsung's Bonus Gap and Samsung Card's First Union", "29715",
       "What grows with the bonus pool is not the gap but the need to publish the criteria. The next task in reward design "
       "starts here."),
    rc("2026.12.12", "ai", "Banning AI Left Half the Applicants at Zero: What Firms That Dropped Résumés Are Really Doing", "29455",
       "The differentiator in hiring is moving from the cost of writing to the cost of verification."),
    rc("2026.12.10", "bizmodel", "Revenue Up, Emergency Management Declared: A Trillion-Won Company's Four-Day Week", "29082",
       "The four-day week a KRW 1tn company reached for is a design for keeping people employed, not for cutting cost."),
    rc("2026.12.09", "bizmodel", "The Platform That Blocked AI Assistants: Lessons from Cyworld and BlackBerry", "28845",
       "What decides the outcome is not the technology that closes the door but the rules that open it."),
    rc("2026.12.08", "ai", "Why a Company That Told Staff to Use Only Its Own AI Published an Apology Within a Week", "28667",
       "A policy meant to slow adoption by regulation was withdrawn inside a week; the episode is a test bed for "
       "implementation."),
    rc("2026.12.07", "ai", "The Six-Employee Paradox: How Many AIs Do You Employ?", "28525",
       "Organizations are moving to a reading in which AIs per person comes before headcount."),
    rc("2026.12.06", "bizmodel", "Executive Seats Fell by 20%: Why Thirty-Something Directors Surface Faster", "28338",
       "In a flatter pyramid, the meaning of promotion is being negotiated again."),
    rc("2026.12.04", "ai", "AI Writes a Report in Ten Seconds and the Company Still Takes Three Days", "28145",
       "Writing cost converges on zero while approval still takes three days. The remaining gap belongs to organizational "
       "structure."),
]

LINKEDIN = [
    li("2026.10.30", "ai", "GEO Strategy Models Through a Brunch Column: Four Company Cases",
       "%EB%B8%8C%EB%9F%B0%EC%B9%98-%EC%B9%BC%EB%9F%BC%EC%9C%BC%EB%A1%9C-%EC%9D%BD%EB%8A%94-geo-%EC%A0%84%EB%9E%B5-%EB%AA%A8%EB%8D%B8-%EB%84%A4-%EA%B8%B0%EC%97%85-%EC%82%AC%EB%A1%80%EB%A1%9C-%EB%B3%B8-3c-ai-activity-7521796959968342016-ypw0",
       "An introduction to the column series that pairs four company cases with classical theory and the new models."),
    li("2026.07.27", "esg", "[ESG Modeling 47] Leaving Wealth to Society (Part 1)",
       "심준규의-esg-모델링47-유산을-사회에-남기는-방법上-프리윌이-없앤-activity-7487335655640014848-zIkn",
       "In a super-aged society, lowering the threshold of inheritance is the condition for giving."),
    li("2026.07.20", "esg", "[ESG Modeling 46] Rebuilding Employment (Part 2): Schneider Electric",
       "심준규의-esg-모델링46-고용의-재구성下-슈나이더-일렉트릭이-사내에-activity-7484856373164335104-Ct-G",
       "A design that moves from holding people in place to an organization people choose to stay in."),
    li("2026.07.14", "esg", "[ESG Modeling 45] Rebuilding Employment (Part 1): Upwork",
       "심준규의-esg-모델링45-고용의-재구성上-업워크가-설계한-독립노동자-activity-7482677332785225730-35Pj",
       "How people who work outside a company are treated decides the outcome of talent acquisition."),
    li("2026.07.06", "esg", "[ESG Modeling 44] Redesigning the Wealth Ladder (Part 2): France's CPA",
       "심준규의-esg-모델링44-부의-사다리를-재설계下-프랑스-개인활동계좌-activity-7479709788377858048-V1PZ",
       "The next step in asset building is the design of the investment path, not the size of the grant."),
    li("2026.06.29", "esg", "[ESG Modeling 43] Redesigning the Wealth Ladder (Part 1): Youth Savings and the UK Lifetime ISA",
       "심준규의-esg-모델링43-부의-사다리를-재설계上-청년미래적금과-영국-activity-7477165013707673600-9MWt",
       "Two schemes with the same aim end differently depending on whether they connect to capital markets."),
    li("2026.06.22", "esg", "[ESG Modeling 42] Idle Assets, Revisited (Part 2): Parking Bays",
       "심준규의-esg-모델링42-멈춰-있는-자원의-재발견下-비어-있는-주차-activity-7474618871857979392--LIa",
       "Monetisation that works inside a rule set moves to the next domain once the regulatory wall is crossed."),
    li("2026.06.08", "esg", "[ESG Modeling 40] When a Brand Stands in the Ideological Ring (Part 2): Nike",
       "심준규의-esg-모델링40-브랜드가-이념의-링-위에-설-때下-나이키-트럼프의-sns-공격에도-굴하지-않은-정체성-activity-7469631828430192640-VYu1",
       "What customers ask is not which side you are on but whether you have the standing to be there."),
]

CONCEPTS = [
    page("2026.12.07", "esg ai", "Answer-washing: How Generative AI Distorts ESG Information",
         "../esg/answer-washing.html", "Concept · definition",
         "Six ways ESG information slips during an AI answer, whatever the company intended, with a detection procedure.",
         SRC_EN),
    page("2026.12.07", "esg ai", "The A²C² Model: Four Conditions for ESG Information in AI Answers",
         "../esg/a2c2-model.html", "Concept · model",
         "Authenticity, verification, consistency and currency. Met in that order, ESG information holds up inside an AI "
         "answer.",
         SRC_EN),
    page("2026.11.30", "esg", "Sustainability Disclosure and the Third-Party Assurance Market in Korea",
         "../esg/sustainability-assurance-korea-ko.html", "Research note",
         "How to design entry conditions for assurance providers and the reuse of evidence ahead of mandatory disclosure.",
         SRC_KO),
    page("", "stablecoin", "The Tax of Distrust",
         "../stablecoin/tax-of-distrust.html", "Concept · model",
         "How to measure the hidden cost that conditional payments leave with every participant.", SRC_EN),
    page("", "stablecoin", "The Four Vectors of Trust Architecture",
         "../stablecoin/four-vectors-of-trust.html", "Concept · model",
         "A model proposed in “Target Money”, comparing four ways to tie payment to verified evidence.", SRC_EN),
    page("", "stablecoin esg", "Exogenous Value Monetization Model",
         "../stablecoin/exogenous-value-monetization.html", "Concept · model",
         "Turning value that sat outside the market, such as carbon and biodiversity, into a verified and payable form.",
         SRC_EN),
    page("", "stablecoin", "Side-Value Catcher Tokenomics",
         "../stablecoin/side-value-catcher.html", "Concept · model",
         "Separating the payment token from the token that captures revenue, and whether that separation really divides "
         "risk.",
         SRC_EN),
    page("", "stablecoin", "The Stablecoin Reserve–Distribution Feedback Model",
         "../stablecoin/reserve-distribution-feedback-model.html", "Concept · model",
         "How payment-network demand reaches the Treasury market, and how the income pushes distribution up again.",
         SRC_EN),
]

ENGLISH = [
    page("2026.12.08", "ai", "Seoul’s Digital Gatekeepers Have a New Enemy: Your AI Assistant",
         "seoul-digital-gatekeepers-ai-assistant.html", KIND_ESSAY,
         "Why platforms block outside AI assistants, read against search-ad rent and the Cyworld and BlackBerry failures.",
         SRC_EN,
         extra=[("https://jaceshim.substack.com/p/seouls-digital-gatekeepers-have-a", "Substack")]),
]

GROUPS = [
    ("ch-insight-b", "INSIGHT B columns",
     "<p>The latest columns from The Solution Company B's INSIGHT B archive, each with a short comment on what the piece "
     "argues and a link to the full text. The complete archive is at "
     "<a href=\"https://tscbgroup.com/insight-b?lang=en\" target=\"_blank\" rel=\"noopener\">tscbgroup.com/insight-b ↗</a>. "
     "The columns are written in Korean.</p>",
     INSIGHT_B),
    ("ch-remember", "Remember Connect business insights",
     "<p>A fortnightly series of management insights, each edition starting from the week's news and ending somewhere worth "
     "reflecting on. <a href=\"https://connect.rememberapp.co.kr/profile/1958620\" target=\"_blank\" rel=\"noopener\">"
     "Profile ↗</a>. Written in Korean.</p>",
     REMEMBER),
    ("ch-linkedin", "LinkedIn posts",
     "<p>A record of the columns and insights as they were posted on LinkedIn "
     "(<a href=\"https://www.linkedin.com/in/jaceshim/\" target=\"_blank\" rel=\"noopener\">Jace Shim ↗</a>). The ESG "
     "Modeling series is the same writing as the INSIGHT B shelf above; the weekly newsletter "
     "<a href=\"https://www.linkedin.com/newsletters/7536640029289328641/\" target=\"_blank\" rel=\"noopener\">Business "
     "Models and ESG Insights ↗</a> continues in the same place.</p>",
     LINKEDIN),
    ("ch-concepts", "Concepts & research notes",
     "<p>Where a short column became a concept, and the concept went back into research and books. The text of these pieces "
     "lives on this site.</p>",
     CONCEPTS),
    ("ch-english", "English essays",
     "<p>Essays written in English, published first on "
     "<a href=\"https://jaceshim.substack.com/\" target=\"_blank\" rel=\"noopener\">Substack ↗</a> and "
     "<a href=\"https://medium.com/@junkyushim\" target=\"_blank\" rel=\"noopener\">Medium ↗</a>, and archived here for "
     "open citation.</p>",
     ENGLISH),
]

HEAD_EN = """  <div class="wrap">
    <section class="page-head">
      <h1>Essays</h1>
      <p class="lead">Notes on what is happening in technology and markets, and where corporate strategy and policy should move next. Columns from INSIGHT B, insights from Remember Connect and posts from LinkedIn are gathered channel by channel, each with a short comment on the point and a link to the original. The record follows a thought that starts as a short column, becomes a concept, and returns as research and books.</p>
    </section>
"""

SEC_NOTE_EN = """<p class="sec-note">New pieces appear first on Brunch (<a href="https://brunch.co.kr/@jaceshim" target="_blank" rel="noopener">@jaceshim</a>), Tistory (<a href="https://jaceshim.tistory.com" target="_blank" rel="noopener">jaceshim.tistory.com</a>), the Google blog (<a href="https://jaceshim-insight.blogspot.com/" target="_blank" rel="noopener">INSIGHT B</a>) and the LinkedIn newsletter; English pieces are written separately on <a href="https://jaceshim.substack.com" target="_blank" rel="noopener">Substack</a> and <a href="https://medium.com/@junkyushim" target="_blank" rel="noopener">Medium</a>. Writing that has settled into a concept stays on this site.</p>
    <div class="contact-line">
      <p>Questions on a piece, citation requests and interview invitations are welcome by email.</p>
      <a href="/en/contact.html">Get in touch →</a>
    </div>
  </div>"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def entry(date, cat, title, href, kind, note, label, extra):
    paras = "".join("<p>%s</p>" % esc(p.strip()) for p in note.split("\n\n") if p.strip())
    tail = "".join(' · <a href="%s" target="_blank" rel="noopener">%s ↗</a>' % (h, l) for h, l in extra)
    blank = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return "\n".join([
        '      <article class="pub two" data-cat="%s">' % cat,
        '        <div class="yr">%s</div>' % date,
        "        <div>",
        '          <h3><a href="%s"%s>%s</a></h3>' % (href, blank, esc(title)),
        '          <p class="venue"><span class="kind">%s</span></p>' % esc(kind),
        '          <div class="note">%s</div>' % paras,
        '          <p class="src"><a href="%s" target="_blank" rel="noopener">%s ↗</a>%s</p>' % (href, esc(label), tail),
        "        </div>",
        "      </article>",
    ])


def build_body():
    out = []
    out.append('<div class="filters" data-filters="#essays-list" data-unit=" posts" role="group" aria-label="Filter essays by field">')
    out.append('      <button class="filter" type="button" data-filter="all" aria-pressed="true">All</button>')
    for key, label in [("esg", "ESG"), ("ai", "AI"), ("stablecoin", "Stablecoin"), ("bizmodel", "Business model")]:
        out.append('      <button class="filter" type="button" data-filter="%s" aria-pressed="false">%s</button>' % (key, label))
    out.append('      <span class="filter-status" aria-live="polite"></span>')
    out.append("    </div>")
    out.append('    <div id="essays-list">')
    for gid, heading, intro, entries in GROUPS:
        out.append('      <section class="shelf-group" id="%s">' % gid)
        out.append('        <header class="group-head">')
        out.append("          <h2>%s</h2>" % heading)
        out.append("          %s" % intro)
        out.append("        </header>")
        for e in entries:
            out.append(entry(*e))
        out.append("      </section>")
    out.append("    </div>")
    out.append("")
    out.append(SEC_NOTE_EN)
    return "\n".join(out)


# --- shared chrome: the Korean page, relabelled ------------------------------

REPLACEMENTS = [
    # document
    ('<html lang="ko">', '<html lang="en">'),
    ("<title>에세이 | 심준규 Jace Shim</title>", "<title>Essays | Jace Shim</title>"),
    ('<meta name="description" content="심준규의 에세이와 칼럼. 생성형 AI 시대의 ESG(앤서워싱), AI 검색과 GEO, 스테이블코인과 프로그래머블 머니, 그리고 기업의 비즈니스 모델에 관한 글.">',
     '<meta name="description" content="English index of the essays and columns by Jace Shim on ESG and answer-washing in the generative AI era, AI search and GEO, stablecoins, and business model strategy — with a comment and a source link for each.">'),
    ('<meta name="author" content="심준규 (Jace Shim)">', '<meta name="author" content="Jace Shim (심준규)">'),
    ('<link rel="canonical" href="https://jaceshim.com/essays/">', '<link rel="canonical" href="https://jaceshim.com/essays/en.html">'),
    ('<link rel="alternate" hreflang="en" href="https://jaceshim.com/essays/en.html">',
     '<link rel="alternate" hreflang="en" href="https://jaceshim.com/essays/en.html">'),
    ('<meta property="og:title" content="에세이 | 심준규 Jace Shim">', '<meta property="og:title" content="Essays | Jace Shim">'),
    ('<meta property="og:description" content="생각은 짧은 글에서 시작해 개념이 되고, 책이 된다.">',
     '<meta property="og:description" content="Essays and columns on ESG, AI search, stablecoins and business models, gathered by channel.">'),
    ('<meta property="og:url" content="https://jaceshim.com/essays/">', '<meta property="og:url" content="https://jaceshim.com/essays/en.html">'),
    ('<meta name="theme-color" content="#ffffff">', '<meta name="theme-color" content="#ffffff">\n<meta property="og:site_name" content="Jace Shim · 심준규">\n<meta property="og:locale" content="en_US">'),
    # structured data
    ('{"@context":"https://schema.org","@type":"CollectionPage","@id":"https://jaceshim.com/essays/","url":"https://jaceshim.com/essays/","name":"에세이 — 심준규","inLanguage":"ko",',
     '{"@context":"https://schema.org","@type":"CollectionPage","@id":"https://jaceshim.com/essays/en.html","url":"https://jaceshim.com/essays/en.html","name":"Essays — Jace Shim","inLanguage":"en",'),
    # header
    ('<a class="skip" href="#main">본문으로 건너뛰기</a>', '<a class="skip" href="#main">Skip to content</a>'),
    ('<a class="brand" href="../index.html">Jace Shim</a>', '<a class="brand" href="/en.html">Jace Shim</a>'),
    ('<nav class="nav" id="site-nav" aria-label="주 메뉴">', '<nav class="nav" id="site-nav" aria-label="Main menu">'),
    ('      <a href="../index.html">Home</a>', '      <a href="/en.html">Home</a>'),
    ('      <a href="../about.html">About</a>', '      <a href="/en/about.html">About</a>'),
    ('      <a href="../research/ko.html">Focus Areas</a>', '      <a href="/research/">Focus Areas</a>'),
    ('      <a href="../frameworks/ko.html">Frameworks</a>', '      <a href="/frameworks/">Frameworks</a>'),
    ('      <a href="../books.html">Books</a>', '      <a href="/en/books.html">Books</a>'),
    ('      <a href="../papers/">Papers</a>', '      <a href="/en/papers/">Papers</a>'),
    ('      <a href="../essays/" aria-current="page">Essays</a>', '      <a href="/essays/en.html" aria-current="page">Essays</a>'),
    ('      <a href="../contact.html">Contact</a>', '      <a href="/en/contact.html">Contact</a>'),
    ('<a href="/essays/" hreflang="ko" lang="ko" aria-current="true">KR</a>', '<a href="/essays/" hreflang="ko" lang="ko">KR</a>'),
    ('<a href="/essays/en.html" hreflang="en" lang="en">EN</a>', '<a href="/essays/en.html" hreflang="en" lang="en" aria-current="true">EN</a>'),
    ('aria-label="메뉴 열기"', 'aria-label="Open menu"'),
    # share row
    ('<section class="share share-bar" aria-label="공유하기"><h2>공유하기</h2>', '<section class="share share-bar" aria-label="Share"><h2>Share</h2>'),
    ('https%3A%2F%2Fjaceshim.com%2Fessays%2F', 'https%3A%2F%2Fjaceshim.com%2Fessays%2Fen.html'),
    ('data-url="https://jaceshim.com/essays/"', 'data-url="https://jaceshim.com/essays/en.html"'),
    ('&amp;text=%EC%97%90%EC%84%B8%EC%9D%B4%20%7C%20%EC%8B%AC%EC%A4%80%EA%B7%9C%20Jace%20Shim',
     '&amp;text=Essays%20%7C%20Jace%20Shim'),
    ('text=%EC%97%90%EC%84%B8%EC%9D%B4%20%7C%20%EC%8B%AC%EC%A4%80%EA%B7%9C%20Jace%20Shim%20https%3A%2F%2Fjaceshim.com%2Fessays%2Fen.html',
     'text=Essays%20%7C%20Jace%20Shim%20https%3A%2F%2Fjaceshim.com%2Fessays%2Fen.html'),
    ('aria-label="LinkedIn에 공유" title="LinkedIn에 공유"', 'aria-label="Share on LinkedIn" title="Share on LinkedIn"'),
    ('aria-label="Facebook에 공유" title="Facebook에 공유"', 'aria-label="Share on Facebook" title="Share on Facebook"'),
    ('aria-label="X에 공유" title="X에 공유"', 'aria-label="Share on X" title="Share on X"'),
    ('aria-label="WhatsApp으로 공유" title="WhatsApp으로 공유"', 'aria-label="Share on WhatsApp" title="Share on WhatsApp"'),
    ('aria-label="WeChat으로 공유" title="WeChat으로 공유"', 'aria-label="Share on WeChat" title="Share on WeChat"'),
    ('aria-label="링크 복사" title="링크 복사"', 'aria-label="Copy link" title="Copy link"'),
    # footer
    ('<a class="foot-brand" href="../index.html">Jace Shim<span>심준규 · 경영학자, 컨설턴트</span></a>',
     '<a class="foot-brand" href="/en.html">Jace Shim<span>Business scholar and consultant</span></a>'),
    ('<p class="foot-note">컨설팅 · 강연 · 연구 문의 <a href="mailto:junkyushim@gmail.com">junkyushim@gmail.com</a><br>회사 <a class="foot-co" href="https://tscbgroup.com" target="_blank" rel="noopener">(주)더솔루션컴퍼니비 (tscbgroup.com) ↗</a></p>',
     '<p class="foot-note">Consulting · speaking · research <a href="mailto:junkyushim@gmail.com">junkyushim@gmail.com</a><br>Company <a class="foot-co" href="https://tscbgroup.com" target="_blank" rel="noopener">The Solution Company B (tscbgroup.com) ↗</a></p>'),
    ('<p class="foot-lead">심준규의 칼럼과 에세이 등 다양한 글을 각 채널에서 접하실 수 있습니다.</p>',
     '<p class="foot-lead">Read Jace Shim\'s columns, essays, and notes across each of his writing channels.</p>'),
    ('<p class="foot-legal">© 2026 심준규 (Jace Shim)</p>', '<p class="foot-legal">© 2026 Jace Shim</p>'),
]


def relabel(chrome):
    for old, new in REPLACEMENTS:
        if old not in chrome:
            raise SystemExit("pattern not found in essays/index.html: %r" % old[:80])
        chrome = chrome.replace(old, new)
    return chrome


# --- parity check against the Korean page ------------------------------------

def ko_entries():
    s = SRC.read_text(encoding="utf-8")
    start = s.index('<div id="essays-list">')
    end = s.index('</div>\n<p class="sec-note"')
    groups = re.split(r'<section class="shelf-group" id="([^"]+)">', s[start:end])
    found = []
    for i in range(1, len(groups), 2):
        arts = re.findall(r'<article class="pub two" data-cat="([^"]+)">\s*<div class="yr">([^<]*)</div>\s*<div>\s*<h3><a href="([^"]+)"',
                          groups[i + 1], re.S)
        found.append((groups[i], [(c, d, h.replace("&lang=ko", "&lang=en")) for c, d, h in arts]))
    return found


def verify():
    ko = ko_entries()
    en = [(gid, [(e[1], e[0], e[3]) for e in entries]) for gid, _, _, entries in GROUPS]
    problems = []
    if [g[0] for g in ko] != [g[0] for g in en]:
        problems.append("group order differs: %s vs %s" % ([g[0] for g in ko], [g[0] for g in en]))
    for (kg, ke), (eg, ee) in zip(ko, en):
        if len(ke) != len(ee):
            problems.append("%s: Korean has %d entries, English has %d" % (kg, len(ke), len(ee)))
        for k, e in zip(ke, ee):
            if k != e:
                problems.append("%s: entry differs\n    ko=%r\n    en=%r" % (kg, k, e))
    if problems:
        raise SystemExit("English page is out of step with the Korean page:\n- " + "\n- ".join(problems))
    print("parity ok: %d groups, %d entries" % (len(en), sum(len(e) for _, e in en)))


def main():
    src = relabel(SRC.read_text(encoding="utf-8"))
    head_end = src.index('<main id="main">')
    main_end = src.index("</main>") + len("</main>")
    out = src[:head_end] + "<main id=\"main\">\n" + HEAD_EN + "\n" + build_body() + "\n</main>" + src[main_end:]
    OUT.write_text(out, encoding="utf-8")
    print("wrote %s" % OUT)


if __name__ == "__main__":
    verify()
    main()
