# LibreOffice profiles for Macro Deck

[![Donate with PayPal](https://img.shields.io/badge/Donate-PayPal-003087?logo=paypal&logoColor=white)](https://www.paypal.com/donate/?hosted_button_id=B9X7MVK25XRS6)

This project builds three individually importable profiles for LibreOffice. The toolbar keeps Save, Undo, Redo and Find available across all panels.

| Package | GNOME application class | Controls |
| --- | --- | --- |
| writer.macrodeck | libreoffice-writer | Clipboard, formatting, alignment, page breaks, styles, tables and Navigator |
| calc.macrodeck | libreoffice-calc | Edit and format cells, fill down, filter, select rows and columns, name ranges and use the Function Wizard |
| impress.macrodeck | libreoffice-impress | Edit slides, duplicate and group objects, format text, present and navigate slides |

The profiles recognize module-specific desktop IDs and application classes. For shared LibreOffice processes such as soffice.bin, matching also checks the window title for the module name, for example “LibreOffice Calc”. This avoids selecting a spreadsheet profile for Writer or the start center. Localized titles and some packaging formats may need adjusted rules. On GNOME use `sleep 3 && macro-deckctl inspect-window` and focus the document to check the identifiers.

## Shortcut references

See the LibreOffice guides for [Writer](https://help.libreoffice.org/latest/en-US/text/swriter/04/01020000.html), [Calc](https://help.libreoffice.org/latest/en-US/text/scalc/04/01020000.html), [Impress](https://help.libreoffice.org/latest/en-US/text/simpress/04/01020000.html) and [general shortcuts](https://help.libreoffice.org/latest/en-US/text/shared/04/01010000.html).

## Installation

1. Run `python3 build.py` or obtain the built packages. Extract the suite ZIP before importing the individual files. Choose **dist/gnome** for symbolic icons or **dist/windows** for Fluent icons. Inside the ZIP the two folders are named `gnome` and `windows`. Both variants have the same IDs. Install only one per application.
2. On GNOME open **Settings → Open editor → Exchange → Import profile**. On Windows choose **Settings → Exchange → Import**. Review each package, approve it and save any pending changes.
3. Choose **Automatic** and focus an application. Verify the profile name, then try **Find** with a disposable document. If an existing rule takes priority, select the profile manually or edit the rules.

Only keyboard shortcuts and submenu navigation are included. Commands go to the focused control even when a profile is locked. Start a slide show before opening **Present**. B and W switch screen colors during a show and can type letters during editing. Fullscreen shows can cover a single-display dock. Use a second display or presentation window when needed. Spreadsheet fill operations change selected data. Check your keyboard layout and custom bindings before working on important documents.

## Development

Edit `suite.json` to change rules or bindings. Each button row contains a stable ID, caption, symbolic icon name and a shortcut or `@menu` reference. The icon map supplies Windows glyphs. The builder prefixes IDs with the suite and application to avoid collisions. It only requires Python 3. Run `sha256sum -c SHA256SUMS` inside the chosen output directory to verify package integrity.

With macro-deckd and macro-deckctl on PATH, run `python3 test.py`. The test imports all three profiles for each theme into isolated mock sessions, checks matching and exercises the buttons. It does not send keys to a desktop or verify the applications themselves.

## License

This project is distributed under the [GNU General Public License](LICENSE), version 3 or later (`GPL-3.0-or-later`).
