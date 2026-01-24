# AI AGENT HANDOFF REPORT: ICHAMBER.ORG URL REPLACEMENT PROJECT

**Report Date:** November 7, 2025  
**Project:** Replace all external ichamber.org dependencies with local Django static files  
**Total URLs to Replace:** 78+ instances across 65+ template files  
**Status:** Phase 1 Complete (Download) → Phase 2 Ready (URL Replacement)

---

## EXECUTIVE SUMMARY FOR CONTINUATION

**WHAT WAS DONE:**
- ✅ Downloaded 32 out of 37 files from ichamber.org
- ✅ Organized files in `IC-/main/static/assets/images/ichamber-backup/`
- ✅ Identified 5 files that don't exist (404 errors)
- ✅ Created comprehensive audit of all external dependencies

**WHAT NEEDS TO BE DONE:**
- ⏭️ Replace all ichamber.org URLs with Django `{% static %}` template tags
- ⏭️ Remove references to the 5 missing files
- ⏭️ Update sitemap.xml with new domain placeholder
- ⏭️ Update Python email utility code
- ⏭️ Test all pages for broken images

**EXPECTED OUTCOME:**
Website becomes 100% independent from ichamber.org domain with all assets served locally.

---

## SECTION 1: FILE DOWNLOAD RESULTS

### 1.1 SUCCESSFULLY DOWNLOADED FILES (32 files)

All files saved to: `IC-/main/static/assets/images/ichamber-backup/`

#### LOGOS (2 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| logos/logo.png | https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png | 132 KB | assets/images/ichamber-backup/logos/logo.png |
| logos/logo_black.png | https://ichamber.org/static/media/logo_black.9e68837707eb30c0ae2f.png | 25 KB | assets/images/ichamber-backup/logos/logo_black.png |

#### PARTNERSHIPS (7 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| partnerships/pic1-ref-support.png | https://ichamber.org/static/media/pic1.9f599e03f01e13c7c3cd.png | 2.3 MB | assets/images/ichamber-backup/partnerships/pic1-ref-support.png |
| partnerships/pic2-ima-mou.png | https://ichamber.org/static/media/pic2.63cf61086d7343865c46.png | 1.7 MB | assets/images/ichamber-backup/partnerships/pic2-ima-mou.png |
| partnerships/pic3-msme-partnership.png | https://ichamber.org/static/media/pic3.01113a6aa0614aa36477.png | 1.7 MB | assets/images/ichamber-backup/partnerships/pic3-msme-partnership.png |
| partnerships/pic4-msme-letter.png | https://ichamber.org/static/media/pic4.bd54c3f1155818b6f642.png | 1.5 MB | assets/images/ichamber-backup/partnerships/pic4-msme-letter.png |
| partnerships/pic5-health-support.png | https://ichamber.org/static/media/pic5.67e988d1242e30711f52.png | 784 KB | assets/images/ichamber-backup/partnerships/pic5-health-support.png |
| partnerships/pic7-appreciation.png | https://ichamber.org/static/media/pic7.65296c118e25fc071aff.png | 758 KB | assets/images/ichamber-backup/partnerships/pic7-appreciation.png |
| partnerships/pic8-goi-msme.png | https://ichamber.org/static/media/pic8.c57b45cb768a1e281fd9.png | 972 KB | assets/images/ichamber-backup/partnerships/pic8-goi-msme.png |

#### PRESS RELEASES (7 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| press/press1.png | https://ichamber.org/static/media/press1.e2cb1ff098dbe4320d8c.png | 2.9 MB | assets/images/ichamber-backup/press/press1.png |
| press/press2.png | https://ichamber.org/static/media/press2.ee5d60909df5fe20ce95.png | 3.5 MB | assets/images/ichamber-backup/press/press2.png |
| press/press3.png | https://ichamber.org/static/media/press3.4871173ea29cf789a43a.png | 1.6 MB | assets/images/ichamber-backup/press/press3.png |
| press/press4.png | https://ichamber.org/static/media/press4.4ada5bf1397c205c2f53.png | 3.7 MB | assets/images/ichamber-backup/press/press4.png |
| press/press5.png | https://ichamber.org/static/media/press5.c6ed5a44c2b4cdde1bd2.png | 2.8 MB | assets/images/ichamber-backup/press/press5.png |
| press/press_release.png | https://ichamber.org/static/media/press_release.36d3b64b651d3f13c664.png | 554 KB | assets/images/ichamber-backup/press/press_release.png |
| press/partnerships.png | https://ichamber.org/static/media/partnerships.5e197f18a8f3b1a21dc9.png | 529 KB | assets/images/ichamber-backup/press/partnerships.png |

