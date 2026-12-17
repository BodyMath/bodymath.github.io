# Calc-a-Lift: where we are and what's next

_Last updated: December 17, 2026_

## Done so far
- [x] Site built: 20 calculators in 4 groups (strength training, body composition, nutrition, cardio & activity), plus about, privacy, terms and contact pages
- [x] **Focused on lifters** (Dec 17): strength tools first on the homepage and in the menu; added plate, warm-up, strength standards, DOTS/Wilks/IPF GL and RPE calculators
- [x] Added 8 calculators (Dec 17): protein, calories burned, ideal weight, heart rate zones, waist-to-hip ratio, lean body mass, FFMI, steps to miles
- [x] Name chosen: **Calc-a-Lift** (Dec 17), domain **calcalift.com**. Earlier names BodyMath and LiftMath were dropped because other calculator sites already use them. The GitHub organization is still called BodyMath; visitors won't see that once the domain is connected.
- [x] GitHub account (`kdshirk7797`) and free organization (**BodyMath**) created
- [x] Site live at **https://bodymath.github.io**, hosted free on GitHub Pages
- [x] Automatic publishing: any change pushed to `main` goes live in 1 to 2 minutes (`.github/workflows/deploy.yml`)

## Status: on hold (Dec 17, 2026)
Paused until there's room in the budget for the domain (about $10 to $12 a year). The site stays live and free at https://bodymath.github.io in the meantime. Nothing expires or breaks while it waits.

**Free things that can still be done while on hold:**
- Add the site to Google Search Console at its current address and submit `https://bodymath.github.io/sitemap.xml`, so Google starts finding it. Free, and it moves over when the domain is added later.
- Share genuinely useful tools (plate calculator, warm-up sets, RPE) in lifting communities when they answer someone's question.
- Ask Claude for more lifting calculators. Hosting stays free no matter how many pages there are.

When ready to buy: get **calcalift.com** from Porkbun (turn on free WHOIS privacy and auto-renew; skip the extras). If it has been taken by then, pick another name and check it the same way (.com free, and no fitness site or app using the name).

## To do, in order

| # | Step | Who | Notes |
|---|------|-----|-------|
| 1 | Buy **calcalift.com** (about $10/year) | You | It was available on Dec 17. Buy it soon so nobody else takes it. |
| 2 | Connect calcalift.com to the site | Claude, with you adding DNS records | Set `base_url` to `https://calcalift.com`, add a CNAME file, set the custom domain in GitHub Pages settings, and add GitHub's DNS records at the registrar. Don't change `base_url` before the domain works, or Google will be pointed at an address that doesn't load yet. |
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
