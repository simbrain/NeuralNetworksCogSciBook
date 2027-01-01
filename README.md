# Neural Networks for Cognitive Science

Latex files and other scripts that can be used to compile a book about neural networks, especially as they are used in cognitive science. As noted in the preface (which also gives a sense of the contents of the book and the philosophy used when writing it), the book can be customized for different teaching purposes, by producing custom "container documents".

# License

This work is licensed under the Creative Commons Attribution 4.0 Attribution-ShareAlike 
CC BY-SA  License. To view a copy of this license, visit https://creativecommons.org/licenses/by-sa/4.0/. As noted in the description of the license, this allows the content here to be extended and remixed, but assumes that in such a case changes be noted ``but not in any way that suggests the licensor endorses you or your use.''  

# Versions

Calendar based versioning is used in the format `year.version`.  

# How To Use This Book

This folder contains a master document (`NeuralNetworksCogsci.tex`) whose chapter inputs define the full book.

Custom container documents can be created containing specific chapters of interest, as well as other custom docs that are in this repo but not in the master document, including abridgements of long chapters (as in [ActFuncAndLinearAlgebra.tex](ActFuncAndLinearAlgebra.tex)), syntheses and condensations of other chapters (as in [PhilosophicalOverview.tex](PhilosophicalOverview.tex)) and unfinished material. Two sample container docs are [SampleContainerDoc.tex](SampleContainerDoc.tex) and [NewMaterialContainer.tex](NewMaterialContainer.tex).

# Accessibility

