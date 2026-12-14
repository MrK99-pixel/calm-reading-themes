# Calm Reading Themes for VS Code

**Eight calm, low-glare color themes for Visual Studio Code: two soft dark themes and six warm light themes, including sepia, parchment, sand, sunset, sage, paper and sky tones.** They are designed for long reading and writing sessions, in code, Markdown and documentation alike. Every syntax color, comments included, meets **WCAG AA contrast (4.5:1)**, and the build script checks this automatically.

Works in **VS Code**, **Cursor**, **Windsurf**, **VSCodium** and any other editor that installs VS Code extensions.

**[Website](https://mrk99-pixel.github.io/calm-reading-themes/) · [Download the latest release](https://github.com/MrK99-pixel/calm-reading-themes/releases/latest)**

![All eight Calm Reading themes side by side: Night Focus, Warm Slate, Sand Focus, Soft Parchment, Sunset, Sage, Paper and Sky](images/overview.png)

## Why Calm Reading?

- **No pure white, no pure black.** The light themes sit on warm paper, sand and sage tones. The dark themes use soft charcoal and warm slate. This keeps the screen gentle in both bright and dim rooms.
- **Readable comments.** Many popular themes make comments so faint that they fail accessibility contrast. Here every syntax color, comments and docstrings included, is checked against WCAG AA.
- **Quiet syntax colors.** Each theme uses one accent color for keywords, links and the cursor, and muted, low-saturation tones for everything else, so the code doesn't shout.
- **Made for focus.** Low stimulation and no visual noise. See the [ADHD-friendly focus setup](#focus-setup-adhd-friendly-distraction-free) and the [dyslexia-friendly reading](#dyslexia-friendly-reading) tips.
- **Good for Markdown and prose.** Headings, bold text, links, quotes and code blocks all get distinct but calm colors, so long documents stay easy to scan.
- **The whole editor is themed.** Side bar, tabs, terminal, panels, menus, git decorations and the diff view all follow the same palette.

## The themes

| Theme | Type | Look |
|---|---|---|
| [Night Focus](#night-focus) | Dark | Cool charcoal, mint accent, soft gold highlights |
| [Warm Slate](#warm-slate) | Dark | Warm brown-grey, amber accent, no cold blues |
| [Sand Focus](#sand-focus) | Light | Sand beige, deep teal-green accent |
| [Soft Parchment](#soft-parchment) | Light | Aged paper, bronze accent, like a printed book |
| [Sunset](#sunset) | Light | Peach and apricot, plum accent |
| [Sage](#sage) | Light | Pale sage green, forest accent |
| [Paper](#paper) | Light | Warm off-white, teal accent |
| [Sky](#sky) | Light | Cool near-white, clear blue accent |

### Night Focus

A cool charcoal dark theme with a mint-green accent and soft gold for strings and highlights. Built for long, focused sessions at night.

![Calm Reading Night Focus, a dark VS Code theme with charcoal background and mint accent](images/night-focus.png)

### Warm Slate

A warm dark theme in brown-grey tones with an amber accent, close in spirit to Gruvbox but softer. A good choice if cold blue dark themes feel harsh to you.

![Calm Reading Warm Slate, a warm brown dark VS Code theme with amber accent](images/warm-slate.png)

### Sand Focus

A matte sand-beige light theme with a deep teal-green accent. Warm and easy on the eyes in daylight.

![Calm Reading Sand Focus, a beige light VS Code theme with teal-green accent](images/sand-focus.png)

### Soft Parchment

An aged-paper, sepia-like light theme with a bronze accent. It feels like reading a printed book.

![Calm Reading Soft Parchment, a sepia parchment light VS Code theme with bronze accent](images/soft-parchment.png)

### Sunset

A peach and apricot light theme with a plum accent, for warm evening light.

![Calm Reading Sunset, a peach light VS Code theme with plum accent](images/sunset.png)

### Sage

A pale sage-green light theme with a forest-green accent. Calm and fresh, never glaring.

![Calm Reading Sage, a pale green light VS Code theme with forest accent](images/sage.png)

### Paper

A warm off-white light theme with a teal accent. The brightest of the warm themes, for well-lit rooms.

![Calm Reading Paper, an off-white paper light VS Code theme with teal accent](images/paper.png)

### Sky

A cool near-white light theme with a clear blue accent. Clean and crisp, for people who like a classic light theme with softer edges.

![Calm Reading Sky, a cool white light VS Code theme with blue accent](images/sky.png)

## Installation

### From a release file (.vsix)

1. Download `calm-reading-themes-<version>.vsix` from the [latest release](https://github.com/MrK99-pixel/calm-reading-themes/releases/latest).
2. In VS Code, open the Extensions view (`Ctrl+Shift+X`, or `Cmd+Shift+X` on macOS).
3. Click the `...` menu at the top of the view, choose **Install from VSIX...** and select the file.

Or from a terminal:

```bash
code --install-extension calm-reading-themes-1.0.0.vsix
```

Cursor, Windsurf and VSCodium have the same **Install from VSIX...** command. Use `cursor`, `windsurf` or `codium` instead of `code` on the command line.

### Choose a theme

Open the color theme picker with `Ctrl+K Ctrl+T` (`Cmd+K Cmd+T` on macOS) and type **Calm Reading**. You can also run **Preferences: Color Theme** from the Command Palette.

To switch automatically between a light and a dark theme with your system appearance:

```jsonc
// settings.json
"window.autoDetectColorScheme": true,
"workbench.preferredLightColorTheme": "Calm Reading Sand Focus",
"workbench.preferredDarkColorTheme": "Calm Reading Night Focus"
```

## Recommended settings for reading

The themes were first designed as reading themes, where extra line spacing helps a lot. These settings bring the same feel to the editor:

```jsonc
// settings.json
"editor.lineHeight": 1.7,
"editor.fontSize": 15,
"editor.wordWrap": "on",
"editor.renderLineHighlight": "line",
"markdown.preview.lineHeight": 1.7
```

## Focus setup (ADHD-friendly, distraction-free)

A calm theme is only half of a quiet editor. If you get easily pulled away by blinking cursors, pop-ups and busy side panels (common with ADHD, and in long writing sessions in general), these settings turn VS Code into a low-stimulation, distraction-free workspace. Pair them with any Calm Reading theme:

```jsonc
// settings.json
"workbench.reduceMotion": "on",
"workbench.activityBar.location": "hidden",
"workbench.tips.enabled": false,
"breadcrumbs.enabled": false,
"editor.minimap.enabled": false,
"editor.stickyScroll.enabled": false,
"editor.cursorBlinking": "solid",
"editor.occurrencesHighlight": "off",
"editor.hover.delay": 800,
"editor.wordWrap": "on",
"editor.lineHeight": 1.8,
"zenMode.centerLayout": true,
// optional: hide AI ghost-text suggestions while you think
"editor.inlineSuggest.enabled": false
```

Then press `Ctrl+K Z` (`Cmd+K Z` on macOS) for **Zen Mode**, a full-screen view with only the file you are working on. Press `Esc` twice to leave it.

## Dyslexia-friendly reading

Dyslexia style guides, such as the one from the British Dyslexia Association, recommend dark text on a light background that is not pure white, such as cream or a soft pastel, because bright white can look dazzling. That is exactly what **Sand Focus**, **Soft Parchment**, **Sunset** and **Sage** do. For a dark theme, **Warm Slate** avoids pure black and harsh blue tones.

A legibility-focused font and a little more spacing help as well. [Atkinson Hyperlegible Mono](https://github.com/googlefonts/atkinson-hyperlegible-next-mono) is a free monospace font from the Braille Institute, designed so that similar letters such as `l`, `I` and `1` are easy to tell apart:

```jsonc
// settings.json
"editor.fontFamily": "'Atkinson Hyperlegible Mono', monospace",
"editor.fontSize": 16,
"editor.lineHeight": 1.8,
"editor.letterSpacing": 0.5,
"editor.fontLigatures": false,
"markdown.preview.fontFamily": "'Atkinson Hyperlegible Next', sans-serif",
"markdown.preview.lineHeight": 1.8
```

Every reader is different: try a few themes and keep the one that feels easiest to you.

## Accessibility and contrast

All syntax colors (keywords, strings, numbers, functions, types, comments and plain text) reach at least **4.5:1** contrast against the editor background, the WCAG 2.x AA level for normal text. `build.py` measures every color and darkens or lightens any that falls short, so the numbers below are guaranteed by the build:

| Theme | Lowest syntax contrast |
|---|---|
| Night Focus | 5.47 : 1 |
| Warm Slate | 5.00 : 1 |
| Sand Focus | 4.54 : 1 |
| Soft Parchment | 4.53 : 1 |
| Sunset | 4.55 : 1 |
| Sage | 4.61 : 1 |
| Paper | 4.99 : 1 |
| Sky | 4.56 : 1 |

Some secondary interface elements, such as line numbers and inactive tabs, are dimmer on purpose so that the code stays in front.

## Customizing

To change a few colors just for yourself, use VS Code's built-in overrides:

```jsonc
// settings.json
"workbench.colorCustomizations": {
  "[Calm Reading Sage]": {
    "editor.lineHighlightBackground": "#e3e9e0"
  }
},
"editor.tokenColorCustomizations": {
  "[Calm Reading Sage]": {
    "comments": "#5a6a60"
  }
}
```

To change a palette for good, edit the `PALETTES` table in [`build.py`](build.py) and rebuild:

```bash
python3 build.py              # regenerate themes/*.json (no dependencies)
python3 build.py --previews   # also regenerate the screenshots (needs Chrome/Chromium and Pillow)
npx @vscode/vsce package      # build the .vsix
```

## FAQ

**Is there a VS Code light theme that isn't bright white?**
Yes: that is what most of this pack is for. Sand Focus, Soft Parchment, Sunset and Sage are tinted backgrounds with no pure white at all. Paper is a warm off-white.

**Which theme should I try first?**
For a dark theme, Night Focus if you like cool tones and Warm Slate if you like warm ones. For a light theme, Sand Focus or Soft Parchment if you want a sepia, book-like feel, and Sage if you prefer green.

**Is there a VS Code theme for ADHD?**
No color theme treats ADHD, but a calm, low-stimulation editor can make it easier to stay focused. Calm Reading keeps colors quiet and uses a single accent color, and the [focus setup](#focus-setup-adhd-friendly-distraction-free) above removes most visual distractions from VS Code.

**Is there a dyslexia-friendly VS Code theme?**
Sand Focus, Soft Parchment, Sunset and Sage follow the common dyslexia style guide advice of dark text on a cream or pastel background instead of pure white. See [dyslexia-friendly reading](#dyslexia-friendly-reading) for font and spacing settings.

**Is there a VS Code theme that looks like a Kindle or an e-ink screen?**
Soft Parchment and Paper are the closest: warm, matte, paper-like backgrounds with dark text and very little color.

**Is there a Gruvbox or Solarized alternative with softer colors?**
Yes. Warm Slate is a softer take on Gruvbox Dark, and Sand Focus and Soft Parchment are warmer, calmer alternatives to Solarized Light.

**Will these themes reduce eye strain?**
Eye comfort is personal, and no color theme is a medical treatment. These themes avoid the usual causes of glare (pure white backgrounds, pure black with bright text, saturated neon syntax colors) while keeping every syntax color above the WCAG AA contrast level.

**Do they work in Cursor, Windsurf or VSCodium?**
Yes. They are a standard VS Code color theme extension. Install the `.vsix` with each editor's **Install from VSIX...** command.

**Do they support semantic highlighting?**
Yes. Semantic highlighting is enabled, and the TextMate scopes cover Python, JavaScript/TypeScript, HTML, CSS, JSON, Markdown and most other common languages.

**Are they similar to Gruvbox, Everforest, Solarized, Rosé Pine Dawn or Flexoki?**
They share the same idea of warm, low-saturation colors. Warm Slate sits close to Gruvbox, Sage close to Everforest Light, Soft Parchment and Sand Focus close to Solarized Light, Sunset close to Rosé Pine Dawn, and Paper close to Flexoki Light. All of them are a little softer and use a single accent color.

## Contributing

Issues and pull requests are welcome, for example a screenshot where a language looks off, or a request for a new palette. All colors live in [`build.py`](build.py); please change them there rather than editing the generated files in `themes/`.

## License

[MIT](LICENSE)
