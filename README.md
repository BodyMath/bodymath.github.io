# FitFigures: a passive-income fitness calculator site

A static site with 7 free calculators (BMI, calories/TDEE, macros, body fat, running pace, one-rep max, water intake). It makes money from **display ads** (Google AdSense, later Mediavine/Raptive) and **affiliate links** (Amazon Associates and others).

Why this model is close to passive: people search for "TDEE calculator" or "macro calculator" every day, all year. A tool page that answers that search keeps getting visits without new posts, and hosting is free.

## Project layout

```
build.py        ← edit CONFIG + AFFILIATE at the top, then run it
static/         ← style.css, app.js (all calculator math), favicon.svg
site/           ← generated output: this folder is what you upload
```

Rebuild after any change:

```bash
python3 build.py
```

## Launch checklist (about 1 to 2 hours)

1. **Buy a domain** (about $10/year) from Cloudflare Registrar, Porkbun or Namecheap. A brandable .com is best.
2. **Edit `CONFIG`** in `build.py`: set `site_name`, `base_url` (your domain) and `contact_email`. If you rename the site, also change the logo text in `page()`. Then run `python3 build.py`.
3. **Host it for free** on one of these:
   - **Cloudflare Pages** (recommended): create a project, then upload the `site/` folder or connect a GitHub repo with the build command `python3 build.py` and output directory `site`.
   - Netlify: drag and drop the `site/` folder at app.netlify.com/drop.
   - GitHub Pages: push the `site/` contents to a repo and turn on Pages.
4. **Connect your domain** in the host's dashboard. HTTPS is automatic.
5. **Google Search Console**: add your domain, verify it, and submit `https://yourdomain.com/sitemap.xml`.

## Turning on revenue

### Display ads
1. Wait until the site has some traffic and has been indexed (usually 2 to 8 weeks), then apply at **adsense.google.com**.
2. Once approved, put your publisher ID in `CONFIG["adsense_client"]` (`ca-pub-…`) and rebuild. That adds the AdSense script and generates `ads.txt` automatically. Turn on **Auto ads** in AdSense, or create two display ad units and paste their slot IDs into `adsense_slot_top` and `adsense_slot_bottom`.
3. When you pass about 10k monthly sessions (Journey by Mediavine) or 25k+ pageviews (Raptive), switch to one of those networks. They usually pay 3 to 5 times AdSense rates, and health/fitness is a well-paid niche.

### Affiliate links
1. Join **Amazon Associates** (and later direct programs, for example running-watch, supplement and fitness-equipment brands, which often pay 8 to 20%).
2. Paste your links into the `AFFILIATE` dict in `build.py`. Products without a URL stay hidden, so nothing broken ever shows. A "Helpful gear" box with the required disclosure appears automatically.

## Realistic expectations

- Tool sites take **3 to 12 months** to rank on Google. Months 1 to 3 are often close to zero.
- These keywords are competitive, so the long tail is where small sites win. Rough ad earnings run about **$10 to $30 per 1,000 pageviews** on good ad networks with US traffic, less on AdSense.
- 50,000 pageviews a month ≈ a few hundred dollars a month from ads, plus affiliate income.

## Growing it (the part that pays off most)

Each new calculator is a new page that can rank. Good next tools in this niche, mostly less competitive:
- Protein intake, calories burned (walking/running/cycling), steps to miles, ideal weight
- Waist-to-hip ratio, lean body mass, FFMI, VO2 max estimate, heart rate zones
- Pregnancy weight gain, intermittent fasting timer, keto net carbs
- Long-tail pages such as "calorie calculator for women over 50" or "bench press 1RM chart"

To add one, copy an entry in `CALCS` (in `build.py`), add its function to `calcs` in `static/app.js`, and rebuild. Link to the new page from related tools and get it shared (Reddit fitness communities, Pinterest pins of the result tables, and running/lifting forums) for early traffic and backlinks.

## Notes
- Health content is "Your Money or Your Life" (YMYL) territory for Google. Keep the formula explanations accurate and the disclaimers in place, and consider adding a named author or reviewer on the About page to build trust.
- If you get significant EU/UK traffic with ads, AdSense requires a certified consent banner. Turn on Google's free one in AdSense under **Privacy & messaging**.
