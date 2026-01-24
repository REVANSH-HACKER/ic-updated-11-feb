# IIH (India Investment Hub) - Mobile Responsive Guide

## File Location on EC2
```bash
/var/www/ic-chamber/main/templates/platforms/investment_hub.html
```

---

## STEP 1: HERO SECTION

### 1.1 Add Logo (Hidden on Desktop, Visible on Mobile)

**Find this HTML:**
```html
<div class="iih-hero-left">
```

**Add logo image after it:**
```html
<img src="{% static 'assets/images/new-logo.png' %}" alt="India Chamber Logo" class="iih-hero-logo">
```

**Add this CSS inside `<style>` tag:**
```css
/* Desktop - Hide logo */
.iih-hero-logo {
    display: none;
}

/* Mobile - Show logo */
@media (max-width: 767px) {
    .iih-hero-logo {
        display: block !important;
        width: 240px !important;
        height: auto !important;
        margin: 0 auto 1cm auto !important;
    }
}
```

---

### 1.2 Title on 3 Lines

**Find this HTML:**
```html
<h1>India Investment Hub</h1>
```

**Change to:**
```html
<h1>
    <span class="iih-title-line">India</span>
    <span class="iih-title-line">Investment</span>
    <span class="iih-title-line">Hub</span>
</h1>
```

**Add this CSS:**
```css
/* Desktop - inline */
.iih-title-line {
    display: inline;
}

/* Mobile - block (each word on new line) */
@media (max-width: 767px) {
    .iih-title-line {
        display: block !important;
    }

    .iih-hero h1 {
        font-size: 4.5rem !important;
        line-height: 1.05 !important;
        font-weight: 600 !important;
    }
}
```

---

### 1.3 Hero Full Screen

**Add this CSS:**
```css
@media (max-width: 767px) {
    .iih-hero {
        min-height: 100vh !important;
        padding: 0.5cm 1.5rem 2rem 1.5rem !important;
    }

    .iih-hero-subtitle {
        font-size: 1.5rem !important;
        line-height: 1.3 !important;
    }

    .iih-hero-buttons {
        flex-direction: row !important;
        gap: 0.8rem !important;
    }

    .iih-btn {
        padding: 0.7rem 1.2rem !important;
        font-size: 0.85rem !important;
    }
}
```

---

## STEP 2: SECTION HEADERS

**Add this CSS:**
```css
@media (max-width: 767px) {
    .iih-section {
        min-height: 100vh !important;
        padding: 1rem 0 !important;
    }

    .iih-section-header {
        margin-bottom: 2cm !important;
    }

    .iih-section-title {
        font-size: 2.2rem !important;
        font-weight: 500 !important;
    }

    .iih-section-subtitle {
        font-size: 1rem !important;
    }
}
```

---

## STEP 3: CARD SECTIONS - HORIZONTAL SCROLL

### 3.1 Generic Pattern for All Card Sections

**CSS Pattern:**
```css
@media (max-width: 767px) {
    .iih-cards-container {
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        -webkit-overflow-scrolling: touch !important;
        gap: 15px !important;
        scrollbar-width: none !important;
    }

    .iih-cards-container::-webkit-scrollbar {
        display: none !important;
    }

    .iih-card {
        flex: 0 0 85vw !important;
        min-width: 85vw !important;
        scroll-snap-align: start !important;
    }
}
```

---

## STEP 4: INVESTMENT PILLARS - ONE CARD AT A TIME

### 4.1 Move Grid Outside Container

**BEFORE:**
```html
<div class="iih-container">
    <div class="iih-section-header">...</div>
    <div class="iih-pillars-grid">...</div>
</div>
```

**AFTER:**
```html
<div class="iih-container">
    <div class="iih-section-header">...</div>
</div>
<!-- Outside container for full width -->
<div class="iih-pillars-grid">...</div>
```

### 4.2 Remove overflow:hidden

**Find:**
```html
<section class="iih-section" style="overflow: hidden;">
```

**Change to:**
```html
<section class="iih-section iih-pillars-section">
```

### 4.3 Pillars CSS

```css
@media (max-width: 767px) {
    .iih-pillars-section {
        overflow: visible !important;
    }

    .iih-pillars-grid {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 0 !important;
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        -webkit-overflow-scrolling: touch !important;
        width: 100vw !important;
        scrollbar-width: none !important;
    }

    .iih-pillars-grid::-webkit-scrollbar {
        display: none !important;
    }

    .iih-pillar-card {
        flex: 0 0 100vw !important;
        min-width: 100vw !important;
        max-width: 100vw !important;
        height: 80vh !important;
        border-radius: 0 !important;
        scroll-snap-align: start !important;
    }
}
```

