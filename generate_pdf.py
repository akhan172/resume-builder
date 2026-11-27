#!/usr/bin/env python3
"""
JSON -> ATS-friendly PDF resume generator.

Usage:
    pip install reportlab
    python generate_pdf.py resume.json
    python generate_pdf.py resume.json -o resume.pdf

The layout is inspired by the supplied sample PDF:
- A4, single-column, compact typography
- centered contact header
- uppercase section labels with blue rules
- right-aligned dates
- italic technology stacks
- clickable contact/project links
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, HRFlowable
)

BLUE = colors.HexColor("#2457D6")
DARK = colors.HexColor("#111111")
MUTED = colors.HexColor("#555555")


def clean(value):
    """Escape plain text for ReportLab Paragraph markup."""
    if value is None:
        return ""
    return escape(str(value))


def fmt_month(value):
    """Convert YYYY-MM or YYYY-MM-DD to a readable month/year."""
    if not value:
        return ""
    try:
        dt = datetime.strptime(value[:7], "%Y-%m")
        return dt.strftime("%b %Y")
    except ValueError:
        return str(value)


def date_range(start, end, current=False):
    left = fmt_month(start)
    right = "Present" if current else fmt_month(end)
    if left and right:
        return f"{left} – {right}"
    return left or right


def make_link(label, url):
    if not url:
        return clean(label)
    safe_url = escape(str(url), {'"': '&quot;'})
    return f'<link href="{safe_url}" color="#111111"><u>{clean(label)}</u></link>'


def make_styles():
    base = getSampleStyleSheet()
    return {
        "name": ParagraphStyle(
            "ResumeName", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=17, leading=19, alignment=TA_CENTER, textColor=DARK,
            spaceAfter=2
        ),
        "headline": ParagraphStyle(
            "Headline", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9.2, leading=11, alignment=TA_CENTER,
            textColor=DARK, spaceAfter=3
        ),
        "contact": ParagraphStyle(
            "Contact", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.1, leading=10, alignment=TA_CENTER,
            textColor=DARK, spaceAfter=7
        ),
        "section": ParagraphStyle(
            "Section", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9.2, leading=11, textColor=DARK, spaceBefore=5,
            spaceAfter=2
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.15, leading=9.8, textColor=DARK,
            spaceAfter=1.5, allowWidows=0, allowOrphans=0
        ),
        "small": ParagraphStyle(
            "Small", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.8, leading=9.2, textColor=DARK, spaceAfter=1
        ),
        "role": ParagraphStyle(
            "Role", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=10, textColor=DARK
        ),
        "company": ParagraphStyle(
            "Company", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.2, leading=9.5, textColor=DARK
        ),
        "date": ParagraphStyle(
            "Date", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8, leading=9.5, alignment=TA_RIGHT, textColor=DARK
        ),
        "tech": ParagraphStyle(
            "Tech", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=7.8, leading=9.2, textColor=MUTED, spaceAfter=1.5
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=9.5, leftIndent=11, firstLineIndent=-8,
            bulletIndent=0, textColor=DARK, spaceAfter=1
        ),
        "project": ParagraphStyle(
            "Project", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.4, leading=10, textColor=DARK, spaceBefore=2
        ),
        "footer": ParagraphStyle(
            "Footer", parent=base["Normal"], fontName="Helvetica",
            fontSize=7, leading=8, alignment=TA_CENTER, textColor=MUTED
        ),
    }


def section(title, styles):
    return [
        Spacer(1, 3),
        Paragraph(clean(title.upper()), styles["section"]),
        HRFlowable(width="100%", thickness=0.65, color=BLUE,
                   spaceBefore=0, spaceAfter=4),
    ]


def bullet(text, styles, symbol="•"):
    return Paragraph(f'<font name="Helvetica-Bold">{symbol}</font>  {clean(text)}',
                     styles["bullet"])


def add_experience(story, item, styles):
    role = item.get("role") or item.get("title") or ""
    company = item.get("company") or ""
    location = item.get("location") or item.get("employment_type") or ""
    dates = date_range(item.get("start_date"), item.get("end_date"),
                       item.get("is_current", False))

    block = [Paragraph(clean(role), styles["role"])]

    company_line = clean(company)
    if location:
        company_line += f"  |  {clean(location)}"
    row = Table(
        [[Paragraph(company_line, styles["company"]),
          Paragraph(clean(dates), styles["date"])]],
        colWidths=["68%", "32%"]
    )
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    block.append(row)

    tech = item.get("technologies") or []
    if tech:
        block.append(Paragraph(
            "<i>Tech Stack:</i> " + clean(", ".join(map(str, tech))),
            styles["tech"]
        ))

    achievements = item.get("achievements") or []
    for achievement in achievements:
        text = achievement.get("description", "") if isinstance(achievement, dict) else achievement
        if text:
            block.append(bullet(text, styles))
    if not achievements and item.get("description"):
        block.append(Paragraph(clean(item["description"]), styles["body"]))

    story.append(KeepTogether(block))
    story.append(Spacer(1, 3))


def add_project(story, item, styles):
    name = item.get("name") or "Project"
    tagline = item.get("tagline")
    links = item.get("links") or {}
    github = links.get("github")
    demo = links.get("live_demo")

    title = clean(name)
    if tagline:
        title += f" – {clean(tagline)}"
    link_parts = []
    if github:
        link_parts.append(make_link("GitHub", github))
    if demo:
        link_parts.append(make_link("Live Demo", demo))
    if link_parts:
        title += "  |  " + "  •  ".join(link_parts)

    block = [Paragraph(title, styles["project"])]
    tech = item.get("technologies") or []
    if tech:
        block.append(Paragraph(clean(", ".join(map(str, tech))), styles["tech"]))

    features = item.get("features") or []
    if features:
        for feature in features:
            block.append(bullet(feature, styles, symbol="▸"))
    elif item.get("description"):
        block.append(Paragraph(clean(item["description"]), styles["body"]))

    story.append(KeepTogether(block))
    story.append(Spacer(1, 2))


def add_skills(story, skills, styles):
    for group in skills or []:
        category = group.get("category", "")
        items = group.get("items") or []
        names = [
            item.get("name", "") if isinstance(item, dict) else str(item)
            for item in items
        ]
        names = [name for name in names if name]
        if names:
            story.append(Paragraph(
                f"<b>{clean(category)}:</b>  {clean(', '.join(names))}",
                styles["body"]
            ))


def add_education(story, education, styles):
    for item in education or []:
        degree = " ".join(filter(None, [
            item.get("degree"), item.get("field_of_study")
        ]))
        dates = date_range(item.get("start_date"), item.get("end_date"))
        row = Table(
            [[Paragraph(f"<b>{clean(degree)}</b>", styles["body"]),
              Paragraph(clean(dates), styles["date"])]],
            colWidths=["70%", "30%"]
        )
        row.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(row)
        institution = item.get("institution")
        if institution:
            story.append(Paragraph(clean(institution), styles["company"]))
        details = []
        if item.get("grade"):
            details.append(f"Grade: {item['grade']}")
        if item.get("location"):
            details.append(item["location"])
        if details:
            story.append(Paragraph(clean(" | ".join(details)), styles["small"]))


def add_certifications(story, data, styles):
    entries = []
    for cert in data.get("certifications", []) or []:
        name = cert.get("name", "")
        issuer = cert.get("issuer")
        duration = cert.get("duration")
        date = fmt_month(cert.get("issue_date"))
        suffix = " — " + clean(issuer) if issuer else ""
        if duration:
            suffix += f" ({clean(duration)})"
        elif date:
            suffix += f" ({clean(date)})"
        entries.append(f"<b>{clean(name)}</b>{suffix}")

    for award in data.get("awards", []) or []:
        title = award.get("title", "")
        issuer = award.get("issuer")
        suffix = f" — {clean(issuer)}" if issuer else ""
        entries.append(f"<b>{clean(title)}</b>{suffix}")

    for entry in data.get("open_source", []) or []:
        if isinstance(entry, dict):
            label = entry.get("title") or entry.get("description") or ""
        else:
            label = str(entry)
        if label:
            entries.append(clean(label))

    for entry in entries:
        story.append(Paragraph(f"▸  {entry}", styles["small"]))


def build_resume(data, output_path):
    styles = make_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=0.35 * inch,
        leftMargin=0.35 * inch,
        topMargin=0.25 * inch,
        bottomMargin=0.25 * inch,
        title=f"{data.get('identity', {}).get('full_name', 'Resume')} - Resume",
        author=data.get("identity", {}).get("full_name", ""),
    )
    story = []

    identity = data.get("identity") or {}
    contact = identity.get("contact") or {}
    location = identity.get("location") or {}
    summary = data.get("summary") or {}

    name = identity.get("full_name") or "Your Name"
    story.append(Paragraph(clean(name), styles["name"]))

    headline = summary.get("headline")
    if headline:
        story.append(Paragraph(clean(headline), styles["headline"]))

    contact_items = []
    if contact.get("phone"):
        contact_items.append(
        make_link(contact["phone"], "tel:" + contact["phone"].replace("-", "").replace(" ", ""))
    )
    if contact.get("email"):
        contact_items.append(make_link(contact["email"], "mailto:" + contact["email"]))
    city = location.get("city")
    region = location.get("state")
    country = location.get("country")
    place = ", ".join(str(x) for x in [city, region, country] if x)
    if place:
        contact_items.append(clean(place))
    for key, label in [("linkedin", "LinkedIn"), ("github", "GitHub"), ("website", "Website")]:
        if contact.get(key):
            contact_items.append(make_link(label, contact[key]))
    if contact_items:
        story.append(Paragraph("  •  ".join(contact_items), styles["contact"]))

    if summary.get("about"):
        story.extend(section("Summary", styles))
        story.append(Paragraph(clean(summary["about"]), styles["body"]))

    if data.get("skills"):
        story.extend(section("Technical Skills", styles))
        add_skills(story, data["skills"], styles)

    if data.get("experience"):
        story.extend(section("Work Experience", styles))
        for item in data["experience"]:
            add_experience(story, item, styles)

    if data.get("projects"):
        story.extend(section("Projects", styles))
        for item in data["projects"]:
            add_project(story, item, styles)

    if data.get("education"):
        story.extend(section("Education", styles))
        add_education(story, data["education"], styles)

    if data.get("certifications") or data.get("awards") or data.get("open_source"):
        story.extend(section("Certifications & Achievements", styles))
        add_certifications(story, data, styles)

    def page_footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        # Keep the sample's clean look: no visible footer on page one.
        canvas.restoreState()

    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)


def main():
    parser = argparse.ArgumentParser(description="Convert a resume JSON file into a styled PDF.")
    parser.add_argument("json_file", help="Path to the resume JSON file")
    parser.add_argument("-o", "--output", default=None, help="Output PDF path")
    args = parser.parse_args()

    input_path = Path(args.json_file)
    output_path = Path(args.output) if args.output else input_path.with_suffix(".pdf")

    with input_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    build_resume(data, output_path)
    print(f"PDF created: {output_path.resolve()}")


if __name__ == "__main__":
    main()
