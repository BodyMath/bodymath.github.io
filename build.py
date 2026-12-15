#!/usr/bin/env python3
"""Builds the static site into ./site.  Run:  python3 build.py
No dependencies. Edit the CONFIG block below, rebuild, and upload ./site anywhere."""

import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

# =============================================================================
# CONFIG: the only part you need to edit to go live
# =============================================================================
CONFIG = {
    "site_name": "BodyMath",
    "tagline": "Free, fast fitness and health calculators",
    "base_url": "https://kdshirk7797.github.io/bodymath",  # your domain, no trailing slash
    "contact_email": "hello@example.com",
    # Google AdSense publisher ID, e.g. "ca-pub-1234567890123456". Leave "" until approved.
    "adsense_client": "",
    # Optional manual ad unit slot IDs from AdSense (leave "" to rely on Auto ads only)
    "adsense_slot_top": "",
    "adsense_slot_bottom": "",
    # Optional analytics: a Google Analytics 4 measurement ID like "G-XXXXXXX", or ""
    "ga4_id": "",
}

# Affiliate products shown under each calculator. A product without a "url" is hidden.
# Paste your Amazon Associates (or other affiliate) links here.
AFFILIATE = {
    "bmi":       [{"name": "Digital bathroom scale", "url": ""}, {"name": "Body-composition smart scale", "url": ""}],
    "calories":  [{"name": "Digital kitchen food scale", "url": ""}, {"name": "Meal-prep containers", "url": ""}],
    "macros":    [{"name": "Whey protein powder", "url": ""}, {"name": "Digital kitchen food scale", "url": ""}],
    "bodyfat":   [{"name": "Body tape measure", "url": ""}, {"name": "Skinfold caliper", "url": ""}],
    "pace":      [{"name": "GPS running watch", "url": ""}, {"name": "Running shoes", "url": ""}],
    "onerepmax": [{"name": "Adjustable dumbbells", "url": ""}, {"name": "Weightlifting belt", "url": ""}],
    "water":     [{"name": "Insulated water bottle", "url": ""}, {"name": "Electrolyte drink mix", "url": ""}],
}
# =============================================================================

ROOT = Path(__file__).parent
OUT = ROOT / "site"
TODAY = date.today().isoformat()
C = CONFIG

# ---------------------------------------------------------------- form helpers
def units_toggle():
    return ('<div class="units" role="group" aria-label="Units">'
            '<button type="button" data-units="metric">Metric</button>'
            '<button type="button" data-units="imperial">US / Imperial</button></div>')

def sex_field():
    return ('<div class="field"><label for="sex">Sex</label><select id="sex">'
            '<option value="male">Male</option><option value="female">Female</option></select></div>')

def age_field():
    return '<div class="field"><label for="age">Age</label><div class="suffix"><input id="age" type="number" min="15" max="100" inputmode="numeric" placeholder="30"><em>years</em></div></div>'

def height_field():
    return ('<div class="field"><div class="label">Height</div>'
            '<div class="m-only suffix"><input id="height_cm" type="number" min="100" max="250" step="0.1" inputmode="decimal" placeholder="175" aria-label="Height in centimeters"><em>cm</em></div>'
            '<div class="i-only row"><div class="suffix"><input id="height_ft" type="number" min="3" max="8" inputmode="numeric" placeholder="5" aria-label="Height, feet"><em>ft</em></div>'
            '<div class="suffix"><input id="height_in" type="number" min="0" max="11.9" step="0.1" inputmode="decimal" placeholder="9" aria-label="Height, inches"><em>in</em></div></div></div>')

def weight_field(optional=False):
    lab = "Weight" + (' <span class="hint">(optional)</span>' if optional else "")
    return ('<div class="field"><div class="label">' + lab + '</div>'
            '<div class="m-only suffix"><input id="weight_kg" type="number" min="25" max="300" step="0.1" inputmode="decimal" placeholder="70" aria-label="Weight in kilograms"><em>kg</em></div>'
            '<div class="i-only suffix"><input id="weight_lb" type="number" min="55" max="660" step="0.1" inputmode="decimal" placeholder="155" aria-label="Weight in pounds"><em>lb</em></div></div>')

