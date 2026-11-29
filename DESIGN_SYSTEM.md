# Ribe Photo — Design System

This document is the single source of truth for all visual decisions.
**Consult it before implementing or redesigning any page or component.**
Every new value must be added here before it is added to the SCSS.

---

## Brand Colours

| Token (SCSS variable)  | Hex       | Usage                                     |
|------------------------|-----------|-------------------------------------------|
| `$colour-mineral`      | `#DDE1DF` | Light theme background; hero gradient     |
| `$colour-anthracite`   | `#222426` | Dark theme background; all headings; footer |
| `$colour-teal`         | `#396B6E` | Primary CTA button; dark-page sports nav  |
| `$colour-teal-hover`   | `#2d5557` | CTA hover / active                        |
| `$colour-teal-light`   | `#9CC9CB` | Sports nav accent (light and dark pages)  |
| `$colour-text-muted`   | `#40494B` | Body text, eyebrows, captions on light    |
| `$colour-footer-text`  | `#B8BABC` | Footer copy                               |
| `$colour-footer-accent`| `#F5F5F3` | Footer accent link                        |
| `$colour-footer-border`| `#424548` | Footer top border                         |

---

## Themes

### Light theme (default)
Pages: Homepage · Nature & Travel gallery · Individual nature galleries · About · Contact

- Background: `$colour-mineral` (`#DDE1DF`)
- Headings: `$colour-anthracite`
- Body text: `$colour-text-muted`
- Navbar at top: mineral-grey bg, anthracite text, **black** logo (`filter: brightness(0)`)
- Navbar on scroll (desktop ≥1200px): anthracite bg, mineral-grey text, **white** logo

Apply with: `body.page-home` (homepage) or `body.page-light` (future pages).

### Dark theme
Pages: Sports portfolio · Individual sports event galleries

- Background: `$colour-anthracite`
- Headings: `$colour-mineral`
- Body text: `$colour-mineral` / lighter tones
- Navbar at top: anthracite bg, mineral-grey text, **white** logo
- Navbar on scroll (desktop ≥1200px): mineral-grey bg, anthracite text, **black** logo

Apply with: `body.page-dark` via the `body_class` Jinja block in each template.

### Scroll inversion
- Threshold: **72 px** (`NAVBAR_SCROLL_THRESHOLD` in `script.js`)
- Triggered by: `is-scrolled` class toggled on `.navbar` by JS
- Transition: `all 250ms ease` on the navbar element
- Breakpoint: **desktop only (≥1200px)**; mobile/tablet navbar colour is static
- Logo: `filter: brightness(0)` for black; `filter: none` for white; transitions in 250ms

---

## Typography

All text uses **Poppins** (Google Fonts, weights 400 / 500 / 700 / 800 / 900).

### Mixins (`scss/styles.scss`)

| Mixin               | Use                                                              |
|---------------------|------------------------------------------------------------------|
| `heading-mobile`    | Section headings at mobile (< 768px)                             |
| `heading-tablet`    | Section headings at tablet (768–1199px)                          |
| `heading-desktop`   | Section headings at desktop (≥1200px)                            |
| `page-heading`      | Primary page heading — sports, About, Contact and future pages   |
| `eyebrow`           | Section eyebrow / label                                          |
| `figcaption-style`  | Photo captions under images                                      |
| `body-text`         | Paragraph body copy                                              |

### Canonical values (do not deviate)

| Level              | Font size                          | Weight | Line-height | Letter-spacing |
|--------------------|------------------------------------|--------|-------------|----------------|
| Hero headline      | `clamp(2.75rem, 19vw, 7rem)` mob   | 800    | 1.12        | −0.02em        |
|                    | `clamp(4rem, 10.8vw, 12rem)` tab+  | 800    | 1.08        |                |
| Section heading    | `clamp(2.5rem, 12.1vw, 4rem)` mob  | 800    | 1.08        | −0.02em        |
|                    | `clamp(4rem, 7.7vw, 7.7rem)` tab   | 800    | 1.0         |                |
|                    | `clamp(4.75rem, 8.2vw, 8.2rem)` dk | 800    | 1.0         |                |
| **Page heading**   | `clamp(2.5rem, 12.1vw, 4rem)` mob  | 800    | **1.12**    | −0.02em        |
| (via `page-heading` mixin) | `clamp(4rem, 7.7vw, 7.7rem)` tab | 800 | **1.08** |                |
|                    | `clamp(4.75rem, 8.2vw, 8.2rem)` dk | 800    | **1.08**    |                |
| Eyebrow / label    | `0.7rem`                           | 500    | —           | 0.25em         |
| Figcaption         | `0.7rem`                           | 500    | —           | 0.2em          |
| Nav links          | `0.875rem`                         | 500    | —           | 0.05em         |
| Body copy          | `1rem`                             | 400    | 1.7         | —              |

