# Content inventory A: signed-out pages, app shell, macro and sector pages, tours

Contract for the presentation-only restyle. Every row must still render and still work afterwards. Read from the working tree at `C:\Users\Zaki_Mir\Downloads\files\frontend` on 2026-12-06 (uncommitted changes included). All paths below are relative to `frontend/`.

Conventions:
- "Owner copy" files are frozen. They are cited by path, export and item count, never copied.
- `SHARED-*` rows (shared components) are listed once in the "Shared components" section and referenced from each route that renders them.
- A label in quotes is the verbatim visible text. `{expr}` means runtime data.
- SectionHeader drops its `subtitle` prop on purpose (`src/components/SectionHeader.tsx:6-7,12`). Every page passes a subtitle that never renders. Keep it that way; do not "restore" subtitles in the restyle.

---

## Shell: `/app/*` layout (`src/components/AppShell.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SHELL-01 | section | Sidebar `<aside>` | src/components/AppShell.tsx:88-154 | Fixed on mobile, sticky on lg. Width collapses to 0 when `desktopCollapsed`. localStorage `ifed.sidebar.collapsed` ("1"/"0") at :49,55,66 |
| SHELL-02 | link | Logo mark + "Intrinsic" + "FinEd" (gold) | src/components/AppShell.tsx:97-102 | NavLink to `/app`. `LogoMark size=32 idSuffix="shell"` (gradient id `lg-tile-shell`, src/components/Logo.tsx:46) |
| SHELL-03 | button | (icon X) aria-label "Close menu" | src/components/AppShell.tsx:103-109 | lg:hidden, mobile only |
| SHELL-04 | button | (icon) aria-label "Collapse sidebar", title "Collapse sidebar" | src/components/AppShell.tsx:110-117 | lg only |
| SHELL-05 | link | "Dashboard" (index "01") | src/components/AppShell.tsx:36,121-144 | NAV array; `end` match. Index numbers "0{i+1}" render at :140-142 |
| SHELL-06 | link | "Economic" ("02") | src/components/AppShell.tsx:37 | /app/economic |
| SHELL-07 | link | "Credit & Banking" ("03") | src/components/AppShell.tsx:38 | /app/credit |
| SHELL-08 | link | "Sector Rotation" ("04") | src/components/AppShell.tsx:39 | /app/rotation |
| SHELL-09 | link | "Sector" ("05") | src/components/AppShell.tsx:40 | /app/sector |
| SHELL-10 | link | "Industry" ("06") | src/components/AppShell.tsx:41 | /app/industry |
| SHELL-11 | link | "Comparative" ("07") | src/components/AppShell.tsx:42 | /app/comparative |
| SHELL-12 | link | "Individual" ("08") | src/components/AppShell.tsx:43 | /app/individual |
| SHELL-13 | link | "Final Report" ("09") | src/components/AppShell.tsx:44 | /app/report |
| SHELL-14 | link | "Stock Simulator" ("10") | src/components/AppShell.tsx:45 | /app/simulator |
| SHELL-15 | link | "Learn" ("11") | src/components/AppShell.tsx:46 | /app/learn. NAV labels also drive the tab title `IntrinsicFinEd - <label>` (:78-83). The hyphen there is the one allowed hyphen (CLAUDE.md) |
| SHELL-16 | section | "Educational tool. Not financial advice. Always verify primary sources." | src/components/AppShell.tsx:148-150 | Sidebar footer note |
| SHELL-17 | button | "Sign out" (aria-label "Sign out", icon LogOut) | src/SignOutButton.tsx:14-21 | Rendered at AppShell.tsx:151. Returns null when not authenticated (anonymous sessions are authenticated) |
| SHELL-18 | button | Mobile overlay, aria-label "Close menu" | src/components/AppShell.tsx:157-163 | Only when sidebar open on mobile |
| SHELL-19 | section | Header bar `<header>` sticky h-16 | src/components/AppShell.tsx:167-218 | `top-16` sticky children elsewhere (rotation ranked strip, DefinitionPanel top-20) assume this 64px height |
| SHELL-20 | button | (icon Menu) aria-label "Open menu" | src/components/AppShell.tsx:170-176 | lg:hidden |
| SHELL-21 | button | (icon) aria-label "Expand sidebar", title "Expand sidebar" | src/components/AppShell.tsx:177-186 | Only when desktopCollapsed |
| SHELL-22 | link | Breadcrumbs: "Workspace" / {Capitalized segment} | src/components/AppShell.tsx:187,244-268 | `nav aria-label="Breadcrumb"`; "app" renders as "Workspace"; last crumb gold |
| SHELL-23 | toggle | (icon MessageSquare) aria-label "Toggle AI chat", title "Ask AI" | src/components/AppShell.tsx:190-201 | aria-pressed = chat open. Calls `toggleChat` (lib/aiPanelStore) |
| SHELL-24 | toggle | (icon NotebookPen) aria-label "Toggle notebook", title "Notebook" | src/components/AppShell.tsx:202-214 | **data-tour="notebook-toggle"** (:207), Welcome tour step 4. localStorage `ifed.notebook.open` via notebookStorage.ts:4 |
| SHELL-25 | button | Help menu trigger (icon HelpCircle) aria-label "Help and guide", title "Help" | src/components/onboarding/HelpMenu.tsx:39-54 | Rendered at AppShell.tsx:215. **data-tour="help-menu"** (:47), Welcome tour step 6 |
| SHELL-26 | button | Help menu item "Take the tour" | src/components/onboarding/HelpMenu.tsx:69-79 | Starts WELCOME_TOUR |
| SHELL-27 | button | Help menu item "Show me this page" | src/components/onboarding/HelpMenu.tsx:80-92 | Only when `pathToTourId(pathname)` returns a tour (lib/tours/index.ts:58-77) |
| SHELL-28 | link | Help menu item "How it works" | src/components/onboarding/HelpMenu.tsx:93-96 | to /app/guide |
| SHELL-29 | button | Help menu invisible close-catcher | src/components/onboarding/HelpMenu.tsx:58-64 | Full-screen, aria-hidden. Escape also closes (:19-27) |
| SHELL-30 | section | `<main>` content area | src/components/AppShell.tsx:220-222 | **Load-bearing**: PageTOC scans `main h1, main h2` (PageTOC.tsx:49-53,89) and SelectionExplainButton only works inside `main` (SelectionExplainButton.tsx:23). Keep a single `<main>` |
| SHELL-31 | section | "© 2026 IntrinsicFinEd" | src/components/AppShell.tsx:224-226 | Footer |
| SHELL-32 | section | Notebook panel `<aside aria-label="Notebook">` | src/components/notebook/NotebookPanel.tsx:37-77 | Class `notebook-panel` is load-bearing: src/index.css:252-261 style `.notebook-panel .tiptap-editor`. Wrapped in ErrorBoundary compact (AppShell.tsx:230-232) |
| SHELL-33 | section | Notebook header "Notebook" | src/components/notebook/NotebookPanel.tsx:56 | |
| SHELL-34 | button | aria-label "Close notebook" (x2: mobile backdrop + header X) | src/components/notebook/NotebookPanel.tsx:32,62 | |
| SHELL-35 | section | Note list "Notes" | src/components/notebook/NoteList.tsx:35 | |
| SHELL-36 | button | "New note" | src/components/notebook/NoteList.tsx:43 | |
| SHELL-37 | button | Empty state "No notes yet" + "Create your first note" | src/components/notebook/NoteList.tsx:58,66 | |
| SHELL-38 | input | Rename note, placeholder "Note title", aria-label "Rename note" | src/components/notebook/NoteList.tsx:137-151 | |
| SHELL-39 | button | title/aria "Rename note" | src/components/notebook/NoteList.tsx:178-179 | |
| SHELL-40 | button | Delete note, title "Delete note" / "Click again to delete", aria "Delete note"/"Confirm delete", armed label "Sure?" | src/components/notebook/NoteList.tsx:187-194 | Two-click delete |
| SHELL-41 | button | aria-label/title "Back to notes" | src/components/notebook/NoteEditor.tsx:141-142 | |
| SHELL-42 | input | Note title, placeholder "Untitled", aria-label "Note title" | src/components/notebook/NoteEditor.tsx:146-150 | localStorage `ifed.notebook.activeNoteId` (notebookStorage.ts:5) |
| SHELL-43 | button | Export, aria-label/title "Export as PDF" | src/components/notebook/NoteEditor.tsx:162-163 | |
| SHELL-44 | metric | Save status "Saving" / "Saved" / "Save failed" | src/components/notebook/NoteEditor.tsx:191,197,200 | |
| SHELL-45 | toolbar | Block type dropdown (title "Block type"; options incl. "Paragraph") | src/components/notebook/NoteToolbar.tsx:50,61 | ToolbarDropdown (ToolbarDropdown.tsx:29-41, has "Close" aria button) |
| SHELL-46 | button | Toolbar buttons "Bold", "Italic", "Bullet list", "Ordered list", "Task list", "Quote", "Undo", "Redo" | src/components/notebook/NoteToolbar.tsx:76,82,91,97,103,109,163,169 | label becomes title + aria-label (:191-192) |
| SHELL-47 | toolbar | Dropdowns "Font family", "Font size" | src/components/notebook/NoteToolbar.tsx:117,142 | |
| SHELL-48 | section | AI panel `<aside aria-label="AI assistant">` | src/components/AiPanel.tsx:381-574 | **data-ai-panel** attribute (:393) is read by SelectionExplainButton.tsx:21. localStorage `ifed.panel.chat` (:68) and `ifed.ai.model` (src/lib/aiModelStore.ts:8). Escape closes (:360) |
| SHELL-49 | button | Mobile backdrop aria-label "Close AI panel" | src/components/AiPanel.tsx:383-384 | |
| SHELL-50 | section | AI panel header: {req.title ?? "AI"} + mode tag "Explain" / "Chat" / "Answer" | src/components/AiPanel.tsx:413-420 | |
| SHELL-51 | toggle | Model switch group aria-label "AI model": "Opus" / "Haiku" (titles "Opus 5.5: deeper answers", "Haiku 5.5: faster answers") | src/components/AiPanel.tsx:421-439 | aria-pressed |
| SHELL-52 | toggle | Previous chats, aria/title "Previous chats" / "Back to the chat" | src/components/AiPanel.tsx:443-455 | Chat mode only; renders ChatList (:482-485) |
| SHELL-53 | button | aria/title "Open the chat" | src/components/AiPanel.tsx:457-465 | Answer/explain mode |
| SHELL-54 | toggle | Expand, aria "Expand panel"/"Collapse panel", title "Widen the panel for long answers"/"Narrow the panel" | src/components/AiPanel.tsx:467-476 | |
| SHELL-55 | button | Close, aria-label "Close" | src/components/AiPanel.tsx:477 | |
| SHELL-56 | metric | Loading "Explaining from the vault…" / "Researching the vault and web…" | src/components/AiPanel.tsx:497-500 | |
| SHELL-57 | button | Error state "Retry" | src/components/AiPanel.tsx:507-512 | |
| SHELL-58 | metric | "Saved · {date}" cache line | src/components/AiPanel.tsx:519-524 | Only when answer came from cache |
| SHELL-59 | section | Verification strip "Figures checked" + "Show original"/"Show revised" toggle | src/components/AiVerification.tsx:90-146 | Behind `AI_VERIFY_UI` flag (AiPanel.tsx:518) |
| SHELL-60 | section | Verification detail "{n} figures to review" / "Figures to review", rows "Page data …", "Stated …", "Recomputed …", "Calculator …" | src/components/AiVerification.tsx:179-240 | |
| SHELL-61 | section | Answer body (Markdown) | src/components/AiPanel.tsx:541 | `[S:..]` tags become book links that open SourcePanel |
| SHELL-62 | button | "Copy to my answer" / "Copied to your answer" | src/components/AiPanel.tsx:547-553 | Writes into the originating QuestionField |
| SHELL-63 | button | "Regenerate", title "Run a fresh answer and replace the saved one" | src/components/AiPanel.tsx:557-563 | |
| SHELL-64 | section | Chat log `role="log" aria-live="polite"` | src/components/AiChat.tsx:524 | Rendered inside AI panel when mode = chat (AiPanel.tsx:487) |
| SHELL-65 | metric | "Opening the chat…" + empty-state intros (tutor / study companion / page Q&A variants) | src/components/AiChat.tsx:528,535-544 | Copy is inline; variant depends on tutor/shelf/books flags |
| SHELL-66 | toggle | Chat mode group aria-label "Chat mode": "Tutor" / "Ask" | src/components/AiChat.tsx:99-117,626 | Only when `shelf && !tutorSeed` |
| SHELL-67 | toggle | Chat model group aria-label "AI model": "Opus" / "Haiku" | src/components/AiChat.tsx:123-140,625 | |
| SHELL-68 | button | Per-message "Copy"/"Copied" (title "Copy the answer"), "Retry", "Edit question", error "Send again"/"Edit and resend" | src/components/AiChat.tsx:569,579-600 | |
| SHELL-69 | input | Chat textarea aria-label "Your question", placeholders "Your answer, or a topic to learn (type @ to reference a book)" / "Ask a question (type @ to reference a book)" / "Ask a question" | src/components/AiChat.tsx:663-676 | Enter sends, Shift+Enter newline; `@` opens Books listbox (:640, aria-label "Books") |
| SHELL-70 | button | Send, aria-label "Send", title "Send (Enter)" | src/components/AiChat.tsx:680-683 | |
| SHELL-71 | button | "Show the answer" | src/components/AiChat.tsx:689-699 | Tutor mode only |
| SHELL-72 | button | "New chat" | src/components/AiChat.tsx:702-708 | |
| SHELL-73 | section | ChatList: "New chat", search input (placeholder/aria "Search chats"), nav "Saved chats", states "Sign in to save your chats." / "Loading chats" / "No chat title matches." / "Your chats appear here after the first question.", rename (aria "Chat title", "Save title"), delete ("Delete this chat?", "Delete", "Cancel", aria "Rename {title}"/"Delete {title}") | src/components/learn/ChatList.tsx:51-135 | |
| SHELL-74 | section | Source panel `<aside aria-label="Source in the book">`: eyebrow "Source", {book}, {chapter}, page line, "Opening the book…", "Finding the page…" | src/components/SourcePanel.tsx:65-93 | ErrorBoundary compact (AppShell.tsx:234-236). Escape closes (:54) |
| SHELL-75 | button | aria-label "Close the source" | src/components/SourcePanel.tsx:83 | |
| SHELL-76 | button | Floating "Explain using AI" over a text selection | src/components/SelectionExplainButton.tsx:88-109 | Opens AI panel mode "explain", title "Explanation". Ignores selections inside `input, textarea, [contenteditable='true'], [data-ai-panel], [data-notebook], button` (:21) and outside `main` (:23) |
| SHELL-77 | toggle | Page outline toggle, aria "Open page outline"/"Close page outline" | src/components/PageTOC.tsx:164-167 | localStorage `ifed.toc.open` (:12). Shown when >= 2 headings (MIN_HEADINGS :13) |
| SHELL-78 | section | Page outline `nav aria-label="Page outline"`, heading "On this page", one button per heading (title = heading text) | src/components/PageTOC.tsx:180-211 | Built from visible `main h1, main h2`. Assigns `id="toc-heading-N"` to headings without an id (:58-60). Changing an h1/h2 to another tag removes it from the outline |
| SHELL-79 | section | Definition sidebar (per page, see SHARED-30) | src/components/individual/DefinitionPanel.tsx | Mounted by each page, not by AppShell |
| SHELL-80 | section | Tour overlay (see Tours section) | src/components/tour/TourOverlay.tsx | Mounted at AppShell.tsx:238. Auto-starts Welcome tour once per version |
| SHELL-81 | note | No `/benchmarks` route or sidebar exists in AppShell or App.tsx | src/App.tsx:95-145 | The benchmark block now lives in DefinitionPanel "Against its industry and sector" (SHARED-34). ApiStatusBadge is not rendered anywhere (removed chrome) |