PDF accessibility conventions and the current tagged-PDF pilot are documented
in [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Build requirements

The supported LaTeX toolchain is **TeX Live 2026**. Tagged-PDF builds require
TeX Live 2026; build the master with `just build-master`. A small BasicTeX
installation is sufficient, provided that the `latexmk` and `cm-super`
packages are also installed.

You can make your own container document that contain only the chapters of interest to you. When doing so:

- Be sure to copy your container document directly from the master document. Every container document (including the master) starts with `\input{BookMacros}` — this single line enables tagged-PDF output (see [ACCESSIBILITY.md](ACCESSIBILITY.md)), sets `\documentclass[oneside]{book}`, and pulls in the packages, page geometry, and custom commands (`\code`, `\simref`, `\extref`, `\chapterauthor`, `\glossary`, `\figureAttributions`, `\bookReferences`, etc.) shared across all container docs. Anything specific to one container doc only (an extra package, additional `\hypersetup` keys like `pdftitle`/`pdfauthor`) goes in that doc, right after the `\input{BookMacros}` line. Edit `BookMacros.tex` itself, not a per-document copy, when changing something shared, so the change applies everywhere at once.

- It is requested that you include `Preface.tex` which credits those involved in the broader project, information about the nature of the document, and information useful to readers such as an explanation of the *-notation for external citations.*

- To prepare and compile a custom container document, use:
```
just build <container document>.tex
```
  The `.tex` suffix is optional, so `just build Book_124` is equivalent to
  `just build Book_124.tex`.

  This updates author attribution, verifies glossary coverage, generates
  `CustomGlossary.tex`, changes the container document to include it, and
  writes the corresponding PDF.
  The recipes use `python3` by default. If a system uses another Python 3
  command, set `PYTHON` first (for example, `PYTHON=py just build book_103.tex`
  on Windows).

  If a build is interrupted (for example by Ctrl-C or two compiles running at
  once), it can leave truncated auxiliary files that make every later build
  fail with errors unrelated to your edits. Run `just clean <container document>`
  to remove them (the PDF is kept) and then rebuild. A failed build prints this
  suggestion.

  `just prep <container document>.tex` remains an alias for this command.

  `just compile <container document>` runs only the LaTeX step (no author or
  glossary update), with SyncTeX output for editor/PDF sync.

  **TeXShop and other editors.** The tagged PDF needs more pdfTeX memory than
  the default, so an editor's plain `pdflatex` command fails with "TeX capacity
  exceeded" and can leave a truncated `.aux` behind. In TeXShop, install the
  provided engine once:
  ```
  cp scripts/BookBuild.engine ~/Library/TeXShop/Engines/
  ```
  (a copy, not a symlink, which TeXShop ignores; re-copy if the script changes),
  restart TeXShop, then choose **BookBuild** in the typeset menu (or add
  `% !TEX TS-program = BookBuild` as the first line of a container document).
  It runs `just compile` and shows a macOS notification if the build fails.
  Other editors should likewise be configured to run `just compile`.
  Build the full book with `just build-master`; it retains the canonical
  `Glossary.tex` rather than using `CustomGlossary.tex`.

- If you wish, add a bibliography and figure attribution list at the end of the document (before `\end{document}`) using the shared commands from `BookMacros.tex`:
```latex
	\figureAttributions
	\bookReferences
```
  These add the corresponding table-of-contents entries and print the figure list / bibliography (`NeuralNetworksCogsci.bib`, plain numeric style).

# How To Create New Chapters

- By default, open a chapter with a short introduction without a heading that sets up the chapter and previews its sections, followed by the first `\section`. This is a default, not a rule.

- Indicate authorship using `\chapterauthor`.
	<!-- Add parameters indicating author weight -->

- To refer to labels in chapters outside the current chapter, use the custom command `\extref`. Note that to compile a document using this command the master document must also be compiled.

- To make a glossary item use `\glossary` and be sure there is a corresponding entry in `Glossary.tex` (which is the "master" glossary document). If the displayed text differs from the glossary entry, use the optional key form, e.g. `\glossary[activation]{activations}`.

- `Glossary.tex` is the canonical, alphabetized glossary and is manually edited. The release build runs the master glossary check; run `just check-master-glossary` locally to validate that every full-book `\glossary` reference has an entry. To audit the master glossary for entries not referenced in the full book, run `just check-stranded-glossary`. To alphabetize the master glossary after editing it, run:
```
just format-glossary
```

- Use `\cite` command and update `NeuralNetworksCogsci.bib` as usual.

- When using `\caption` in the figure environment, be sure to include a bracketed sentence to be used in the figure attribution list.

- Figures drawn by script live in `scripts/figures/` and write SVG, PDF, and PNG to `images/`. Use grayscale unless color adds information, light gray grid lines, normal-weight labels, and the minimum labels needed. The scripts share this style, and the code that saves to `images/`, through `scripts/figures/figure_style.py`; line-art objects such as apples and brains are in `scripts/figures/line_art.py`.

- Draft figures and galleries go in `figure_drafts/`, which is gitignored. When a figure is approved, move its script to `scripts/figures/` and its output to `images/`.

- For code and file-name references use `\code{}` (defined in `BookMacros.tex`), e.g. `\code{README.md}`.

- For hyperlinks use `\weburl`

- To reference any Simbrain UI menu, submenu, or menu item (not just the Simulations menu — this also covers menus like Insert, Network, etc.), use `\simref{}` (defined in `BookMacros.tex`) with the exact label, e.g. `\simref{Classical conditioning}`. 
  - For a simulation, give its path in the Simulations menu, omitting "Simulations" itself and separating levels with `$>$`, e.g. "the Simbrain simulation `\simref{Behaviorism $>$ Classical conditioning}`". For a whole submenu, e.g. "the Simbrain simulations under `\simref{Dynamical systems}`". Avoid the longer "in the X submenu of Simbrain's Simulations menu" phrasing.
  - Other menu paths use the same form, e.g. `\simref{Insert $>$ Network $>$ Competitive}`.
  - Put pointers to Simbrain simulations in footnotes, e.g. `\footnote{See the Simbrain simulation \simref{Behaviorism $>$ Classical conditioning}.}`, unless the simulation is itself the topic of the running text.

- When referring to figures, sections, and chapters in running text, write "figure", "section", and "chapter" lowercase (e.g. "as shown in figure 3.2", "see chapter 4"), never abbreviated ("Fig."). Capitalize only when the word is the first word of a sentence.

- Use title case for chapter, section, and subsection titles: capitalize all major words, and lowercase articles, coordinating conjunctions, and short prepositions unless they come first (e.g. "Oja's Rule and Dimensionality Reduction Networks", "Classification of Orbits").

- Use US spelling (e.g. "labeled", not "labelled").

- Give page numbers only for direct quotations (including figures reproduced from a book) and for further-reading pointers to specific pages of a long work (e.g. "see Levine \cite[p.~12]{levine2000introduction} for a useful summary"). Put them in the citation itself, `\cite[p.~1465]{kohonen1990self}`, rather than in the running text. A footnote that lists pages by topic can give them in the text after a single citation.

- A term can be tagged with `\glossary` more than once in a chapter, e.g. where it is first introduced and again where it is formally defined, or when it reappears as a key idea in a later section. Don't tag passing mentions.

## Releases

See `just release`.