#### EVENT GALLERY (9 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| events/img5-gaushala.jpg | https://ichamber.org/static/media/img5.12c7212288878d662782.jpg | 90 KB | assets/images/ichamber-backup/events/img5-gaushala.jpg |
| events/img-event1.jpg | https://ichamber.org/static/media/img.766ac9501678113f066f.jpg | 176 KB | assets/images/ichamber-backup/events/img-event1.jpg |
| events/img4-ceo-roundtable.jpg | https://ichamber.org/static/media/img4.6d09fdbf20777f8bd4e9.jpg | 169 KB | assets/images/ichamber-backup/events/img4-ceo-roundtable.jpg |
| events/img-event2.jpg | https://ichamber.org/static/media/img.4b6432b762a456a55cc7.jpg | 156 KB | assets/images/ichamber-backup/events/img-event2.jpg |
| events/img-health-dialogue.jpg | https://ichamber.org/static/media/img.b7c8963dfb02bab2f297.jpg | 133 KB | assets/images/ichamber-backup/events/img-health-dialogue.jpg |
| events/img-ima-partnership.jpg | https://ichamber.org/static/media/img.d3b444a86e9c3b53986c.jpg | 161 KB | assets/images/ichamber-backup/events/img-ima-partnership.jpg |
| events/img1-manufacturing.jpg | https://ichamber.org/static/media/img1.8707e0ec12bae6b5b010.jpg | 98 KB | assets/images/ichamber-backup/events/img1-manufacturing.jpg |
| events/img-maharashtra.jpg | https://ichamber.org/static/media/img.da14480cc1b8dd7676d3.jpg | 308 KB | assets/images/ichamber-backup/events/img-maharashtra.jpg |
| events/img-food-processing.jpg | https://ichamber.org/static/media/img.ac167a3ae2d35f40b80f.jpg | 161 KB | assets/images/ichamber-backup/events/img-food-processing.jpg |

#### LEADERSHIP (2 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| leadership/dr-ravinder-singh.png | https://ichamber.org/static/media/pic6.f5cff7c918298dafbc15.png | 370 KB | assets/images/ichamber-backup/leadership/dr-ravinder-singh.png |
| leadership/atul-dayal.png | https://ichamber.org/static/media/pic9.50d510352111de6e2cf0.png | 415 KB | assets/images/ichamber-backup/leadership/atul-dayal.png |

#### PROGRAMS (3 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| programs/ihd-mission.png | https://ichamber.org/static/media/mission_image.347007c760caf2ee5be8.png | 608 KB | assets/images/ichamber-backup/programs/ihd-mission.png |
| programs/gaushala-cow.png | https://ichamber.org/static/media/cow.2e363eafcb60d28976da.png | 1.1 MB | assets/images/ichamber-backup/programs/gaushala-cow.png |
| programs/pof-logo.png | https://ichamber.org/static/media/POF_logo.75e1332d017603f01860.png | 2.3 MB | assets/images/ichamber-backup/programs/pof-logo.png |

#### PUBLICATIONS (2 files)
| Local Filename | Original URL | Size | Django Static Path |
|----------------|--------------|------|-------------------|
| publications/ref-summit-cover.png | https://ichamber.org/static/media/REF_img.23e46538a13645643258.png | 173 KB | assets/images/ichamber-backup/publications/ref-summit-cover.png |
| publications/ref-summit-report.pdf | https://ichamber.org/REF%20SUMMIT_REPORT-1.pdf | 2.0 MB | assets/images/ichamber-backup/publications/ref-summit-report.pdf |

### 1.2 MISSING FILES (404 ERRORS - 5 files)

These URLs are referenced in code but returned 404 errors. **ACTION REQUIRED:** Remove these references or replace with alternative images.

