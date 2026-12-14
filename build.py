#!/usr/bin/env python3
"""Build the Calm Reading color themes for VS Code.

All colors live in the PALETTES table below. Running this script:

  1. checks that every syntax color reaches WCAG AA contrast (4.5:1) on the
     editor background, nudging it darker/lighter until it does;
  2. writes one theme file per palette into themes/;
  3. updates the "themes" list in package.json;
  4. with --previews, renders the screenshots in images/ using headless
     Chrome (google-chrome or chromium must be on PATH) and Pillow.

Usage:
    python3 build.py              # themes only
    python3 build.py --previews   # themes + screenshots
"""
import colorsys
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent
AA = 4.5


# --------------------------------------------------------------------------
# Color helpers
# --------------------------------------------------------------------------

def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def rgb(hex_color):
    h = hex_color.lstrip("#")[:6]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(hex_color):
    def channel(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    a, b = luminance(fg), luminance(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def ensure_contrast(fg, bg, target=AA):
    """Move fg's lightness away from bg until the contrast reaches target."""
    r, g, b = rgb(fg)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    step = 0.01 if luminance(bg) < 0.18 else -0.01
    color = fg
    while contrast(color, bg) < target and 0 <= l <= 1:
        l += step
        r, g, b = colorsys.hls_to_rgb(h, min(max(l, 0), 1), s)
        color = "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))
    return color


# --------------------------------------------------------------------------
# Palettes
#   bg       editor background        side     side bar, panels, title bar
#   surface  inputs, menus, hovers    raised   pressed / secondary buttons
#   border   all borders              text     main text
#   muted    secondary text           faint    line numbers, inactive tabs
#   accent   links, cursor, focus     heading  markdown headings / bold
#   mark     search matches           code     code blocks, peek view
#   syntax colors: keyword, string, number, function, type, comment
# --------------------------------------------------------------------------

PALETTES = [
    dict(name="Night Focus", slug="night-focus", type="dark",
         summary="Cool charcoal with a mint accent and soft gold highlights. For long focused sessions at night.",
         bg="#1b1e22", side="#15171a", surface="#262b31", raised="#2b3138", border="#323840",
         text="#dde3e6", muted=hsl(204.7, 10.6, 68.4), faint=hsl(205.3, 8.0, 53.5),
         accent="#7cc4a8", heading="#8fcfb5", mark="#e8c46e", code="#212a2c",
         keyword="#7cc4a8", string="#e8c46e", number="#e0a07a", function="#8fb8de", typ="#c3a6e0", comment="#8a959d"),
    dict(name="Warm Slate", slug="warm-slate", type="dark",
         summary="Warm brown-grey with an amber accent. A low-glare dark theme without cold blues.",
         bg="#1f1d1b", side="#181715", surface="#2a2724", raised="#2f2c29", border="#3a3631",
         text="#e4ddd2", muted=hsl(34.3, 12.3, 66.5), faint=hsl(33.3, 7.1, 50.6),
         accent="#d2a463", heading="#f0e9de", mark="#d2a463", code="#282522",
         keyword="#d2a463", string="#a8c48a", number="#e0957a", function="#8fb3c9", typ="#c9a0c0", comment="#948b7e"),
    dict(name="Sand Focus", slug="sand-focus", type="light",
         summary="Sand beige with a deep teal-green accent. Warm, matte and easy on the eyes in daylight.",
         bg="#e4dacb", side="#d9cfbe", surface="#ece4d7", raised="#cdc2ae", border="#c6baa5",
         text="#2b261f", muted=hsl(36.0, 14.1, 27.8), faint=hsl(35.5, 13.1, 32.9),
         accent="#2f5d50", heading="#2f5d50", mark="#c48c32", code="#d9d0bf",
         keyword="#2f5d50", string="#8a5a1a", number="#9a4a2e", function="#3d5a80", typ="#6b4a7a", comment="#6e6455"),
    dict(name="Soft Parchment", slug="soft-parchment", type="light",
         summary="Aged-paper tones with a bronze accent. Like reading a printed book.",
         bg="#e7decd", side="#ddd3c0", surface="#eee6d7", raised="#d2c7b2", border="#c9bda6",
         text="#2e2820", muted=hsl(33.0, 13.5, 29.0), faint=hsl(33.9, 13.3, 33.9),
         accent="#7a5a1f", heading="#1f1a14", mark="#b8862e", code="#ddd4c2",
         keyword="#7a5a1f", string="#4f6b2a", number="#9a4a2e", function="#3d5a80", typ="#7a3f5a", comment="#71675a"),
    dict(name="Sunset", slug="sunset", type="light",
         summary="Peach and apricot with a plum accent. A warm evening light theme.",
         bg="#ead8c6", side="#e0cdb9", surface="#f0e2d4", raised="#d5c0aa", border="#cfb9a3",
         text="#35271e", muted=hsl(24.7, 22.7, 29.4), faint=hsl(25.0, 20.5, 34.5),
         accent="#84485a", heading="#2a1d15", mark="#c0806a", code="#dfcdb9",
         keyword="#84485a", string="#6e5a18", number="#a0522d", function="#3f5f7a", typ="#5f4a80", comment="#7a6656"),
    dict(name="Sage", slug="sage", type="light",
         summary="Pale sage green with a forest accent. Calm and fresh, never glaring.",
         bg="#eef2ec", side="#e3e9e0", surface="#f6f9f4", raised="#d9e2d5", border="#c9d4c5",
         text="#1f2a24", muted=hsl(145.7, 8.3, 32.9), faint=hsl(144.0, 7.6, 38.6),
         accent="#2e6b4f", heading="#2e6b4f", mark="#e2b248", code="#e2eadf",
         keyword="#2e6b4f", string="#8a6418", number="#a04a3a", function="#2f5f8a", typ="#6a4a8a", comment="#66756c"),
    dict(name="Paper", slug="paper", type="light",
         summary="Warm off-white paper with a teal accent. The brightest of the warm themes.",
         bg="#f6f2ea", side="#ece6da", surface="#fbf8f2", raised="#e6dfd1", border="#d6ccbb",
         text="#2a2622", muted=hsl(33.7, 9.5, 32.9), faint=hsl(33.3, 8.9, 39.6),
         accent="#1f6f78", heading="#1d1a17", mark="#d9a441", code="#ede6d8",
         keyword="#1f6f78", string="#8a5a1a", number="#a0453a", function="#3f4fa0", typ="#7a3f6a", comment="#6f675c"),
    dict(name="Sky", slug="sky", type="light",
         summary="Cool near-white with a clear blue accent. Clean and crisp for bright rooms.",
         bg="#f7f9fc", side="#edf1f7", surface="#ffffff", raised="#e4eaf3", border="#d3dbe6",
         text="#18212d", muted=hsl(214.3, 15.9, 34.5), faint=hsl(214.3, 13.5, 40.8),
         accent="#2f5fd0", heading="#0f1620", mark="#f0c14b", code="#edf1f7",
         keyword="#2f5fd0", string="#2e7d4f", number="#b0503a", function="#7a3fb0", typ="#0f7a8a", comment="#6a7686"),
]

SYNTAX = ("keyword", "string", "number", "function", "typ", "comment", "text", "muted")


def finalize(p):
    """Add derived colors and enforce AA contrast on syntax colors."""
    p = dict(p)
    dark = p["type"] == "dark"
    for key in SYNTAX:
        p[key] = ensure_contrast(p[key], p["bg"])
    p["on_accent"] = "#15171a" if dark else "#ffffff"
    p["added"] = "#6fae7f" if dark else "#3f7a4f"
    p["changed"] = "#8fb8de" if dark else "#3f5f8a"
    p["removed"] = "#d97a7a" if dark else "#a04040"
    p["error"] = "#e07a7a" if dark else "#a33b3b"
    p["warning"] = "#e0b86e" if dark else "#8a5a10"
    p["info"] = "#8fb8de" if dark else "#3f6fa0"
    p["shadow"] = "#00000040" if dark else "#00000018"
    return p


# --------------------------------------------------------------------------
# Theme file
# --------------------------------------------------------------------------

def workbench(p):
    a = p["accent"]
    return {
        "focusBorder": a + "aa",
        "foreground": p["text"],
        "descriptionForeground": p["muted"],
        "disabledForeground": p["faint"],
        "errorForeground": p["error"],
        "icon.foreground": p["muted"],
        "widget.border": p["border"],
        "widget.shadow": p["shadow"],
        "selection.background": a + "55",
        "textLink.foreground": a,
        "textLink.activeForeground": p["heading"],
        "textPreformat.foreground": p["text"],
        "textPreformat.background": p["code"],
        "textBlockQuote.background": p["code"],
        "textBlockQuote.border": a,
        "textCodeBlock.background": p["code"],
        "textSeparator.foreground": p["border"],
        "sash.hoverBorder": a,
        "progressBar.background": a,
        "badge.background": a,
        "badge.foreground": p["on_accent"],

        "button.background": a,
        "button.foreground": p["on_accent"],
        "button.hoverBackground": a + "dd",
        "button.secondaryBackground": p["raised"],
        "button.secondaryForeground": p["text"],
        "button.secondaryHoverBackground": p["border"],
        "button.border": "#00000000",
        "checkbox.background": p["surface"],
        "checkbox.border": p["border"],
        "dropdown.background": p["surface"],
        "dropdown.border": p["border"],
        "dropdown.foreground": p["text"],
        "dropdown.listBackground": p["surface"],
        "input.background": p["surface"],
        "input.border": p["border"],
        "input.foreground": p["text"],
        "input.placeholderForeground": p["faint"],
        "inputOption.activeBackground": a + "33",
        "inputOption.activeBorder": a,
        "inputOption.activeForeground": p["text"],
        "inputValidation.errorBackground": p["surface"],
        "inputValidation.errorBorder": p["error"],
        "inputValidation.warningBackground": p["surface"],
        "inputValidation.warningBorder": p["warning"],
        "inputValidation.infoBackground": p["surface"],
        "inputValidation.infoBorder": p["info"],
        "scrollbar.shadow": p["shadow"],
        "scrollbarSlider.background": p["faint"] + "33",
        "scrollbarSlider.hoverBackground": p["faint"] + "55",
        "scrollbarSlider.activeBackground": a + "77",

        "activityBar.background": p["side"],
        "activityBar.foreground": p["text"],
        "activityBar.inactiveForeground": p["faint"],
        "activityBar.border": p["border"],
        "activityBar.activeBorder": a,
        "activityBarBadge.background": a,
        "activityBarBadge.foreground": p["on_accent"],
        "sideBar.background": p["side"],
        "sideBar.foreground": p["muted"],
        "sideBar.border": p["border"],
        "sideBarTitle.foreground": p["text"],
        "sideBarSectionHeader.background": p["side"],
        "sideBarSectionHeader.foreground": p["text"],
        "sideBarSectionHeader.border": p["border"],

        "list.activeSelectionBackground": a + "33",
        "list.activeSelectionForeground": p["text"],
        "list.inactiveSelectionBackground": p["raised"],
        "list.inactiveSelectionForeground": p["text"],
        "list.hoverBackground": p["surface"],
        "list.hoverForeground": p["text"],
        "list.focusOutline": a + "88",
        "list.highlightForeground": a,
        "list.dropBackground": a + "22",
        "list.errorForeground": p["error"],
        "list.warningForeground": p["warning"],
        "tree.indentGuidesStroke": p["border"],

        "editorGroupHeader.tabsBackground": p["side"],
        "editorGroupHeader.tabsBorder": p["border"],
        "editorGroup.border": p["border"],
        "tab.activeBackground": p["bg"],
        "tab.activeForeground": p["text"],
        "tab.activeBorderTop": a,
        "tab.inactiveBackground": p["side"],
        "tab.inactiveForeground": p["faint"],
        "tab.hoverBackground": p["surface"],
        "tab.border": p["border"],
        "tab.unfocusedActiveForeground": p["muted"],
        "breadcrumb.foreground": p["faint"],
        "breadcrumb.focusForeground": p["text"],
        "breadcrumb.activeSelectionForeground": a,
        "breadcrumbPicker.background": p["surface"],

        "editor.background": p["bg"],
        "editor.foreground": p["text"],
        "editorLineNumber.foreground": p["faint"] + "99",
        "editorLineNumber.activeForeground": a,
        "editorCursor.foreground": a,
        "editor.selectionBackground": a + "44",
        "editor.inactiveSelectionBackground": a + "22",
        "editor.selectionHighlightBackground": a + "22",
        "editor.wordHighlightBackground": a + "22",
        "editor.wordHighlightStrongBackground": a + "33",
        "editor.findMatchBackground": p["mark"] + "66",
        "editor.findMatchHighlightBackground": p["mark"] + "33",
        "editor.lineHighlightBackground": p["surface"] + "aa",
        "editor.lineHighlightBorder": "#00000000",
        "editor.rangeHighlightBackground": a + "15",
        "editorWhitespace.foreground": p["faint"] + "44",
        "editorIndentGuide.background1": p["border"],
        "editorIndentGuide.activeBackground1": p["faint"] + "88",
        "editorRuler.foreground": p["border"],
        "editorBracketMatch.background": a + "22",
        "editorBracketMatch.border": a + "88",
        "editorLink.activeForeground": a,
        "editorCodeLens.foreground": p["faint"],
        "editorInlayHint.foreground": p["faint"],
        "editorInlayHint.background": p["surface"] + "aa",
        "editorGutter.background": p["bg"],
        "editorGutter.addedBackground": p["added"],
        "editorGutter.modifiedBackground": p["changed"],
        "editorGutter.deletedBackground": p["removed"],
        "editorError.foreground": p["error"],
        "editorWarning.foreground": p["warning"],
        "editorInfo.foreground": p["info"],
        "editorWidget.background": p["surface"],
        "editorWidget.border": p["border"],
        "editorSuggestWidget.background": p["surface"],
        "editorSuggestWidget.border": p["border"],
        "editorSuggestWidget.selectedBackground": a + "33",
        "editorSuggestWidget.highlightForeground": a,
        "editorHoverWidget.background": p["surface"],
        "editorHoverWidget.border": p["border"],
        "editorOverviewRuler.border": p["border"],
        "editorStickyScroll.background": p["bg"],
        "minimap.background": p["bg"],
        "diffEditor.insertedTextBackground": p["added"] + "22",
        "diffEditor.removedTextBackground": p["removed"] + "22",

        "peekView.border": a,
        "peekViewEditor.background": p["code"],
        "peekViewResult.background": p["surface"],
        "peekViewTitle.background": p["surface"],

        "panel.background": p["side"],
        "panel.border": p["border"],
        "panelTitle.activeBorder": a,
        "panelTitle.activeForeground": p["text"],
        "panelTitle.inactiveForeground": p["faint"],
        "terminal.background": p["side"],
        "terminal.foreground": p["text"],
        "terminalCursor.foreground": a,
        "terminal.selectionBackground": a + "44",
        "terminal.ansiRed": p["removed"],
        "terminal.ansiGreen": p["added"],
        "terminal.ansiYellow": p["warning"],
        "terminal.ansiBlue": p["function"],
        "terminal.ansiMagenta": p["typ"],
        "terminal.ansiCyan": p["keyword"],

        "statusBar.background": p["side"],
        "statusBar.foreground": p["muted"],
        "statusBar.border": p["border"],
        "statusBar.debuggingBackground": p["mark"],
        "statusBar.debuggingForeground": "#15171a",
        "statusBar.noFolderBackground": p["side"],
        "statusBarItem.remoteBackground": a,
        "statusBarItem.remoteForeground": p["on_accent"],
        "statusBarItem.hoverBackground": p["surface"],

        "titleBar.activeBackground": p["side"],
        "titleBar.activeForeground": p["text"],
        "titleBar.inactiveBackground": p["side"],
        "titleBar.inactiveForeground": p["faint"],
        "titleBar.border": p["border"],
        "menu.background": p["surface"],
        "menu.foreground": p["text"],
        "menu.selectionBackground": a + "33",
        "menu.selectionForeground": p["text"],
        "menu.separatorBackground": p["border"],
        "commandCenter.background": p["surface"],
        "commandCenter.border": p["border"],
        "quickInput.background": p["surface"],
        "quickInput.foreground": p["text"],
        "quickInputList.focusBackground": a + "33",
        "pickerGroup.foreground": a,
        "pickerGroup.border": p["border"],
        "keybindingLabel.background": p["raised"],
        "keybindingLabel.border": p["border"],
        "keybindingLabel.foreground": p["text"],
        "notifications.background": p["surface"],
        "notifications.border": p["border"],
        "notificationCenterHeader.background": p["raised"],

        "gitDecoration.addedResourceForeground": p["added"],
        "gitDecoration.modifiedResourceForeground": p["changed"],
        "gitDecoration.deletedResourceForeground": p["removed"],
        "gitDecoration.untrackedResourceForeground": p["added"],
        "gitDecoration.ignoredResourceForeground": p["faint"],
        "gitDecoration.conflictingResourceForeground": p["mark"],

        "welcomePage.tileBackground": p["surface"],
        "walkThrough.embeddedEditorBackground": p["code"],
        "settings.headerForeground": p["heading"],
        "settings.modifiedItemIndicator": a,
        "chat.requestBackground": p["surface"],
    }


def token_colors(p):
    def rule(scope, fg, style=None):
        settings = {"foreground": fg}
        if style:
            settings["fontStyle"] = style
        return {"scope": scope, "settings": settings}

    return [
        rule(["comment", "punctuation.definition.comment", "string.quoted.docstring"], p["comment"], "italic"),
        rule(["keyword", "storage.type", "storage.modifier", "keyword.control"], p["keyword"]),
        rule(["keyword.operator", "punctuation"], p["muted"]),
        rule(["string", "string.quoted", "string.template"], p["string"]),
        rule(["constant.character.escape", "string.regexp"], p["number"]),
        rule(["constant.numeric", "constant.language", "constant.other", "support.constant"], p["number"]),
        rule(["entity.name.function", "support.function", "meta.function-call entity.name.function"], p["function"]),
        rule(["entity.name.type", "entity.name.class", "support.type", "support.class",
              "entity.other.inherited-class"], p["typ"]),
        rule(["variable", "meta.definition.variable"], p["text"]),
        rule(["variable.parameter"], p["text"], "italic"),
        rule(["variable.language", "variable.language.this", "variable.language.self"], p["keyword"], "italic"),
        rule(["entity.name.tag"], p["keyword"]),
        rule(["entity.other.attribute-name"], p["function"]),
        rule(["support.type.property-name", "meta.object-literal.key"], p["function"]),
        rule(["entity.name.decorator", "meta.decorator", "punctuation.decorator"], p["typ"]),
        rule(["markup.heading", "entity.name.section"], p["heading"], "bold"),
        rule(["markup.bold"], p["heading"], "bold"),
        rule(["markup.italic"], p["text"], "italic"),
        rule(["markup.underline.link", "string.other.link"], p["accent"]),
        rule(["markup.inline.raw", "markup.fenced_code"], p["string"]),
        rule(["markup.quote"], p["comment"], "italic"),
        rule(["markup.list punctuation.definition.list"], p["accent"]),
        rule(["markup.inserted"], p["added"]),
        rule(["markup.deleted"], p["removed"]),
        rule(["invalid"], p["error"]),
    ]


def theme(p):
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": f"Calm Reading {p['name']}",
        "type": p["type"],
        "semanticHighlighting": True,
        "colors": workbench(p),
        "tokenColors": token_colors(p),
    }


# --------------------------------------------------------------------------
# Previews
# --------------------------------------------------------------------------

SAMPLE = r'''[comment|# Turn a folder of reading notes into a short digest]
[keyword|from] dataclasses [keyword|import] [function|dataclass]
[keyword|from] pathlib [keyword|import] [typ|Path]

[typ|@dataclass]
[keyword|class] [typ|Note]:
    title: [typ|str]
    words: [typ|int]
    tags: [typ|list][[typ|str]]

[keyword|def] [function|load_notes](folder: [typ|Path]) -> [typ|list][[typ|Note]]:
    [comment|"""Read every markdown file in the folder."""]
    notes = []
    [keyword|for] file [keyword|in] [function|sorted](folder.[function|glob]([string|"*.md"])):
        text = file.[function|read_text](encoding=[string|"utf-8"])
        notes.[function|append]([typ|Note](file.stem, [function|len](text.[function|split]()), [[string|"reading"]]))
    [keyword|return] notes

[keyword|if] __name__ == [string|"__main__"]:
    digest = [function|load_notes]([typ|Path]([string|"notes"]))
    [function|print]([string|f"{][function|len](digest)[string|} notes, {][function|sum](n.words [keyword|for] n [keyword|in] digest)[string|} words"])
    limit = [number|250]  [comment|# words per minute]'''


def highlight(line, p):
    out, pos = [], 0
    for m in re.finditer(r"\[(\w+)\|((?:[^\]]|\](?=\]))*?)\]", line):
        out.append(html.escape(line[pos:m.start()]))
        italic = ";font-style:italic" if m.group(1) == "comment" else ""
        out.append(f'<span style="color:{p[m.group(1)]}{italic}">{html.escape(m.group(2))}</span>')
        pos = m.end()
    out.append(html.escape(line[pos:]))
    return "".join(out)


def preview_html(p):
    lines = SAMPLE.split("\n")
    code = "".join(
        f'<div class="ln{" cur" if i == 11 else ""}"><span class="num">{i}</span>'
        f'<span class="src">{highlight(l, p) or "&nbsp;"}</span></div>'
        for i, l in enumerate(lines, 1)
    )
    tree = "".join(
        f'<div class="file{" sel" if f == "digest.py" else ""}" style="padding-left:{12 + d * 14}px">{f}</div>'
        for d, f in [(0, "▾ calm-notes"), (1, "▾ notes"), (2, "chapter-01.md"), (2, "chapter-02.md"),
                     (2, "ideas.md"), (1, "digest.py"), (1, "README.md"), (1, "pyproject.toml")]
    )
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:720px;overflow:hidden;font:13px "DejaVu Sans",sans-serif;background:{p['side']};color:{p['text']}}}
.title{{height:34px;display:flex;align-items:center;justify-content:center;border-bottom:1px solid {p['border']};color:{p['muted']};position:relative}}
.dots{{position:absolute;left:14px;display:flex;gap:7px}}.dots i{{width:11px;height:11px;border-radius:50%;background:{p['border']}}}
.cmd{{width:420px;height:22px;border:1px solid {p['border']};background:{p['surface']};border-radius:6px;text-align:center;line-height:20px;font-size:12px}}
.main{{display:flex;height:660px}}
.act{{width:48px;border-right:1px solid {p['border']};padding-top:10px}}
.act b{{display:block;width:22px;height:22px;margin:12px auto 18px;border-radius:5px;border:2px solid {p['faint']};opacity:.6}}
.act b.on{{border-color:{p['text']};opacity:1;box-shadow:-13px 0 0 -9px {p['accent']}}}
.side{{width:230px;border-right:1px solid {p['border']};padding-top:8px;color:{p['muted']}}}
.side h4{{font-size:11px;letter-spacing:.08em;padding:6px 14px 10px;color:{p['text']};font-weight:600}}
.file{{height:24px;line-height:24px}}.file.sel{{background:{p['accent']}33;color:{p['text']};outline:1px solid {p['accent']}88;outline-offset:-1px}}
.ed{{flex:1;display:flex;flex-direction:column;background:{p['bg']}}}
.tabs{{height:36px;display:flex;background:{p['side']};border-bottom:1px solid {p['border']}}}
.tab{{padding:0 18px;line-height:35px;color:{p['faint']};border-right:1px solid {p['border']}}}
.tab.on{{background:{p['bg']};color:{p['text']};box-shadow:inset 0 2px 0 {p['accent']};height:37px}}
.crumbs{{padding:6px 20px;color:{p['faint']};font-size:12px}}
.code{{font:14px/22px "DejaVu Sans Mono",monospace;padding-top:4px;color:{p['text']}}}
.ln{{display:flex;white-space:pre}}.ln.cur{{background:{p['surface']}aa}}
.num{{width:56px;text-align:right;padding-right:22px;color:{p['faint']}99}}.cur .num{{color:{p['accent']}}}
.status{{height:26px;display:flex;align-items:center;gap:18px;padding:0 0 0 0;border-top:1px solid {p['border']};color:{p['muted']};font-size:12px}}
.remote{{background:{p['accent']};color:{p['on_accent']};height:100%;padding:0 12px;line-height:26px}}
.name{{margin-left:auto;padding-right:16px;color:{p['accent']};font-weight:600}}
</style></head><body>
<div class="title"><div class="dots"><i></i><i></i><i></i></div><div class="cmd">calm-notes</div></div>
<div class="main">
 <div class="act"><b class="on"></b><b></b><b></b><b></b></div>
 <div class="side"><h4>EXPLORER</h4>{tree}</div>
 <div class="ed">
  <div class="tabs"><div class="tab on">digest.py</div><div class="tab">README.md</div><div class="tab">ideas.md</div></div>
  <div class="crumbs">calm-notes › digest.py › load_notes</div>
  <div class="code">{code}</div>
 </div>