---

## STEP 5: GENESIS/FRAMEWORK CARDS

**Add this CSS:**
```css
@media (max-width: 767px) {
    .iih-genesis-scroll {
        display: flex !important;
        gap: 15px !important;
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        -webkit-overflow-scrolling: touch !important;
        scrollbar-width: none !important;
    }

    .iih-genesis-scroll::-webkit-scrollbar {
        display: none !important;
    }

    .iih-genesis-card {
        flex: 0 0 80vw !important;
        min-width: 80vw !important;
        scroll-snap-align: start !important;
    }

    .iih-genesis-card-image {
        height: 35vh !important;
    }

    .iih-genesis-card h3 {
        font-size: 1.4rem !important;
        font-weight: 500 !important;
    }

    .iih-genesis-card p {
        font-size: 1rem !important;
    }
}
```

---

## STEP 6: PARTNERS SECTION

**Add this CSS:**
```css
@media (max-width: 767px) {
    .iih-partners-grid {
        grid-template-columns: repeat(2, 1fr) !important;
        gap: 1rem !important;
    }

    .iih-partner-box {
        padding: 1.5rem !important;
        min-height: 100px !important;
    }

    .iih-partner-box img {
        max-height: 50px !important;
    }
}
```

---

## STEP 7: NEWS SECTION - KEEP GRID

**Add this CSS:**
```css
@media (max-width: 768px) {
    .news-grid-container {
        display: grid !important;
        grid-template-columns: 1.2fr 1fr !important;
        gap: 0.5rem !important;
    }

    .news-grid-bottom {
        display: grid !important;
        grid-template-columns: repeat(3, 1fr) !important;
        gap: 0.5rem !important;
    }

    .news-card-featured h3 {
        font-size: 0.95rem !important;
    }

    .news-card h3 {
        font-size: 0.65rem !important;
    }
}
```

---

## STEP 8: CTA SECTION

**Add this CSS:**
```css
@media (max-width: 767px) {
    .iih-cta {
        padding: 2.5rem 0 !important;
    }

    .iih-cta h2 {
        font-size: 1.8rem !important;
    }

    .iih-cta p {
        font-size: 1rem !important;
    }

    .iih-cta-buttons {
        flex-direction: column !important;
        gap: 0.75rem !important;
        align-items: center !important;
    }

    .iih-cta-buttons .iih-btn {
        width: 80% !important;
        justify-content: center !important;
    }
}
```

---

## QUICK CSS CHEATSHEET

| Effect | CSS |
|--------|-----|
| 1 card at a time | `flex: 0 0 100vw` |
| 85% width card | `flex: 0 0 85vw` |
| Full screen height | `min-height: 100vh` |
| 80% screen height | `height: 80vh` |
| Horizontal scroll | `overflow-x: scroll` |
| Snap cards | `scroll-snap-type: x mandatory` |
| Snap position | `scroll-snap-align: start` |
| iOS smooth scroll | `-webkit-overflow-scrolling: touch` |
| Hide scrollbar | `scrollbar-width: none` |
| No gap between cards | `gap: 0` |
| No rounded corners | `border-radius: 0` |
| Less bold text | `font-weight: 500` |

---

## COMMON FIXES

### 2 cards showing instead of 1
```css
/* Solution */
.your-card {
    flex: 0 0 100vw !important;  /* Not 85vw */
    min-width: 100vw !important;
}
.your-container {
    gap: 0 !important;  /* No gap */
}
```

### Scroll not working
```css
/* Solution - check parent has no overflow:hidden */
.parent-section {
    overflow: visible !important;
}
.scroll-container {
    overflow-x: scroll !important;
    -webkit-overflow-scrolling: touch !important;
}
```

### CSS not applying
```
1. Add !important to all values
2. Check @media (max-width: 767px)
3. Hard refresh: Ctrl+Shift+R
```

---

## EC2 COMMANDS

```bash
# Edit IIH file
sudo nano /var/www/ic-chamber/main/templates/platforms/investment_hub.html

# Restart server
sudo systemctl restart gunicorn

# Check logs
sudo journalctl -u gunicorn -f

# Clear nginx cache
sudo nginx -s reload
```

---

## SIZE REFERENCE

| CM | REM | Effect |
|----|-----|--------|
| 0.3cm | 0.12rem | Small gap |
| 0.5cm | 0.2rem | Medium gap |
| 1cm | 0.4rem | Large gap |
| 2cm | 0.8rem | Section gap |

| VW/VH | Meaning |
|-------|---------|
| 100vw | Full screen width |
| 85vw | 85% screen width |
| 100vh | Full screen height |
| 80vh | 80% screen height |
| 50vh | Half screen height |