def length_field(name, label, hint="", cls="field"):
    h = f'<div class="hint">{hint}</div>' if hint else ""
    return (f'<div class="{cls}"><div class="label">{label}</div>'
            f'<div class="m-only suffix"><input id="{name}_cm" type="number" min="10" max="250" step="0.1" inputmode="decimal" aria-label="{label} in centimeters"><em>cm</em></div>'
            f'<div class="i-only suffix"><input id="{name}_in" type="number" min="4" max="100" step="0.1" inputmode="decimal" aria-label="{label} in inches"><em>in</em></div>{h}</div>')

def activity_field():
    opts = [("1.2", "Sedentary: little or no exercise"), ("1.375", "Light: exercise 1 to 3 days a week"),
            ("1.55", "Moderate: exercise 3 to 5 days a week"), ("1.725", "Active: hard exercise 6 to 7 days a week"),
            ("1.9", "Very active: physical job or training twice a day")]
    o = "".join(f'<option value="{v}"{" selected" if v == "1.55" else ""}>{t}</option>' for v, t in opts)
    return f'<div class="field"><label for="activity">Activity level</label><select id="activity">{o}</select></div>'

def select(id_, label, options, selected=None):
    o = "".join(f'<option value="{v}"{" selected" if v == selected else ""}>{t}</option>' for v, t in options)
    return f'<div class="field"><label for="{id_}">{label}</label><select id="{id_}">{o}</select></div>'

GO = '<button class="go" type="submit">Calculate</button>'