</div>
<div class="status"><span class="remote">⎇ main</span><span>Python 3.12</span><span>UTF-8</span><span>Ln 11, Col 5</span>
<span class="name">Calm Reading {p['name']}</span></div>
</body></html>"""


def find_chrome():
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("headless Chrome/Chromium not found: install it or run without --previews")


def screenshot(chrome, html_text, out, size=(1200, 720)):
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "page.html"
        page.write_text(html_text, encoding="utf-8")
        out = pathlib.Path(out)
        out.unlink(missing_ok=True)
        # Chrome sometimes lingers after writing the file: stop it once the PNG is there.
        proc = subprocess.Popen([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                                 f"--user-data-dir={tmp}/profile", f"--window-size={size[0]},{size[1]}",
                                 f"--screenshot={out}", page.as_uri()],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(600):
            if proc.poll() is not None or (out.exists() and out.stat().st_size > 0):
                break
            time.sleep(0.1)
        time.sleep(0.5)
        proc.kill()
        proc.wait()
        if not out.exists():
            sys.exit(f"Chrome did not write {out}")


def build_previews(palettes):
    from PIL import Image, ImageDraw

    chrome = find_chrome()
    images = ROOT / "images"
    images.mkdir(exist_ok=True)
    shots = []
    for p in palettes:
        out = images / f"{p['slug']}.png"
        screenshot(chrome, preview_html(p), out)
        shots.append(out)
        print("  preview", out.relative_to(ROOT))

    # Overview: 2 columns x 4 rows of half-size screenshots.
    w, h, gap = 600, 360, 16
    sheet = Image.new("RGB", (2 * w + 3 * gap, 4 * h + 5 * gap), "#2a2724")
    for i, shot in enumerate(shots):
        img = Image.open(shot).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        sheet.paste(img, (gap + (i % 2) * (w + gap), gap + (i // 2) * (h + gap)))
    sheet.save(images / "overview.png", optimize=True)
    print("  preview images/overview.png")

    # Social preview for GitHub (1280x640): the eight themes as slanted slices + title card.
    from PIL import ImageFont

    social = Image.new("RGB", (1280, 640))
    for i, shot in enumerate(shots):
        img = Image.open(shot).convert("RGB").resize((1280, 768), Image.Resampling.LANCZOS).crop((0, 64, 1280, 704))
        left_top, right_top = i * 160 + 60, (i + 1) * 160 + 60
        left_bottom, right_bottom = i * 160 - 60, (i + 1) * 160 - 60
        if i == 0:
            left_top = left_bottom = -200
        if i == len(shots) - 1:
            right_top = right_bottom = 1500
        mask = Image.new("L", (1280, 640), 0)
        ImageDraw.Draw(mask).polygon([(left_top, 0), (right_top, 0), (right_bottom, 640), (left_bottom, 640)], fill=255)
        social.paste(img, (0, 0), mask)
    card = Image.new("RGBA", (1280, 640), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((190, 400, 1090, 580), radius=22, fill=(24, 23, 21, 252))
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 52)
    regular = ImageFont.truetype("DejaVuSans.ttf", 26)
    draw.text((640, 462), "Calm Reading Themes", font=bold, fill="#f0e9de", anchor="mm")
    draw.text((640, 530), "8 low-glare VS Code themes  ·  WCAG AA syntax colors", font=regular, fill="#d2a463", anchor="mm")
    social = Image.alpha_composite(social.convert("RGBA"), card).convert("RGB")
    social.save(images / "social-preview.png", optimize=True)
    print("  preview images/social-preview.png")

    # Extension icon (128x128): eight rounded stripes, one per theme.
    size, scale = 128, 4
    big = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big)
    draw.rounded_rectangle((0, 0, size * scale - 1, size * scale - 1), radius=28 * scale, fill="#3a3631")
    stripe = (size * scale - 2 * 16 * scale) / len(palettes)
    for i, p in enumerate(palettes):
        x = 16 * scale + i * stripe
        draw.rounded_rectangle((x + 2 * scale, 24 * scale, x + stripe - 2 * scale, 104 * scale),
                               radius=5 * scale, fill=p["bg"])
        draw.rounded_rectangle((x + 4 * scale, 30 * scale, x + stripe - 4 * scale, 40 * scale),
                               radius=3 * scale, fill=p["accent"])
    big.resize((size, size), Image.Resampling.LANCZOS).save(images / "icon.png", optimize=True)
    print("  preview images/icon.png")

    # The project website (docs/, served by GitHub Pages) uses its own copy of the images.
    site_images = ROOT / "docs" / "images"
    site_images.mkdir(parents=True, exist_ok=True)
    for png in images.glob("*.png"):
        shutil.copy(png, site_images / png.name)
    print("  copied images to docs/images/")


# --------------------------------------------------------------------------

def main():
    palettes = [finalize(p) for p in PALETTES]
    themes_dir = ROOT / "themes"
    themes_dir.mkdir(exist_ok=True)

    contributions = []
    print(f"{'theme':<16} {'min syntax contrast':>20}  (WCAG AA = {AA})")
    for p in palettes:
        path = themes_dir / f"calm-reading-{p['slug']}.json"
        path.write_text(json.dumps(theme(p), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        contributions.append({"label": f"Calm Reading {p['name']}",
                              "uiTheme": "vs-dark" if p["type"] == "dark" else "vs",
                              "path": f"./themes/{path.name}"})
        lowest = min(contrast(p[k], p["bg"]) for k in SYNTAX)
        print(f"{p['name']:<16} {lowest:>20.2f}")

    pkg_path = ROOT / "package.json"
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    pkg.setdefault("contributes", {})["themes"] = contributions
    pkg_path.write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if "--previews" in sys.argv:
        build_previews(palettes)


if __name__ == "__main__":
    main()
