# Design.md — Design System

> Reference: dark, premium AI-assistant aesthetic (sidebar nav, gradient orb mark, centered greeting, pill message input, suggestion cards) adapted from the provided UI inspiration to KnowledgeForge's grounded-RAG use case.

## Design Philosophy
A dark, focused "command center" aesthetic — the interface should feel like a premium AI workspace, not a generic chat widget. A collapsible sidebar keeps knowledge-base navigation always within reach; the center stage is reserved for one thing at a time (a calm greeting when idle, the conversation when active). The signature gradient orb doubles as both brand mark and a live "thinking/grounded" indicator, giving the product a distinct visual identity beyond a stock chat bubble UI. Despite the dark, moody backdrop, grounding and source-transparency remain visually loud — citations and fallback states must never get lost against the dark surface.

## Color Palette (HEX)
**Base (dark, primary theme)**
- **Background Base**: `#0B0E14` — app background
- **Surface 1** (sidebar, cards): `#12151F`
- **Surface 2** (input pill, hover cards): `#1A1E2A`
- **Border / Divider**: `#242836`
- **Text Primary**: `#F2F3F7`
- **Text Secondary**: `#8B90A0`
- **Text Muted / Placeholder**: `#5C6070`

**Brand Gradient (orb, primary CTAs, active states)**
- Gradient stops: `#7C6CF0` → `#C864D8` → `#F0708F` (purple → magenta → coral-pink, diagonal 135°)
- Solid accent fallback (icons, links, focus rings): `#8C7CF5`

**Semantic**
- **Grounded / Source-cited (success-equivalent)**: `#3FCF8E`
- **Fallback / Not-found (amber, not red)**: `#F0A857`
- **Error**: `#F0616B`
- **Info**: `#5FA8F0`

## Typography
- **Font family**: `Inter` (UI + body), `JetBrains Mono` (source snippets, chunk text, code)
- **Scale**: 12px (meta/caption) / 14px (body-small, sidebar labels) / 16px (body, chat text) / 20px (card headings) / 28px (section title) / 36px (hero greeting, e.g. "Good evening, Ayesha")
- **Weights**: 400 body, 500 labels/buttons, 600 headings, 700 hero greeting only
- **Line height**: 1.5 body, 1.2 hero/headings
- Hero greeting uses a soft gradient text-fill (same brand gradient) on the emphasized name/phrase, matching the reference's two-tone greeting treatment.

## Spacing
4px base unit: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64px. Sidebar item padding 12px/16px; card padding 20px; page gutters 32px desktop / 16px mobile.

## Grid System
- **Sidebar**: fixed 260px (collapsible to 72px icon-rail).
- **Main content**: fluid, max-width 880px for the chat column, centered.
- **Suggestion/stat card row**: 3-column grid desktop (`repeat(3, 1fr)`, 16px gap), stacks to 1-column mobile.

## Border Radius
- Small (chips, badges, icon buttons): 8px
- Medium (cards, sidebar items): 12px
- Large (message input pill, modals): 24px (input pill fully rounded — `9999px` on the ends)

## Shadows
Dark UI relies on subtle borders + glow rather than drop shadows:
- **Card rest**: `0 0 0 1px #242836` (border-only, no shadow)
- **Card hover / elevated**: `0 8px 24px rgba(140,124,245,0.12)` — faint brand-gradient glow
- **Orb glow** (active/thinking state): `0 0 40px rgba(200,100,216,0.35)` pulsing glow behind the gradient orb
- **Modal**: `0 16px 48px rgba(0,0,0,0.5)`