# ---------------------------------------------------------------- calculators
CALCS = [
  {
    "slug": "bmi-calculator", "key": "bmi", "units": True,
    "nav": "BMI Calculator",
    "title": "BMI Calculator: Check Your Body Mass Index",
    "h1": "BMI Calculator",
    "desc": "Free BMI calculator for adults. Enter your height and weight in metric or US units to get your body mass index, your category and a healthy weight range.",
    "card": "Find your body mass index and a healthy weight range for your height.",
    "lead": "Find your body mass index (BMI), what category it falls in, and the healthy weight range for your height.",
    "form": height_field() + weight_field() + GO,
    "content": """
<h2>What is BMI?</h2>
<p>Body mass index (BMI) is a simple screening number that compares your weight to your height. Doctors and public health agencies use it because it is quick, free, and fits most adults reasonably well.</p>
<h2>How BMI is calculated</h2>
<p>BMI is your weight in kilograms divided by your height in meters squared: <code>BMI = kg / m²</code>. In US units the formula is <code>703 × lb / in²</code>. For example, someone who is 175 cm tall and weighs 70 kg has a BMI of 70 / 1.75² = 22.9.</p>
<h2>BMI categories for adults</h2>
<ul><li><strong>Below 18.5:</strong> underweight</li><li><strong>18.5 to 24.9:</strong> healthy weight</li><li><strong>25 to 29.9:</strong> overweight</li><li><strong>30 or higher:</strong> obesity</li></ul>
<h2>Limitations of BMI</h2>
<p>BMI cannot tell muscle from fat. Muscular athletes often score as "overweight" while carrying little fat, and older adults can have a normal BMI with low muscle mass. For a fuller picture, pair BMI with a <a href="body-fat-calculator.html">body fat estimate</a> and your waist measurement. BMI cutoffs for children and teens use age- and sex-specific percentiles, so this calculator is for adults only.</p>
""",
    "faq": [
      ("What is a healthy BMI?", "For most adults, a BMI between 18.5 and 24.9 is considered a healthy weight range."),
      ("Is BMI accurate for athletes?", "Not always. BMI does not separate muscle from fat, so very muscular people can have a high BMI with low body fat."),
      ("Does BMI differ for men and women?", "The adult BMI formula and categories are the same for men and women, although body fat at a given BMI tends to be higher in women."),
    ],
    "related": ["body-fat-calculator", "calorie-calculator", "water-intake-calculator"],
  },
  {
    "slug": "calorie-calculator", "key": "calories", "units": True,
    "nav": "Calorie Calculator",
    "title": "Calorie Calculator: Daily Calories to Lose, Maintain or Gain Weight",
    "h1": "Calorie Calculator (TDEE)",
    "desc": "Work out how many calories you burn per day (TDEE) and how many to eat to lose, maintain or gain weight. Uses the Mifflin-St Jeor equation.",
    "card": "Estimate the calories you burn each day and targets for weight loss or gain.",
    "lead": "Estimate your total daily energy expenditure (TDEE) and get calorie targets for losing, maintaining or gaining weight.",
    "form": sex_field() + age_field() + height_field() + weight_field() + activity_field() + GO,
    "content": """
<h2>How this calorie calculator works</h2>
<p>First it estimates your <strong>basal metabolic rate (BMR)</strong>, the energy your body uses at complete rest, with the Mifflin-St Jeor equation, which studies have found to be among the most accurate for most adults:</p>
<ul><li>Men: <code>10 × kg + 6.25 × cm − 5 × age + 5</code></li><li>Women: <code>10 × kg + 6.25 × cm − 5 × age − 161</code></li></ul>
<p>It then multiplies BMR by an activity factor (1.2 to 1.9) to estimate your <strong>total daily energy expenditure (TDEE)</strong>. TDEE is the number of calories that keeps your weight stable.</p>
<h2>Calories for weight loss</h2>
<p>A pound of body fat stores roughly 3,500 calories, so a daily deficit of about 500 calories leads to around 1 lb (0.45 kg) of loss per week. Slower loss is easier to sustain and helps preserve muscle. Pair your target with enough protein using our <a href="macro-calculator.html">macro calculator</a>.</p>
<h2>Make your estimate more accurate</h2>
<p>Any formula is a starting point. Track your intake and weight for two to three weeks. If your weight is not moving the way you expect, adjust by 100 to 200 calories per day and reassess.</p>
""",
    "faq": [
      ("What is TDEE?", "Total daily energy expenditure is the total number of calories you burn in a day, including your resting metabolism, digestion and all activity."),
      ("How many calories should I eat to lose weight?", "A common approach is to eat about 300 to 500 calories below your TDEE, which typically leads to 0.5 to 1 lb (0.25 to 0.5 kg) of weight loss per week."),
      ("Which activity level should I pick?", "Most people overestimate their activity. If you have a desk job and work out a few times a week, 'Light' or 'Moderate' is usually right."),
    ],
    "related": ["macro-calculator", "bmi-calculator", "body-fat-calculator"],
  },
  {
    "slug": "macro-calculator", "key": "macros", "units": True,
    "nav": "Macro Calculator",
    "title": "Macro Calculator: Protein, Carbs and Fat for Your Goal",
    "h1": "Macro Calculator",
    "desc": "Free macro calculator. Get daily grams of protein, carbs and fat for fat loss, maintenance or muscle gain, with balanced, high-protein, low-carb or keto splits.",
    "card": "Get daily protein, carb and fat targets for your goal and diet style.",
    "lead": "Turn your calorie target into daily grams of protein, carbohydrates and fat.",
    "form": sex_field() + age_field() + height_field() + weight_field() + activity_field()
            + select("goal", "Goal", [("lose", "Lose fat (−20%)"), ("maintain", "Maintain"), ("gain", "Build muscle (+10%)")], "lose")
            + select("style", "Diet style", [("balanced", "Balanced (30/40/30)"), ("highprotein", "High protein (40/30/30)"), ("lowcarb", "Low carb (35/25/40)"), ("keto", "Keto (25/5/70)")], "balanced")
            + GO,
    "content": """
<h2>What are macros?</h2>
<p>Macronutrients ("macros") are the three nutrients that provide calories: <strong>protein</strong> (4 kcal per gram), <strong>carbohydrates</strong> (4 kcal per gram) and <strong>fat</strong> (9 kcal per gram). Counting macros instead of only calories helps you keep muscle while losing fat and fuel your training properly.</p>
<h2>How we calculate your macros</h2>
<p>We estimate your maintenance calories with the Mifflin-St Jeor equation (the same as our <a href="calorie-calculator.html">calorie calculator</a>), then adjust for your goal: a 20% deficit for fat loss or a 10% surplus for muscle gain. The calories are then split by your chosen diet style and converted to grams.</p>
<h2>How much protein do you need?</h2>
<p>Research on active adults generally supports 1.6 to 2.2 g of protein per kg of body weight per day (0.7 to 1 g per lb) for building or keeping muscle, with the higher end useful during a calorie deficit. Check the protein-per-kg figure in your result and pick a higher-protein split if it is low.</p>
<h2>Which split should I choose?</h2>
<p>For most people, the best split is the one they can stick to. Balanced suits most goals; high protein helps during fat loss; low carb or keto may suit people who prefer fattier foods and less bread, rice and pasta.</p>
""",
    "faq": [
      ("What is the best macro ratio for fat loss?", "A higher-protein split, such as 40% protein, 30% carbs and 30% fat, combined with a moderate calorie deficit, works well for many people."),
      ("Do I have to hit my macros exactly?", "No. Staying within about 5 to 10 grams of each target on most days is plenty for good results."),
      ("Should I count fiber or alcohol?", "Fiber is part of your carbs. Alcohol has 7 kcal per gram and is not a macro you need, so keep it occasional while chasing a goal."),
    ],
    "related": ["calorie-calculator", "one-rep-max-calculator", "body-fat-calculator"],
  },
  {
    "slug": "body-fat-calculator", "key": "bodyfat", "units": True,
    "nav": "Body Fat Calculator",
    "title": "Body Fat Calculator: US Navy Tape Measure Method",
    "h1": "Body Fat Calculator",
    "desc": "Estimate your body fat percentage with a tape measure using the US Navy method. Get your category plus fat mass and lean mass.",
    "card": "Estimate body fat percentage with just a tape measure.",
    "lead": "Estimate your body fat percentage using a tape measure and the US Navy formula.",
    "form": sex_field() + height_field()
            + length_field("neck", "Neck", "Just below the larynx (Adam's apple).")
            + length_field("waist", "Waist", "Men: at the navel. Women: at the narrowest point.")
            + length_field("hip", "Hips", "At the widest point of the buttocks.", cls="field female-only")
            + weight_field(optional=True) + GO,
    "content": """
<h2>How the US Navy body fat method works</h2>
<p>The US Navy developed this method to estimate body fat quickly without special equipment. It uses the ratio of your waist (and hips for women) to your neck and height, all of which correlate with body fat. Results are usually within 3 to 4 percentage points of lab methods such as DEXA.</p>
<h2>How to measure correctly</h2>
<ul><li>Use a flexible, non-stretch tape and keep it level and snug without squeezing the skin.</li><li>Measure in the morning, before eating, and relaxed (do not suck in).</li><li>Take each measurement two or three times and use the average.</li></ul>
<h2>Body fat categories</h2>
<p>Common reference ranges (American Council on Exercise): for men, essential fat 2 to 5%, athletes 6 to 13%, fitness 14 to 17%, average 18 to 24%; for women, essential fat 10 to 13%, athletes 14 to 20%, fitness 21 to 24%, average 25 to 31%.</p>
<h2>Track the trend, not the number</h2>
<p>Every home method has error. Measure the same way every two to four weeks and watch the direction of change. Combine it with your <a href="bmi-calculator.html">BMI</a> and how your clothes fit.</p>
""",
    "faq": [
      ("How accurate is the Navy body fat calculator?", "For most people it is within about 3 to 4 percentage points of lab methods, and it is very good for tracking changes over time when you measure consistently."),
      ("What is a healthy body fat percentage?", "Roughly 10 to 20% for men and 18 to 28% for women is a common healthy range, though it varies with age."),
      ("Why do women measure their hips?", "Women typically store more fat around the hips and thighs, so adding the hip measurement makes the estimate more accurate."),
    ],
    "related": ["bmi-calculator", "macro-calculator", "calorie-calculator"],
  },
  {
    "slug": "running-pace-calculator", "key": "pace", "units": False,
    "nav": "Running Pace Calculator",
    "title": "Running Pace Calculator with 5K, 10K and Marathon Predictions",
    "h1": "Running Pace Calculator",
    "desc": "Calculate your running pace per km and per mile, your speed, and predicted finish times for the 5K, 10K, half marathon and marathon.",
    "card": "Get your pace per km and mile, plus race time predictions.",
    "lead": "Enter a distance and a time to get your pace, your speed and predicted race times.",
    "form": ('<div class="field"><label for="distance">Distance</label><div class="row">'
             '<input id="distance" type="number" min="0.1" step="0.01" inputmode="decimal" placeholder="5">'
             '<select id="dist_unit" style="max-width:120px"><option value="km">km</option><option value="mi">miles</option></select></div>'
             '<div class="chips">'
             '<button type="button" data-target="distance" data-value="5" data-unit="km" data-unit-target="dist_unit">5K</button>'
             '<button type="button" data-target="distance" data-value="10" data-unit="km" data-unit-target="dist_unit">10K</button>'
             '<button type="button" data-target="distance" data-value="21.0975" data-unit="km" data-unit-target="dist_unit">Half</button>'
             '<button type="button" data-target="distance" data-value="42.195" data-unit="km" data-unit-target="dist_unit">Marathon</button></div></div>'
             '<div class="field"><div class="label">Time</div><div class="row">'
             '<div class="suffix"><input id="t_h" type="number" min="0" inputmode="numeric" placeholder="0" aria-label="Hours"><em>h</em></div>'
             '<div class="suffix"><input id="t_m" type="number" min="0" max="59" inputmode="numeric" placeholder="25" aria-label="Minutes"><em>min</em></div>'
             '<div class="suffix"><input id="t_s" type="number" min="0" max="59" inputmode="numeric" placeholder="0" aria-label="Seconds"><em>s</em></div></div></div>'
             + GO),
    "content": """
<h2>How to use the pace calculator</h2>
<p>Enter the distance of a recent run or race and how long it took. You get your average pace per kilometer and per mile, your speed, and predicted times for common race distances. Use it to plan training paces or set a realistic goal for your next race.</p>
<h2>How race predictions work</h2>
<p>Predictions use Pete Riegel's formula, <code>T2 = T1 × (D2 / D1)^1.06</code>. The exponent of 1.06 accounts for the fact that you slow down as distance increases. It is most accurate when the two distances are close, for example predicting a 10K from a 5K.</p>
<h2>Tips for better predictions</h2>
<ul><li>Use a recent all-out race or time trial, not an easy run.</li><li>Longer predictions, especially the marathon, assume you have done the endurance training for that distance.</li><li>Heat, hills and wind can add minutes to any prediction.</li></ul>
""",
    "faq": [
      ("What is a good running pace for beginners?", "Many beginners run between 6:30 and 8:00 per km (10:30 to 13:00 per mile). The right pace is one where you can still speak in short sentences."),
      ("How do I convert pace per km to pace per mile?", "Multiply your pace per km by 1.609. For example, 5:00 per km is about 8:03 per mile."),
      ("How accurate are marathon predictions from a 5K?", "They are often optimistic for runners who have not trained for long distances. A recent half marathon gives a much better marathon prediction."),
    ],
    "related": ["calorie-calculator", "water-intake-calculator", "macro-calculator"],
  },
  {
    "slug": "one-rep-max-calculator", "key": "onerepmax", "units": False,
    "nav": "One Rep Max Calculator",
    "title": "One Rep Max Calculator (1RM) with Percentage Chart",
    "h1": "One Rep Max Calculator",
    "desc": "Estimate your one rep max (1RM) for bench press, squat, deadlift and more from any set of 1 to 12 reps. Includes a training percentage chart.",
    "card": "Estimate your 1RM from any set and get a training percentage chart.",
    "lead": "Estimate the most weight you can lift for one rep, without testing a true max.",
    "form": ('<div class="field"><label for="lift">Weight lifted</label><div class="row">'
             '<input id="lift" type="number" min="1" step="0.5" inputmode="decimal" placeholder="100">'
             '<select id="lift_unit" style="max-width:110px"><option value="kg">kg</option><option value="lb">lb</option></select></div></div>'
             '<div class="field"><label for="reps">Reps completed</label><input id="reps" type="number" min="1" max="12" inputmode="numeric" placeholder="5">'
             '<div class="hint">Use a hard set of 1 to 12 reps with good form.</div></div>' + GO),
    "content": """
<h2>What is a one rep max?</h2>
<p>Your one rep max (1RM) is the heaviest weight you can lift for a single repetition with good form. Many strength programs prescribe training weights as a percentage of 1RM, so knowing it helps you train at the right intensity.</p>
<h2>How the 1RM is estimated</h2>
<p>Testing a true max is tiring and carries some injury risk, so this calculator estimates it from a submaximal set. It averages two well-known formulas:</p>
<ul><li><strong>Epley:</strong> <code>1RM = weight × (1 + reps / 30)</code></li><li><strong>Brzycki:</strong> <code>1RM = weight × 36 / (37 − reps)</code></li></ul>
<p>Estimates are most accurate with sets of 2 to 6 reps taken close to failure. Above about 10 reps, accuracy drops because muscular endurance starts to matter more than strength.</p>
<h2>Using the percentage chart</h2>
<p>Strength work usually happens at 80 to 90% of 1RM for 3 to 6 reps, and muscle-building work at 65 to 80% for 6 to 12 reps. To support your training with the right nutrition, see our <a href="macro-calculator.html">macro calculator</a>.</p>
""",
    "faq": [
      ("Is it safe to test my real one rep max?", "It can be, with a proper warm-up and a spotter or safety bars, but most people get the information they need from an estimate."),
      ("Which formula is most accurate?", "Epley and Brzycki give very similar results for 2 to 10 reps. Averaging them, as this calculator does, smooths out their small differences."),
      ("Does this work for every lift?", "It works best for big compound lifts such as the squat, bench press and deadlift. It is less reliable for small isolation exercises."),
    ],
    "related": ["macro-calculator", "calorie-calculator", "body-fat-calculator"],
  },
  {
    "slug": "water-intake-calculator", "key": "water", "units": True,
    "nav": "Water Intake Calculator",
    "title": "Water Intake Calculator: How Much Water Should I Drink?",
    "h1": "Water Intake Calculator",
    "desc": "Find out how much water you should drink per day based on your body weight, exercise and climate. Results in liters, ounces and cups.",
    "card": "See how much water to drink each day based on weight and exercise.",
    "lead": "Get a daily water target based on your body weight, your exercise and the weather.",
    "form": weight_field()
            + '<div class="field"><label for="exercise">Exercise per day</label><div class="suffix"><input id="exercise" type="number" min="0" max="600" inputmode="numeric" placeholder="30"><em>min</em></div></div>'
            + select("climate", "Climate", [("normal", "Temperate / indoors"), ("hot", "Hot or humid")], "normal") + GO,
    "content": """
<h2>How much water do you need?</h2>
<p>Needs vary from person to person. A practical starting point is about 35 ml of fluid per kg of body weight per day (roughly half an ounce per pound), plus extra for exercise and hot weather. This calculator adds about 350 ml (12 oz) for every 30 minutes of exercise and 500 ml (17 oz) for hot or humid conditions.</p>
<p>For reference, the US National Academies suggest a total daily fluid intake of about 3.7 liters for men and 2.7 liters for women, from all drinks and foods.</p>
<h2>Signs you are well hydrated</h2>
<ul><li>Pale yellow urine.</li><li>Rarely feeling thirsty.</li><li>Steady energy and few headaches.</li></ul>
<h2>Tips to drink more water</h2>
<ul><li>Keep a refillable bottle within reach.</li><li>Drink a glass with every meal.</li><li>Eat water-rich foods such as fruit, vegetables and soup.</li><li>Drink before, during and after exercise.</li></ul>
<p>People with heart, kidney or liver conditions may need to limit fluids. Follow your doctor's advice if that applies to you.</p>
""",
    "faq": [
      ("Do coffee and tea count toward water intake?", "Yes. Moderate amounts of coffee and tea count toward your daily fluid intake despite their mild diuretic effect."),
      ("Can you drink too much water?", "Yes. Drinking very large amounts in a short time can dilute blood sodium (hyponatremia). Spread your intake through the day."),
      ("Is the 8 glasses a day rule right?", "It is a reasonable rough guide, but your needs depend on body size, activity and climate, which is what this calculator accounts for."),
    ],
    "related": ["calorie-calculator", "running-pace-calculator", "bmi-calculator"],
  },
]
BY_SLUG = {c["slug"]: c for c in CALCS}

