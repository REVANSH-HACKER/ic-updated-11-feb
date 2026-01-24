# IHD (India Health Dialogue) - Mobile Responsive Guide

## File Location on EC2
```bash
/var/www/ic-chamber/main/templates/platforms/health_dialogue_v2.html
```

---

## STEP 1: HERO SECTION

### 1.1 Add Logo (Hidden on Desktop, Visible on Mobile)

**Find this HTML (around line 1405):**
```html
<div class="ihd-hero-left">
```

**Add logo image after it:**
```html
<img src="{% static 'assets/images/new-logo.png' %}" alt="India Chamber Logo" class="ihd-hero-logo">
```

**Add this CSS inside `<style>` tag:**
```css
/* Desktop - Hide logo */
.ihd-hero-logo {
    display: none;
}

/* Mobile - Show logo */
@media (max-width: 767px) {
    .ihd-hero-logo {
        display: block !important;      /* Show on mobile */
        width: 240px !important;         /* Logo size */
        height: auto !important;
        margin: 0 auto 1cm auto !important;  /* Center + 1cm gap below */
    }
}
```

---

### 1.2 Title on 3 Lines (Mobile Only)

**Find this HTML:**
```html
<h1>India Health Dialogue</h1>
```

**Change to:**
```html
<h1>
    <span class="ihd-title-line">India</span>
    <span class="ihd-title-line">Health</span>
    <span class="ihd-title-line">Dialogue</span>
</h1>
```

**Add this CSS:**
```css
/* Desktop - Title in one line */
.ihd-title-line {
    display: inline;
}

/* Mobile - Each word on new line */
@media (max-width: 767px) {
    .ihd-title-line {
        display: block !important;
    }

    .ihd-hero h1 {
        font-size: 4.5rem !important;
        line-height: 1.05 !important;
        font-weight: 600 !important;    /* Less bold = professional */
    }
}
```

---

### 1.3 Badge (Capsule) Below Logo

**Add this CSS:**
```css
@media (max-width: 767px) {
    .ihd-hero-badge {
        font-size: 0.9rem !important;
        padding: 0.5rem 1.2rem !important;
        margin-bottom: 0.3cm !important;
        align-self: center !important;
        border-radius: 50px !important;
    }
}
```

---

## STEP 2: SECTION HEADERS

### 2.1 Reduce Gap Between Title and Boxes

**Add this CSS:**
```css
@media (max-width: 767px) {
    .ihd-section-header {
        margin-bottom: 2cm !important;  /* Gap between title and boxes */
    }

    .ihd-section-title {
        font-size: 2.2rem !important;
        font-weight: 500 !important;    /* Professional weight */
    }
}
```

---

## STEP 3: HORIZONTAL SCROLL CARDS

### 3.1 Basic Pattern for Any Scroll Section

**CSS Pattern (copy for any section):**
```css
@media (max-width: 767px) {
    .your-scroll-container {
        display: flex !important;
        flex-wrap: nowrap !important;
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        -webkit-overflow-scrolling: touch !important;
        gap: 15px !important;
    }

    .your-card {
        flex: 0 0 85vw !important;       /* 85% screen width */
        min-width: 85vw !important;
        scroll-snap-align: start !important;
    }
}
```

---

## STEP 4: KEY PILLARS - ONE CARD AT A TIME

### 4.1 Move Grid Outside Container (HTML Change)

**BEFORE (wrong - limited width):**
```html
<div class="ihd-container">
    <div class="ihd-section-header">...</div>
    <div class="ihd-pillars-grid">...</div>  <!-- Inside container -->
</div>
```

**AFTER (correct - full width):**
```html
<div class="ihd-container">
    <div class="ihd-section-header">...</div>
</div>
<!-- Pillars OUTSIDE container for full width -->
<div class="ihd-pillars-grid">...</div>
```

### 4.2 Remove overflow:hidden from Section

**Find this:**
```html
<section class="ihd-section" style="overflow: hidden;">
```

**Change to:**
```html
<section class="ihd-section ihd-pillars-section">
```

### 4.3 Pillars CSS (ONE card visible)

```css
@media (max-width: 767px) {
    /* Allow section to overflow */
    .ihd-pillars-section {
        overflow: visible !important;
    }

    .ihd-pillars-grid {
        display: flex !important;
        flex-wrap: nowrap !important;
        gap: 0 !important;              /* NO gap = full width */
        overflow-x: scroll !important;
        scroll-snap-type: x mandatory !important;
        -webkit-overflow-scrolling: touch !important;
        width: 100vw !important;        /* Full viewport width */
    }

    .ihd-pillar-card {
        flex: 0 0 100vw !important;     /* 100% = ONE card */
        min-width: 100vw !important;
        max-width: 100vw !important;
        height: 80vh !important;        /* 80% screen height */
        border-radius: 0 !important;    /* No rounded corners */
        scroll-snap-align: start !important;
    }
}
```

---

## STEP 5: ROLE OF IHD SECTION

**Add this CSS:**
```css
@media (max-width: 767px) {
    .ihd-role-card {
        flex: 0 0 90vw !important;
        min-width: 90vw !important;
        min-height: 50vh !important;
        padding: 2rem !important;
    }

    .ihd-role-card h3 {
        font-size: 1.8rem !important;
    }

    .ihd-role-card p {
        font-size: 1.2rem !important;
        line-height: 1.6 !important;
    }
}
```

---

## STEP 6: NEWS SECTION - KEEP GRID LAYOUT

**Add this CSS (NO horizontal scroll for news):**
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
}
```

---

## QUICK REFERENCE

| What | CSS Value | Effect |
|------|-----------|--------|
| 1 card visible | `flex: 0 0 100vw` | Full width |
| 85% width card | `flex: 0 0 85vw` | Shows edge of next card |
| Full height | `height: 100vh` | Full screen |
| 80% height | `height: 80vh` | 80% of screen |
| Snap to cards | `scroll-snap-type: x mandatory` | Cards snap into place |
| Smooth iOS scroll | `-webkit-overflow-scrolling: touch` | Smooth finger swipe |

---

## TROUBLESHOOTING

### Problem: 2 cards showing instead of 1
**Fix:**
1. Move scroll container OUTSIDE `.ihd-container`
2. Set `flex: 0 0 100vw` (not 85vw)
3. Set `gap: 0`

### Problem: Scroll not working
**Fix:**
1. Check no `overflow: hidden` on parent
2. Add `overflow-x: scroll !important`
3. Add `-webkit-overflow-scrolling: touch`

### Problem: CSS not applying
**Fix:**
1. Add `!important` to all values
2. Check media query: `@media (max-width: 767px)`
3. Hard refresh: `Ctrl+Shift+R`

---

## EC2 COMMANDS

```bash
# Edit file
sudo nano /var/www/ic-chamber/main/templates/platforms/health_dialogue_v2.html

# Restart server after changes
sudo systemctl restart gunicorn

# Check for errors
sudo journalctl -u gunicorn -f
```