---

## `/` Landing (`src/LandingPage.tsx`, `src/components/HeroLiveData.tsx`, `src/components/LandingReviews.tsx`)

Landing marketing copy is inline JSX. Treat it as owner copy: keep every string verbatim.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| LAND-01 | section | Root `div.landing-root` + inline `<style>` (fonts, `.fade-up`, `.aurora`, `.btn-gold`, `.btn-outline`, `.step-card`, `.faq-item`, `.founder-card`, `.ticker-wrap`, `.hide-mobile`, `.hero-grid`, `.about-grid`) | src/LandingPage.tsx:147-222 | The inline `.btn-gold/.btn-outline` override the Tailwind component classes on this page only. Reduced-motion block :210-213 |
| LAND-02 | section | Fixed nav, frosts after 40px scroll | src/LandingPage.tsx:225-246 | |
| LAND-03 | link | Logo (size 30, idSuffix "nav") | src/LandingPage.tsx:233 | |
| LAND-04 | link | Nav anchors "How It Works", "Features", "Our Story", "FAQ" | src/LandingPage.tsx:236-238 | href derived from label: `#how-it-works`, `#features`, `#our-story`, `#faq`. Section ids must match (LAND-13/16/22/27). hide-mobile |
| LAND-05 | button | "Sign In" | src/LandingPage.tsx:242 | `window.location.href = "/auth"` |
| LAND-06 | button | "Get Started" | src/LandingPage.tsx:243 | handleStart → /auth |
| LAND-07 | section | Hero (aurora, grain, guide lines) | src/LandingPage.tsx:249-285 | Parallax disabled under reduced motion |
| LAND-08 | section | H1 "Invest like you understand what you own." ("understand" gold italic) | src/LandingPage.tsx:260-264 | |
| LAND-09 | section | Hero lede "IntrinsicFinEd turns walls of financial data into plain-language explanations, …" | src/LandingPage.tsx:266-268 | |
| LAND-10 | button | "Start analyzing free →" | src/LandingPage.tsx:271 | → /auth |
| LAND-11 | button | "Learn the framework" | src/LandingPage.tsx:272 | → /guide |
| LAND-12 | chart | HeroLiveData panel, tabs (role tablist aria-label "Live data from the workspace"): "Economy", "Sectors", "Valuation"; status "Live"/"Loading"/"Offline" | src/components/HeroLiveData.tsx:33-35,309-327 | Rendered at LandingPage.tsx:279, hide-mobile. Auto-rotates tabs (setInterval :219). Fetches fetchEconomicResult + fetchSectorMetricsResult (:200) |
| LAND-12a | chart | Economy tab: SVG line chart of 10Y minus 2Y spread, dashed reference at 0 labelled "inversion"; reading "{x}%" + "10Y minus 2Y Treasury spread"; note; "Source: FRED · Federal Reserve Bank of St. Louis" | src/components/HeroLiveData.tsx:342-354 | Axis labels are SVG `<text>` (:108,113,123) |
| LAND-12b | chart | Sectors tab: horizontal bars of ROIC minus WACC by sector (aria-label "Return on invested capital minus weighted average cost of capital, by sector"); reading "{n}/{m}" + "sectors earning above their cost of capital"; note; source line with as-of | src/components/HeroLiveData.tsx:156-170,357-371 | |
| LAND-12c | chart | Valuation tab: Shiller CAPE line with "median" reference; reading "{x}x" + "Shiller CAPE (PE10)"; note; "Source: Shiller dataset · monthly" | src/components/HeroLiveData.tsx:374-391 | |
| LAND-12d | metric | Loading "Pulling live figures from the analysis engine"; offline "Live data is unavailable right now." / "Rather than draw a chart from invented numbers, this panel stays empty." | src/components/HeroLiveData.tsx:330-340 | Never shows mock data |
| LAND-13 | section | Ticker strip: 8 items ("FRED Macro Data" … "No Paywall"), doubled for loop | src/LandingPage.tsx:288-301 | Array inline at :292 |
| LAND-14 | section | `#how-it-works`: eyebrow "The Framework", H2 "Five stages, top down: from the economy to a single share." | src/LandingPage.tsx:304-311 | |
| LAND-15 | section | Step cards x5 from `STEPS` (number, icon, subtitle, title, description) | src/LandingPage.tsx:17-84,313-333 | STEPS: 5 items, inline owner copy |
| LAND-16 | section | `#features`: eyebrow "Why IntrinsicFinEd", H2 "Most platforms hand you data. We hand you understanding.", paragraph | src/LandingPage.tsx:344-354 | |
| LAND-17 | button | "Start for free →" | src/LandingPage.tsx:355 | → /auth |
| LAND-18 | section | Feature list x6 from `FEATURES` (h4 title + p) | src/LandingPage.tsx:86-93,358-370 | FEATURES: 6 items |
| LAND-19 | section | Reviews `section#reviews aria-label="Reviews"`: eyebrow "Reviews", H2 "In their own words." | src/components/LandingReviews.tsx:89-106 | Rendered at LandingPage.tsx:380 |
| LAND-20 | section | Review carousel: 5 slides (stars aria "Rated 5 out of 5 stars", quote, name, date) | src/components/LandingReviews.tsx:13-41,143-165 | REVIEWS: 5 items (inline owner copy). Track is focusable, scroll-snap |
| LAND-21 | button | "Previous review", "Next review", dots "Go to review {n}" (aria-current) | src/components/LandingReviews.tsx:120-139,171-177 | |
| LAND-22 | section | `#our-story`: founder portrait `/founder.jpg` (alt "Zaki Mir, founder of IntrinsicFinEd"), fallback monogram "ZM", card "Zaki Mir" / "Founder" | src/LandingPage.tsx:388-415 | img onError swaps to monogram |
| LAND-23 | section | Eyebrow "Our Story", H2 "Built by an investor who started with his mistakes.", 2 paragraphs, blockquote, closing paragraph | src/LandingPage.tsx:419-443 | Founder names are allowed here (user-facing story, not author attribution) |
| LAND-24 | section | `#access`: eyebrow "Free for Everyone", H2 "Financial literacy shouldn't sit behind a paywall.", paragraph | src/LandingPage.tsx:450-466 | |
| LAND-25 | button | "Start analyzing free →", "Read the docs" | src/LandingPage.tsx:469-470 | → /auth, → /guide |
| LAND-26 | metric | Stats x4: "360,000+" Company-years of financials, "31,000+" Tickers covered, "164" Industries tracked, "13" Years of history per company | src/LandingPage.tsx:474-486 | Inline array |
| LAND-27 | section | `#faq`: eyebrow "Common Questions", H2 "The questions everyone asks first." | src/LandingPage.tsx:492-499 | |
| LAND-28 | toggle | FAQ `<details>` x3: "Is it really free?", "Where does the data come from?", "Is this financial advice?" | src/LandingPage.tsx:502-545 | Native details/summary. Answer 2 has 5 external links (FRED, NBER, SEC EDGAR, Shiller, NYU Stern) :522-531 |
| LAND-29 | section | `#get-started`: eyebrow "Get started today", H2 "Ready to invest with conviction?" | src/LandingPage.tsx:551-560 | |
| LAND-30 | button | "Start analyzing free →", "Learn the framework" | src/LandingPage.tsx:562-563 | |
| LAND-31 | link | Footer: Logo (idSuffix "footer"); links "How It Works" (/#how-it-works), "Features" (/#features), "Docs" (/guide), "Terms", "Privacy", "Contact" (mailto) | src/LandingPage.tsx:569-584 | |
| LAND-32 | section | "© 2026 IntrinsicFinEd. Free for everyone. Not financial advice." | src/LandingPage.tsx:586-588 | |

---

## `/auth` (`src/pages/AuthPage.tsx`, `src/SignInForm.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| AUTH-01 | section | Left quote panel (lg only): "I" tile + "Intrinsic"/"FinEd" wordmark | src/pages/AuthPage.tsx:41-49 | |
| AUTH-02 | section | Eyebrow "A small thought" + rotating quote (text, ", {author}", source) | src/pages/AuthPage.tsx:52-64 | QUOTES from src/lib/quotes.ts (export `QUOTES`, 28 items, owner copy, keeps author/source). Rotates every 8000 ms unless reduced motion (:6,13-20) |
| AUTH-03 | section | Progress dots, one per quote | src/pages/AuthPage.tsx:67-77 | aria-hidden |
| AUTH-04 | metric | Stats "5" Stages, "100%" Free, "Source" Open | src/pages/AuthPage.tsx:79-92 | |
| AUTH-05 | section | "Educational tool, not financial advice. Always verify primary filings before making decisions with real money." | src/pages/AuthPage.tsx:95-98 | |
| AUTH-06 | button | "Back" (aria-label "Back to landing") | src/SignInForm.tsx:40-46 | navigate("/") |
| AUTH-07 | section | Eyebrow "Welcome Back"/"Create Account"; H1 "Pick up where you left off." / "Start analyzing with conviction."; lede (two variants) | src/SignInForm.tsx:59-78 | flow state signIn/signUp |
| AUTH-08 | input | "Email", id `email`, type email, placeholder "you@example.com" | src/SignInForm.tsx:84-96 | |
| AUTH-09 | input | "Password", id `password`, placeholder "••••••••" | src/SignInForm.tsx:98-108 | autocomplete switches by flow |
| AUTH-10 | button | Submit "Sign in →"/"Create account →" (busy "Signing in..."/"Creating account...") | src/SignInForm.tsx:111-124 | Errors via toast (:27-31) |
| AUTH-11 | button | "Don't have an account? Sign up instead" / "Already have an account? Sign in instead" | src/SignInForm.tsx:130-136 | |
| AUTH-12 | button | "Continue anonymously" (after "or" divider) | src/SignInForm.tsx:141-163 | Clears `ifed.tour.welcome.done` (clearTourDone) before anonymous sign-in, so the Welcome tour auto-starts |
| AUTH-13 | section | "By continuing you agree this isn't financial advice. It's an educational tool." | src/SignInForm.tsx:165-167 | |

---

## `/guide` public (`src/pages/PublicGuide.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| PGUIDE-01 | link | Header Logo (aria-label "Home", idSuffix "guide-nav") | src/pages/PublicGuide.tsx:26-28 | |
| PGUIDE-02 | link | "Sign in", "Get started" | src/pages/PublicGuide.tsx:30-35 | → /auth |
| PGUIDE-03 | section | Eyebrow "Guide", H1 "How IntrinsicEd works" | src/pages/PublicGuide.tsx:41-44 | |
| PGUIDE-04 | definition-set | Guide body: one `<section id={slug}>` per guide file | src/components/onboarding/GuideContent.tsx:36-45 | Owner copy, frozen: src/lib/guideContent.ts export `GUIDE_SECTIONS` (15 sections, ORDER :14-30) from src/content/guide/01..15-*.md. Section ids are deep-link anchors (`/app/guide#tool-ai` etc.) and must survive |
| PGUIDE-05 | section | "Ready to try it for yourself?" + "Get started" | src/pages/PublicGuide.tsx:48-53 | |
| PGUIDE-06 | section | "© 2026 IntrinsicFinEd. Free for everyone. Not financial advice." | src/pages/PublicGuide.tsx:56-60 | |
| PGUIDE-07 | note | Hash scroll on load | src/pages/PublicGuide.tsx:14-20 | `document.getElementById(hash)` |

---

## `/terms` (`src/pages/TermsPage.tsx`, `src/components/LegalLayout.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| TERMS-01 | link | Header: Logo (aria "Home", idSuffix "legal-nav"), "Terms", "Privacy", "Get started" | src/components/LegalLayout.tsx:26-37 | Shared with /privacy |
| TERMS-02 | section | Eyebrow "Legal", H1 "Terms of service", "Last updated 14 July 2026", lede | src/components/LegalLayout.tsx:40-46; src/pages/TermsPage.tsx:6-10 | Sets document.title `IntrinsicFinEd - Terms of service` |
| TERMS-03 | section | Legal body: 16 numbered `<h2>` sections ("1. Who we are, and what you are agreeing to" … "16. Contact"), 21 `<p>`, 14 `<li>`, 1 `.callout` | src/pages/TermsPage.tsx:11-178 | Owner copy, frozen. Styled by the inline `.legal-body` stylesheet (LegalLayout.tsx:48-67): h2, h3, p, ul, li, strong, a, `.callout` |
| TERMS-04 | link | In-body links: /privacy, mailto x3 | src/pages/TermsPage.tsx:18,55,140,175 | |
| TERMS-05 | section | "Questions about this page?" + "Email us" (mailto) | src/components/LegalLayout.tsx:69-72 | |
| TERMS-06 | link | Footer "© 2026 IntrinsicFinEd. Free and open. Not financial advice." + "Home", "Guide", "Terms", "Privacy" | src/components/LegalLayout.tsx:75-86 | |

## `/privacy` (`src/pages/PrivacyPage.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| PRIV-01 | section | LegalLayout chrome (TERMS-01, -05, -06) | src/components/LegalLayout.tsx | |
| PRIV-02 | section | H1 "Privacy policy", "Last updated 14 July 2026", lede | src/pages/PrivacyPage.tsx:6-10 | |
| PRIV-03 | section | Legal body: 13 numbered `<h2>` ("1. Who is responsible for your data" … "13. Contact"), 4 `<h3>` ("Account information", "The work you do on the site", "Technical information", "Storage on your own device"), 19 `<p>`, 21 `<li>` | src/pages/PrivacyPage.tsx:11-170 | Owner copy, frozen |
| PRIV-04 | link | /terms link, mailto x3 | src/pages/PrivacyPage.tsx:14,16,120,169 | |

---

## `/app` Dashboard (`src/pages/Dashboard.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| DASH-01 | section | SectionHeader eyebrow "Workspace", H1 "Welcome back." (signed in with email) / "Welcome." | src/pages/Dashboard.tsx:71-74 | subtitle passed but not rendered (SHARED-01) |
| DASH-02 | button | "Refresh data" / "Refreshing" (title "Run data/daily_update.py to pull new fiscal-year data from yfinance") | src/pages/Dashboard.tsx:80-85,223-292 | **DEV builds only** (`import.meta.env.DEV`). Toasts "Financial data refreshed", "Daily update finished with errors", "Couldn't reach API, is the FastAPI server running on :8000?", "Refreshing financials from yfinance..." |
| DASH-03 | tooltip | HelpBadge topic `refreshData` | src/pages/Dashboard.tsx:83 | DEV only. See SHARED-40 |
| DASH-04 | section | Getting-started banner: "New here? Start with a quick tour" + "A one-minute walk through the workspace, or read the plain-language guide." | src/pages/Dashboard.tsx:125-186 | localStorage `ifed.onboarding.dashboardBanner.dismissed` = "1" hides it (:31,128,138) |
| DASH-05 | button | "Take the tour" | src/pages/Dashboard.tsx:167-170 | startWelcomeTour() |
| DASH-06 | link | "How it works" | src/pages/Dashboard.tsx:171-174 | /app/guide |
| DASH-07 | button | Dismiss (aria-label "Dismiss") | src/pages/Dashboard.tsx:175-182 | |
| DASH-08 | section | "Quote of the day": blockquote, author, " · {source}" | src/pages/Dashboard.tsx:188-221 | getQuoteOfTheDay() from src/lib/quotes.ts (QUOTES, 28 items, owner copy) |
| DASH-09 | section | Investment Policy Statement card: title "Investment Policy Statement", summary line ("{risk} · {n}-year horizon · every thesis gets judged against this" or "Write down your objectives and constraints before you analyze a single stock.") | src/components/PolicyCard.tsx:69-91 | Collapsed by default, aria-expanded. Convex `api.policy` |
| DASH-10 | section | IPS intro "Professionals write the policy before the analysis (Reilly & Brown, Ch.2). …" | src/components/PolicyCard.tsx:95-99 | Open state only |
| DASH-11 | input | "Objectives" textarea (placeholder "What is this money for, and what return does that goal actually need?") | src/components/PolicyCard.tsx:101-110 | |
| DASH-12 | input | "Constraints & exclusions" textarea | src/components/PolicyCard.tsx:111-120 | |
| DASH-13 | input | "Risk tolerance" select: "Conservative, protecting capital comes first", "Balanced, growth with a real drawdown limit", "Aggressive, long horizon, tolerant of deep swings" | src/components/PolicyCard.tsx:9-13,123-136 | |
| DASH-14 | input | "Time horizon (years)" number 0-80 | src/components/PolicyCard.tsx:137-147 | |
| DASH-15 | input | "Liquidity needs" text (placeholder "Cash you may need within 2 years") | src/components/PolicyCard.tsx:148-157 | |
| DASH-16 | input | "Tax situation" text | src/components/PolicyCard.tsx:159-168 | |
| DASH-17 | button | "Save policy" / "Saving…" / "Saved"; error "Could not save. Are you signed in?" | src/components/PolicyCard.tsx:169-187 | |
| DASH-18 | section | PrinciplesBlock topic `workspace` | src/pages/Dashboard.tsx:96-98 | See SHARED-20. Owner copy src/content/principles/workspace.md |
| DASH-19 | link | Stage cards grid: "Stage 01" Economic Analysis, "Stage 02" Sector Analysis, "Stage 03" Industry Analysis, "Stage 04" Comparative Stock Analysis, "Stage 05" Individual Stock Analysis | src/pages/Dashboard.tsx:33-64,100-120 | **data-tour="dash-stages"** on the grid (:100). Welcome tour step 2 |
| DASH-20 | note | No Final Review card exists | src/pages/Dashboard.tsx:33-64 | Welcome tour step 5 targets `[data-tour="dash-final-review"]`; no element carries it, so that step always falls back to centered. Removed on purpose (CLAUDE.md "Removed chrome") |

---

## `/app/economic` (`src/pages/EconomicPage.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| ECON-01 | section | SectionHeader eyebrow "Stage 01", H1 "Economic Analysis" | src/pages/EconomicPage.tsx:80-85 | |
| ECON-02 | button | PageTourButton "Show me this page" (tourId economic) | src/pages/EconomicPage.tsx:84; src/components/onboarding/PageTourButton.tsx:15-26 | |
| ECON-03 | section | StageGoalPanel stage economic | src/pages/EconomicPage.tsx:87 | SHARED-02. Owner copy `STAGE_GOALS.economic` (src/lib/connectionsCopy.ts:29-46) |
| ECON-04 | section | DataStatusBanner | src/pages/EconomicPage.tsx:90 | Only when `!isLive`. SHARED-03 |
| ECON-05 | section | PrinciplesBlock topic `economic` | src/pages/EconomicPage.tsx:92 | SHARED-20; src/content/principles/economic.md |
| ECON-06 | section | H2 "Understand the Economy First" + intro paragraph "Before reading any single metric, build the working model …" | src/pages/EconomicPage.tsx:95-104 | h2 feeds PageTOC |
| ECON-07 | link | DefinitionLink prominent "How the economy works" | src/pages/EconomicPage.tsx:105-107 | Opens definition 670 (ECON_PANEL_OFFSET + 70, panel-only concept file) |
| ECON-08 | deck | QualitativeBlock economic/global, onlyTitles ECON_UNDERSTAND_TITLES, storageSuffix `understand` | src/pages/EconomicPage.tsx:108-117 | 2 groups: "Understand the Economy First" (6 q), "How the Big-Player Economies Work" (5 q). Owner copy src/lib/questions.ts `QUALITATIVE_QUESTIONS.economic`, titles :11-14. localStorage `ifed.qual.open.economic.understand`. SHARED-10 |
| ECON-09 | section | Fed model panel: eyebrow "Equities vs bonds · Fed model", H2 "Earnings Yield vs 1-Year Treasury", spread summary "{±x}pp spread" | src/components/FedModelSection.tsx:88-112 | Wrapper **data-tour="econ-fed-model"** (EconomicPage.tsx:120). Collapsed by default. Skeleton "Loading Fed model" while loading (:124) |
| ECON-10 | button | Define (aria "Read the Earnings Yield vs 1-Year Treasury definition", title "Definition") | src/components/FedModelSection.tsx:114-124 | Opens def 664 |
| ECON-11 | metric | Stats: "Earnings yield (trailing)", "Earnings yield (forward)", "1Y Treasury (DGS1)", "Spread (trailing)", "S&P 500 PE (price/EPS)", "S&P 500 EPS (trailing) · {asOf}", "S&P 500 EPS (projected · +{g}%)" | src/components/FedModelSection.tsx:128-148 | Fallback note "The earnings-yield snapshot draws on published S&P 500 earnings …" (:149-154) |
| ECON-12 | chart | LineChart: X period (year ticks), Y "%"; series "1Y Treasury", "Earnings yield (trailing)", "Earnings yield (forward)" (dashed); Legend; recession bands + RecessionLegend | src/components/FedModelSection.tsx:156-208 | |
| ECON-13 | section | S&P 500 panel: eyebrow "Market inputs · S&P 500 valuation", H2 "S&P 500 Fair Value & Implied Return", summary "{±x}% vs fair value" | src/components/Sp500ValuationPanel.tsx:35-59 | Wrapper **data-tour="econ-sp500"** (EconomicPage.tsx:128). Skeleton "Loading S&P 500 valuation" |
| ECON-14 | button | Define (aria "Read the S&P 500 Fair Value and Implied Return definition") | src/components/Sp500ValuationPanel.tsx:61-71 | Opens def 665 |
| ECON-15 | metric | Stats: "Index price", "S&P 500 earnings (trailing)", "Implied return", "Implied ERP", "Risk-free (DGS10)", "Expected growth", "Cash payout", "Terminal growth", "Fair value @ {ERP} ERP", "Over / under vs price" | src/components/Sp500ValuationPanel.tsx:74-92 | |
| ECON-16 | table | "5-Year Earnings Projection": columns Year, Projected EPS, Cash to shareholders, PV @ implied return; rows "Year {n}" + "Terminal" | src/components/Sp500ValuationPanel.tsx:94-131 | Only when projection rows exist |
| ECON-17 | section | Verdict sentence (cheap / expensive / "Fair value unavailable, …") | src/components/Sp500ValuationPanel.tsx:134-151 | |
| ECON-18 | section | H2 "Metrics" | src/pages/EconomicPage.tsx:136-140 | Wrapper **data-tour="econ-metrics"** (:136) |
| ECON-19 | section | 10 metric group headings (h3) from ECON_METRIC_GROUPS: "Growth and Inflation: Where the Cycle Stands", "Rates and Liquidity: How Tight Money Is", "Jobs and Households: Strength of Consumer Spending", "Industry and Housing: Real-Economy Build or Cutback", "Credit and Banking: Whether Lending Is Flowing", "Trade and the Dollar: Global Pressure on US Earnings", "Commodities: Global Demand and Input-Cost Signals", "Market Valuation and Sentiment: Is the Economy Already Priced In", "Policy and Geopolitical Risk: Uncertainty Over the Outlook", "Long-Run Structure: The Economy's Growth Ceiling" | src/lib/economicDefinitions.ts:166-177; rendered src/pages/EconomicPage.tsx:143-145 | |
| ECON-20 | definition-set | Metric dropdowns, one per number in the groups except 13 and the panel-only set | src/pages/EconomicPage.tsx:147-170 | 59 dropdowns (60 group numbers minus #13, which renders as ECON-21). Owner copy: src/lib/economicDefinitions.ts `ECONOMIC_METRIC_DEFS` from src/content/economic/*.md (70 numbered files + 00-INDEX.md). Panel-only set `ECON_PANEL_ONLY` = {57-65, 70} (:162). Each dropdown = SHARED-11..16 |
| ECON-21 | section | Treasury Yields dropdown (#13): title "Treasury Yields", "{freq} · {n} maturities · as of {yyyy-mm}", latest "{3M/1Y/2Y/10Y} {x}%" | src/components/TreasuryYieldsSection.tsx:56-88 | Wrapper **data-tour="econ-treasury"** (EconomicPage.tsx:150). `id="metric-body-treasury-yields"` (:53) |
| ECON-22 | button | Define (aria "Read the Treasury Yields definition") | src/components/TreasuryYieldsSection.tsx:90-99 | def 613 |
| ECON-23 | toggle | Maturity switch group aria-label "Treasury maturity": "3M", "1Y", "2Y", "10Y" | src/components/TreasuryYieldsSection.tsx:22-27,104-127 | aria-pressed |
| ECON-24 | chart | MetricBlock for the selected maturity + MetricQuestions | src/components/TreasuryYieldsSection.tsx:128-130 | SHARED-13, SHARED-15 |
| ECON-25 | section | Commodities: eyebrow "Commodities · {n} series", H2 "Commodity Prices + 12-Month Rolling Volatility", sub "Monthly prices from FRED + Yahoo Finance · dashed red line shows annualised log-return volatility …" | src/components/CommoditiesGrid.tsx:42-52 | Wrapper **data-tour="econ-commodities"** (EconomicPage.tsx:179). Only when commodities exist |
| ECON-26 | chart | Commodity card per series: label (button opens def when mapped: Copper 657, Gold 658, Silver 659, Wheat 660, WTI Crude 661, Brent Crude 662, Henry Hub NatGas 663, Heavy Trucks 615), "{ticker} · {unit}", latest, "▲/▼ {x}%"; mini chart price line + dashed vol line (two hidden Y axes) or price area | src/components/CommoditiesGrid.tsx:24-31,62-160 | Tooltip names {label} and "12M Vol". Gradient id `grad-{label}` |
| ECON-27 | toggle | "hide vol" / "show vol"; footer "vol₁₂ₘ {x}%" | src/components/CommoditiesGrid.tsx:149-160 | |
| ECON-28 | section | H2 "Verdict" + "Answer these ten and you have the sector call. …" | src/pages/EconomicPage.tsx:184-192 | **data-tour="econ-verdict"** (:184), not targeted by any tour (orphan, keep) |
| ECON-29 | deck | Sector Verdict deck, storageSuffix `verdict` | src/pages/EconomicPage.tsx:193-200 | 1 group "Sector Verdict: The Questions That Decide" (11 q). questions.ts `ECON_VERDICT_TITLE` :5. dataContext includes sector Value Scores + rotation ranking |
| ECON-30 | deck | Exclusion deck + intro "The verdict names the sectors to pursue. …", storageSuffix `exclusion` | src/pages/EconomicPage.tsx:201-212 | 1 group "Exclusion Verdict: Sectors That Are Out" (4 q). `ECON_EXCLUSION_TITLE` :18 |
| ECON-31 | deck | Bottom bank, header "Qualitative" / "Frameworks & Open Questions" | src/pages/EconomicPage.tsx:215-222 | 25 remaining groups (29 economic groups minus verdict, exclusion, 2 understand). localStorage `ifed.qual.open.economic` |
| ECON-32 | section | NextStagePanel page economic: sector links ordered by rotation ranking, else 11 sectors + note | src/pages/EconomicPage.tsx:225-228 | SHARED-25 |
| ECON-33 | section | DefinitionPanel (no props) | src/pages/EconomicPage.tsx:230 | SHARED-30 |

---

## `/app/credit` (`src/pages/CreditBankingPage.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| CRED-01 | section | SectionHeader eyebrow "Stage 01b", H1 "Credit & Banking" | src/pages/CreditBankingPage.tsx:61-65 | No PageTourButton; no tour for this page (pathToTourId returns undefined) |
| CRED-02 | section | StageGoalPanel stage credit | src/pages/CreditBankingPage.tsx:67 | `STAGE_GOALS.credit` |
| CRED-03 | deck | Connect deck "Connect the Economy to Credit Conditions", defaultOpen, storageSuffix `connect` | src/pages/CreditBankingPage.tsx:69-79 | 1 group, 3 q. Owner copy src/lib/connectQuestions.ts `CONNECT_QUESTIONS.credit` / `buildConnectDeck("credit")`. localStorage `ifed.qual.open.credit.connect` |
| CRED-04 | section | DataStatusBanner | src/pages/CreditBankingPage.tsx:82 | when !isLive |
| CRED-05 | section | PrinciplesBlock topic `credit` | src/pages/CreditBankingPage.tsx:84 | src/content/principles/credit.md |
| CRED-06 | section | H2 "Metrics" | src/pages/CreditBankingPage.tsx:86-90 | |
| CRED-07 | definition-set | 17 MetricDropdowns, section credit, panelOffset 700 | src/pages/CreditBankingPage.tsx:92-105 | Owner copy src/lib/creditDefinitions.ts `CREDIT_METRIC_DEFS` from src/content/credit/01..17-*.md (+00-INDEX). SHARED-11..16 |
| CRED-08 | deck | Bottom bank "Frameworks & Open Questions" (excludes connect deck) | src/pages/CreditBankingPage.tsx:108-115 | `QUALITATIVE_QUESTIONS.credit`: 4 groups, 30 q |
| CRED-09 | section | NextStagePanel page credit (heading reuses economic) | src/pages/CreditBankingPage.tsx:118-121 | SHARED-25 |
| CRED-10 | section | DefinitionPanel | src/pages/CreditBankingPage.tsx:123 | |

---

## `/app/rotation` (`src/pages/SectorRotation.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| ROT-01 | section | SectionHeader eyebrow "Top-Down · Sector Rotation", H1 "Sector Rotation Matrix" | src/pages/SectorRotation.tsx:182-185 | |
| ROT-02 | button | PageTourButton "Show me this page" (rotation) | src/pages/SectorRotation.tsx:188 | |
| ROT-03 | tooltip | HelpBadge topic `rotationWeights` | src/pages/SectorRotation.tsx:189 | SHARED-40 |
| ROT-04 | button | "Fill from data" (titles "Waiting for economic data to load" / "Live data is unavailable, fill needs real readings" / "Set each row from the latest economic readings. …"); sr-only status lines | src/pages/SectorRotation.tsx:190-213 | Wrapper span **data-tour="rotation-autofill"** (:190). Disabled until live data. Toasts: success "Filled {n} of 47 metrics from the latest data" with Undo action, "Readings already match the latest data", error "No readings could be set, …" (:142-177) |
| ROT-05 | button | "Reset" | src/pages/SectorRotation.tsx:214-222 | Clears readings and weights |
| ROT-06 | section | Method panel: eyebrow "Method", H2 "How to use this matrix, and why it works", "Read"/"Hide" | src/pages/SectorRotation.tsx:228-250 | **data-tour="rotation-weights"** (:228). Collapsed by default (useState false) |
| ROT-07 | section | Method body: 3 paragraphs ("Read the Economic page, then set each metric …", "Why rotation: …", "Two refinements come from a monthly historical replay …") | src/pages/SectorRotation.tsx:251-285 | Inline owner copy |
| ROT-08 | table | "Each topic's share of the total score (updates with your weights)": columns Topic, Metrics, Weight, % of score; 9 rows | src/pages/SectorRotation.tsx:286-313 | From groupWeightShares |
| ROT-09 | section | Ranked strip "Ranked sectors" (+ ",  set metric directions below to compute" when empty) | src/pages/SectorRotation.tsx:319-321 | **data-tour="rotation-ranked"** (:319). `sticky top-16 z-30` depends on the 64px header |
| ROT-10 | metric | Conviction badge "High conviction" / "Moderate conviction" / "Low conviction" (title explains 24/12 thresholds) | src/pages/SectorRotation.tsx:323-343 | Only when any reading set |
| ROT-11 | toggle | "Adjust for coverage" switch (role switch, aria-checked) | src/pages/SectorRotation.tsx:344-363 | localStorage `ifed.rotation.normalized` (default on; "0" = off) |
| ROT-12 | link | Ranked sector chips "{rank} {sector} {score}" x11 → /app/sector/{sector} | src/pages/SectorRotation.tsx:366-397 | Title shows % of attainable max when normalized |
| ROT-13 | table | Matrix: columns "Economic metric", "Wt" (with reset-weights icon button, title "Reset weights to sourced defaults"), "Now", then 11 sector codes CYC, FIN, IND, TEC, MAT, ENE, RE, COM, HC, STPL, UTL (each a link to /app/sector/{sector}) | src/pages/SectorRotation.tsx:401-437 | **data-tour="rotation-matrix"** (:401). min-width 980, horizontal scroll |
| ROT-14 | table | 9 group rows (eyebrow): "Rates & yield curve", "Credit & risk", "Inflation & commodities", "Growth & activity", "Labor & consumer", "Liquidity & money", "External & dollar", "Valuation", "Market & context" | src/pages/SectorRotation.tsx:440-449 | From src/lib/sectorRotation.ts `GROUPS` (:70) |
| ROT-15 | table | 47 metric rows; each `<tr id={metric.id}>` | src/pages/SectorRotation.tsx:450-528 | Row ids are hash targets for `/app/rotation#<id>` (:67-80, `target:` CSS class). Rows from src/lib/sectorRotation.ts `METRICS` (47, owner-sourced weights/impacts) |
| ROT-16 | link | Metric name via MetricTerm (opens def 600+ECON_LINK) or plain text when unmapped | src/pages/SectorRotation.tsx:462-470 | |
| ROT-17 | input | Weight number 0-5 per row (aria "{metric} weight"; title "Custom weight (default {n})" / "Edit weight (0-5)") | src/pages/SectorRotation.tsx:472-492 | localStorage `ifed.rotation.weights` |
| ROT-18 | toggle | Reading toggle per row: "▲" Rising, "●" Stable (title "Stable (carries its own tilt)" / "Stable (no effect for this metric)"), "▼" Falling | src/pages/SectorRotation.tsx:495,602-643 | aria-pressed. Click active to clear. localStorage `ifed.rotation.directions` (written via saveRotationDirections, rotationState.ts:97; also written from the Economic page ReadingPicker) |
| ROT-19 | table | Impact cells "+", "−" (U+2212), "·" per sector | src/pages/SectorRotation.tsx:497-527 | The "−" is U+2212, keep |
| ROT-20 | table | Footer row "Weighted score" with signed total + bar per sector | src/pages/SectorRotation.tsx:535-564 | |
| ROT-21 | table | Footer row "Rank" (top 3 gold, "n/a" when empty) | src/pages/SectorRotation.tsx:565-579 | |
| ROT-22 | section | DefinitionPanel with economic metric blocks + recession bands | src/pages/SectorRotation.tsx:585 | Sidebar shows the economic chart for clicked metric |

---

## `/app/sector` picker (`src/pages/IndustryPicker.tsx`, kind="sector")

Same component also serves `/app/industry` and `/app/comparative` (kind="industry"); those variants are noted where they differ.

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SPICK-01 | section | SectionHeader eyebrow "Stage 02", H1 "Sector Analysis" | src/App.tsx:100-111; src/pages/IndustryPicker.tsx:91-96 | Industry: "Stage 03"/"Industry Analysis"; comparative: "Stage 04"/"Comparative Stock Analysis" |
| SPICK-02 | button | PageTourButton "Show me this page" (picker) | src/pages/IndustryPicker.tsx:95 | |
| SPICK-03 | section | PrinciplesBlock topic `sector` (industry variant uses `industry`) | src/pages/IndustryPicker.tsx:98-100 | |
| SPICK-04 | section | H2 "Scorecard" | src/pages/IndustryPicker.tsx:102-111 | **data-tour="picker-scorecard"** (:103). Sector kind only, after sector metrics load |
| SPICK-05 | toggle | ScoreExplainer variant sector "How the sector Value Score works" | src/pages/IndustryPicker.tsx:113 | SHARED-50 |
| SPICK-06 | table | SectorMetricsTable (sector columns, questionSection sector) | src/pages/IndustryPicker.tsx:115 | SHARED-51 |
| SPICK-07 | input | "Search sectors" / "Search industries", id `sector-search` / `industry-search`, placeholder "Type to filter, e.g. Technology, Healthcare, Financials" (industry: "… Semiconductors, Insurance, Pharmaceuticals") | src/pages/IndustryPicker.tsx:119-136 | Wrapper **data-tour="picker-list"** (:119) |
| SPICK-08 | metric | "{filtered} of {total} sectors" (+ " · {n} sectors" when grouped) | src/pages/IndustryPicker.tsx:137-141 | |
| SPICK-09 | button | "Expand all" / "Collapse all" | src/pages/IndustryPicker.tsx:142-150 | Industry kind only (grouped) |
| SPICK-10 | link | Card per entry: {name}, "{n} listed companies", arrow | src/pages/IndustryPicker.tsx:242-270 | Links to {basePath}/{name} |
| SPICK-11 | toggle | Sector group (industry kind): h3 {sector}, "{n} industries · {n} companies", body `id="sector-{slug}"` | src/pages/IndustryPicker.tsx:190-240 | Collapsed by default; all open while searching |
| SPICK-12 | section | Empty "No sectors match "{query}"." | src/pages/IndustryPicker.tsx:272-280 | |
| SPICK-13 | section | DefinitionPanel | src/pages/IndustryPicker.tsx:179 | |

## `/app/sector/:sector` (`src/pages/SectorDetail.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SECT-01 | link | "Back to sectors" | src/pages/SectorDetail.tsx:133-136 | |
| SECT-02 | section | SectionHeader eyebrow "Sector Analysis", H1 {sector} | src/pages/SectorDetail.tsx:138-143 | |
| SECT-03 | button | PageTourButton "Show me this page" (sector) | src/pages/SectorDetail.tsx:142 | |
| SECT-04 | section | StageGoalPanel stage sector | src/pages/SectorDetail.tsx:145 | |
| SECT-05 | deck | Connect deck "Connect the Earlier Stages to This Sector", defaultOpen, storageSuffix `connect`, scope {sector} | src/pages/SectorDetail.tsx:147-157 | 1 group, 7 q. Owner copy `CONNECT_QUESTIONS.sector` (src/lib/connectQuestions.ts:53). localStorage `ifed.qual.open.sector.connect` |
| SECT-06 | section | DataStatusBanner | src/pages/SectorDetail.tsx:160 | |
| SECT-07 | toggle | Sector ETF chart: eyebrow "Index fund", "{sector} price chart" + {ticker}, latest "$x" | src/components/SectorPriceChart.tsx:61-81 | Collapsed; fetches on first open. Reset on sector change |
| SECT-08 | chart | LineChart: X period (year), Y "$" ; series {ticker} adjusted close; caption "{label} · Yahoo Finance · refreshed every 15 min · as of {date}"; empty "Price history for this sector's index fund is unavailable right now."; skeleton "Loading price history…" | src/components/SectorPriceChart.tsx:83-140 | |
| SECT-09 | section | PrinciplesBlock topic `sector` | src/pages/SectorDetail.tsx:164 | src/content/principles/sector.md |
| SECT-10 | section | H2 "Define This Sector First" + intro "Before judging any average, establish what this sector actually is: …" | src/pages/SectorDetail.tsx:166-175 | |
| SECT-11 | link | DefinitionLink prominent "How to read a sector" | src/pages/SectorDetail.tsx:176-178 | def 436 |
| SECT-12 | deck | Define deck, storageSuffix `define` | src/pages/SectorDetail.tsx:179-188 | 1 group "Define This Sector First" (7 q). `SECTOR_DEFINE_TITLE` questions.ts:22 |
| SECT-13 | section | Sector scorecard wrapper | src/pages/SectorDetail.tsx:191-212 | **data-tour="sector-scorecard"** (:191). Skeleton "Loading sector scorecard…"; PanelLoadError "sector scorecard" with Retry |
| SECT-14 | section | SectorMetricsPanel: eyebrow "Current-Year Fundamentals", H2 "Sector Scorecard", "{n} companies · FY{yyyy}" | src/components/SectorMetricsPanel.tsx:28-30,52-60 | SHARED-52 |
| SECT-15 | metric | "ROIC − WACC spread" card with verdict line and "{±x} pp" | src/components/SectorMetricsPanel.tsx:61-85 | Only when ROIC and WACC exist |
| SECT-16 | metric | Metric tiles grouped by `met.group` (eyebrow per group): MetricTerm label + value button (title "{sector} · {label}, click for history") | src/components/SectorMetricsPanel.tsx:86-138 | Rows come from backend `data.metrics` (count is backend-defined). Click opens history + Part 9 questions in sidebar |
| SECT-17 | section | GroupScorePanel: eyebrow "Value Discipline", H3 "Scorecard Verdict", "{sector} sector scores {x} / 100, ranking #{r} of {n} sectors." | src/components/GroupScorePanel.tsx:52-96 | **data-tour="group-score"** (:53), not targeted by any tour (orphan, keep). Score is a button opening the Value Score definition (title "What is the Value Score?") |
| SECT-18 | toggle | ScoreExplainer sector (inside GroupScorePanel) | src/components/GroupScorePanel.tsx:98 | SHARED-50 |
| SECT-19 | deck | Integrity questions: eyebrow "Integrity Questions", H4 "Do the numbers hold up?", deck storageSuffix `integrity` | src/components/GroupScorePanel.tsx:100-114 | Runtime deck from backend integrity checks (buildIntegrityDeck); count varies. Severity dots per question |
| SECT-20 | section | H2 "Industry Scorecard" (loading, error, ok variants) | src/pages/SectorDetail.tsx:214-235 | Skeleton "Loading industry scorecard…"; PanelLoadError "industry scorecard". ok wrapper **data-tour="sector-industries"** (:231) |
| SECT-21 | metric | "Excluded (<3 large-cap companies): {list}" | src/pages/SectorDetail.tsx:236-240 | When backend drops industries |
| SECT-22 | toggle | ScoreExplainer industry "How the industry Value Score works" | src/pages/SectorDetail.tsx:241-243 | |
| SECT-23 | table | SectorMetricsTable of industries in this sector; column headers link to /app/industry/{industry}; "Value Score" row opens industry def | src/pages/SectorDetail.tsx:244-252 | SHARED-51 |
| SECT-24 | section | Profit pool panel: eyebrow {PROFIT_POOL_COPY.title}, note, negative-profit warning | src/components/sector/ProfitPoolChart.tsx:233-245 | **data-tour="profit-pool"** (:234), not targeted (orphan, keep). Owner copy src/lib/industryDecksB.ts `PROFIT_POOL_COPY` (:694). PanelSkeleton while loading; PanelLoadError `WHAT.profitPool` |
| SECT-25 | chart | Profit pool SVG (role img, aria "Profit pool for the sector, bars sized by revenue share and operating margin"): bar width = revenue share, height = operating margin, zero line; per-bar `<title>` and aria-label; focusable bars; labels on large slices | src/components/sector/ProfitPoolChart.tsx:82-142 | |
| SECT-26 | section | Small-slice legend "{industry} ({share})" | src/components/sector/ProfitPoolChart.tsx:145-160 | |
| SECT-27 | table | Profit pool table: columns Industry (link), Revenue share (MetricTerm), Operating margin (MetricTerm), Profit share now, Profit share 5y ago | src/components/sector/ProfitPoolChart.tsx:162-218 | |
| SECT-28 | deck | Profit pool deck, storageSuffix `profitpool` | src/components/sector/ProfitPoolChart.tsx:247-257 | Runtime from src/lib/industryDecksB.ts `buildProfitPoolDeck`; only when non-empty |
| SECT-29 | deck | Bottom bank "Frameworks & Open Questions" (excludes define + connect) | src/pages/SectorDetail.tsx:270-277 | `QUALITATIVE_QUESTIONS.sector`: 6 remaining groups, 24 q |
| SECT-30 | section | NextStagePanel page sector: industry links ordered by profit share | src/pages/SectorDetail.tsx:279-283 | |
| SECT-31 | section | DefinitionPanel with seriesIndex | src/pages/SectorDetail.tsx:286 | |

---

## `/app/report` (`src/pages/ReportPage.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| REP-01 | section | SectionHeader eyebrow "Final Review", H1 "Final Review Questions" | src/pages/ReportPage.tsx:135-140 | |
| REP-02 | button | PageTourButton "Show me this page" (report) | src/pages/ReportPage.tsx:139 | |
| REP-03 | section | StageGoalPanel stage report | src/pages/ReportPage.tsx:142 | |
| REP-04 | section | Picker eyebrow {REPORT_PICKER.eyebrow} ("Review a specific company") | src/pages/ReportPage.tsx:144-145 | Owner copy src/lib/connectionsCopy.ts `REPORT_PICKER` (:123-133) |
| REP-05 | input | Ticker input, placeholder {REPORT_PICKER.placeholder} ("AAPL"), maxLength 6, uppercase | src/pages/ReportPage.tsx:147-162 | 200 ms debounced search |
| REP-06 | button | {REPORT_PICKER.load} ("Load") | src/pages/ReportPage.tsx:163-170 | Validates against ticker search first |
| REP-07 | metric | "{REPORT_PICKER.reviewing} {TICKER}" | src/pages/ReportPage.tsx:171-176 | URL `?ticker=` holds the choice |
| REP-08 | section | Not found {REPORT_PICKER.notFound} | src/pages/ReportPage.tsx:178-180 | |
| REP-09 | button | Suggestions list (up to 6): {ticker} {name} | src/pages/ReportPage.tsx:181-205 | |
| REP-10 | section | "Your Investment Policy": Risk, Horizon "{n} years", Liquidity, objectives, "Constraints: …", note "Judge every answer below against this policy. …" | src/pages/ReportPage.tsx:208-240 | When a policy exists |
| REP-11 | link | "No Investment Policy Statement on file yet. …" + "Write yours on the dashboard" | src/pages/ReportPage.tsx:241-251 | When policy === null |
| REP-12 | section | SynthesisReview: eyebrow {SYNTHESIS_REVIEW.eyebrow} ("Your Connect Synthesis Answers"), intro, 4 stage blocks (sector, industry, comparative, company) each with saved answer or "unanswered" line | src/components/connections/SynthesisReview.tsx:37-112 | Only with a ticker. Owner copy `SYNTHESIS_REVIEW` (connectionsCopy.ts:134) |
| REP-13 | link | Sell intro "If you don't own {T} yet, …" + "When to buy and when to sell" | src/pages/ReportPage.tsx:262-272 | → /app/simulator |
| REP-14 | deck | Selling With a Motive deck, storageSuffix `sell`, scope {ticker} | src/pages/ReportPage.tsx:273-281 | 1 group, 6 q. Owner copy src/lib/questions.ts `sellWithMotive` (:1372), filtered by src/lib/sellMotive.ts `sellDeckFor` |
| REP-15 | deck | Final review deck, section final_review, scope global | src/pages/ReportPage.tsx:285 | `QUALITATIVE_QUESTIONS.final_review`: 2 groups, 9 q. Report tour step 2 targets `[data-tour="ai-explain"]`, which is the first QualitativeBlock controls on this page (REP-14 when a ticker is loaded, else REP-15) |

---

## `/app/guide` (`src/pages/GuidePage.tsx`)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| GUIDE-01 | section | SectionHeader eyebrow "Help", H1 "How IntrinsicEd works" | src/pages/GuidePage.tsx:27-36 | |
| GUIDE-02 | button | "Take the tour" | src/pages/GuidePage.tsx:31-34 | startWelcomeTour() |
| GUIDE-03 | link | Contents nav (aria-label "Guide contents"), label "On this page", 15 numbered links "01".."15" → `#{section.id}` | src/pages/GuidePage.tsx:38-55 | From GUIDE_SECTIONS titles (guideContent.ts:14-30) |
| GUIDE-04 | definition-set | GuideContent sections (`<section id>` each) | src/pages/GuidePage.tsx:57 | Same as PGUIDE-04. Hash scroll :17-23. HelpBadge "Learn more" links deep-link here |

---

## Shared components (rendered by several routes above)

| ID | Type | Visible label or heading, verbatim | Source file:line | Notes |
|---|---|---|---|---|
| SHARED-01 | section | SectionHeader: eyebrow `<p class="eyebrow">`, `<h1>` title, actions slot | src/components/SectionHeader.tsx:12-24 | subtitle intentionally not rendered (:6-7) |
| SHARED-02 | section | StageGoalPanel: one paragraph | src/components/StageGoalPanel.tsx:20-29 | Owner copy `STAGE_GOALS` (connectionsCopy.ts:29-46; keys economic, credit, sector, industry, comparative, company, report) |
| SHARED-03 | section | DataStatusBanner (role alert): "Live data unavailable - showing simulated placeholder data" + "The analysis backend could not be reached, so every figure on this page is a synthetic example. Do not use these numbers for real analysis." | src/components/DataStatusBanner.tsx:10-28 | Contains a hyphen-minus " - " in the heading today; copy rule says no hyphen substitution elsewhere, leave as is |
| SHARED-04 | button | PanelLoadError: "Couldn't load the {what}." + "Retry" | src/components/DataStatusBanner.tsx:40-56 | |
| SHARED-10 | deck | QualitativeBlock: header eyebrow "Qualitative" + H2 "Frameworks & Open Questions" (unless hideHeader); "Expand all" / "Collapse all"; per group a button with h3 {title} and "{answered}/{total}" | src/components/QualitativeBlock.tsx:129-245 | Controls row carries **data-tour="ai-explain"** (:130) on every instance; tours hit the first one in the DOM. Group body `id="qual-{section}-{slug}"` (:171). localStorage `ifed.qual.open.{section}[.{suffix}]` (:68). Optional "Check my reasons" / "Checking..." + "Ask AI on your reasons (your answer is unchanged)" (:250-303, not used on these routes) |
| SHARED-11 | input | QuestionField: label `<span>{question}</span>`, hint, severity dot (titles "This check flagged something notable" / "… something to look at"), "Work it out in steps:" + ordered steps, close sentence | src/components/QuestionField.tsx:93-116 | **Source-scanned by tests**: `<span>{question}</span>` (questionPrompt.test.ts:117), "Work it out in steps:" (:177), askAi shape (:121,178) |
| SHARED-12 | button | "Explain using AI" (disabled with budget wait message); gather-failed note | src/components/QuestionField.tsx:117-134 | |
| SHARED-13 | input | Answer textarea `id={questionId}`, class `textarea`, placeholder "Your analysis..." ; status "saving..." / "saved" / "save failed, try again" | src/components/QuestionField.tsx:135-155 | Debounced autosave to Convex |
| SHARED-14 | toggle | MetricDropdown header: number "NN", h3 {def.title}, "{freq} · as of {yyyy-mm}" / "loading market data…" / "chart data source pending", latest value | src/components/MetricDropdown.tsx:53-100 | Body `id="metric-body-{number}"` (:50) |
| SHARED-15 | button | MetricDropdown "Define" (aria "Read the {title} definition", title "Definition") | src/components/MetricDropdown.tsx:103-112 | Opens panelOffset + number |
| SHARED-16 | section | MetricDropdown body: MetricBlock or "Loading {title} chart…" skeleton or "Chart data source pending. This metric is not available as a free FRED series. Open the definition for the full explanation." | src/components/MetricDropdown.tsx:115-131 | |
| SHARED-17 | chart | MetricBlock top chart: label "Annual Trend (end-of-year)" / "Trend" / "% Change from Year Ago" / "Level Over Time"; BarChart (X period, Y unit, zero line) or split pos/neg Area + Line (YoY) or gold Area; latest value Label at right; recession areas | src/components/MetricBlock.tsx:248-255,369-614 | Embedded + hideHeader inside dropdowns. Header variant (:316-365) shows "Metric", frequency, "rate of change", "NBER recession", "As of · {period}", "▲/▼ {x}% since {start}". **Source-scanned**: must contain `compactLadder(` and no `/ 1e9).toFixed` (format.test.ts:105-116) |
| SHARED-18 | toggle | Time period group (aria "Time period"): "1Y", "5Y", "10Y", "20Y", "All"; Series variant group (aria "Series variant"): {base} "Nominal" / {alt} "Real"; Units group (aria "Chart units"): "Level" / "YoY %" (title "Percent change from a year ago"); point-count caption "{n} pts · {start} → {end}" | src/components/MetricBlock.tsx:145-149,373-463 | Variant and units groups only when applicable |
| SHARED-19 | section | MetricBlock strips: "Period-over-Period % Change" (highlighted when |Δ| ≥ 20%) annual only; "Lookback Snapshots" (1y/3y/5y/10y) sub-annual | src/components/MetricBlock.tsx:616-712 | |
| SHARED-19a | chart | MetricBlock bottom: "Historical ({freq})" LineChart (X period, Y unit); dl "Start", "Latest", "Δ pp"/"Δ %"; "Definition", "Analysis", "Vertical Analysis" grid | src/components/MetricBlock.tsx:714-820 | RecessionLegend (src/components/RecessionOverlay.tsx:73) |
| SHARED-20 | toggle | PrinciplesBlock: eyebrow "Principles", h2 {title from markdown H1}, "Read"/"Hide" | src/components/PrinciplesBlock.tsx:49-79 | localStorage `ifed.principles.open.{topic}` (:29). Owner copy src/content/principles/{workspace,economic,credit,sector,industry,comparative,individual}.md (7 files) via src/lib/principlesContent.ts |
| SHARED-21 | question-set | MetricQuestions: h4 "Precise Qualitative Questions", "{saved}/{total} answered"; optional sector-benefit Q1 (hint "Name the favored sectors, then test durability. …"), exclusion Q2, def questions, historical-trend Q (hint "Historical trend analysis. Explain using AI reads …") | src/components/MetricQuestions.tsx:83-157 | Questions from each definition's Part 9 (owner markdown). Convex question ids q1..qN, q-history fixed |
| SHARED-22 | question-set | ReadingPicker (between chart and questions): section aria {LENS_COPY["picker.title"]}, auto line + change/close/use-automatic buttons, evidence lines latest/trend/level, radio group (undecided + readings), meaning toggles, rotation note + direction buttons | src/components/ReadingPicker.tsx:395-589 | Owner copy src/lib/lensCopy.ts `LENS_COPY` (:16). Writes `ifed.rotation.directions` |
| SHARED-25 | section | NextStagePanel: eyebrow {PANEL.eyebrow} ("Connections"), h3 {NEXT_STAGE[page]}, link lists; notes `NEXT_STAGE_NOTE.noRotation/noIndustries/noCompanies` | src/components/connections/NextStagePanel.tsx:194-226 | Owner copy connectionsCopy.ts `NEXT_STAGE` (:48), `NEXT_STAGE_NOTE` (:58), `NEXT_STAGE_LINK` (:67), `PANEL` (:23) |
| SHARED-30 | section | DefinitionPanel `<aside aria-label="Metric definition">`, mobile backdrop aria "Close definition" | src/components/individual/DefinitionPanel.tsx:205-391 | Sticky `lg:top-20` under the h-16 header. Escape closes (:169) |
| SHARED-31 | section | Panel header: "NNN" number, h3 {title} | src/components/individual/DefinitionPanel.tsx:242-249 | |
| SHARED-32 | tooltip | HelpBadge topic `definitions` in panel header | src/components/individual/DefinitionPanel.tsx:250 | |
| SHARED-33 | toggle | Expand (aria "Expand panel"/"Collapse panel", title "Widen the panel for long definitions"/"Narrow the panel"); Close (aria "Close") | src/components/individual/DefinitionPanel.tsx:251-268 | |
| SHARED-34 | chart | Panel body: MetricBlock (+ MetricTrendQuestion "Historical Trend Analysis" + "Explain using AI" outside economic), DefinitionChart "History" / "% of {base}", benchmark rows "Against its industry and sector" ("This company", industry, sector) + note, calculation dl/FormulaTree, definition Markdown, DefinitionQuestions ("Precise Qualitative Questions", "{n}/{m} answered"), states "Could not load this definition. …" / "loading definition…" | src/components/individual/DefinitionPanel.tsx:271-389; src/components/MetricTrendQuestion.tsx:124-145; src/components/DefinitionQuestions.tsx:38-45 | Definition text = owner markdown, frozen |
| SHARED-35 | link | DefinitionLink (plain dotted underline or prominent rounded CTA), default text "Definition" | src/components/individual/DefinitionsBlock.tsx:38-80 | |
| SHARED-36 | link | MetricTerm (clickable metric label, button or span role=button) | src/components/individual/DefinitionsBlock.tsx:110-158 | Education-first contract item 1 |
| SHARED-40 | tooltip | HelpBadge "?" (aria "Help: {title}"), popover dialog with h3 {title}, markdown body, "Learn more" → /app/guide#{anchor}, close "Close help" | src/components/onboarding/HelpBadge.tsx:23-161 | Owner copy src/content/help/*.md (10 files), titles/anchors src/lib/helpTopics.ts:32-41 |
| SHARED-41 | button | PageTourButton default label "Show me this page" | src/components/onboarding/PageTourButton.tsx:15-26 | Renders null if tour id unknown |
| SHARED-50 | toggle | ScoreExplainer: "How the sector Value Score works" (5 paras) / "How the industry Value Score works" (4 paras) | src/components/ScoreExplainer.tsx:13-72 | Inline owner copy `COPY` (:13-34), frozen |
| SHARED-51 | table | SectorMetricsTable: caption (sr-only) "Current-year fundamentals by sector. {universe}."; column "Metric" + one per sector/industry (header shows "{n} cos · {year}" or "FY {year}"); group header rows; per row MetricTerm + sort button (aria "Rank columns by {label}", titles high-to-low / low-to-high / restore); cells role=button tabIndex 0 (title "{col} · {label}, click for history"); footer "as of {date}" | src/components/SectorMetricsTable.tsx:51-200 | Heatmap tint per row. Rows from backend `data.metrics` |
| SHARED-52 | section | SectorMetricsPanel (see SECT-14..16) | src/components/SectorMetricsPanel.tsx:25-141 | Defaults title "Sector Scorecard", eyebrow "Current-Year Fundamentals" |
| SHARED-53 | section | Skeletons: ChartSkeleton, MatrixSkeleton ("Loading data table…"), ScorecardSkeleton ("Loading scorecard…"), PanelSkeleton | src/components/Skeletons.tsx:38,85,138,175 | Reduced-motion safe (CLAUDE.md) |

---

## Onboarding tours (`src/lib/tours/*`, `src/lib/tourStore.ts`, `src/components/tour/*`)

Mechanics:
- TourOverlay mounted once at src/components/AppShell.tsx:238. Auto-starts WELCOME_TOUR when `ifed.tour.welcome.done` < version (src/components/tour/TourOverlay.tsx:113-119). Escape skips (:121-129). For each step: navigate to `route` if set, then `waitForElement(target, waitTimeout ?? 4000)` (document.querySelector, first match), else center or skip per `onMissing` (:131-171). `onEnter`/`onLeave` open/close a demo definition.
- Spotlight: full-screen click-catcher that skips (src/components/tour/Spotlight.tsx:25-28) and cutout (:33-34), z-70.
- TourPopover (role dialog, aria-modal, labelled by `tour-step-title`, described by `tour-step-body`): "Step {n} of {total}", close X (aria "Close tour"), h2 title, body, progress bar, "Skip tour", "Back", "Next"/"Done" (src/components/tour/TourPopover.tsx:64-127). z-80. sr-only live region (TourOverlay.tsx:250-252).
- Done flag: localStorage `ifed.tour.{tourId}.done` = completed version (src/lib/tourStorage.ts:9).
- Entry points: Help menu (SHELL-26/27), Dashboard banner (DASH-05), GuidePage (GUIDE-02), PageTourButton on economic, rotation, picker, sector detail, report, industry/comparative detail (IndustryDetail.tsx), simulator, individual (TickerSearchForm.tsx).
- Tour copy (titles, bodies) is owner copy, frozen. Counts: WELCOME 6 steps; economic 8; rotation 6; sector 4; industry 3; comparative 3; individual 6; report 2; simulator 3; picker 4. Total 45.

| ID | Type | Tour / step id: title | Step def file:line | Target selector | Element file:line (carries the attribute) | Notes |
|---|---|---|---|---|---|---|
| TOUR-01 | tour-step | welcome v1 / intro: "Welcome to IntrinsicEd" | src/lib/tours/welcomeTour.ts:13-17 | none (center) | n/a | |
| TOUR-02 | tour-step | welcome / stages: "Start here: the stages" | src/lib/tours/welcomeTour.ts:19-26 | `[data-tour="dash-stages"]` | src/pages/Dashboard.tsx:100 | route /app |
| TOUR-03 | tour-step | welcome / tools: "Two helpers, on every page" | src/lib/tours/welcomeTour.ts:28-31 | none | n/a | |
| TOUR-04 | tour-step | welcome / notebook: "Keep notes as you go" | src/lib/tours/welcomeTour.ts:34-40 | `[data-tour="notebook-toggle"]` | src/components/AppShell.tsx:207 | |
| TOUR-05 | tour-step | welcome / report: "It all leads to a report" | src/lib/tours/welcomeTour.ts:42-49 | `[data-tour="dash-final-review"]` | **NONE** | Target missing in the working tree; step always centers (onMissing center). Pre-existing, not caused by restyle |
| TOUR-06 | tour-step | welcome / replay: "If you get stuck" | src/lib/tours/welcomeTour.ts:51-57 | `[data-tour="help-menu"]` | src/components/onboarding/HelpMenu.tsx:47 | |
| TOUR-07 | tour-step | page-economic v2 / intro: "Start with the whole economy" | src/lib/tours/pageTours.ts:31-36 | none | n/a | route /app/economic |
| TOUR-08 | tour-step | page-economic / treasury: "What it costs to borrow" | src/lib/tours/pageTours.ts:38-45 | `[data-tour="econ-treasury"]` | src/pages/EconomicPage.tsx:150 | |
| TOUR-09 | tour-step | page-economic / fed-model: "Stocks or bonds right now" | src/lib/tours/pageTours.ts:47-54 | `[data-tour="econ-fed-model"]` | src/pages/EconomicPage.tsx:120 | |
| TOUR-10 | tour-step | page-economic / sp500: "Is the market cheap or dear" | src/lib/tours/pageTours.ts:56-63 | `[data-tour="econ-sp500"]` | src/pages/EconomicPage.tsx:128 | |
| TOUR-11 | tour-step | page-economic / commodities: "Raw materials" | src/lib/tours/pageTours.ts:65-72 | `[data-tour="econ-commodities"]` | src/pages/EconomicPage.tsx:179 | Only rendered when commodities exist |
| TOUR-12 | tour-step | page-economic / metrics: "Open any measure" | src/lib/tours/pageTours.ts:74-81 | `[data-tour="econ-metrics"]` | src/pages/EconomicPage.tsx:136 | |
| TOUR-13 | tour-step | page-economic / define: "Every measure has a definition" | src/lib/tours/pageTours.ts:83-92 | `[data-tour="econ-metrics"]` | src/pages/EconomicPage.tsx:136 | placement left; demoDef 601 |
| TOUR-14 | tour-step | page-economic / ai: "Ask when you are stuck" | src/lib/tours/pageTours.ts:94-101 | `[data-tour="ai-explain"]` | src/components/QualitativeBlock.tsx:130 | First instance = ECON-08 controls |
| TOUR-15 | tour-step | page-rotation v3 / intro: "Rank the sectors yourself" | src/lib/tours/pageTours.ts:110-115 | none | n/a | route /app/rotation |
| TOUR-16 | tour-step | page-rotation / matrix: "Measures down, sectors across" | src/lib/tours/pageTours.ts:117-124 | `[data-tour="rotation-matrix"]` | src/pages/SectorRotation.tsx:401 | |
| TOUR-17 | tour-step | page-rotation / define: "Click a measure to learn it" | src/lib/tours/pageTours.ts:126-135 | `[data-tour="rotation-matrix"]` | src/pages/SectorRotation.tsx:401 | demoDef 613 |
| TOUR-18 | tour-step | page-rotation / autofill: "Start from the data" | src/lib/tours/pageTours.ts:137-144 | `[data-tour="rotation-autofill"]` | src/pages/SectorRotation.tsx:190 | |
| TOUR-19 | tour-step | page-rotation / weights: "Set the weights" | src/lib/tours/pageTours.ts:146-153 | `[data-tour="rotation-weights"]` | src/pages/SectorRotation.tsx:228 | |
| TOUR-20 | tour-step | page-rotation / ranked: "Your ranked sectors" | src/lib/tours/pageTours.ts:155-162 | `[data-tour="rotation-ranked"]` | src/pages/SectorRotation.tsx:319 | |
| TOUR-21 | tour-step | page-sector v1 / intro: "A sector is a big slice of the market" | src/lib/tours/pageTours.ts:171-175 | none | n/a | no route (runs on current sector) |
| TOUR-22 | tour-step | page-sector / scorecard: "The sector at a glance" | src/lib/tours/pageTours.ts:177-183 | `[data-tour="sector-scorecard"]` | src/pages/SectorDetail.tsx:191 | |
| TOUR-23 | tour-step | page-sector / define: "Read any measure" | src/lib/tours/pageTours.ts:185-193 | `[data-tour="sector-scorecard"]` | src/pages/SectorDetail.tsx:191 | demoDef 434 |
| TOUR-24 | tour-step | page-sector / industries: "Compare the industries inside" | src/lib/tours/pageTours.ts:195-201 | `[data-tour="sector-industries"]` | src/pages/SectorDetail.tsx:231 | Only when industry metrics status ok |
| TOUR-25 | tour-step | page-industry v1 / intro: "An industry is a narrow slice" | src/lib/tours/pageTours.ts:210-214 | none | n/a | out of this inventory's routes |
| TOUR-26 | tour-step | page-industry / scorecard: "The industry scorecard" | src/lib/tours/pageTours.ts:216-222 | `[data-tour="industry-scorecard"]` | src/pages/IndustryDetail.tsx:373 | |
| TOUR-27 | tour-step | page-industry / define: "Learn a measure as you go" | src/lib/tours/pageTours.ts:224-232 | `[data-tour="industry-scorecard"]` | src/pages/IndustryDetail.tsx:373 | demoDef 306 |
| TOUR-28 | tour-step | page-comparative v1 / intro: "Put the companies side by side" | src/lib/tours/pageTours.ts:241-245 | none | n/a | |
| TOUR-29 | tour-step | page-comparative / scorecard: "How to read this table" | src/lib/tours/pageTours.ts:247-253 | `[data-tour="comparative-scorecard"]` | src/pages/IndustryDetail.tsx:431 | |
| TOUR-30 | tour-step | page-comparative / define: "Open the definitions too" | src/lib/tours/pageTours.ts:255-263 | `[data-tour="comparative-scorecard"]` | src/pages/IndustryDetail.tsx:431 | demoDef 205 |
| TOUR-31 | tour-step | page-individual v2 / intro: "Now zoom in on one company" | src/lib/tours/pageTours.ts:271-276 | none | n/a | route /app/individual |
| TOUR-32 | tour-step | page-individual / search: "Search by symbol" | src/lib/tours/pageTours.ts:278-285 | `[data-tour="ticker-search"]` | src/components/individual/TickerSearchForm.tsx:79 | |
| TOUR-33 | tour-step | page-individual / valuation: "What is it worth" | src/lib/tours/pageTours.ts:287-293 | `[data-tour="individual-valuation"]` | src/pages/IndividualPage.tsx:284 | |
| TOUR-34 | tour-step | page-individual / history: "Thirteen years of figures" | src/lib/tours/pageTours.ts:295-301 | `[data-tour="individual-history"]` | src/pages/IndividualPage.tsx:293 | |
| TOUR-35 | tour-step | page-individual / define: "Click a measure to learn it" | src/lib/tours/pageTours.ts:303-311 | `[data-tour="individual-history"]` | src/pages/IndividualPage.tsx:293 | demoDef 2 |
| TOUR-36 | tour-step | page-individual / checklist: "Score the soft stuff" | src/lib/tours/pageTours.ts:313-320 | `[data-tour="individual-checklist"]` | src/pages/IndividualPage.tsx:516 | |
| TOUR-37 | tour-step | page-report v1 / intro: "Your Final Report" | src/lib/tours/pageTours.ts:328-333 | none | n/a | route /app/report |
| TOUR-38 | tour-step | page-report / ai: "Get help while you write" | src/lib/tours/pageTours.ts:335-342 | `[data-tour="ai-explain"]` | src/components/QualitativeBlock.tsx:130 | First QualitativeBlock on /app/report (REP-14 or REP-15) |
| TOUR-39 | tour-step | page-simulator v1 / intro: "Practice with virtual money" | src/lib/tours/pageTours.ts:350-355 | none | n/a | route /app/simulator |
| TOUR-40 | tour-step | page-simulator / trade: "Buy and sell" | src/lib/tours/pageTours.ts:357-364 | `[data-tour="sim-trade"]` | src/components/simulator/PortfolioDashboard.tsx:173 | |
| TOUR-41 | tour-step | page-simulator / lessons: "Lessons and questions" | src/lib/tours/pageTours.ts:366-371 | none (centered) | n/a | `data-tour="sim-lessons"` exists (LessonsReader.tsx:43) but this step does not target it |
| TOUR-42 | tour-step | page-picker v2 / intro: "Choose where to look next" | src/lib/tours/pageTours.ts:380-385 | none | n/a | /app/sector, /app/industry, /app/comparative |
| TOUR-43 | tour-step | page-picker / scorecard: "Compare them first" | src/lib/tours/pageTours.ts:387-394 | `[data-tour="picker-scorecard"]` | src/pages/IndustryPicker.tsx:103 | onMissing skip (absent on industry pickers) |
| TOUR-44 | tour-step | page-picker / define: "Read any measure" | src/lib/tours/pageTours.ts:396-403 | `[data-tour="picker-scorecard"]` | src/pages/IndustryPicker.tsx:103 | onMissing skip; demoDef 406 |
| TOUR-45 | tour-step | page-picker / list: "Browse or search" | src/lib/tours/pageTours.ts:405-411 | `[data-tour="picker-list"]` | src/pages/IndustryPicker.tsx:119 | |

Orphan `data-tour` attributes (no tour step targets them; keep, they are cheap and may be wired later): `econ-verdict` (EconomicPage.tsx:184), `group-score` (GroupScorePanel.tsx:53), `profit-pool` (sector/ProfitPoolChart.tsx:234), `growth-viability` (IndividualPage.tsx:340), `industry-environment` (industry/EnvironmentDecks.tsx:93), `industry-evolution` (industry/EvolutionDashboard.tsx:79), `industry-lifecycle` (industry/LifecyclePanel.tsx:58), `share-return-curve` (industry/ShareReturnCurve.tsx:134), `strategic-group-map` (industry/StrategicGroupMap.tsx:144), `value-system` (industry/ValueSystemSection.tsx:233), `sim-lessons` (simulator/LessonsReader.tsx:43), `sim-trade-ticket` (simulator/TradeTicket.tsx:201).

---

## Selectors that must survive

### Tour targets (reference → element)

| Selector | Referenced at | Element at |
|---|---|---|
| `[data-tour="dash-stages"]` | src/lib/tours/welcomeTour.ts:21 | src/pages/Dashboard.tsx:100 |
| `[data-tour="notebook-toggle"]` | src/lib/tours/welcomeTour.ts:35 | src/components/AppShell.tsx:207 |
| `[data-tour="dash-final-review"]` | src/lib/tours/welcomeTour.ts:44 | none (already missing) |
| `[data-tour="help-menu"]` | src/lib/tours/welcomeTour.ts:52 | src/components/onboarding/HelpMenu.tsx:47 |
| `[data-tour="econ-treasury"]` | src/lib/tours/pageTours.ts:40 | src/pages/EconomicPage.tsx:150 |
| `[data-tour="econ-fed-model"]` | src/lib/tours/pageTours.ts:49 | src/pages/EconomicPage.tsx:120 |
| `[data-tour="econ-sp500"]` | src/lib/tours/pageTours.ts:58 | src/pages/EconomicPage.tsx:128 |
| `[data-tour="econ-commodities"]` | src/lib/tours/pageTours.ts:67 | src/pages/EconomicPage.tsx:179 |
| `[data-tour="econ-metrics"]` | src/lib/tours/pageTours.ts:76,85 | src/pages/EconomicPage.tsx:136 |
| `[data-tour="ai-explain"]` | src/lib/tours/pageTours.ts:96,337 | src/components/QualitativeBlock.tsx:130 |
| `[data-tour="rotation-matrix"]` | src/lib/tours/pageTours.ts:119,128 | src/pages/SectorRotation.tsx:401 |
| `[data-tour="rotation-autofill"]` | src/lib/tours/pageTours.ts:139 | src/pages/SectorRotation.tsx:190 |
| `[data-tour="rotation-weights"]` | src/lib/tours/pageTours.ts:148 | src/pages/SectorRotation.tsx:228 |
| `[data-tour="rotation-ranked"]` | src/lib/tours/pageTours.ts:157 | src/pages/SectorRotation.tsx:319 |
| `[data-tour="sector-scorecard"]` | src/lib/tours/pageTours.ts:178,186 | src/pages/SectorDetail.tsx:191 |
| `[data-tour="sector-industries"]` | src/lib/tours/pageTours.ts:196 | src/pages/SectorDetail.tsx:231 |
| `[data-tour="industry-scorecard"]` | src/lib/tours/pageTours.ts:217,225 | src/pages/IndustryDetail.tsx:373 |
| `[data-tour="comparative-scorecard"]` | src/lib/tours/pageTours.ts:248,256 | src/pages/IndustryDetail.tsx:431 |
| `[data-tour="ticker-search"]` | src/lib/tours/pageTours.ts:281 | src/components/individual/TickerSearchForm.tsx:79 |
| `[data-tour="individual-valuation"]` | src/lib/tours/pageTours.ts:288 | src/pages/IndividualPage.tsx:284 |
| `[data-tour="individual-history"]` | src/lib/tours/pageTours.ts:296,304 | src/pages/IndividualPage.tsx:293 |
| `[data-tour="individual-checklist"]` | src/lib/tours/pageTours.ts:314 | src/pages/IndividualPage.tsx:516 |
| `[data-tour="sim-trade"]` | src/lib/tours/pageTours.ts:360 | src/components/simulator/PortfolioDashboard.tsx:173 |
| `[data-tour="picker-scorecard"]` | src/lib/tours/pageTours.ts:388,396 | src/pages/IndustryPicker.tsx:103 |
| `[data-tour="picker-list"]` | src/lib/tours/pageTours.ts:406 | src/pages/IndustryPicker.tsx:119 |
| ids `tour-step-title`, `tour-step-body` | src/components/tour/TourOverlay.tsx:243-244 | src/components/tour/TourPopover.tsx:69-70,90,93 |

### Other DOM hooks read by code

| Selector / hook | Referenced at | Element at | Why it matters |
|---|---|---|---|
| `[data-ai-panel]` | src/components/SelectionExplainButton.tsx:21 | src/components/AiPanel.tsx:393 | Selections inside the AI panel must not offer "Explain using AI" |
| `[data-notebook]` | src/components/SelectionExplainButton.tsx:21 | **none** | Pre-existing gap: the notebook aside has class `notebook-panel` but no `data-notebook`. Its editor is `contenteditable="true"`, which the same selector already excludes, so behavior is fine. Do not "fix" during the restyle unless asked |
| `main` (single element) | src/components/PageTOC.tsx:49,89; src/components/SelectionExplainButton.tsx:23 | src/components/AppShell.tsx:220 | Outline source and explain-on-select scope |
| `main h1, main h2` (visible) | src/components/PageTOC.tsx:53 | every page heading | Heading tags define the outline; restyling must keep h1/h2 semantics on section titles |
| auto ids `toc-heading-{n}` | src/components/PageTOC.tsx:58-60,107,144,154 | assigned at runtime | Do not set conflicting ids |
| `.notebook-panel .tiptap-editor h1/h2/h3/p` | src/index.css:252-261 | src/components/notebook/NotebookPanel.tsx:41 | Editor typography |
| `.legal-body` + `.callout` | src/components/LegalLayout.tsx:50-67 | LegalLayout.tsx:48; TermsPage.tsx:26 | Legal page typography is scoped by this class |
| `.landing-root` scoped classes (`.btn-gold`, `.btn-outline`, `.fade-up`/`.in`, `.d1-.d5`, `.aurora .a1-.a3`, `.grain`, `.nav-link`, `.step-card`, `.ticker-wrap`, `.faq-item/.faq-q/.faq-plus/.faq-a/.faq-link`, `.founder-card`, `.hide-mobile`, `.hero-grid`, `.about-grid`, `.footer-link`) | src/LandingPage.tsx:148-222 | src/LandingPage.tsx:225-590 | Inline stylesheet; note `.btn-gold`/`.btn-outline` here are global rules injected while the landing is mounted |
| `.hld-*` classes | src/components/HeroLiveData.tsx (inline style block, ends :307) | HeroLiveData.tsx:309-391 | Hero panel styling and reduced-motion overrides |
| `.reviews-track`, `.review-slide`, `.review-dot[aria-current]` | src/components/LandingReviews.tsx:91-97 | LandingReviews.tsx:143-177 | Carousel scroll-snap and active dot |
| Landing section ids `how-it-works`, `features`, `reviews`, `our-story`, `access`, `faq`, `get-started` | nav hrefs src/LandingPage.tsx:237; footer :575-576 | src/LandingPage.tsx:304,344,388,450,492,551; LandingReviews.tsx:89 | In-page anchors |
| Guide section ids (15: `start-here` … `not-advice`) | src/lib/helpTopics.ts:32-41 (anchors); src/pages/GuidePage.tsx:44; HelpBadge.tsx:150 | src/components/onboarding/GuideContent.tsx:40 | `/app/guide#<id>` deep links |
| Rotation row ids `{metric.id}` (47) | src/pages/SectorRotation.tsx:70-80 (hash scroll) | src/pages/SectorRotation.tsx:455 | `/app/rotation#<id>`; CSS `target:bg-gold/[0.06]` (:456). No producer of this link remains in src (lib/cfFormatters.ts:12 says the panel was removed); keep the ids |
| Form ids `email`, `password` | labels htmlFor src/SignInForm.tsx:84,98 | src/SignInForm.tsx:88,102 | Label association, autofill |
| Picker input ids `sector-search` / `industry-search` | label htmlFor src/pages/IndustryPicker.tsx:120 | src/pages/IndustryPicker.tsx:126 | |
| `metric-body-{n}`, `metric-body-treasury-yields`, `qual-{section}-{slug}`, `sector-{slug}` | aria-controls in the same files | MetricDropdown.tsx:50,116; TreasuryYieldsSection.tsx:53,103; QualitativeBlock.tsx:171,200; IndustryPicker.tsx:201,230 | aria-expanded/controls pairs |
| Gradient ids `lg-tile-{idSuffix}` (shell, nav, footer, guide-nav, legal-nav), `g-{metric.id}`, `grad-{label}`, `hld-fill` | url(#…) in the same SVGs | Logo.tsx:31,46; MetricBlock.tsx:566,596; CommoditiesGrid.tsx:133,144; HeroLiveData.tsx:99 | Unique `idSuffix` per Logo instance prevents gradient id clashes |

### Source text that vitest reads directly

| Test | Asserts | File it reads |
|---|---|---|
| src/lib/questionPrompt.test.ts:113-122,176-178 | contains `<span>{question}</span>`, `Work it out in steps:`, and `askAi({ … question: questionWithSteps(question, steps, close),\n guidance,` | src/components/QuestionField.tsx:79-90,102,108 |
| src/lib/format.test.ts:105-116 | contains `compactLadder(`; no `/ 1e(12\|9\|6\|3)).toFixed` | src/components/MetricBlock.tsx:84,88 (and individual/UsesOfCashSection.tsx) |
| src/lib/peerRanking.test.ts:166-170,468-494 | reads PeerRankingTable.tsx, CompanyScorecardTable.tsx, IndustryDetail.tsx, IndividualPage.tsx | other inventories' scope |
| src/lib/story.test.ts:16-18; src/lib/dcfLab.test.ts:274-300 | read IndividualPage.tsx, ValuationSection.tsx, DcfLabPanel.tsx (no em dash, specific strings) | other inventories' scope |
| src/components/individual/GrowthReconciliationSection.test.tsx:25-41 | rendered HTML contains specific labels | other inventories' scope |

No test in `src/**/*.test.ts*` queries the DOM by data-attribute, id or class. `frontend/scripts/genMetricSectorMap.mjs` only spawns vitest with vitest.gen.config.ts; it references no DOM selector or storage key.

### localStorage keys

| Key | Read/written at | Referenced by tests |
|---|---|---|
| `ifed.sidebar.collapsed` | src/components/AppShell.tsx:49,55,66 | no |
| `ifed.notebook.open`, `ifed.notebook.activeNoteId` | src/components/notebook/notebookStorage.ts:4-5 | no |
| `ifed.panel.chat` | src/components/AiPanel.tsx:68,72,94-95 | no |
| `ifed.ai.model` | src/lib/aiModelStore.ts:8 | no (aiModelStore.test.ts tests the store, not the key literal) |
| `ifed.toc.open` | src/components/PageTOC.tsx:12,18,26 | no |
| `ifed.tour.{tourId}.done` (welcome, page-economic, page-rotation, page-sector, page-industry, page-comparative, page-individual, page-report, page-simulator, page-picker) | src/lib/tourStorage.ts:9; cleared for welcome in src/SignInForm.tsx (Continue anonymously) | no |
| `ifed.onboarding.dashboardBanner.dismissed` | src/pages/Dashboard.tsx:31,128,138 | no |
| `ifed.principles.open.{topic}` | src/components/PrinciplesBlock.tsx:29 | no |
| `ifed.qual.open.{section}[.{suffix}]` (suffixes on these routes: understand, verdict, exclusion, connect, define, integrity, profitpool, sell) | src/components/QualitativeBlock.tsx:68 | no |
| `ifed.rotation.directions`, `ifed.rotation.weights`, `ifed.rotation.normalized` | src/lib/rotationState.ts:17-19,24,33,51,97; src/pages/SectorRotation.tsx:90,98 | no |
| `ifed.valuation.stableGrowth.{TICKER}` | src/lib/stableGrowthChoice.ts:11 | yes, src/lib/dcfAccuracyDisplay.test.ts:77-84 (individual page, other inventory) |
| `ifed.dcfLab.{TICKER}` | src/lib/dcfLabStore.ts:22 | yes, src/lib/dcfLabStore.test.ts:36-37 (other inventory) |
| `ifed.valuationTab.{ticker}` | src/lib/valuationStrip.ts:190 | yes, src/lib/valuationStrip.test.ts:131 (other inventory) |
| Out of scope, listed for completeness: `ifed.reader.paper`, `ifed.learn.studyDeck`, `ifed.learn.chat`, `ifed.learn.tab`, `ifed.sim.tab`, `ifed.valuation.stages.{ticker}`, `ifed.story.conversion.{key}`, `ifed.story.mode.{key}` | FilingReader.tsx:19; learn/StudyDeckChoice.ts:7; LearnPage.tsx:14,69; SimulatorPage.tsx:12; stageStore.ts:15; storyStore.ts:35-36 | no |

### Frozen owner-copy sources touched by these routes

| File | Export | Items |
|---|---|---|
| src/lib/questions.ts | `QUALITATIVE_QUESTIONS.economic` | 29 groups, 220 q |
| src/lib/questions.ts | `QUALITATIVE_QUESTIONS.credit` | 4 groups, 30 q |
| src/lib/questions.ts | `QUALITATIVE_QUESTIONS.sector` | 7 groups, 31 q |
| src/lib/questions.ts | `QUALITATIVE_QUESTIONS.final_review` | 2 groups, 9 q |
| src/lib/questions.ts | `sellWithMotive` | 1 group, 6 q |
| src/lib/connectQuestions.ts | `CONNECT_QUESTIONS` (credit 3 q, sector 7 q), `CONNECT_DECK_TITLE`, `CONNECT_AI` | 5 stages |
| src/lib/connectionsCopy.ts | `STAGE_GOALS` (7), `NEXT_STAGE`, `NEXT_STAGE_NOTE`, `NEXT_STAGE_LINK`, `PANEL`, `REPORT_PICKER`, `SYNTHESIS_REVIEW` | |
| src/lib/economicDefinitions.ts + src/content/economic/*.md | `ECONOMIC_METRIC_DEFS`, `ECON_METRIC_GROUPS` (10 groups), `ECON_PANEL_ONLY` | 70 definitions + index |
| src/lib/creditDefinitions.ts + src/content/credit/*.md | `CREDIT_METRIC_DEFS` | 17 definitions + index |
| src/content/principles/*.md via src/lib/principlesContent.ts | `getPrinciples` | 7 files |
| src/content/guide/*.md via src/lib/guideContent.ts | `GUIDE_SECTIONS` | 15 sections |
| src/content/help/*.md via src/lib/helpTopics.ts | `getHelpTopic` | 10 topics |
| src/lib/tours/welcomeTour.ts, src/lib/tours/pageTours.ts | `WELCOME_TOUR`, 9 page tours | 45 steps |
| src/lib/quotes.ts | `QUOTES` | 28 quotes |
| src/lib/lensCopy.ts | `LENS_COPY` | ReadingPicker strings |
| src/lib/industryDecksB.ts | `PROFIT_POOL_COPY`, `buildProfitPoolDeck` | |
| src/components/ScoreExplainer.tsx | `COPY` (inline) | 2 variants, 9 paragraphs |
| src/lib/sectorRotation.ts | `METRICS` (47), `GROUPS` (9), `SECTOR_COLS` (11), `ECON_LINK` | matrix model, also logic |
| Inline page copy | LandingPage STEPS (5), FEATURES (6), ticker (8), stats (4), FAQ (3); LandingReviews REVIEWS (5); SectorRotation method paragraphs (3); TermsPage (16 sections); PrivacyPage (13 sections) | keep verbatim |