# ---------------------------------------------------------------- templates
def head_extras():
    out = ""
    if C["adsense_client"]:
        out += (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={C["adsense_client"]}" '
                'crossorigin="anonymous"></script>\n')
    if C["ga4_id"]:
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={C["ga4_id"]}"></script>\n'
                "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
                f"gtag('js',new Date());gtag('config','{C['ga4_id']}');</script>\n")
    return out

def ad(slot):
    if not (C["adsense_client"] and slot):
        return ""
    return (f'<div class="ad"><ins class="adsbygoogle" style="display:block" data-ad-client="{C["adsense_client"]}" '
            f'data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')

def page(path, title, desc, body, schema=None, page_class=""):
    url = f'{C["base_url"]}/{path}'.replace("/index.html", "/")
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in (schema or []))
    nav = "".join(f'<a href="{s}.html">{BY_SLUG[s]["nav"].replace(" Calculator", "")}</a>' for s in
                  ["bmi-calculator", "calorie-calculator", "macro-calculator", "running-pace-calculator"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{escape(C['site_name'])}">
<meta name="theme-color" content="#0f7b6c">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
{head_extras()}{ld}</head>
<body class="{page_class}">
<header class="site"><div class="wrap">
<a class="logo" href="index.html">Body<span>Math</span></a>
<nav class="top">{nav}<a href="index.html#all">All tools</a></nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<p><a href="index.html">Home</a><a href="about.html">About</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms &amp; disclaimer</a><a href="contact.html">Contact</a></p>
<p>&copy; <span id="year"></span> {escape(C['site_name'])}. For general information only. Not medical advice.</p>
</div></footer>
<script src="app.js" defer></script>
</body>
</html>
"""

def gear_box(key):
    items = [i for i in AFFILIATE.get(key, []) if i.get("url")]
    if not items:
        return ""
    lis = "".join(f'<li><a href="{escape(i["url"])}" rel="sponsored nofollow noopener" target="_blank">{escape(i["name"])}</a></li>' for i in items)
    return (f'<section class="gear card" style="margin-top:26px"><h2 style="margin-top:0">Helpful gear</h2><ul>{lis}</ul>'
            '<p class="disclosure">As an affiliate, we may earn a commission from qualifying purchases at no extra cost to you.</p></section>')

def calc_page(c):
    faq_html = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in c["faq"])
    related = "".join(f'<a class="tool card" href="{s}.html"><h3>{BY_SLUG[s]["nav"]}</h3><p>{BY_SLUG[s]["card"]}</p></a>' for s in c["related"])
    body = f"""
<div class="crumbs"><a href="index.html">Home</a> › {c["nav"]}</div>
<h1>{c["h1"]}</h1>
<p class="lead">{c["lead"]}</p>
{ad(C["adsense_slot_top"])}
<div class="card calc">
{units_toggle() if c["units"] else ""}
<form data-calc="{c["key"]}" novalidate>
{c["form"]}
</form>
<div id="result" class="result" hidden aria-live="polite"></div>
</div>
{gear_box(c["key"])}
<article class="content">
{c["content"]}
{ad(C["adsense_slot_bottom"])}
<h2>Frequently asked questions</h2>
{faq_html}
<p class="note">This calculator gives estimates for general information only and is not a substitute for advice from a doctor, dietitian or other qualified professional.</p>
</article>
<h2>Related calculators</h2>
<div class="grid">{related}</div>
"""
    schema = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": c["h1"], "url": f'{C["base_url"]}/{c["slug"]}.html',
         "applicationCategory": "HealthApplication", "operatingSystem": "Any", "description": c["desc"],
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f'{C["base_url"]}/'},
            {"@type": "ListItem", "position": 2, "name": c["nav"], "item": f'{C["base_url"]}/{c["slug"]}.html'}]},
    ]
    return page(f'{c["slug"]}.html', f'{c["title"]} | {C["site_name"]}', c["desc"], body, schema)

def home_page():
    cards = "".join(f'<a class="tool card" href="{c["slug"]}.html"><h3>{c["nav"]}</h3><p>{c["card"]}</p></a>' for c in CALCS)
    body = f"""
<section class="hero"><h1>Free fitness &amp; health calculators</h1>
<p class="lead">Fast, accurate and private. Every calculation runs in your browser, with no sign-up and no data sent anywhere.</p></section>
{ad(C["adsense_slot_top"])}
<div class="grid" id="all">{cards}</div>
<article class="content">
<h2>Why use {escape(C['site_name'])}?</h2>
<p>Each tool uses established, published formulas, such as Mifflin-St Jeor for calories, the US Navy method for body fat and Riegel for race predictions. Every page explains how its numbers are worked out, so you can see exactly where they come from. All tools work in metric and US units, on phone or desktop.</p>
<p class="note">These calculators provide estimates for general information only and are not medical advice.</p>
</article>
"""
    schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": C["site_name"], "url": f'{C["base_url"]}/'}]
    return page("index.html", f'{C["site_name"]}: {C["tagline"]}', "Free fitness and health calculators: BMI, calories (TDEE), macros, body fat, running pace, one rep max and water intake. Metric and US units.", body, schema)

def simple_page(slug, title, html):
    return page(f"{slug}.html", f"{title} | {C['site_name']}", f"{title} for {C['site_name']}.", f'<article class="content"><h1>{title}</h1>{html}</article>')

def legal_pages():
    n, e = escape(C["site_name"]), escape(C["contact_email"])
    return {
        "about": ("About", f"""<p>{n} offers free, easy-to-use calculators for fitness, nutrition and health. Our goal is to make reliable, research-based formulas accessible to everyone, with clear explanations of how each result is calculated.</p>
<p>All calculations run in your browser. We don't ask for an account and we don't store what you enter.</p>
<p>Found a bug or have an idea for a new calculator? <a href="contact.html">Get in touch</a>.</p>"""),
        "contact": ("Contact", f"""<p>Questions, corrections or partnership enquiries are welcome. Email us at <a href="mailto:{e}">{e}</a>.</p>"""),
        "privacy": ("Privacy Policy", f"""<p><em>Last updated: {TODAY}</em></p>
<h2>Information you enter</h2><p>The numbers you type into our calculators are processed in your browser and are never sent to our servers. We store only your preferred unit system (metric or US) in your browser's local storage.</p>
<h2>Advertising</h2><p>We use third-party advertising companies, including Google, to serve ads. These companies may use cookies to serve ads based on your previous visits to this and other websites. Google's use of advertising cookies enables it and its partners to serve ads based on your visits to our site and/or other sites on the Internet. You can opt out of personalized advertising by visiting <a href="https://www.google.com/settings/ads" rel="nofollow">Google Ads Settings</a> or <a href="https://www.aboutads.info/choices/" rel="nofollow">aboutads.info</a>. See <a href="https://policies.google.com/technologies/partner-sites" rel="nofollow">how Google uses data from partner sites</a>.</p>
<h2>Analytics</h2><p>We may use privacy-respecting analytics to understand overall traffic, such as which pages are popular. This data is aggregated and does not identify you personally.</p>
<h2>Affiliate links</h2><p>Some pages contain affiliate links. If you buy through them we may earn a commission at no extra cost to you.</p>
<h2>Your rights</h2><p>Depending on where you live (for example in the EU, the UK or California), you may have rights to access, delete or opt out of the sale of personal data. Contact us at <a href="mailto:{e}">{e}</a>.</p>
<h2>Children</h2><p>This site is not directed at children under 13.</p>"""),
        "terms": ("Terms & Medical Disclaimer", f"""<p><em>Last updated: {TODAY}</em></p>
<h2>Not medical advice</h2><p>The calculators and content on {n} are for general information and education only. Results are estimates based on population-level formulas and may not apply to you. They are not a substitute for professional medical advice, diagnosis or treatment. Always consult a qualified health professional before changing your diet, exercise or medication, especially if you are pregnant or have a medical condition.</p>
<h2>No warranty</h2><p>We work to keep our tools accurate, but we provide them "as is" without warranties of any kind. We are not liable for decisions made on the basis of the results.</p>
<h2>Affiliate disclosure</h2><p>{n} participates in affiliate programs, which may include the Amazon Services LLC Associates Program. As an Amazon Associate we earn from qualifying purchases.</p>"""),
    }

# ---------------------------------------------------------------- build
def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for f in (ROOT / "static").iterdir():
        shutil.copy(f, OUT / f.name)
    (OUT / "index.html").write_text(home_page())
    for c in CALCS:
        (OUT / f'{c["slug"]}.html').write_text(calc_page(c))
    for slug, (title, html) in legal_pages().items():
        (OUT / f"{slug}.html").write_text(simple_page(slug, title, html))
    urls = [""] + [f'{c["slug"]}.html' for c in CALCS] + ["about.html", "privacy.html", "terms.html", "contact.html"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f'  <url><loc>{C["base_url"]}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f'User-agent: *\nAllow: /\n\nSitemap: {C["base_url"]}/sitemap.xml\n')
    if C["adsense_client"]:
        pub = C["adsense_client"].replace("ca-", "")
        (OUT / "ads.txt").write_text(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n")
    print(f"Built {len(list(OUT.iterdir()))} files into {OUT}")

if __name__ == "__main__":
    build()
