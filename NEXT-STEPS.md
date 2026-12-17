# LiftMath: where we are and what's next

_Last updated: December 17, 2026_

## Done so far
- [x] Site built: 20 calculators in 4 groups (strength training, body composition, nutrition, cardio & activity), plus about, privacy, terms and contact pages
- [x] **Focused on lifters** (Dec 17): strength tools first on the homepage and in the menu; added plate, warm-up, strength standards, DOTS/Wilks/IPF GL and RPE calculators
- [x] Added 8 calculators (Dec 17): protein, calories burned, ideal weight, heart rate zones, waist-to-hip ratio, lean body mass, FFMI, steps to miles
- [x] Name chosen: **LiftMath** (Dec 17; replaced BodyMath, which was already taken). The GitHub organization is still called BodyMath; visitors won't see that once the site has its own domain.
- [x] GitHub account (`kdshirk7797`) and free organization (**BodyMath**) created
- [x] Site live at **https://bodymath.github.io**, hosted free on GitHub Pages
- [x] Automatic publishing: any change pushed to `main` goes live in 1 to 2 minutes (`.github/workflows/deploy.yml`)

## To do, in order

| # | Step | Who | Notes |
|---|------|-----|-------|
| 1 | Buy the domain for LiftMath (about $10/year) | You | First check liftmath.com is free and that no other fitness site or app uses the name. Fallbacks: getliftmath.com, liftmath.co, liftmathtools.com. |
| 2 | Connect the domain to the site | Claude | Update `base_url` in `build.py`, add a CNAME file, and set the domain's DNS records |
| 3 | Set a real contact email | You decide, Claude sets it | `contact_email` in `build.py` is still `hello@example.com` |
| 4 | Add the site to Google Search Console and submit `sitemap.xml` | You, with Claude's help | Free; this is how Google finds the site |
| 5 | ~~Add 8 to 10 more calculators~~ Done (8 added) | Claude | |
| 6 | Apply for Google AdSense (after the domain is live) | You | Needs your name, address, and bank and tax details. Pays out once you reach $100. |
| 7 | Paste the AdSense ID into `CONFIG["adsense_client"]` | Claude | This also creates `ads.txt` automatically |
| 8 | Join Amazon Associates once there are visitors | You | You must make 3 sales within 180 days or the account is closed, so don't join too early |
| 9 | Paste affiliate links into `AFFILIATE` in `build.py` | Claude | Products without a link stay hidden |
| 10 | Early traffic: lifting communities (Reddit's strength and powerlifting forums, lifting Discords), Pinterest | You | Be genuinely helpful, not spammy |
| 11 | Move to a premium ad network once traffic is steady | You | Journey by Mediavine or Raptive pay several times more than AdSense. Check their current traffic minimums. |
| 12 | Keep adding a few lifting tools a month | Claude, on request | Ideas: attempt selection for meets, percentage-based program builder, 1RM charts per lift (e.g. "bench press 1RM chart"), bodyweight-class strength tables, bar speed/velocity, meet weight-class converter, Olympic lifting (Sinclair) |

## How the money works
- **Ads** (main income): about $5 to $15 per 1,000 page views on AdSense, and $20 to $40 on premium networks.
- **Affiliate links** (extra): typically 1 to 10% commission on products bought through your links.
- **Traffic is everything.** Ranking on Google usually takes 3 to 12 months, and the first months are often close to $0.

| Monthly page views | Rough monthly income |
|---|---|
| 5,000 | $25 to $75 (AdSense) |
| 50,000 | $500 to $1,500 (premium ad network) |
| 200,000 | $4,000 to $8,000 |

These are estimates, not promises. Earnings are taxable income.

**Total cost:** about $10 a year for the domain. Hosting is free.

## Picking up again
Start a new Claude Code session with the **BodyMath/bodymath.github.io** repository selected, and say something like: _"Read NEXT-STEPS.md and let's continue."_
