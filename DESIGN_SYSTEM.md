# Ribe Photo — Design System

This document is the single source of truth for all visual decisions.
**Consult it before implementing or redesigning any page or component.**
Every new value must be added here before it is added to the SCSS.

---

## Photography — Non-negotiable rule

**Always preserve the original photographic aspect ratio and composition.**

- Never crop, stretch, or distort photographs.
- Never force photographs into square or fixed-aspect-ratio containers.
- Use `width: 100%; height: auto;` on `<img>` elements (or CSS equivalent).
- If a layout requires a constrained slot, use `object-fit: contain` — never `cover` on photographs unless the photographer has explicitly approved the crop for that context.
- This rule applies to all sports and nature photography galleries, contact sheets, feature images, and archive thumbnails.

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

## Light Theme Pages

All pages with `body.page-light` receive `background-color: $colour-mineral` (#DDE1DF), matching the homepage light theme. This applies to: Nature & Travel portfolio · About · Contact · all individual nature galleries.

---

## Contact Page

Route: `/contact`  
Template: `templates/contact.html`  
Theme: `body.page-light`  
SCSS class prefix: `.ct-*`, scoped inside `body.page-light {}`.

### Page structure

| Section | Class | Description |
|---|---|---|
| Page heading | `.ct-header` / `.ct-title` | H1 "Get in touch" — `page-heading` mixin |
| Contact body | `.ct-body` | Asymmetric 2fr/3fr grid: intro left, form right |

No banner. No contact CTA partial. Global footer.

### Layout

| Breakpoint | Layout |
|---|---|
| Mobile (<768px) | flex column — intro then form |
| Tablet + desktop (≥768px) | grid `2fr 3fr`, `align-items: start` |

Desktop uses `$container-pad-desk` (4rem) horizontal padding; tablet uses `$container-pad-mob` (1.5rem).

### Left column content

- Eyebrow "PROJECTS & COLLABORATIONS"
- Two body-text paragraphs
- Discreet divider: `1px solid rgba($colour-anthracite, 0.18)`
- Eyebrow "BASED IN"
- Location line: `$colour-text-muted`, `1rem`
- Social icons row (Instagram, Behance, LinkedIn) — `1.25rem`, `$colour-text-muted`, teal on hover

### Form

Field names: `name`, `email`, `message`. Labels are visible `<label>` elements above each field. The form uses `id="contactForm"` (required by `script.js`) and `id="flash-message"` for the success/error display. Submission is via JS fetch to `/send_email` (POST).

Form field styling: `background-color: transparent`, `border: 1.5px solid rgba($colour-anthracite, 0.3)`, `border-radius: 3px`. Focus: `border-color: $colour-teal`, `box-shadow: 0 0 0 3px rgba($colour-teal, 0.12)`.

Submit: `.btn-secondary` (teal filled), "Send message".

### SCSS class reference

| Class | Purpose |
|---|---|
| `.ct-header` | Page heading section wrapper |
| `.ct-header__inner` | `container-inner` mixin |
| `.ct-title` | H1 — `page-heading` mixin + `$colour-anthracite` |
| `.ct-body` | Two-column section wrapper |
| `.ct-body__inner` | flex column → grid `2fr 3fr` tablet+ |
| `.ct-intro` | Left column: intro text |
| `.ct-intro__text` | Body paragraphs — `body-text` mixin |
| `.ct-eyebrow` | Section eyebrow — `eyebrow` mixin |
| `.ct-divider` | `<hr>` separator between intro and location |
| `.ct-location` | Location line — `$colour-text-muted`, `1rem` |
| `.ct-social` | Social icons flex row |
| `.ct-social__link` | Individual icon link — teal hover |
| `.ct-form-wrap` | Right column: form wrapper |
| `.ct-form__group` | Field + label group, `margin-bottom: 1.25rem` |
| `.ct-form__label` | Visible field label — `0.75rem`, uppercase |
| `.ct-form__field` | Input / textarea — transparent bg, border, teal focus |

---

## About Page

Route: `/about`  
Template: `templates/about.html`  
Theme: `body.page-light`  
SCSS class prefix: `.ab-*`, scoped inside `body.page-light {}`.

### Cloudinary images

| Template variable | Cloudinary public ID | Description |
|---|---|---|
| `about_portrait_url` | `Andrea_Ribero_qoxohn` | Opening portrait — same photograph used on the homepage About section |
| `spread_photo_url` | `ribe_About_wnx8bn` | Andrea photographing the lake — previously used as the Nature & Travel portfolio banner |
| `banner_url` | `Andrea_Ribero_bio_photo_qltpgn` | B&W biographical photograph — photographic spread secondary + OG image |

### Page structure

| Section | Class | Description |
|---|---|---|
| Opening composition | `.ab-hero` | Staggered H1 (left) + portrait + professional ID (right) |
| Biography | `.ab-bio` | Standalone editorial text: heading + 2 paragraphs |
| Photographic spread | `.ab-spread` | Asymmetric two-photo composition |
| Professional direction | `.ab-direction` | Standalone editorial text: heading + 2 paragraphs |
| Navigation | `.ab-nav` | Two CTA buttons — sports portfolio and contact |

No contact CTA partial. No CSS banner. Global footer.

### Opening composition layout

| Breakpoint | Layout |
|---|---|
| Mobile (<768px) | flex column — text stack then portrait |
| Tablet + desktop (≥768px) | grid `6fr 5fr`, `align-items: start` — text left, portrait right |

Desktop (≥1200px) uses `$container-pad-desk` (4rem) horizontal padding. Tablet uses `$container-pad-mob` (1.5rem).

**H1 stagger**: `.ab-title` is a flex column. `.ab-title__second` ("Ribero") receives `padding-left: 15%` at tablet+ to shift the second line rightward, creating the asymmetric editorial effect.

### Photographic spread layout

| Breakpoint | Layout |
|---|---|
| Mobile (<768px) | flex column — primary then secondary |
| Tablet + desktop (≥768px) | grid `5fr 3fr`, `align-items: end` — primary left, secondary right |

`.ab-spread__secondary` has `padding-top: 5rem` at tablet+ to create a vertical stagger (bottom-aligned to primary, visually offset upward).

### SCSS class reference

| Class | Purpose |
|---|---|
| `.ab-hero` | Opening composition section wrapper |
| `.ab-hero__inner` | Grid container (flex column → `6fr 5fr` tablet+) |
| `.ab-hero__text` | Left column: eyebrow + staggered H1 |
| `.ab-hero__aside` | Right column: portrait + professional ID |
| `.ab-hero__photo` | Portrait photograph wrapper |
| `.ab-hero__id` | Professional ID block below portrait |
| `.ab-title` | H1 — `page-heading` mixin + `$colour-anthracite`, flex column |
| `.ab-title__first` | First name line ("Andrea") — no offset |
| `.ab-title__second` | Surname line ("Ribero") — `padding-left: 15%` at tablet+ |
| `.ab-eyebrow` | "BEHIND THE LENS" label — `eyebrow` mixin, `margin: 0` |
| `.ab-role` | "FREELANCE PHOTOGRAPHER" — uppercase, `0.7rem`, `$colour-text-muted` |
| `.ab-location` | Location line — `0.875rem`, `$colour-text-muted` |
| `.ab-h2` | Section heading H2 — `heading-mobile/tablet/desktop` mixins |
| `.ab-bio` | Biography section wrapper |
| `.ab-bio__inner` | `container-inner` mixin — provides consistent gutters |
| `.ab-spread` | Photographic spread section wrapper |
| `.ab-spread__inner` | Grid container (flex column → `5fr 3fr` tablet+) |
| `.ab-spread__primary` | Dominant photograph (left, full height) |
| `.ab-spread__secondary` | Smaller photograph (right, vertically offset) |
| `.ab-direction` | Professional direction section wrapper |
| `.ab-direction__inner` | `container-inner` mixin |
| `.ab-nav` | Navigation section wrapper |
| `.ab-nav__inner` | `container-inner` mixin |
| `.ab-nav__buttons` | Flex row (tablet+) of two CTA buttons |

### Buttons

| Button | Class | Link |
|---|---|---|
| Explore my work | `.btn-secondary` (teal filled) | `url_for('sports')` |
| Get in touch | `.btn-outline-dark` (outlined) | `url_for('contact')` |

### Photographs

All photographs use `width: 100%; height: auto; display: block` — natural aspect ratios preserved, no cropping, no `object-fit: cover`.

---

## Nature & Travel Portfolio

Route: `/galleries`  
Template: `templates/galleries.html`  
Theme: `body.page-light`  
SCSS class prefix: `.nt-*`, scoped inside `body.page-light {}`.

Cover images for all nine collections are generated by `cloudinary_url()` at request time. No manifest, no new Cloudinary integration.

### Page structure

| Section | Element | Notes |
|---------|---------|-------|
| Page heading | `.nt-header` / `.nt-title` | `page-heading` mixin + `$colour-anthracite` |
| Introduction | `.nt-intro` | `body-text` mixin, `max-width: 65ch` per paragraph |
| Portfolio | `.nt-portfolio` | Three groups, flex column, `gap: 3rem` / `3.5rem` desktop |

### Collections, grouped

| Group eyebrow         | Collections (title → Flask endpoint)                                 |
|-----------------------|----------------------------------------------------------------------|
| THROUGH THE SEASONS   | Summer Vibes → `mountains_summer`, Autumn Vibes → `mountains_autumn`, Winter Vibes → `mountains_winter` |
| LANDSCAPES & DETAILS  | Leman Colors → `lake_leman`, Sahara Sand → `sahara_sands`, Mushroom → `mushrooms` |
| TRAVEL                | Greece → `greece`, Dubrovnik → `dubrovnik_croatia`, Plitvice National Park → `plitvice_national_park_croatia` |

### Grid

| Breakpoint | Columns | Gap    |
|------------|---------|--------|
| Mobile     | 1       | 1.5rem |
| Tablet     | 2       | 1.5rem |
| Desktop    | 3       | 1.5rem |

Gaps are equal horizontally and vertically at every breakpoint.

### SCSS class reference

| Class | Purpose |
|---|---|
| `.nt-header` | Page heading section wrapper |
| `.nt-title` | H1 — `page-heading` mixin + `$colour-anthracite` |
| `.nt-intro` | Introduction text section |
| `.nt-portfolio` | Outer portfolio wrapper |
| `.nt-group` | One group (eyebrow + grid) |
| `.nt-group__eyebrow` | Category label — `eyebrow` mixin |
| `.nt-grid` | Responsive 1→2→3-column grid |
| `.nt-card` | Fully-clickable collection card (`<a>`) |
| `.nt-card__img` | Cover photograph — `width:100%; height:auto` |
| `.nt-card__title` | Collection name below photograph |

### Card hover / focus

- Hover: image opacity → 0.82; title colour → `$colour-teal`
- Focus-visible: `2px solid $colour-teal` outline, 4px offset
- No dark overlays. No transforms. Aspect ratios never modified.

### No contact CTA

The Nature & Travel portfolio page does not include the shared contact CTA. The page closes with the existing global footer.

---

## Individual Nature Gallery Pages

Routes: `/mountains_summer`, `/mountains_winter`, `/mountains_autumn`, `/lake_leman`, etc.  
SCSS class prefix: `.ng-*`, scoped inside `body.page-light {}`.  
Theme: `body.page-light` — mineral-grey background, same as the Nature & Travel portfolio.  
Back-link target: `/galleries` (the Nature & Travel portfolio overview).

### Layout

Each individual gallery page follows a fixed four-section structure:

1. **Header** (`.ng-header`): back link, eyebrow (location/category), H1 (gallery title)
2. **Feature** (`.ng-feature`): title photograph (left) + introductory text (right) on desktop; stacked on mobile
3. **Gallery** (`.ng-gallery`): masonry photograph grid using existing global `.gallery-grid` / `.gallery-item`
4. **Footer** (`.ng-foot`): closing back link to `/galleries`

No contact CTA. No banner overlay. No Bootstrap `container` class.

### Feature section layout

| Breakpoint | Layout |
|------------|--------|
| Mobile + tablet (< 1200px) | flex column — photograph above, text below |
| Desktop (≥ 1200px) | grid `3fr 2fr`, `column-gap: 3rem`, `align-items: start` |

Introductory text: `body-text` mixin, `margin-bottom: 1.25rem` per paragraph; last paragraph has no bottom margin.

### Photography

- Banner/title photograph: `width: 100%; height: auto` — natural aspect ratio always preserved.
- Masonry gallery: global `.gallery-grid` (3 columns → 2 → 1) with `column-gap: 10px`; `break-inside: avoid; margin-bottom: 10px` per item.
- Gallery image corners: `border-radius: 0` (overrides the global 5px for redesigned pages).
- Lightbox: `data-lightbox` and `data-title` attributes on the `<a>` wrapper; handled by global `script.js`.

### SCSS class reference

| Class | Purpose |
|---|---|
| `.ng-back-link` | Discreet teal navigation link (back to `/galleries`) |
| `.ng-header` | Page heading section wrapper |
| `.ng-header__inner` | Flex column container for back link + eyebrow + h1 |
| `.ng-eyebrow` | Location/category label — `eyebrow` mixin, `margin: 0` |
| `.ng-title` | H1 — `page-heading` mixin + `$colour-anthracite` |
| `.ng-feature` | Opening feature section |
| `.ng-feature__inner` | Flex column (mobile) → grid `3fr 2fr` (desktop) |
| `.ng-feature__photo` | Photograph column (`img`: `width:100%; height:auto`) |
| `.ng-feature__text` | Introductory text column (`body-text` mixin per `p`) |
| `.ng-gallery` | Masonry gallery section wrapper |
| `.ng-gallery__inner` | `container-inner` mixin — provides consistent gutters |
| `.ng-foot` | Closing navigation section |
| `.ng-foot__inner` | `container-inner` mixin |

### Back link style

`.ng-back-link`: `$colour-teal`, `0.875rem`, `font-weight: 500`, `letter-spacing: 0.02em`, no underline.  
Hover/focus-visible: colour → `$colour-teal-hover`.  
Focus-visible: `2px solid $colour-teal` outline, 3px offset.

### No contact CTA

Individual nature gallery pages do not include the shared contact CTA partial. The page closes with the global footer.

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

## Sports Editorial Gallery

Routes: `/sports/<slug>` with a gallery manifest at `data/events/<slug>/manifest.json`.  
SCSS class prefix: `.seg-*`, scoped inside `body.page-dark {}`.  
Template: `templates/sports_event.html`.  
Gallery blocks are built by `_build_gallery_blocks()` in `app.py` — zero Admin API calls at request time.

### Spacing token

| Variable   | Value   | Usage                                                     |
|------------|---------|-----------------------------------------------------------|
| `$seg-gap` | `1rem`  | Uniform gap between all gallery blocks, rows, and columns |

This single token drives all spacing in the gallery: the outer flex gap on `.seg-gallery__inner`, the grid gap within `.seg-block--two`, `.seg-block--three-portrait`, and `.seg-block--mixed-two`. Horizontal and vertical gaps are equal at every breakpoint. Do not add block-level padding that would accumulate on top of this gap.

### Mobile stacking rule (< 768px)

All editorial blocks display photographs in a single column below 768px. No exceptions.

| Block type       | Mobile layout                                 |
|------------------|-----------------------------------------------|
| `full`           | Photo full-width — no change needed           |
| `two`            | 1fr (stacked) → `1fr 1fr` at tablet+          |
| `three-portrait` | 1fr (stacked) → `1fr 1fr 1fr` at tablet+      |
| `mixed-two`      | 1fr (stacked) → `var(--mixed-cols)` at tablet+ |
| `text-photo`     | flex column (text then photo) → grid at tablet+ |
| `photo-text`     | flex column (photo then text) → grid at tablet+ |
| `text`           | Full-width, constrained to `max-width: 55ch`  |

### `sizes` for mobile

All `sizes` attributes use `calc(100vw - 3rem)` as their mobile (no-breakpoint) fallback. This reflects the `$container-pad-mob: 1.5rem` applied left and right by the `container-inner` mixin (1.5 × 2 = 3rem). The `mixed-two` block computes per-image sizes dynamically from aspect ratios; the mobile fallback is always `calc(100vw - 3rem)`.

### Mixed-orientation columns

`.seg-block--mixed-two` column widths are set via the `--mixed-cols` CSS custom property, computed in `_build_gallery_blocks()` from each image's `aspect_ratio` in the manifest. The formula `ar0:ar1` produces equal displayed heights for both photographs without cropping. The fallback is `1fr 1fr`.

### Block types

| Type             | SCSS class                    | Description                                      |
|------------------|-------------------------------|--------------------------------------------------|
| `full`           | `.seg-block--full`            | Single photograph spanning the full container    |
| `text-photo`     | `.seg-block--text-photo`      | Text left (5fr) + portrait right (4fr) on desktop |
| `photo-text`     | `.seg-block--photo-text`      | Portrait left (2fr) + text right (3fr) on desktop |
| `two`            | `.seg-block--two`             | Two photographs side by side (1fr 1fr)           |
| `three-portrait` | `.seg-block--three-portrait`  | Three portraits side by side (1fr 1fr 1fr)       |
| `mixed-two`      | `.seg-block--mixed-two`       | Portrait + landscape, AR-proportioned columns    |
| `text`           | `.seg-block--text`            | Full-width text passage, `max-width: 55ch`       |

### Text colour

Editorial passages use `$colour-mineral` (#DDE1DF) — the standard dark-page body tone. Do not use `$colour-footer-text` (#B8BABC) for body text in gallery blocks.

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
