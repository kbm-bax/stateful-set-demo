#!/usr/bin/env python3.11
"""Generate Day 0 PowerPoint presentation for AI-DLC introduction."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ── Brand colors ──
DARK_BG = RGBColor(0x1B, 0x1B, 0x2F)       # Dark navy
ACCENT_BLUE = RGBColor(0x00, 0x7A, 0xCC)    # Baxter-ish blue
ACCENT_TEAL = RGBColor(0x00, 0xB4, 0xD8)    # Teal accent
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xE0, 0xE0, 0xE0)
MED_GRAY = RGBColor(0xA0, 0xA0, 0xA0)
DARK_TEXT = RGBColor(0x2D, 0x2D, 0x2D)
GREEN = RGBColor(0x2E, 0xCC, 0x71)
ORANGE = RGBColor(0xF3, 0x9C, 0x12)
RED = RGBColor(0xE7, 0x4C, 0x3C)
LIGHT_BG = RGBColor(0xF5, 0xF7, 0xFA)
SECTION_BG = RGBColor(0x0D, 0x47, 0xA1)     # Deeper blue for section dividers

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW = prs.slide_width
SH = prs.slide_height


def add_solid_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape_bg(slide, left, top, width, height, color, alpha=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    if alpha is not None:
        # Set transparency via XML manipulation
        from lxml import etree
        solidFill = shape.fill._fill
        srgb = solidFill.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr')
        if srgb is not None:
            alpha_elem = etree.SubElement(srgb, '{http://schemas.openxmlformats.org/drawingml/2006/main}alpha')
            alpha_elem.set('val', str(int(alpha * 1000)))
    return shape


def add_textbox(slide, left, top, width, height, text, font_size=18,
                color=DARK_TEXT, bold=False, alignment=PP_ALIGN.LEFT,
                font_name='Calibri'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return tf


def add_bullet_slide(slide, left, top, width, height, items, font_size=16,
                     color=DARK_TEXT, level_colors=None, bullet_char='•'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, (text, level) in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        indent = level * 0.35
        prefix = bullet_char + ' ' if level == 0 else '  ' * level + '◦ ' if level == 1 else '  ' * level + '– '
        p.text = prefix + text
        p.font.size = Pt(font_size - level * 1)
        p.font.name = 'Calibri'
        c = color
        if level_colors and level < len(level_colors):
            c = level_colors[level]
        p.font.color.rgb = c
        p.space_before = Pt(2)
        p.space_after = Pt(2)
        p.level = level
    return tf


def add_table(slide, left, top, width, rows_data, col_widths=None,
              header_color=ACCENT_BLUE, font_size=13):
    rows = len(rows_data)
    cols = len(rows_data[0])
    table_shape = slide.shapes.add_table(rows, cols, left, top, width,
                                          Inches(0.4 * rows))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for r, row in enumerate(rows_data):
        for c, cell_text in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(cell_text)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(font_size)
                paragraph.font.name = 'Calibri'
                if r == 0:
                    paragraph.font.bold = True
                    paragraph.font.color.rgb = WHITE
                else:
                    paragraph.font.color.rgb = DARK_TEXT
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_color
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r % 2 == 1 else RGBColor(0xF0, 0xF4, 0xF8)
    return table


def section_divider(title, subtitle=''):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    add_solid_bg(slide, SECTION_BG)
    # Accent bar
    add_shape_bg(slide, Inches(0.8), Inches(2.8), Inches(1.5), Inches(0.06), ACCENT_TEAL)
    add_textbox(slide, Inches(0.8), Inches(3.0), Inches(11), Inches(1.5),
                title, font_size=40, color=WHITE, bold=True)
    if subtitle:
        add_textbox(slide, Inches(0.8), Inches(4.4), Inches(11), Inches(1),
                    subtitle, font_size=20, color=LIGHT_GRAY)
    return slide


def content_slide(title, subtitle=''):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    add_solid_bg(slide, LIGHT_BG)
    # Top bar
    add_shape_bg(slide, Inches(0), Inches(0), SW, Inches(1.1), ACCENT_BLUE)
    add_textbox(slide, Inches(0.6), Inches(0.15), Inches(12), Inches(0.8),
                title, font_size=28, color=WHITE, bold=True)
    if subtitle:
        add_textbox(slide, Inches(0.6), Inches(0.7), Inches(12), Inches(0.4),
                    subtitle, font_size=14, color=RGBColor(0xBB, 0xDE, 0xFB))
    return slide


# ═══════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_solid_bg(slide, DARK_BG)
# Decorative accent bar
add_shape_bg(slide, Inches(1.2), Inches(1.8), Inches(2), Inches(0.07), ACCENT_TEAL)
add_textbox(slide, Inches(1.2), Inches(2.0), Inches(11), Inches(1.5),
            'Day 0: Introducing AI-Driven Development', font_size=44, color=WHITE, bold=True)
add_textbox(slide, Inches(1.2), Inches(3.5), Inches(11), Inches(0.8),
            'AI-DLC — AI-Driven Development Lifecycle', font_size=24, color=ACCENT_TEAL)
add_textbox(slide, Inches(1.2), Inches(4.5), Inches(11), Inches(0.6),
            'Methodology by Raja SP', font_size=18, color=MED_GRAY)
add_textbox(slide, Inches(1.2), Inches(5.5), Inches(11), Inches(0.6),
            'Baxter R&D  •  2026', font_size=16, color=MED_GRAY)

# ═══════════════════════════════════════════════════════════════
# SLIDE 2 — Purpose & Goals
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Purpose of Day 0')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), [
    ('Day 0 is the foundational onboarding day', 0),
    ('The goal is NOT to ship features', 0),
    ('Establish shared mental models across the team', 1),
    ('Align on prerogatives — quality, ownership, accountability', 1),
    ('Build confidence through hands-on practice with AI tools', 1),
    ('Understand how AI-DLC integrates with Baxter QMS', 1),
    ('Set the stage for Day 1+ real feature development', 0),
], font_size=20, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE 3 — Agenda Overview
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Agenda Overview', 'Full-day program (~7 hours with breaks)')
add_table(slide, Inches(0.6), Inches(1.4), Inches(12), [
    ['#', 'Block', 'Duration', 'Format'],
    ['1', 'AI-Assisted Development Tooling', '60 min', 'Demo + Hands-on'],
    ['2', 'Mob Programming', '45 min', 'Presentation + Live Session'],
    ['3', 'Paradigm Shifts & Prerogatives', '45 min', 'Talk + Discussion'],
    ['4', 'Skills, Agents & Open Spec', '45 min', 'Demo + Discussion'],
    ['5', 'Baxter QMS & Software Safety', '45 min', 'Presentation + Mapping'],
    ['6', 'AI-DLC Framework Walkthrough', '45 min', 'Presentation + Discussion'],
    ['7', 'Hands-on: Full AI-DLC Session', '90 min', 'Live Mob Session'],
    ['8', 'Retrospective & Next Steps', '30 min', 'Team Discussion'],
], col_widths=[0.5, 5.5, 2, 4], font_size=14)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 1
# ═══════════════════════════════════════════════════════════════
section_divider('Block 1', 'AI-Assisted Development Tools  •  60 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — VS Code as AI-Native IDE
# ═══════════════════════════════════════════════════════════════
slide = content_slide('VS Code as the AI-Native IDE', 'Block 1  •  15 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Why VS Code?', 0),
    ('Extensions ecosystem — thousands of integrations', 1),
    ('Native Copilot integration — inline, chat, agent', 1),
    ('First-class terminal, Git, debugging', 1),
    ('Key Extensions', 0),
    ('GitHub Copilot & Copilot Chat', 1),
    ('GitLens for Git history/blame', 1),
    ('Language-specific extensions', 1),
], font_size=18, color=DARK_TEXT)

add_bullet_slide(slide, Inches(6.8), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Copilot UI Surfaces', 0),
    ('Inline suggestions — Tab to accept', 1),
    ('Chat panel — free-form conversation', 1),
    ('Agent mode — autonomous multi-step', 1),
    ('Edits mode — targeted file changes', 1),
    ('Inline chat (Cmd+I) — contextual edits', 1),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — GitHub Copilot Deep Dive
# ═══════════════════════════════════════════════════════════════
slide = content_slide('GitHub Copilot / Continue', 'Block 1  •  20 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Code Completion', 0),
    ('Tab-complete, multi-line suggestions', 1),
    ('Accept, reject, or cycle alternatives', 1),
    ('Inline Chat (Cmd+I)', 0),
    ('Targeted edits: explain, fix, refactor', 1),
    ('Works on selected code', 1),
    ('Chat Panel', 0),
    ('@workspace for codebase context', 1),
    ('#file references for specific files', 1),
    ('Free-form conversation with history', 1),
], font_size=17, color=DARK_TEXT)

add_bullet_slide(slide, Inches(6.8), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Agent Mode', 0),
    ('Autonomous multi-step execution', 1),
    ('Uses tools: terminal, file edit, search', 1),
    ('Plans → executes → verifies', 1),
    ('Context Management', 0),
    ('Keep relevant files open', 1),
    ('Use #file, #selection, @workspace', 1),
    ('Write clear, specific prompts', 1),
    ('Continue (Open Source)', 0),
    ('Alternative/complement to Copilot', 1),
    ('Model flexibility (local/cloud)', 1),
], font_size=17, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Vibe Coding
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Vibe Coding — Experience It', 'Block 1  •  25 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(3), [
    ('What is Vibe Coding?', 0),
    ('Describe intent in natural language → AI generates the code', 1),
    ('When it works well', 0),
    ('Prototyping, boilerplate, CRUD, well-understood patterns', 1),
    ('When it breaks down', 0),
    ('Complex domain logic, security-critical code, novel architecture', 1),
], font_size=18, color=DARK_TEXT)

add_textbox(slide, Inches(0.6), Inches(4.6), Inches(12), Inches(0.4),
            'Hands-on Exercise: Pick a task and vibe-code it', font_size=20,
            color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(0.6), Inches(5.1), Inches(12), Inches(2), [
    ('"Create a REST endpoint that returns system uptime"', 0),
    ('"Write a function that validates an email address"', 0),
    ('"Create a React component that displays a sorted table"', 0),
    ('Debrief: What surprised you? What did AI get wrong? How did you correct it?', 0),
], font_size=16, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Prompt Engineering
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Prompt Engineering Fundamentals', 'Block 1  •  Woven through demos')

# Left column
add_textbox(slide, Inches(0.6), Inches(1.4), Inches(5.5), Inches(0.4),
            'Effective Prompting', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(0.6), Inches(1.9), Inches(5.5), Inches(5), [
    ('Be Specific', 0),
    ('✓ "Add retry with exponential backoff to the HTTP client"', 1),
    ('✗ "Make it more robust"', 1),
    ('Provide Context', 0),
    ('Include constraints, tech stack, existing patterns', 1),
    ('Iterate', 0),
    ('First output is a draft — refine through follow-ups', 1),
    ('Verify', 0),
    ('AI output needs same review rigor as human code', 1),
], font_size=17, color=DARK_TEXT)

# Right column
add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'Key Principle', font_size=22, color=ACCENT_BLUE, bold=True)
add_shape_bg(slide, Inches(6.8), Inches(2.1), Inches(5.8), Inches(2.5),
             RGBColor(0xE3, 0xF2, 0xFD))
add_textbox(slide, Inches(7.0), Inches(2.3), Inches(5.4), Inches(2),
            'The quality of AI output is directly proportional to the quality of your prompt.\n\n'
            'Think of prompting as writing a ticket for a very fast, very literal junior developer.',
            font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 2
# ═══════════════════════════════════════════════════════════════
section_divider('Block 2', 'Mob Programming  •  45 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — What is Mob Programming
# ═══════════════════════════════════════════════════════════════
slide = content_slide('What is Mob Programming?', 'Block 2  •  15 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(2), [
    ('The entire team working on the same thing, at the same time, on the same computer', 0),
    ('Knowledge sharing, real-time review, reduced rework, collective ownership', 0),
    ('In AI-DLC: AI is the Driver, Team is the Mob (Navigators)', 0),
], font_size=20, color=DARK_TEXT)

# Llewellyn Falco quote
add_shape_bg(slide, Inches(0.6), Inches(3.5), Inches(12), Inches(1.2),
             RGBColor(0xE8, 0xF5, 0xE9))
add_textbox(slide, Inches(0.8), Inches(3.6), Inches(11.5), Inches(1),
            '"For an idea to go from your head into the computer,\nit must go through someone else\'s hands"\n— Llewellyn Falco',
            font_size=20, color=RGBColor(0x2E, 0x7D, 0x32), bold=False)

add_bullet_slide(slide, Inches(0.6), Inches(5.0), Inches(12), Inches(2), [
    ('Key Principles', 0),
    ('Kindness, consideration, and respect', 1),
    ('Yes-and thinking — build on ideas, don\'t shoot them down', 1),
    ('Bias toward action — try it and learn, don\'t debate endlessly', 1),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Mob Roles
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Mob Programming Roles', 'Block 2  •  10 min')
add_table(slide, Inches(0.6), Inches(1.5), Inches(12), [
    ['Role', 'Responsibility', 'In AI-DLC Context'],
    ['Driver', 'Types code, follows instructions from Navigator',
     'AI (Copilot) — generates code, runs commands'],
    ['Navigator', 'Directs the Driver with intent and strategy',
     'Lead developer — guides the AI with prompts and decisions'],
    ['Mob', 'Observes, asks questions, catches issues, suggests alternatives',
     'Rest of the team — reviews AI output, raises concerns, approves gates'],
], col_widths=[2, 5, 5], font_size=14)

add_bullet_slide(slide, Inches(0.6), Inches(4.2), Inches(12), Inches(2.5), [
    ('Traditional Mob: Navigator rotates every 10-15 minutes', 0),
    ('AI-DLC Mob: Navigator rotates, but Driver is always AI', 0),
    ('Any team member can challenge AI output at any time', 0),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Mob Exercise
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Try Out a Mob Session', 'Block 2  •  15 min  •  Hands-on')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), [
    ('Exercise Setup', 0),
    ('Assign Navigator (rotates every 5 min), rest are Mob', 1),
    ('Navigator directs the AI via Copilot Chat', 1),
    ('Mob watches, challenges, and approves', 1),
    ('Example Task', 0),
    ('"Build a function that takes a list of RabbitMQ queue names and returns the ones exceeding a depth threshold"', 1),
    ('Debrief Questions', 0),
    ('How did it feel navigating an AI?', 1),
    ('What was hard? What was surprisingly easy?', 1),
    ('What would you do differently?', 1),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 3
# ═══════════════════════════════════════════════════════════════
section_divider('Block 3', 'Paradigm Shifts & Prerogatives  •  45 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — The Fundamental Shift
# ═══════════════════════════════════════════════════════════════
slide = content_slide('The Fundamental Shift', 'Block 3  •  10 min')

# Key message box
add_shape_bg(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(1.8),
             RGBColor(0xFF, 0xF3, 0xE0))
add_textbox(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(1.5),
            'Code generation is no longer the long pole in the tent.\n\n'
            'The new bottlenecks are: understanding the problem, designing the right solution,\n'
            'verifying correctness, and maintaining quality.',
            font_size=22, color=RGBColor(0xE6, 0x5C, 0x00), bold=True)

add_bullet_slide(slide, Inches(0.6), Inches(3.6), Inches(12), Inches(3.5), [
    ('The value shifts from "writing code" to "making decisions"', 0),
    ('What to build and why', 1),
    ('How it fits the system', 1),
    ('What trade-offs to accept', 1),
    ('AI accelerates execution, but judgment remains human', 0),
    ('Writing code was the bottleneck — now it can be generated in seconds', 0),
    ('The engineer\'s role evolves: from typist to decision-maker', 0),
], font_size=19, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Primary Prerogative 1: Quality
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Primary Prerogative 1: Highest Quality', 'Block 3  •  Across ALL phases of SDLC')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), [
    ('User Needs — Are we solving the right problem?', 0),
    ('AI can explore edge cases and personas, humans validate problem-market fit', 1),
    ('System Requirements — AI can draft, humans ensure completeness and correctness', 0),
    ('Systems Thinking & Design — AI proposes architectures, humans evaluate systemic impact', 0),
    ('Failure modes, scalability, maintainability', 1),
    ('Architecture & Design — Review for SOLID, separation of concerns, existing patterns', 0),
    ('Code Artifacts — AI code must pass same review bar as human code', 0),
    ('Tests, static analysis, security scanning', 1),
    ('Testing & Verification — AI generates tests, humans verify tests test the right things', 0),
    ('Validation — Does the delivered system actually solve the user\'s problem?', 0),
], font_size=17, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Primary Prerogative 2: Ownership
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Primary Prerogative 2: Team Owns Everything', 'Block 3  •  Non-negotiable')

add_shape_bg(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(1.5),
             RGBColor(0xFC, 0xE4, 0xEC))
add_textbox(slide, Inches(0.8), Inches(1.5), Inches(11.5), Inches(1.3),
            'AI is NEVER responsible for decisions. Period.\n\n'
            'Every AI action must be: studied, understood, reviewed, vetted, verified,\n'
            'and approved by the Development Team.',
            font_size=20, color=RED, bold=True)

add_bullet_slide(slide, Inches(0.6), Inches(3.2), Inches(12), Inches(4), [
    ('If an AI-generated artifact causes a defect, the team that approved it owns the defect', 0),
    ('No unsolicited AI actions', 0),
    ('AI must not auto-commit, auto-deploy, auto-merge, or auto-modify without approval', 1),
    ('Gate-based approval (AI-DLC) enforces this structurally', 1),
    ('Traceability', 0),
    ('Every AI-generated artifact traceable to a human-approved decision', 1),
    ('There can\'t be unsolicited actions done by AI', 0),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Secondary Prerogatives
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Secondary Prerogatives', 'Block 3  •  Learning & Explainability')

add_textbox(slide, Inches(0.6), Inches(1.4), Inches(5.5), Inches(0.4),
            'Learning & Skills Development', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(0.6), Inches(1.9), Inches(5.8), Inches(2.5), [
    ('When AI performs design, use it as a learning opportunity', 0),
    ('Ask: "Why this pattern? What alternatives? What trade-offs?"', 1),
    ('Junior engineers see expert-level thinking in real-time', 1),
    ('Team should evaluate & challenge AI, not rubber-stamp', 0),
], font_size=17, color=DARK_TEXT)

add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'AI Artifacts Must Be:', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(6.8), Inches(1.9), Inches(5.8), Inches(2.5), [
    ('Reasonable — Does it make sense? Would a competent engineer agree?', 0),
    ('Explainable — Can you articulate WHY each artifact exists?', 0),
    ('Accountable — Clear human owner, traceable decisions', 0),
], font_size=17, color=DARK_TEXT)

# Tertiary
add_textbox(slide, Inches(0.6), Inches(4.8), Inches(12), Inches(0.4),
            'Tertiary Benefits: Productivity', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(0.6), Inches(5.3), Inches(12), Inches(2), [
    ('Productivity is a consequence, not a goal — focus on quality → reduced rework → faster delivery', 0),
    ('Track: defect escape rate, rework cycles, time-to-first-correct-implementation', 0),
], font_size=17, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Common Concerns
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Addressing Common Concerns', 'Block 3  •  Open Discussion')

concerns = [
    ['"Will AI replace my job?"', 'No. AI shifts your role from typist to decision-maker.\n'
     'More valuable, not less.'],
    ['"Can I trust AI output?"', 'No more than an untested PR from a new hire.\n'
     'Same review rigor applies.'],
    ['"What about IP / confidentiality?"', 'Address data handling policies for\nthe specific tools being used.'],
]
for i, (q, a) in enumerate(concerns):
    y = 1.4 + i * 1.8
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(5.5), Inches(1.5),
                 RGBColor(0xE3, 0xF2, 0xFD))
    add_textbox(slide, Inches(0.8), Inches(y + 0.1), Inches(5.2), Inches(0.5),
                q, font_size=20, color=ACCENT_BLUE, bold=True)
    add_shape_bg(slide, Inches(6.5), Inches(y), Inches(6.2), Inches(1.5),
                 RGBColor(0xE8, 0xF5, 0xE9))
    add_textbox(slide, Inches(6.7), Inches(y + 0.15), Inches(5.8), Inches(1.2),
                a, font_size=18, color=RGBColor(0x2E, 0x7D, 0x32))

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 4
# ═══════════════════════════════════════════════════════════════
section_divider('Block 4', 'Skills, Agents & Open Spec  •  45 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — What Are Skills?
# ═══════════════════════════════════════════════════════════════
slide = content_slide('What Are Skills?', 'Block 4  •  15 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Reusable packages of domain knowledge for AI', 0),
    ('Markdown files (SKILL.md) with YAML frontmatter', 1),
    ('Copilot discovers and invokes them automatically', 1),
    ('Think: "playbooks" or "SOPs" for the AI', 1),
    ('Why Skills Matter', 0),
    ('Without them, you re-explain context every conversation', 1),
    ('Encode: methodology, patterns, standards, procedures', 1),
    ('Repeatable, consistent across team members', 1),
    ('Teams Can Create Their Own', 0),
    ('Identify repetitive workflows', 1),
    ('Encode as Skills, share via the repo', 1),
], font_size=17, color=DARK_TEXT)

# Right column: anatomy
add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'Anatomy of a Skill', font_size=22, color=ACCENT_BLUE, bold=True)
add_shape_bg(slide, Inches(6.8), Inches(1.9), Inches(5.8), Inches(4),
             RGBColor(0x26, 0x32, 0x38))
add_textbox(slide, Inches(7.0), Inches(2.0), Inches(5.4), Inches(3.8),
            '.github/skills/<skill-name>/\n'
            '├── SKILL.md\n'
            '│   (YAML frontmatter + instructions)\n'
            '├── copilot-instructions.md\n'
            '│   (Always-on behavioral rules)\n'
            '└── references/\n'
            '    (Supporting documents)\n\n'
            'YAML frontmatter:\n'
            '  name, description, argument-hint\n\n'
            'Body:\n'
            '  Step-by-step instructions for AI',
            font_size=15, color=GREEN, font_name='Consolas')

# ═══════════════════════════════════════════════════════════════
# SLIDE — What Are Agents?
# ═══════════════════════════════════════════════════════════════
slide = content_slide('What Are Agents?', 'Block 4  •  15 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Specialized AI personas with defined tools & scope', 0),
    ('Beyond skills: can use tools autonomously', 1),
    ('Think: "specialized team members" with constrained authority', 1),
    ('Types of Agents', 0),
    ('Built-in: @workspace, @terminal, @vscode', 1),
    ('Custom: defined in AGENTS.md', 1),
    ('Agent Mode: autonomous plan-execute-verify', 1),
    ('How Agents Relate to AI-DLC', 0),
    ('AI in Agent Mode = the Driver', 1),
    ('Team constrains via: skill instructions, gates, copilot-instructions', 1),
    ('Can be scoped: "only modify files under src/"', 1),
], font_size=17, color=DARK_TEXT)

# Right: AGENTS.md example
add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'AGENTS.md Example', font_size=22, color=ACCENT_BLUE, bold=True)
add_shape_bg(slide, Inches(6.8), Inches(1.9), Inches(5.8), Inches(4),
             RGBColor(0x26, 0x32, 0x38))
add_textbox(slide, Inches(7.0), Inches(2.0), Inches(5.4), Inches(3.8),
            '---\n'
            'name: deployment-agent\n'
            'description: K8s deployment\n'
            'tools:\n'
            '  - run_in_terminal\n'
            '  - read_file\n'
            '  - replace_string_in_file\n'
            'instructions: |\n'
            '  You are a deployment specialist.\n'
            '  Only modify files under k8s/\n'
            '  and helm/.\n'
            '  Always run --dry-run first.\n'
            '  Never delete namespaces without\n'
            '  explicit approval.\n'
            '---',
            font_size=15, color=GREEN, font_name='Consolas')

# ═══════════════════════════════════════════════════════════════
# SLIDE — Open Spec
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Open Spec', 'Block 4  •  15 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('What Is Open Spec?', 0),
    ('Open standard for machine-readable software specifications', 1),
    ('Readable by both humans and AI', 1),
    ('Living documents that evolve with the codebase', 1),
    ('Why It Matters for AI-DLC', 0),
    ('Standard format for AI-DLC artifacts', 1),
    ('AI can parse specs consistently', 1),
    ('Enables spec-to-code traceability', 1),
    ('Detects spec drift (implementation ≠ spec)', 1),
], font_size=18, color=DARK_TEXT)

add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'Leverage in AI-DLC', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(6.8), Inches(1.9), Inches(5.8), Inches(5), [
    ('Inception Phase', 0),
    ('User stories in Open Spec format', 1),
    ('Machine-parseable acceptance criteria', 1),
    ('Construction Phase', 0),
    ('AI reads spec to understand what to build', 1),
    ('Traceability from spec → code', 1),
    ('Verification', 0),
    ('Automated checks: all spec items have tests', 1),
    ('Living Documentation', 0),
    ('Spec updates as implementation evolves', 1),
], font_size=17, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 5
# ═══════════════════════════════════════════════════════════════
section_divider('Block 5', 'Baxter QMS & Software Safety  •  45 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — QMS Overview
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Baxter Quality Management System', 'Block 5  •  10 min')

add_textbox(slide, Inches(0.6), Inches(1.4), Inches(5.5), Inches(0.4),
            'GQP-09-05: Software Development', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(0.6), Inches(1.9), Inches(5.8), Inches(2.5), [
    ('Defines lifecycle: Requirements → Design → Implementation → Testing → Release', 0),
    ('Maps to AI-DLC stages:', 0),
    ('Inception ≈ Requirements + Design', 1),
    ('Construction ≈ Implementation + Testing', 1),
    ('Operations ≈ Release', 1),
], font_size=16, color=DARK_TEXT)

add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'GQP-09-55: Software Validation', font_size=22, color=ACCENT_BLUE, bold=True)
add_bullet_slide(slide, Inches(6.8), Inches(1.9), Inches(5.8), Inches(2.5), [
    ('Defines validation activities & documentation requirements', 0),
    ('Evidence and traceability standards', 0),
    ('AI-generated artifacts must meet same standards as human-generated', 0),
], font_size=16, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Software Safety Classification
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Software Safety Classification', 'Block 5  •  IEC 62304  •  15 min')

add_table(slide, Inches(0.6), Inches(1.5), Inches(12), [
    ['Class', 'Risk Level', 'Implication'],
    ['Class A', 'No injury or damage to health possible',
     'Minimal documentation, standard testing'],
    ['Class B', 'Non-serious injury possible',
     'Moderate documentation, structured testing, traceability'],
    ['Class C', 'Death or serious injury possible',
     'Full documentation, rigorous testing, formal verification'],
], col_widths=[2, 4.5, 5.5], font_size=14)

add_bullet_slide(slide, Inches(0.6), Inches(3.8), Inches(12), Inches(3.5), [
    ('Key Questions for IQE/CQI', 0),
    ('What is the Software Safety Classification?', 1),
    ('What does it mean for our documentation depth?', 1),
    ('What testing rigor is required?', 1),
    ('What review and approval workflows apply?', 1),
    ('What change control processes are needed?', 1),
    ('Higher classification → more rigorous documentation, review, and testing', 0),
], font_size=18, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — QMS-to-AI-DLC Mapping
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Mapping AI-DLC Gates to QMS', 'Block 5  •  10 min')
add_table(slide, Inches(0.3), Inches(1.4), Inches(12.5), [
    ['AI-DLC Gate', 'QMS Mapping', 'Evidence Generated'],
    ['Intent approval', 'Requirements Review', 'Approved intent document'],
    ['User Stories approval', 'Requirements Spec Review', 'Stories with acceptance criteria'],
    ['Tech Decisions approval', 'Architecture/Design Review', 'Tech decisions table, ADRs'],
    ['Risk Register ack.', 'Risk Analysis', 'Risk register with mitigations'],
    ['Bolt approval (code)', 'Code Review', 'Diff summary, test results'],
    ['Unit Verification gate', 'Integration Testing', 'Build + test pass evidence'],
    ['Deploy verification', 'System Testing / Validation', 'Health check, E2E results'],
    ['Operations sign-off', 'Release Review', 'Documentation, observability'],
], col_widths=[3.5, 4, 5], font_size=13)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 6
# ═══════════════════════════════════════════════════════════════
section_divider('Block 6', 'AI-DLC Framework Walkthrough  •  45 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — AI-DLC Stages
# ═══════════════════════════════════════════════════════════════
slide = content_slide('AI-DLC: The Three Stages', 'Block 6  •  15 min')

# Stage boxes
stages = [
    ('Stage 1: INCEPTION', 'Mob Elaboration', 'Intent → Stories → NFRs → Risks → Units → Bolts',
     RGBColor(0xE3, 0xF2, 0xFD), ACCENT_BLUE),
    ('Stage 2–N: CONSTRUCTION', 'Per Unit, Bolt-by-Bolt',
     'Domain Design → Logical Design → Code Gen → Tests → Verify',
     RGBColor(0xE8, 0xF5, 0xE9), GREEN),
    ('Stage N+1: OPERATIONS', 'Deploy + Observe',
     'Deploy → Verify → Observe → Document',
     RGBColor(0xFF, 0xF3, 0xE0), ORANGE),
]
for i, (title, sub, desc, bg_color, accent) in enumerate(stages):
    y = 1.5 + i * 1.9
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(12), Inches(1.6), bg_color)
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(0.12), Inches(1.6), accent)
    add_textbox(slide, Inches(1.0), Inches(y + 0.1), Inches(5), Inches(0.5),
                title, font_size=22, color=accent, bold=True)
    add_textbox(slide, Inches(1.0), Inches(y + 0.6), Inches(5), Inches(0.4),
                sub, font_size=16, color=MED_GRAY)
    add_textbox(slide, Inches(6.5), Inches(y + 0.3), Inches(6), Inches(0.8),
                desc, font_size=17, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Gate-Based Approval
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Gate-Based Approval Model', 'Block 6  •  Human-in-the-Loop')

add_textbox(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(0.5),
            'Every GATE follows this pattern:', font_size=22, color=ACCENT_BLUE, bold=True)

steps = [
    ('1. AI PRESENTS', 'Clear summary of what was done and artifacts produced'),
    ('2. AI ASKS', '"Do you approve? Any changes needed?"'),
    ('3. HUMAN RESPONDS', 'Approve ✅  •  Revise 🔄  •  Reject ❌  •  Explain ❓'),
]
for i, (step, desc) in enumerate(steps):
    y = 2.2 + i * 1.3
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(3.5), Inches(1),
                 ACCENT_BLUE)
    add_textbox(slide, Inches(0.8), Inches(y + 0.2), Inches(3.2), Inches(0.6),
                step, font_size=20, color=WHITE, bold=True)
    add_shape_bg(slide, Inches(4.3), Inches(y), Inches(8.4), Inches(1),
                 RGBColor(0xE3, 0xF2, 0xFD))
    add_textbox(slide, Inches(4.5), Inches(y + 0.2), Inches(8), Inches(0.6),
                desc, font_size=18, color=DARK_TEXT)

add_textbox(slide, Inches(0.6), Inches(6.0), Inches(12), Inches(0.5),
            'Never skip gates  •  Never batch bolts  •  Never assume environment details',
            font_size=16, color=RED, bold=True)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Roles Mapping
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Roles & Responsibilities', 'Block 6  •  10 min')
add_table(slide, Inches(0.3), Inches(1.4), Inches(12.5), [
    ['Role', 'Traditional Agile', 'Mob Programming', 'AI-DLC'],
    ['Product Owner', 'Defines stories', 'Provides business context', 'Provides intent, approves stories'],
    ['Scrum Master', 'Facilitates process', 'Facilitates Mob session', 'Ensures gates followed, manages cadence'],
    ['Developer', 'Writes code', 'Driver or Navigator', 'Navigator (AI is Driver)'],
    ['QA', 'Tests after dev', 'Part of the Mob', 'Part of Mob — verifies at every gate'],
    ['Architect', 'Designs upfront', 'Part of the Mob', 'Part of Mob — reviews AI designs'],
    ['DevOps', 'Deploys after dev', 'May join for deploy', 'Part of Mob for Deployment Unit'],
], col_widths=[2, 3, 3.2, 4.3], font_size=13)

# ═══════════════════════════════════════════════════════════════
# SLIDE — AI-DLC vs Other Methodologies
# ═══════════════════════════════════════════════════════════════
slide = content_slide('AI-DLC vs Existing Practices', 'Block 6  •  10 min')
comparisons = [
    ('vs. Scrum', 'Inception ≈ Sprint Planning + Refinement\nConstruction ≈ Sprint execution\nOperations ≈ Release'),
    ('vs. SAFe', 'AI-DLC units map to features/capabilities\nCan be nested within PI planning'),
    ('vs. Waterfall', 'Iterative by design — each bolt is a mini plan-build-verify\nwith rapid feedback loops'),
    ('vs. Vibe Coding', 'Adds structure, quality gates, and human accountability\naround AI code generation'),
]
for i, (label, desc) in enumerate(comparisons):
    y = 1.5 + i * 1.4
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(2.8), Inches(1.1),
                 ACCENT_BLUE)
    add_textbox(slide, Inches(0.8), Inches(y + 0.2), Inches(2.5), Inches(0.7),
                label, font_size=20, color=WHITE, bold=True)
    add_textbox(slide, Inches(3.8), Inches(y + 0.05), Inches(9), Inches(1),
                desc, font_size=16, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 7
# ═══════════════════════════════════════════════════════════════
section_divider('Block 7', 'Hands-on: Full AI-DLC Session  •  90 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — Hands-on Setup
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Hands-on Session Setup', 'Block 7  •  10 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(5.8), Inches(5.5), [
    ('Setup', 0),
    ('Everyone has VS Code + Copilot', 1),
    ('Clone the demo repository', 1),
    ('Assign initial roles: Navigator, Mob', 1),
    ('Choose a sample feature', 1),
], font_size=18, color=DARK_TEXT)

# Feature options
add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'Sample Feature Options', font_size=22, color=ACCENT_BLUE, bold=True)

options = [
    ('Option A', 'Health check summary endpoint', 'Simple, good for full flow practice'),
    ('Option B', 'Queue depth alerting with thresholds', 'Moderate, practices unit decomposition'),
    ('Option C', 'Real feature from team backlog', 'Max relevance, scope to 90 min'),
]
for i, (opt, feat, note) in enumerate(options):
    y = 2.0 + i * 1.5
    add_shape_bg(slide, Inches(6.8), Inches(y), Inches(5.8), Inches(1.2),
                 RGBColor(0xE3, 0xF2, 0xFD))
    add_textbox(slide, Inches(7.0), Inches(y + 0.05), Inches(5.4), Inches(0.4),
                f'{opt}: {feat}', font_size=17, color=ACCENT_BLUE, bold=True)
    add_textbox(slide, Inches(7.0), Inches(y + 0.55), Inches(5.4), Inches(0.5),
                note, font_size=14, color=MED_GRAY)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Hands-on Flow
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Hands-on: AI-DLC in Action', 'Block 7  •  70 min')

# Inception column
add_textbox(slide, Inches(0.6), Inches(1.4), Inches(5.5), Inches(0.4),
            'Inception (30 min)', font_size=22, color=ACCENT_BLUE, bold=True)
steps_inception = [
    ('Navigator describes intent to AI', '5 min'),
    ('AI generates user stories → Mob reviews', '10 min'),
    ('AI proposes tech decisions → Mob reviews', '5 min'),
    ('AI identifies risks → Mob acknowledges', '5 min'),
    ('AI decomposes into units & bolts → Mob approves', '5 min'),
]
for i, (step, time) in enumerate(steps_inception):
    y = 1.9 + i * 0.7
    add_textbox(slide, Inches(0.8), Inches(y), Inches(4.5), Inches(0.5),
                f'{i+1}. {step}', font_size=15, color=DARK_TEXT)
    add_textbox(slide, Inches(5.3), Inches(y), Inches(1), Inches(0.5),
                time, font_size=14, color=MED_GRAY, alignment=PP_ALIGN.RIGHT)

# Construction column
add_textbox(slide, Inches(6.8), Inches(1.4), Inches(5.5), Inches(0.4),
            'Construction — 1 Bolt (30 min)', font_size=22, color=GREEN, bold=True)
steps_construct = [
    ('AI presents bolt scope', '2 min'),
    ('AI generates code', '5 min'),
    ('AI runs build and tests', '5 min'),
    ('Mob reviews diff and test results', '10 min'),
    ('Mob approves or requests changes', '5 min'),
    ('Mark bolt complete', '3 min'),
]
for i, (step, time) in enumerate(steps_construct):
    y = 1.9 + i * 0.7
    add_textbox(slide, Inches(7.0), Inches(y), Inches(4.5), Inches(0.5),
                f'{i+1}. {step}', font_size=15, color=DARK_TEXT)
    add_textbox(slide, Inches(11.8), Inches(y), Inches(1), Inches(0.5),
                time, font_size=14, color=MED_GRAY, alignment=PP_ALIGN.RIGHT)

# Reflection
add_shape_bg(slide, Inches(0.6), Inches(6.0), Inches(12), Inches(1),
             RGBColor(0xFF, 0xF3, 0xE0))
add_textbox(slide, Inches(0.8), Inches(6.1), Inches(11.5), Inches(0.8),
            'Reflection (10 min, interspersed): Pause at each gate — '
            '"What did AI get right? What did it miss?" — Rotate Navigator at least once',
            font_size=16, color=ORANGE)

# ═══════════════════════════════════════════════════════════════
# SECTION DIVIDER — Block 8
# ═══════════════════════════════════════════════════════════════
section_divider('Block 8', 'Retrospective & Next Steps  •  30 min')

# ═══════════════════════════════════════════════════════════════
# SLIDE — Retrospective
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Retrospective', 'Block 8  •  20 min')

questions = [
    ('What went well today?', RGBColor(0xE8, 0xF5, 0xE9), GREEN),
    ('What was confusing or\nneeds more practice?', RGBColor(0xFF, 0xF3, 0xE0), ORANGE),
    ('What concerns do you have\nabout adopting AI-DLC?', RGBColor(0xFC, 0xE4, 0xEC), RED),
    ('What would you change\nabout the process?', RGBColor(0xE3, 0xF2, 0xFD), ACCENT_BLUE),
]
for i, (q, bg, accent) in enumerate(questions):
    x = 0.6 + i * 3.15
    add_shape_bg(slide, Inches(x), Inches(1.5), Inches(2.9), Inches(3), bg)
    add_shape_bg(slide, Inches(x), Inches(1.5), Inches(2.9), Inches(0.08), accent)
    add_textbox(slide, Inches(x + 0.2), Inches(1.8), Inches(2.5), Inches(2.5),
                q, font_size=18, color=accent, bold=True,
                alignment=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Next Steps
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Next Steps', 'Block 8  •  10 min')
add_bullet_slide(slide, Inches(0.6), Inches(1.4), Inches(12), Inches(5.5), [
    ('Day 1+: Start applying AI-DLC to a real feature from the backlog', 0),
    ('Skill Creation: Identify team-specific workflows to encode as Skills', 0),
    ('QMS Integration: Begin mapping existing QMS templates to AI-DLC artifacts', 0),
    ('Metrics Baseline: Establish current metrics for later comparison', 0),
    ('Cycle time, defect rate, rework %', 1),
    ('Feedback Loop: Weekly retro on AI-DLC adoption', 0),
    ('What\'s working, what needs adjustment', 1),
], font_size=20, color=DARK_TEXT)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Key Messages
# ═══════════════════════════════════════════════════════════════
slide = content_slide('Key Messages to Remember')

messages = [
    ('Quality first, speed follows.', 'We build better. Speed is a side effect.'),
    ('You own everything AI produces.', 'If you approve it, it\'s yours. Review with PR rigor.'),
    ('AI is a power tool, not autopilot.', 'A power drill doesn\'t replace the carpenter.'),
    ('It\'s okay to be skeptical.', 'Healthy skepticism is a feature, not a bug.'),
    ('Learning is a first-class outcome.', 'When AI proposes unfamiliar patterns, pause and learn.'),
]
for i, (msg, sub) in enumerate(messages):
    y = 1.4 + i * 1.15
    add_shape_bg(slide, Inches(0.6), Inches(y), Inches(0.08), Inches(0.9), ACCENT_TEAL)
    add_textbox(slide, Inches(0.9), Inches(y + 0.05), Inches(5), Inches(0.5),
                f'{i+1}. {msg}', font_size=20, color=DARK_TEXT, bold=True)
    add_textbox(slide, Inches(0.9), Inches(y + 0.5), Inches(11.5), Inches(0.4),
                sub, font_size=16, color=MED_GRAY)

# ═══════════════════════════════════════════════════════════════
# SLIDE — Thank You
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_solid_bg(slide, DARK_BG)
add_shape_bg(slide, Inches(1.2), Inches(2.5), Inches(2), Inches(0.07), ACCENT_TEAL)
add_textbox(slide, Inches(1.2), Inches(2.7), Inches(11), Inches(1.2),
            'Thank You', font_size=48, color=WHITE, bold=True)
add_textbox(slide, Inches(1.2), Inches(3.9), Inches(11), Inches(0.8),
            'Let\'s build better, together.', font_size=24, color=ACCENT_TEAL)
add_textbox(slide, Inches(1.2), Inches(5.2), Inches(11), Inches(0.6),
            'AI-DLC — AI-Driven Development Lifecycle  •  Methodology by Raja SP',
            font_size=16, color=MED_GRAY)

# ── Save ──
output_path = '/home/baa/stateful-set-demo/aidlc-docs/Day0_AI-DLC_Introduction.pptx'
prs.save(output_path)
print(f'Presentation saved to: {output_path}')
print(f'Total slides: {len(prs.slides)}')
