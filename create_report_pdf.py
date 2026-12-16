from pathlib import Path
import json

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    PageTemplate,
    Frame,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    NextPageTemplate,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Research_Agents_Project_Report.pdf"
GITHUB_URL = "https://github.com/anushika6204/Research-Agents"


def load_json(relative_path: str):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def first_page(canvas, doc):
    canvas.saveState()
    canvas.setTitle("Research Agents Project Report")
    canvas.setAuthor("Anushika")
    canvas.setFillColor(colors.HexColor("#16243A"))
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    canvas.restoreState()


def later_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D9E1EC"))
    canvas.line(inch * 0.65, inch * 0.55, A4[0] - inch * 0.65, inch * 0.55)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#65758B"))
    canvas.drawString(inch * 0.65, inch * 0.35, "Research Agents - Project Report")
    canvas.drawRightString(
        A4[0] - inch * 0.65,
        inch * 0.35,
        f"Page {doc.page}",
    )
    canvas.restoreState()


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=30,
    leading=35,
    alignment=TA_CENTER,
    textColor=colors.white,
))
styles.add(ParagraphStyle(
    name="CoverSubtitle",
    parent=styles["Normal"],
    fontSize=13,
    leading=19,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#DDE8F5"),
))
styles.add(ParagraphStyle(
    name="Section",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=17,
    leading=22,
    textColor=colors.HexColor("#1F4E79"),
    spaceBefore=12,
    spaceAfter=7,
))
styles.add(ParagraphStyle(
    name="Subsection",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12,
    leading=15,
    textColor=colors.HexColor("#2F5D8A"),
    spaceBefore=8,
    spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="Body",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor("#253248"),
))
styles.add(ParagraphStyle(
    name="Small",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8,
    leading=11,
    textColor=colors.HexColor("#405066"),
))
styles.add(ParagraphStyle(
    name="CustomBullet",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.5,
    leading=14,
    leftIndent=14,
    firstLineIndent=-7,
    bulletIndent=0,
))


def h(text):
    return Paragraph(text, styles["Section"])


def sh(text):
    return Paragraph(text, styles["Subsection"])


def p(text):
    return Paragraph(text, styles["Body"])


def bullet(text):
    return Paragraph("&#8226; " + text, styles["CustomBullet"])