The **page-heading** mixin uses slightly larger line-heights (1.12 / 1.08) compared to section headings (1.08 / 1.0) to prevent descenders/ascenders touching when the title wraps onto two lines. No colour is defined in the mixin — apply `color: $colour-anthracite` on light pages and `color: $colour-mineral` on dark pages.

---

## Layout & Spacing

### Container

| Variable              | Value   | Usage                                     |
|-----------------------|---------|-------------------------------------------|
| `$container-max`      | 1400px  | `max-width` on all `__inner` wrappers     |
| `$container-pad-mob`  | 1.5rem  | Horizontal padding mobile/base            |
| `$container-pad-desk` | 4rem    | Horizontal padding desktop (≥1200px)      |

### Breakpoints

| Variable        | Value     |
|-----------------|-----------|
| `$bp-tablet`    | 768px     |
| `$bp-desktop`   | 1200px    |
| `$bp-mobile-max`| 767.98px  |
| `$bp-tablet-max`| 1199.98px |
| `$bp-nav-max`   | 991.98px  |

### Section spacing (desktop)

| Section transition       | Top padding | Bottom padding |
|--------------------------|-------------|----------------|
| Sports                   | 6rem        | 5rem           |
| Nature (tight join)      | 1rem        | 5rem           |
| About (tight join)       | 4.5rem      | 6rem           |
| Contact (tight join)     | 3.5rem      | 4rem           |

---

## Buttons

Both variants are defined globally in `scss/styles.scss`. Base `.btn` override applies site-wide: `border-radius: 4px`, `min-height: 44px` (accessibility), `padding: 0.6rem 1.75rem`, `transition: background-color / border-color / color 250ms ease`.

### `.btn-secondary` — primary CTA (filled teal)

| State   | Background         | Text  | Border             |
|---------|--------------------|-------|--------------------|
| Default | `$colour-teal`     | white | `$colour-teal`     |
| Hover   | `$colour-teal-hover` | white | `$colour-teal-hover` |

Identical on light and dark pages.

### `.btn-outline-dark` — secondary CTA (outlined)

Implemented via Bootstrap 5 CSS variables. Background is `transparent` by default on all states.

#### Light theme (global default)

| State        | Background               | Text / Border            |
|--------------|--------------------------|--------------------------|
| Default      | transparent              | `$colour-anthracite`     |
| Hover / Focus| `$colour-anthracite`     | `$colour-mineral`        |

#### Dark theme (`body.page-dark`)

| State        | Background               | Text / Border            |
|--------------|--------------------------|--------------------------|
| Default      | transparent              | `$colour-mineral`        |
| Hover / Focus| `$colour-mineral`        | `$colour-anthracite`     |