| Missing URL | Referenced In File | Line Number | Action |
|-------------|-------------------|-------------|--------|
| https://ichamber.org/static/media/pic6.7c8f9d2e4a1b3e5f6g7h.png | IC-/main/templates/app/partnerships.html | 303 | REMOVE reference |
| https://ichamber.org/static/media/pic1.f30a0b077fc77fb4e8b0.png | IC-/main/templates/app/partnerships_alt.html | 97 | REMOVE reference |
| https://ichamber.org/static/media/pic3.90de3e8ac66cad22b0d7.png | IC-/main/templates/app/partnerships_alt.html | 111 | REMOVE reference |
| https://ichamber.org/static/media/pic4.1e1b0e3f3636fc5e8c89.png | IC-/main/templates/app/partnerships_alt.html | 125 | REMOVE reference |
| https://ichamber.org/static/media/pic5.90de3e8ac66cad22b0d7.png | IC-/main/templates/app/partnerships_alt.html | 210 | REMOVE reference |

---

## SECTION 2: DETAILED REPLACEMENT INSTRUCTIONS

### 2.1 URL REPLACEMENT MAP

**CRITICAL:** All replacements MUST use Django's `{% static %}` template tag and ensure `{% load static %}` is at the top of the template.

#### Template Format:
```django
{% load static %}

<!-- OLD -->
<img src="https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png" alt="Logo">

<!-- NEW -->
<img src="{% static 'assets/images/ichamber-backup/logos/logo.png' %}" alt="Logo">
```

### 2.2 FILES TO MODIFY - COMPLETE LIST

#### GROUP 1: LOGO REPLACEMENTS (9 instances in 6 files)

**File:** `IC-/main/stories/templates/stories/index.html`
- Line 35: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`
- Line 314: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

**File:** `IC-/main/member_directory/templates/member_directory/index.html`
- Line 35: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`
- Line 279: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

**File:** `IC-/main/services/templates/services/index.html`
- Line 47: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`
- Line 275: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

**File:** `IC-/main/publications/templates/publications/index.html`
- Line 35: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`
- Line 233: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

**File:** `IC-/main/authentication/templates/authentication/base_auth.html`
- Line 287: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

**File:** `IC-/main/contact/templates/contact/index.html`
- Line 323: Replace `https://ichamber.org/static/media/logo.f2f560e4aeab7960f1a0.png` → `{% static 'assets/images/ichamber-backup/logos/logo.png' %}`

#### GROUP 2: EMAIL LOGO REPLACEMENTS (7 instances in 7 files)

**IMPORTANT:** Email templates need absolute URLs, not relative static paths. Use this format:
```django
{% load static %}
<img src="https://{{ request.get_host }}{% static 'assets/images/ichamber-backup/logos/logo_black.png' %}" alt="Logo">
```

**Files to modify:**
1. `IC-/main/templates/emails/verification_email.html` - Line 13
2. `IC-/main/templates/emails/welcome_email.html` - Line 13
3. `IC-/main/templates/emails/otp_email.html` - Line 13
4. `IC-/main/templates/emails/contact_form_user.html` - Line 13
5. `IC-/main/templates/emails/ref_registration_user.html` - Line 13
6. `IC-/main/templates/emails/join_membership_user.html` - Line 13

Replace: `https://ichamber.org/static/media/logo_black.9e68837707eb30c0ae2f.png`
With: `https://{{ request.get_host }}{% static 'assets/images/ichamber-backup/logos/logo_black.png' %}`

**File:** `IC-/main/authentication/email_utils.py`
- Line 219: Replace Python string `"https://ichamber.org/static/media/logo_black.9e68837707eb30c0ae2f.png"`
- With: Use Django's `build_absolute_uri()` method or hardcode domain placeholder

#### GROUP 3: PARTNERSHIP DOCUMENTS (12 instances - 5 MISSING, 7 VALID)

**File:** `IC-/main/templates/app/partnerships.html`

Valid replacements:
- Line 283: `pic1.9f599e03f01e13c7c3cd.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic1-ref-support.png' %}`
- Line 294: `pic2.63cf61086d7343865c46.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic2-ima-mou.png' %}`
- Line 316: `pic3.01113a6aa0614aa36477.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic3-msme-partnership.png' %}`
- Line 327: `pic4.bd54c3f1155818b6f642.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic4-msme-letter.png' %}`
- Line 338: `pic5.67e988d1242e30711f52.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic5-health-support.png' %}`
- Line 349: `pic7.65296c118e25fc071aff.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic7-appreciation.png' %}`
- Line 360: `pic8.c57b45cb768a1e281fd9.png` → `{% static 'assets/images/ichamber-backup/partnerships/pic8-goi-msme.png' %}`

**REMOVE (404 error):**
- Line 303: Delete entire image tag for `pic6.7c8f9d2e4a1b3e5f6g7h.png`

**File:** `IC-/main/templates/app/partnerships_alt.html`