def build():
    trace = load_json("traces/run.json")
    metrics = load_json("artifacts/three_scenario_metrics.json")
    scores = load_json("artifacts/source_scores.json")
    conflicts = load_json("artifacts/conflicts.json")
    span_store = load_json("artifacts/span_store.json")
    adversarial = load_json("artifacts/adversarial_review.json")

    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=inch * 0.65,
        leftMargin=inch * 0.65,
        topMargin=inch * 0.65,
        bottomMargin=inch * 0.65,
        title="Research Agents Project Report",
        author="Anushika",
    )
    doc.addPageTemplates([
        PageTemplate(
            id="cover",
            frames=[Frame(inch * 0.65, inch * 0.65, A4[0] - inch * 1.3, A4[1] - inch * 1.3)],
            onPage=first_page,
        ),
        PageTemplate(
            id="body",
            frames=[Frame(inch * 0.65, inch * 0.72, A4[0] - inch * 1.3, A4[1] - inch * 1.37)],
            onPage=later_page,
        ),
    ])

    story = []
    story.append(Spacer(1, inch * 2.1))
    story.append(Paragraph("Research Agents", styles["CoverTitle"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "Detailed Project Report",
        styles["CoverSubtitle"],
    ))
    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph(
        "Offline-first query planning, evidence triage, contradiction handling,<br/>"
        "and citation-verifiable research briefing",
        styles["CoverSubtitle"],
    ))
    story.append(Spacer(1, 0.7 * inch))
    story.append(Paragraph(
        "Prepared for LMS submission",
        styles["CoverSubtitle"],
    ))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph(
        f"Repository: {GITHUB_URL}",
        styles["CoverSubtitle"],
    ))
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())

    story.append(h("1. Executive Summary"))
    story.append(p(
        "This project implements a bounded, offline-first research-agent pipeline for "
        "decomposing a research question, collecting evidence, assessing sources, "
        "identifying conflicts, writing a concise brief, and proving that every citation "
        "points to an addressable source span."
    ))
    story.append(p(
        "The system is reproducible without credentials or API usage. It uses a curated "
        "local corpus that behaves like retrieved source records, while also preserving "
        "guardrails for a live-acquisition implementation: per-host pacing, robots.txt "
        "checking, HTTPS URLs, user-agent identification, and timeouts."
    ))

    summary_data = [
        ["Metric", "Result"],
        ["Research scenarios", "3"],
        ["Sub-queries per scenario", "5"],
        ["Corpus sources", str(len(scores))],
        ["Addressable spans", str(len(span_store))],
        ["Citation failures", "0"],
        ["Automated tests", "4 passed"],
        ["API cost", "$0.00 (offline)"],
        ["Detected contradiction", str(len(conflicts))],
    ]
    summary_table = Table(summary_data, colWidths=[2.45 * inch, 3.85 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_table)

    story.append(h("2. Problem and Learning Objectives"))
    objectives = [
        "Decompose a broad question into distinct, searchable sub-queries.",
        "Track source coverage and re-query uncovered sub-queries once.",
        "Acquire, clean, chunk, and store evidence with stable span identifiers.",
        "Score sources by authority, recency, and independence.",
        "Surface genuine disagreements rather than averaging contradictory evidence.",
        "Generate a structured brief with verifiable citations.",
        "Demonstrate failure behavior using a deliberately invalid citation.",
    ]
    for item in objectives:
        story.append(bullet(item))

    story.append(h("3. Project Architecture"))
    story.append(sh("Agent Loop"))
    story.append(p(
        "Reason -> Act -> Observe is implemented as a bounded pipeline. The runner "
        "decomposes the question, fetches corpus records, observes coverage, performs "
        "one gap-requery pass, triages sources, detects conflicts, generates the brief, "
        "and runs adversarial and citation checks."
    ))

    architecture = [
        ["Component", "Responsibility"],
        ["planner.py", "Produces 4-6 sub-queries and tracks independent source coverage."],
        ["fetcher.py", "Checks robots.txt, applies pacing/timeouts, cleans text, and creates spans."],
        ["triage.py", "Scores authority, recency, independence, and numeric disagreements."],
        ["adversarial.py", "Checks findings for contrary evidence in the retrieved corpus."],
        ["runner.py", "Coordinates the complete loop and writes trace and artifact files."],
        ["verify_citations.py", "Rejects missing spans and unsupported claim-citation pairs."],
        ["brief.md", "Presents the executive summary, findings, conflict, rule, and sources."],
    ]
    table = Table(architecture, colWidths=[1.45 * inch, 4.85 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)

    story.append(PageBreak())
    story.append(h("4. Query Planning and Coverage"))
    story.append(p(
        "The primary research question is: “How can cities cut transport emissions by "
        "2030?” The planner generated five distinct sub-queries covering transit, "
        "electric vehicles, active travel, demand management, and freight."
    ))
    for query in trace["sub_queries"]:
        story.append(bullet(query))

    story.append(sh("Coverage Before and After Re-query"))
    coverage_data = [["Sub-query", "Before", "After"]]
    before = trace["coverage_before"]
    after = trace["coverage_after"]
    for query in trace["sub_queries"]:
        coverage_data.append([query, str(before[query]), str(after[query])])
    coverage_table = Table(coverage_data, colWidths=[4.45 * inch, 0.55 * inch, 0.55 * inch])
    coverage_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(coverage_table)

    story.append(h("5. Acquisition, Cleaning, and Chunking"))
    story.append(p(
        "Evidence records are cleaned and divided into stable 800-character spans. "
        "Each span receives an identifier in the form source-hash#chunk-index. This "
        "makes citation targets exact and independently resolvable."
    ))
    acquisition_items = [
        "Correlated source metadata: title, URL, publication date, topic, and text.",
        "Stable SHA-1-derived source IDs.",
        "800-character chunks for deterministic citation resolution.",
        "JSON persistence in artifacts/span_store.json.",
        "Live-fetch safeguards for robots.txt, host pacing, a user agent, and a timeout.",
        "A recorded robots.txt denial example in evidence/robots_refusal.log.",
    ]
    for item in acquisition_items:
        story.append(bullet(item))

    story.append(h("6. Source Triage"))
    story.append(p(
        "Source scores combine authority, publication age, and source independence. "
        "The scoring implementation provides a numeric score for transparent comparison "
        "and full source metadata for every row."
    ))
    top_sources = sorted(scores, key=lambda r: r["authority_recency_independence"], reverse=True)[:5]
    source_data = [["Source", "Published", "Score"]]
    for row in top_sources:
        source_data.append([
            row["title"],
            row["published"],
            f"{row['authority_recency_independence']:.3f}",
        ])
    source_table = Table(source_data, colWidths=[4.35 * inch, 1.15 * inch, 0.8 * inch])
    source_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(source_table)

    story.append(h("7. Contradiction Handling"))
    story.append(p(
        "The transport brief detected a genuine numeric disagreement: one source stated "
        "a 20-30% reduction for high-ridership corridors, while another reported 12-18% "
        "for dedicated bus corridors."
    ))
    for conflict in conflicts:
        story.append(bullet(
            f"Source A: “{conflict['left']}” [{conflict['a']}]"
        ))
        story.append(bullet(
            f"Source B: “{conflict['right']}” [{conflict['b']}]"
        ))
    story.append(sh("Resolution Rule"))
    story.append(p(
        "The brief does not average the estimates. It reports both claims and applies "
        "the rule that recency and authority win only for policy recommendations; "
        "minority evidence remains visible."
    ))

    story.append(PageBreak())
    story.append(h("8. Brief Generation"))
    story.append(p(
        "The generated brief contains an executive summary, five findings, an explicit "
        "contradiction section, a written resolution rule, and a source table."
    ))
    story.append(sh("Five Principal Findings"))
    finding_texts = [
        "Public transport investment can shift trips from private cars and reduce urban transport emissions.",
        "Battery electric vehicles produce lower lifecycle greenhouse gas emissions than comparable gasoline cars.",
        "Safe walking and cycling networks can increase active travel and reduce short car journeys.",
        "Low-emission zones and congestion pricing can discourage polluting vehicles and fund cleaner mobility.",
        "Freight emissions can decline through consolidation, electrification, rail substitution, and efficiency rules.",
    ]
    for index, finding in enumerate(finding_texts, start=1):
        story.append(bullet(f"<b>{index}.</b> {finding}"))
    story.append(p(
        "The complete citation-linked version is available in brief.md."
    ))

    story.append(h("9. Citation Verification"))
    story.append(p(
        "The verifier performs two independent checks for each citation: the span ID must "
        "exist in the persisted span store, and the cited span must provide support for "
        "the claim on the same line."
    ))
    verification_data = [
        ["Check", "Outcome"],
        ["Valid brief verification", "PASS - 0 citation failures"],
        ["Missing or unknown span", "Caught: span does not exist"],
        ["Unsupported claim", "Caught: span does not support the claim"],
        ["Deliberately broken citation", "FAIL expected - 1 citation failure"],
    ]
    verification_table = Table(verification_data, colWidths=[2.25 * inch, 4.05 * inch])
    verification_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(verification_table)

    story.append(h("10. Adversarial Review"))
    surviving = sum(1 for result in adversarial if result["survived_unchanged"])
    story.append(p(
        f"The adversarial reviewer evaluated the corpus against generated findings. "
        f"{surviving} of {len(adversarial)} sampled findings were reported as surviving "
        "unchanged under the bounded local review rule."
    ))
    story.append(p(
        "The implementation does not claim that this constitutes a complete external "
        "counter-evidence search. In production, the reviewer would search separately "
        "for evidence with a retrieval API and compare citations from independent sources."
    ))

    story.append(h("11. Testing and Execution Evidence"))
    test_items = [
        "pytest collection and execution: 4 tests passed.",
        "Planner and coverage test: sub-query count and need-threshold behavior.",
        "Corpus test: at least 15 spans across at least five sources.",
        "Triage test: source table generation and genuine conflict detection.",
        "Citation support test: matching support accepted and unsupported content rejected.",
    ]
    for item in test_items:
        story.append(bullet(item))

    story.append(sh("Three-Scenario Metrics"))
    metrics_data = [["Scenario", "Sources", "Spans", "Conflicts", "Wall Time", "Cost"]]
    for index, result in enumerate(metrics, start=1):
        metrics_data.append([
            str(index),
            str(result["source_count"]),
            str(result["span_count"]),
            str(result["conflict_count"]),
            f"{result['wall_seconds']:.3f}s",
            f"${result['estimated_cost_usd']:.2f}",
        ])
    metrics_table = Table(metrics_data, colWidths=[0.8 * inch, 1.0 * inch, 0.8 * inch, 1.0 * inch, 1.15 * inch, 0.9 * inch])
    metrics_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7D1DE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(metrics_table)

    story.append(h("12. Repository and Submission Evidence"))
    story.append(p(f"<b>Public repository:</b> {GITHUB_URL}"))
    story.append(p(
        "<b>Primary commit:</b> 167fed2421607c67a3e93caf8eb342a8333cb4de "
        "(the commit was pushed to the main branch)."
    ))
    repository_items = [
        "README.md contains setup, execution commands, loop behavior, guardrails, and reflection.",
        "traces/ contains structured JSON traces for scenarios and verification.",
        "artifacts/ contains source scores, coverage reports, conflicts, spans, and reviewer output.",
        "evidence/ contains a broken-citation file and robots.txt refusal log.",
        "tests/ contains focused pytest coverage.",
        "requirements.txt pins Python dependencies.",
        "No API key or credential is stored in the repository.",
    ]
    for item in repository_items:
        story.append(bullet(item))

    story.append(h("13. Challenges and Limitations"))
    challenges = [
        "The curated corpus is small compared with a real web-indexed research system.",
        "Local support checking is lexical rather than fully semantic.",
        "Planner fallback behavior is deterministic and may not equal a live model's phrasing.",
        "Adversarial review is limited to the retrieved corpus until a separate search API is integrated.",
        "Source scores are transparent heuristics, not an external fact-checking certification.",
        "The live fetch implementation requires successful network access and respect for changing robots rules.",
    ]
    for item in challenges:
        story.append(bullet(item))

    story.append(h("14. Recommendations and Future Enhancements"))
    recommendations = [
        "Integrate an authenticated search provider with strict domain and rate-limit controls.",
        "Use a semantic embedding index and source-span retriever for better evidence matching.",
        "Add signed snapshots and retrieval timestamps for auditability.",
        "Separate claim extraction from conflict analysis to improve factual contradiction detection.",
        "Run independent adversarial retrieval against both primary and local-source indexes.",
        "Record exact model, prompt version, token usage, cost, and wall time for API-assisted runs.",
        "Add a CI workflow that executes tests and citation verification on every repository change.",
    ]
    for item in recommendations:
        story.append(bullet(item))

    story.append(h("15. Conclusion"))
    story.append(p(
        "The project demonstrates a complete, verifiable research-agent workflow while "
        "avoiding invented citations and silent averaging of disagreement. It combines "
        "coverage tracking, acquisition safeguards, source triage, contradiction reporting, "
        "adversarial review, structured artifacts, and automated citation verification."
    ))
    story.append(p(
        "The most important outcome is that the final brief is mechanically tied to "
        "persisted evidence spans. This directly addresses the principal assessment "
        "failure mode: claims that appear plausible but cannot be traced to a fetched source."
    ))

    doc.build(story)
    print(OUTPUT)


if __name__ == "__main__":
    build()