Implemented in SCSS via `--bs-btn-color`, `--bs-btn-border-color`, `--bs-btn-hover-bg`, `--bs-btn-hover-border-color`, `--bs-btn-hover-color` (and their `active` equivalents). Focus-visible uses the same fill as hover (Bootstrap's default behaviour).

---

## Navigation Links

All four nav items (SPORTS, NATURE, ABOUT, CONTACT) use identical colour rules — there is no special treatment for any individual item in the default or hover state.

### Colour by header state

| Header state                          | Default            | Hover / Focus      | Active page        | Underline          |
|---------------------------------------|--------------------|--------------------|--------------------|---------------------|
| Light (mineral-grey bg)               | `$colour-anthracite` | `$colour-teal`   | `$colour-teal`     | `$colour-teal`      |
| Dark (anthracite bg, or scrolled light page) | `$colour-mineral` | `$colour-teal-light` | `$colour-teal-light` | `$colour-teal-light` |

The active accent adapts automatically — `is-scrolled` changes the colour via CSS cascade, no JS needed.

### Active page indicator

Determined in `base.html` via `request.endpoint`. Use Bootstrap's `.active` class — do not use a separate flag.

| Nav item | Active when `request.endpoint` is…                                                                                       |
|----------|--------------------------------------------------------------------------------------------------------------------------|
| SPORTS   | `'sports'`, `'sports_event'`                                                                                             |
| NATURE   | `'galleries'`, `'lake_leman'`, `'plitvice_national_park_croatia'`, `'dubrovnik_croatia'`, `'mountains_autumn'`, `'sahara_sands'`, `'mushrooms'`, `'mountains_summer'`, `'mountains_winter'`, `'greece'` |
| ABOUT    | `'about'`                                                                                                                |
| CONTACT  | `'contact'`                                                                                                              |

**Homepage (`'index'`)**: no nav item is active.

### Underline behaviour

Animated `::after` pseudo-element (height 2px). Width animates `0 → 100%` on hover/focus. For the active page, underline is always at 100% (no animation delay). Underline colour transitions with the header inversion (`background-color 250ms ease` on `::after`).

### Technical notes

- `nav-link-sports` class is kept in HTML for semantic targeting but carries no CSS colour treatment.  
- Do not add per-item colour overrides — all items must remain visually equal in the default state.  
- When adding future sports routes, add their endpoint names to the SPORTS `active` condition in `base.html`.

---

## Header / Navbar

### Architecture

One shared `<nav class="navbar navbar-expand-lg navbar-dark">` in `base.html`. `position: sticky; top: 0` on all pages — no `fixed-top`, no per-page positioning override.

The `is-scrolled` class is toggled on `.navbar` by `script.js` at 72px. CSS gates colour inversion to `@media (min-width: 1200px)` only.

### Implementation: CSS custom properties

The header is driven by a single set of global rules. Theme values are CSS custom properties set on `:root` (light, default) or `body.page-dark` (dark). The same rules serve every page — no page-scoped nav selectors.

**Scroll inversion**: `.navbar.is-scrolled` redefines `--nav-link`, `--nav-accent`, and `--nav-social` to their `-s` scrolled-state companions. All descendant rules pick up the new values via CSS custom property inheritance — no additional selectors needed.

| Custom property         | Light (`:root`)             | Dark (`body.page-dark`)       |
|-------------------------|-----------------------------|-------------------------------|
| `--nav-bg`              | `$colour-mineral`           | `$colour-anthracite`          |
| `--nav-link`            | `$colour-anthracite`        | `$colour-mineral`             |
| `--nav-accent`          | `$colour-teal`              | `$colour-teal-light`          |
| `--nav-social`          | `$colour-text-muted`        | `$colour-mineral`             |
| `--nav-logo-filter`     | `brightness(0)` (black)     | `none` (white)                |
| `--nav-bg-s`            | `$colour-anthracite`        | `$colour-mineral`             |
| `--nav-link-s`          | `$colour-mineral`           | `$colour-anthracite`          |
| `--nav-accent-s`        | `$colour-teal-light`        | `$colour-teal`                |
| `--nav-logo-filter-s`   | `none` (white)              | `brightness(0)` (black)       |

### Header theme assignment

| Body class      | Pages                                                                  |
|-----------------|------------------------------------------------------------------------|
| `page-home`     | Homepage only (also drives homepage content styles)                    |
| `page-light`    | About · Contact · Nature portfolio · All 9 nature galleries · Privacy & Terms · 404 · 500 |
| `page-dark`     | Future sports portfolio · Future sports event pages                    |

Pages without a body class (should not exist) fall back to light header via `:root` defaults.

### Removal of legacy navbar styling

The following have been removed and must not be re-introduced:

- Global `.navbar { background-color: rgba(0,0,0,0.3) }` semi-transparent legacy rule
- `.navbar-sticky` class and its CSS
- `fixed-top` class on the `<nav>` element
- Page-scoped `.navbar-dark .navbar-nav .nav-link` colour rules inside `body.page-home` or `body.page-dark`
- Hardcoded `rgba(255,255,255,*)` values in mobile nav toggler / social border
- `isThemedPage` check in `script.js` and legacy `bg-dark`/`navbar-sticky` JS toggles

---

## Shared Contact CTA

Extracted as `templates/partials/contact_cta.html` and used on both the homepage and sports pages.

CSS class: `.cta-contact` (global, not scoped to any page class).

Heading colour: `$colour-anthracite` by default; `$colour-mineral` inside `body.page-dark`.

| Breakpoint  | Padding (global)         | Padding (sports `body.page-dark`) | Heading size                    |
|-------------|--------------------------|------------------------------------|---------------------------------|
| Mobile      | 3.5rem top / 3rem bot    | 2.5rem top / 3rem bot              | `clamp(2.5rem, 15.5vw, 6rem)` |
| Tablet      | 5rem top / 3.5rem bot    | 3.75rem top / 3.5rem bot           | `clamp(4rem, 11vw, 9rem)`      |
| Desktop     | 3.5rem top / 4rem bot    | 2.5rem top / 4rem bot              | `clamp(6.5rem, 8.8vw, 8rem)`  |

On `body.page-dark` a thin mineral-grey `border-top: 1px solid rgba(221, 225, 223, 0.15)` is applied above the section. The footer's existing `border-top` acts as the lower separator — no duplicate line is added.

---

## Sports Portfolio

Routes: `/sports` (index) · `/sports/<slug>` (event detail)  
Template theme: `body.page-dark` on all sports pages.  
Event data: `SPORTS_EVENTS` list in `app.py` — slug, title, sport, classification, start/end dates, date_display, venue, city, country, cloudinary_id, alt_text, published.  
Events are sorted newest-to-oldest by `start_date`; unpublished events are excluded.

### Typography on dark pages

Page heading uses the `page-heading` mixin with `color: $colour-mineral`.

| Element                        | Colour token                            |
|--------------------------------|-----------------------------------------|
| Page h1 (`sp-page-title`)      | `$colour-mineral`                       |
| Event title (`sp-feature__title`) | `$colour-mineral`                    |
| "LATEST PROJECT" eyebrow       | `$colour-teal-light` (contextual rule)  |
| Discipline / classification    | `$colour-footer-text` (#B8BABC)         |
| Dates                          | `$colour-mineral`                       |
| Venue / location               | `$colour-footer-text` (#B8BABC)         |
| Other eyebrows (PREVIOUS EVENTS) | `rgba(221, 225, 223, 0.6)`            |

### SCSS class prefix: `.sp-*`

All sports page styles are scoped inside `body.page-dark {}`.

| Class                  | Purpose                                             |
|------------------------|-----------------------------------------------------|
| `.sp-eyebrow`          | Section eyebrow (LATEST PROJECT, PREVIOUS EVENTS)   |
| `.sp-discipline-label` | Event discipline / classification label             |
| `.sp-title-section`    | Page heading wrapper                                |
| `.sp-page-title`       | Main page h1 (Sports photography / event name)      |
| `.sp-feature`          | Latest-event feature section                        |
| `.sp-feature__fig`     | Feature image (2/3 width on desktop)                |
| `.sp-feature__info`    | Info panel (1/3 width on desktop)                   |
| `.sp-feature__title`   | Event title inside info panel                       |
| `.sp-archive`          | Previous-events grid (hidden when only 1 event)     |
| `.sp-archive__grid`    | 1-col mobile / 2-col tablet / 3-col desktop         |

### Feature section layout

| Breakpoint | Layout                                                      |
|------------|-------------------------------------------------------------|
| Mobile     | Column: image above, info below                             |
| Tablet     | Column: image above, info below                             |
| Desktop    | Grid 2fr + 1fr, `column-gap: 2rem`, info top-aligned (`align-items: start`) |

### Archive grid visibility

The archive section is wrapped in `{% if previous_events %}` in the template — it only renders when there are 2+ published events. With a single event, no archive section appears.

---

## Footer

Always anthracite (`$colour-anthracite` / `#222426`) on every page.
Defined globally in `.site-footer` — do not scope to any page class.

---

## Build

```bash
npm run sass:build
git checkout HEAD -- static/css/bootstrap.css
```

The second command is mandatory after every SCSS compile — the build regenerates `bootstrap.css` and must be restored from git.