**REMOVE ALL (404 errors):**
- Line 97: Delete image tag for `pic1.f30a0b077fc77fb4e8b0.png`
- Line 111: Delete image tag for `pic3.90de3e8ac66cad22b0d7.png`
- Line 125: Delete image tag for `pic4.1e1b0e3f3636fc5e8c89.png`
- Line 210: Delete image tag for `pic5.90de3e8ac66cad22b0d7.png`

#### GROUP 4: PRESS RELEASES (7 instances in 3 files)

**File:** `IC-/main/templates/app/press_release.html`
- Line 172: `press1.e2cb1ff098dbe4320d8c.png` → `{% static 'assets/images/ichamber-backup/press/press1.png' %}`
- Line 207: `press2.ee5d60909df5fe20ce95.png` → `{% static 'assets/images/ichamber-backup/press/press2.png' %}`
- Line 245: `press3.4871173ea29cf789a43a.png` → `{% static 'assets/images/ichamber-backup/press/press3.png' %}`
- Line 283: `press4.4ada5bf1397c205c2f53.png` → `{% static 'assets/images/ichamber-backup/press/press4.png' %}`
- Line 321: `press5.c6ed5a44c2b4cdde1bd2.png` → `{% static 'assets/images/ichamber-backup/press/press5.png' %}`

**File:** `IC-/main/templates/app/news.html`
- Line 283: `press_release.36d3b64b651d3f13c664.png` → `{% static 'assets/images/ichamber-backup/press/press_release.png' %}`
- Line 298: `partnerships.5e197f18a8f3b1a21dc9.png` → `{% static 'assets/images/ichamber-backup/press/partnerships.png' %}`

**File:** `IC-/main/publications/templates/publications/index.html`
- Line 118: `press_release.36d3b64b651d3f13c664.png` → `{% static 'assets/images/ichamber-backup/press/press_release.png' %}`

#### GROUP 5: EVENT GALLERY (9 instances in 2 files)

**File:** `IC-/main/templates/events/gallery.html`
- Line 125: `img5.12c7212288878d662782.jpg` → `{% static 'assets/images/ichamber-backup/events/img5-gaushala.jpg' %}`
- Line 136: `img.766ac9501678113f066f.jpg` → `{% static 'assets/images/ichamber-backup/events/img-event1.jpg' %}`
- Line 147: `img4.6d09fdbf20777f8bd4e9.jpg` → `{% static 'assets/images/ichamber-backup/events/img4-ceo-roundtable.jpg' %}`
- Line 158: `img.4b6432b762a456a55cc7.jpg` → `{% static 'assets/images/ichamber-backup/events/img-event2.jpg' %}`
- Line 169: `img.b7c8963dfb02bab2f297.jpg` → `{% static 'assets/images/ichamber-backup/events/img-health-dialogue.jpg' %}`
- Line 180: `img.d3b444a86e9c3b53986c.jpg` → `{% static 'assets/images/ichamber-backup/events/img-ima-partnership.jpg' %}`
- Line 191: `img1.8707e0ec12bae6b5b010.jpg` → `{% static 'assets/images/ichamber-backup/events/img1-manufacturing.jpg' %}`
- Line 202: `img.da14480cc1b8dd7676d3.jpg` → `{% static 'assets/images/ichamber-backup/events/img-maharashtra.jpg' %}`
- Line 213: `img.ac167a3ae2d35f40b80f.jpg` → `{% static 'assets/images/ichamber-backup/events/img-food-processing.jpg' %}`

**File:** `IC-/main/stories/templates/stories/index.html`
(Same image files reused in stories - apply same replacements)
- Line 79: `img5.12c7212288878d662782.jpg` → `{% static 'assets/images/ichamber-backup/events/img5-gaushala.jpg' %}`
- Line 118: `img4.6d09fdbf20777f8bd4e9.jpg` → `{% static 'assets/images/ichamber-backup/events/img4-ceo-roundtable.jpg' %}`
- Line 137: `img.b7c8963dfb02bab2f297.jpg` → `{% static 'assets/images/ichamber-backup/events/img-health-dialogue.jpg' %}`
- Line 156: `img1.8707e0ec12bae6b5b010.jpg` → `{% static 'assets/images/ichamber-backup/events/img1-manufacturing.jpg' %}`
- Line 175: `img.ac167a3ae2d35f40b80f.jpg` → `{% static 'assets/images/ichamber-backup/events/img-food-processing.jpg' %}`
- Line 194: `img.da14480cc1b8dd7676d3.jpg` → `{% static 'assets/images/ichamber-backup/events/img-maharashtra.jpg' %}`
- Line 213: `img.d3b444a86e9c3b53986c.jpg` → `{% static 'assets/images/ichamber-backup/events/img-ima-partnership.jpg' %}`