## Iconography
Lucide icon set, 20px in sidebar/toolbar, 16px inline. Sidebar nav icons paired with labels (Home, Knowledge Base, History, Settings — adapted from the reference's Home/Templates/Explore/History/Wallet). Input-pill action icons (upload document, insert source reference, voice input, send) are icon-only but always carry `aria-label`, matching the reference's icon-only input toolbar.

## Motion Guidelines
- Sidebar collapse/expand: 200ms ease-in-out width transition.
- Gradient orb: continuous slow (~6s loop) subtle gradient rotation at idle; speeds up and pulses while a query is being answered (this is the primary "thinking" indicator, replacing a generic spinner).
- Message entry: 200ms fade + 8px slide-up, same as prior spec.
- Suggestion cards: 150ms scale (1 → 1.02) + border glow on hover.
- Respect `prefers-reduced-motion`: orb animation reduces to a static gradient with a simple opacity pulse.

## Dark Mode
Dark is the **default and primary** theme (see Base palette above) — this is a reversal from a light-first system, matching the reference image directly.

## Light Mode (secondary, optional toggle)
- Background → `#F7F8FA`, Surface 1 → `#FFFFFF`, Surface 2 → `#EEF0F4`
- Text Primary → `#1A1D23`, Text Secondary → `#5C6270`
- Brand gradient stays identical (gradient orb still reads well on light backgrounds); semantic colors darken slightly for AA contrast (`#2E9E6B` grounded, `#C77D2E` fallback, `#C4423D` error).
- Toggle lives in the sidebar footer near the user profile chip (bottom-left, matching reference layout), persisted via Pinia store + `prefers-color-scheme` default.

## Responsive Design
- **Desktop (≥1024px)**: full sidebar (260px) + centered chat column, exactly per reference.
- **Tablet (768-1023px)**: sidebar collapses to icon-rail (72px) by default, expandable on tap.
- **Mobile (<768px)**: sidebar becomes a slide-over drawer (hidden by default, hamburger toggle in top bar); hero greeting shrinks to 24px; suggestion cards stack to a horizontal scroll row instead of a grid.

## Buttons
- **Primary** (Send, Upload): brand-gradient fill, white text, medium radius, 12px/20px padding, subtle glow shadow on hover.
- **Secondary**: `Surface 2` fill, `Text Primary` text, 1px border `#242836`.
- **Icon buttons** (input toolbar): 36px circular hit target, `Text Secondary` icon color at rest, brand-gradient icon color on hover/active.
- **Destructive** (delete document): outlined `Error` red, confirmation modal required.
- Disabled: 35% opacity, no pointer events.

## Forms
- **Message input pill**: `Surface 2` background, fully rounded (`9999px`), 1px `#242836` border, brand-gradient 2px focus ring, icon buttons inline on the right (upload, search-KB, voice, send) mirroring the reference's toolbar row directly beneath/inside the input.
- **File upload dropzone** (Knowledge Base panel): dashed 2px `#242836` border on `Surface 1`, becomes brand-gradient border + `Surface 2` tint on drag-over.
- Inline validation in `Error` red, 12px, below field.

## Cards
- `Surface 1` background, border-only rest state (`0 0 0 1px #242836`), gradient-glow hover state.
- 12px radius, 20px padding.
- **Suggestion cards** (idle-state prompts, replacing "Smart Budget / Analytics / Spending" from the reference): short bold title + 1-line description, e.g. "Summarize a document", "Find a policy detail", "Compare two sources" — clicking pre-fills the chat input.
- **Document cards** (Knowledge Base panel): filename, status pill (ready/processing/error), chunk count, delete icon on hover.

## Navigation
- **Sidebar** (top → bottom): logo/wordmark, search-chats input, primary nav (Home / Knowledge Base / History), collapsible chat history list grouped by recency ("Today", "Previous 7 days" — matching the reference's "Tomorrow"/"10 days ago" grouping pattern adapted to past-chat grouping), user profile chip pinned at the bottom (avatar, name, plan/role badge).
- **Top bar** (main content, right-aligned): model/provider indicator ("Groq · Llama 3.1"), dark/light toggle, GitHub link, overflow menu — mirrors the reference's top-right "AI Assistant" selector + overflow (⋯) pattern.

## Tables
Used in the Knowledge Base management view: filename, status badge, chunk count, uploaded date, delete action. `Surface 1` rows, 1px `#242836` dividers, no zebra striping (keeps the dark UI calm per reference). Status badges pill-shaped: ready = `Grounded` green, processing = `Fallback` amber, error = `Error` red.

## Empty States
- **Idle / no conversation yet**: centered gradient orb (static/slow-pulse), hero greeting ("Good evening, {name}. Ask me anything from your documents."), suggestion card row beneath — direct adaptation of the reference's idle screen.
- **No documents yet**: Knowledge Base panel shows a centered dashed dropzone with "Your knowledge base is empty — upload a document to get started."

## Error States
- **Upload failure**: inline error banner in the dropzone, `Error` red text/border, retry action.
- **Generation failure**: assistant bubble with `Error` red left border, "Something went wrong — try again," retry button, never a raw stack trace.
- **Fallback (not found in KB)**: bubble with `F0A857` amber left border/accent — visually distinct from both the grounded-green success state and the red error state, consistent with prior grounding-honesty principle: fallback is not an error.

## Accessibility (WCAG)
- WCAG 2.1 AA on the dark theme specifically verified: `Text Primary` (`#F2F3F7`) on `Background Base` (`#0B0E14`) ≈ 16.5:1 contrast; `Text Secondary` (`#8B90A0`) on same background ≈ 6.8:1 — both comfortably pass AA for body text.
- Brand-gradient text/icons never used as the *sole* indicator of state — always paired with an icon or label (gradient-on-dark can dip below AA at certain stops).
- All interactive elements keyboard-navigable; visible focus ring uses solid `#8C7CF5` (2px), not the animated gradient, for consistent focus-visibility.
- Chat stream uses `aria-live="polite"`; sidebar collapse/expand state announced via `aria-expanded`.
- Reduced-motion users get a static orb and no card-hover glow animation, per Motion Guidelines.![alt text](<AI Chatbot.webp>)