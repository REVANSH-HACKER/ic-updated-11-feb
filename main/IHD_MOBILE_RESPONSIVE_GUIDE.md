# IHD V2 Mobile Responsive - Step by Step Guide

## File Location
`main/templates/platforms/health_dialogue_v2.html`

---

## 1. HERO SECTION - Mobile CSS

### Logo (Hidden on Desktop, Visible on Mobile)
```css
/* Desktop - Hide logo */
.ihd-hero-logo {
    display: none;
}

/* Mobile - Show logo */
@media (max-width: 767px) {
    .ihd-hero-logo {
        display: block !important;      /* Show logo on mobile */
        width: 240px !important;         /* Logo width */
        height: auto !important;         /* Auto height */
        margin: 0 auto 1cm auto !important;  /* Center with 1cm gap below */
    }
}
```

### Title on 3 Lines
```css
/* Desktop - Title in one line */
.ihd-title-line {
    display: inline;
}

/* Mobile - Each word on separate line */
@media (max-width: 767px) {
    .ihd-title-line {
        display: block !important;  /* Each word on new line */
    }

    .ihd-hero h1 {
        font-size: 4.5rem !important;  /* Big title */
        line-height: 1.05 !important;   /* Tight line height */
        font-weight: 600 !important;    /* Not too bold */
    }
}
```

### Badge (Capsule below logo)
```css
@media (max-width: 767px) {
    .ihd-hero-badge {
        font-size: 0.9rem !important;
        padding: 0.5rem 1.2rem !important;
        margin-bottom: 0.3cm !important;  /* Small gap to title */
        align-self: center !important;    /* Center align */
        border-radius: 50px !important;   /* Pill shape */
    }
}
```

---

## 2. SECTION HEADERS

### All Section Titles
```css
@media (max-width: 767px) {
    .ihd-section-header {
        margin-bottom: 2cm !important;  /* Gap between title and boxes */
    }

    .ihd-section-title {
        font-size: 2.2rem !important;   /* Title size */
        margin-bottom: 0.3rem !important;
        font-weight: 500 !important;    /* Professional weight */
    }
}
```

---

## 3. HORIZONTAL SCROLL CARDS

### Basic Structure for Any Scroll Container
```css
@media (max-width: 767px) {
    .scroll-container {
        display: flex !important;           /* Flex layout */
        flex-wrap: nowrap !important;       /* No wrapping */
        overflow-x: scroll !important;      /* Horizontal scroll */
        scroll-snap-type: x mandatory !important;  /* Snap to cards */
        -webkit-overflow-scrolling: touch !important;  /* Smooth iOS scroll */
        gap: 0 !important;                  /* No gap for full width cards */
    }

    .scroll-card {
        flex: 0 0 100vw !important;         /* Full screen width */
        min-width: 100vw !important;
        scroll-snap-align: start !important; /* Snap at start */
    }
}
```

---

## 4. KEY PILLARS SECTION

### Move Grid Outside Container (HTML)
```html
<!-- BEFORE: Inside container (limited width) -->
<div class="ihd-container">
    <div class="ihd-pillars-grid">...</div>
</div>

<!-- AFTER: Outside container (full width) -->
<div class="ihd-container">
    <div class="ihd-section-header">...</div>
</div>
<div class="ihd-pillars-grid">...</div>  <!-- Now outside! -->
```

### Pillars CSS
```css
@media (max-width: 767px) {
    .ihd-pillars-grid {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 0 !important;
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        width: 100% !important;
    }

    .ihd-pillar-card {
        flex: 0 0 100vw !important;     /* Full width = 1 card at a time */
        min-width: 100vw !important;
        height: 70vh !important;         /* 70% of screen height */
        border-radius: 0 !important;     /* No rounded corners */
    }
}
```

---

## 5. ROLE OF IHD SECTION

### Title Size
```html
<h2 class="ihd-section-title" style="font-size: 2.2rem !important;">
    Role of India Health Dialogue
</h2>
```

### Role Cards CSS
```css
@media (max-width: 767px) {
    .ihd-role-card {
        flex: 0 0 90vw !important;      /* 90% width */
        min-width: 90vw !important;
        min-height: 50vh !important;    /* 50% screen height */
        padding: 2rem !important;
    }

    .ihd-role-card h3 {
        font-size: 1.8rem !important;   /* Card title */
    }

    .ihd-role-card p {
        font-size: 1.2rem !important;   /* Card text */
        line-height: 1.6 !important;
    }
}
```

---

## 6. NEWS SECTION - ENTANGLED GRID

### Keep Grid Layout on Mobile (Not Horizontal Scroll)
```css
@media (max-width: 768px) {
    .news-grid-container {
        display: grid !important;
        grid-template-columns: 1.2fr 1fr !important;  /* 2 columns */
        gap: 0.5rem !important;
    }

    .news-grid-bottom {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;  /* 3 columns */
        gap: 0.5rem !important;
    }
}
```

---

## 7. COMMON SIZE CONVERSIONS

| CM | REM | PX (approx) |
|----|-----|-------------|
| 1cm | 0.4rem | 38px |
| 2cm | 0.8rem | 76px |
| 3cm | 1.2rem | 113px |
| 5cm | 2rem | 189px |

---

## 8. HOW TO TEST

1. Open Chrome DevTools (F12)
2. Click mobile icon (Toggle device toolbar)
3. Select any phone (iPhone, Pixel, etc.)
4. Hard refresh: `Ctrl+Shift+R`

---

## 9. TROUBLESHOOTING

### Scroll Not Working?
1. Check `overflow-x: auto` or `overflow-x: scroll`
2. Check parent container doesn't have `overflow: hidden`
3. Cards must have fixed width (`flex: 0 0 100vw`)

### 2 Cards Showing Instead of 1?
1. Move scroll container OUTSIDE `.ihd-container`
2. Set card width to `100vw` (full viewport width)
3. Set `gap: 0` on container

### CSS Not Applying?
1. Add `!important` to override
2. Check media query: `@media (max-width: 767px)`
3. Hard refresh browser cache