#### GROUP 6: LEADERSHIP PHOTOS (4 instances in 4 files)

**File:** `IC-/main/governance/templates/governance/index.html`
- Line 701: `pic6.f5cff7c918298dafbc15.png` → `{% static 'assets/images/ichamber-backup/leadership/dr-ravinder-singh.png' %}`
- Line 714: `pic9.50d510352111de6e2cf0.png` → `{% static 'assets/images/ichamber-backup/leadership/atul-dayal.png' %}`

**File:** `IC-/main/governance/templates/governance/dr-ravinder-singh.html`
- Line 213: `pic6.f5cff7c918298dafbc15.png` → `{% static 'assets/images/ichamber-backup/leadership/dr-ravinder-singh.png' %}`

**File:** `IC-/main/governance/templates/governance/atul-dayal.html`
- Line 213: `pic9.50d510352111de6e2cf0.png` → `{% static 'assets/images/ichamber-backup/leadership/atul-dayal.png' %}`

#### GROUP 7: PROGRAM ASSETS (3 instances in 3 files)

**File:** `IC-/main/templates/programs/index.html`
- Line 162: `mission_image.347007c760caf2ee5be8.png` → `{% static 'assets/images/ichamber-backup/programs/ihd-mission.png' %}`

**File:** `IC-/main/templates/programs/smart_sustainable_gaushala.html`
- Line 190: `cow.2e363eafcb60d28976da.png` → `{% static 'assets/images/ichamber-backup/programs/gaushala-cow.png' %}`

**File:** `IC-/main/templates/programs/project_one_future.html`
- Line 336: `POF_logo.75e1332d017603f01860.png` → `{% static 'assets/images/ichamber-backup/programs/pof-logo.png' %}`

#### GROUP 8: PUBLICATIONS (2 instances in 1 file)

**File:** `IC-/main/publications/templates/publications/index.html`
- Line 79: `REF_img.23e46538a13645643258.png` → `{% static 'assets/images/ichamber-backup/publications/ref-summit-cover.png' %}`
- Line 93: `REF%20SUMMIT_REPORT-1.pdf` → `{% static 'assets/images/ichamber-backup/publications/ref-summit-report.pdf' %}`

#### GROUP 9: SITEMAP.XML (160+ instances)

**File:** `IC-/main/static/sitemap.xml`

**ACTION:** Replace ALL occurrences of `https://ichamber.org/` with `https://NEWDOMAIN.com/` (placeholder for user's new domain)

Use find and replace:
- Find: `https://ichamber.org/`
- Replace: `https://NEWDOMAIN.com/`

**Note:** User will need to manually update NEWDOMAIN.com to their actual new domain after migration.

---

## SECTION 3: TECHNICAL NOTES

### 3.1 IMPORTANT CONSIDERATIONS

1. **{% load static %} Requirement:**
   - Every template file that uses `{% static %}` MUST have `{% load static %}` at the very top
   - If already present, don't add duplicate
   - Format: `{% load static %}` on line 1 or 2

2. **Email Templates Special Handling:**
   - Email clients need absolute URLs, not relative paths
   - Use: `https://{{ request.get_host }}{% static 'path/to/file' %}`
   - Or hardcode domain in Python email utility

3. **Python Code Update:**
   - File: `IC-/main/authentication/email_utils.py`
   - Line 219 contains hardcoded URL
   - Replace with Django's static file URL building method

4. **Missing Files Removal:**
   - 5 files don't exist - remove entire `<img>` or `<a>` tags
   - Don't leave broken references
   - Consider adding comment: `<!-- Removed: file not found on old server -->`

### 3.2 VERIFICATION STEPS

After all replacements:

1. Run Django collectstatic: `python manage.py collectstatic`
2. Check for broken images: `grep -r "ichamber.org" IC-/main/` (should return 0 results except comments)
3. Test critical pages:
   - Homepage
   - Partnerships page
   - Event gallery
   - Press releases
   - Governance/leadership pages
   - Send test email
4. Verify no console errors in browser developer tools

### 3.3 AUTOMATION SCRIPT APPROACH

**Recommended Method:** Use find-and-replace with careful regex:

```bash
# Example for logo replacement
find IC-/main -name "*.html" -type f -exec sed -i 's|https://ichamber\.org/static/media/logo\.f2f560e4aeab7960f1a0\.png|{% static '\''assets/images/ichamber-backup/logos/logo.png'\'' %}|g' {} +
```

**CAUTION:** Email templates need different format - don't use global replacement for those.

---

## SECTION 4: REPLACEMENT EXECUTION CHECKLIST

Use this checklist to track progress:

### Phase 1: Template Files
- [ ] Group 1: Logo replacements (9 instances in 6 files)
- [ ] Group 2: Email logo replacements (7 instances in 7 files)
- [ ] Group 3: Partnership documents (7 valid + 5 to remove)
- [ ] Group 4: Press releases (7 instances in 3 files)
- [ ] Group 5: Event gallery (16 instances in 2 files)
- [ ] Group 6: Leadership photos (4 instances in 4 files)
- [ ] Group 7: Program assets (3 instances in 3 files)
- [ ] Group 8: Publications (2 instances in 1 file)
- [ ] Group 9: Sitemap.xml (160+ instances)

### Phase 2: Python Code
- [ ] Update email_utils.py (Line 219)

### Phase 3: Verification
- [ ] Run collectstatic
- [ ] Grep for remaining ichamber.org URLs
- [ ] Test all affected pages
- [ ] Send test emails
- [ ] Check browser console for 404 errors

### Phase 4: Cleanup
- [ ] Add comment documenting migration
- [ ] Update EXTERNAL_LINKS_AUDIT_REPORT.md as complete
- [ ] Optionally: Move ichamber-backup files to permanent location

---

## SECTION 5: QUICK REFERENCE - REPLACEMENT PATTERNS

### Pattern 1: Standard Image Replacement
```django
<!-- OLD -->
<img src="https://ichamber.org/static/media/FILENAME.HASH.ext">

<!-- NEW -->
{% load static %}
<img src="{% static 'assets/images/ichamber-backup/CATEGORY/FILENAME.ext' %}">
```

### Pattern 2: Email Template Image
```django
<!-- OLD -->
<img src="https://ichamber.org/static/media/logo_black.9e68837707eb30c0ae2f.png">

<!-- NEW -->
{% load static %}
<img src="https://{{ request.get_host }}{% static 'assets/images/ichamber-backup/logos/logo_black.png' %}">
```

### Pattern 3: Link/Download (PDF)
```django
<!-- OLD -->
<a href="https://ichamber.org/REF%20SUMMIT_REPORT-1.pdf">

<!-- NEW -->
{% load static %}
<a href="{% static 'assets/images/ichamber-backup/publications/ref-summit-report.pdf' %}">
```

### Pattern 4: Remove Missing File
```django
<!-- OLD -->
<img src="https://ichamber.org/static/media/pic6.7c8f9d2e4a1b3e5f6g7h.png">

<!-- NEW -->
<!-- Removed: file not found on ichamber.org server -->
```

---

## SECTION 6: FILE LOCATIONS QUICK INDEX

All downloaded files are in:
```
IC-/main/static/assets/images/ichamber-backup/
├── logos/           → 2 files (logo.png, logo_black.png)
├── partnerships/    → 7 files (pic1-pic8)
├── press/           → 7 files (press1-5, press_release, partnerships)
├── events/          → 9 files (event photos)
├── leadership/      → 2 files (dr-ravinder-singh, atul-dayal)
├── programs/        → 3 files (ihd-mission, gaushala-cow, pof-logo)
└── publications/    → 2 files (ref-summit-cover, ref-summit-report.pdf)
```

---

## CONCLUSION FOR AI AGENT

**TASK:** Replace 78+ ichamber.org URLs with local Django static file references.

**INPUT:** This handoff report + downloaded files in `IC-/main/static/assets/images/ichamber-backup/`

**OUTPUT:** 
- All template files updated with `{% static %}` tags
- 5 missing file references removed
- Python email utility updated
- Sitemap.xml updated with placeholder domain
- Website 100% independent from ichamber.org

**START WITH:** Group 1 (Logo replacements) as a test, then proceed through Groups 2-9 systematically.

**FINAL VERIFICATION:** `grep -r "ichamber.org" IC-/main/templates IC-/main/authentication` should only return comments or context_processors.py email string.

---

**Report Complete. Ready for execution by continuation AI agent.**
