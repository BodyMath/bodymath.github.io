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
    "site_name": "Calc-a-Lift",
    # The logo shows the site name in two parts; the second part is drawn in the accent colour.
    "logo": ["Calc-a-", "Lift"],
    "tagline": "Free calculators for lifters",
    "base_url": "https://bodymath.github.io",  # your domain, no trailing slash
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
    "protein":   [{"name": "Whey protein powder", "url": ""}, {"name": "Plant-based protein powder", "url": ""}],
    "burned":    [{"name": "Fitness tracker", "url": ""}, {"name": "Heart rate monitor chest strap", "url": ""}],
    "idealweight": [{"name": "Digital bathroom scale", "url": ""}, {"name": "Body-composition smart scale", "url": ""}],
    "hrzones":   [{"name": "Heart rate monitor chest strap", "url": ""}, {"name": "GPS sports watch", "url": ""}],
    "whr":       [{"name": "Body tape measure", "url": ""}, {"name": "Body-composition smart scale", "url": ""}],
    "lbm":       [{"name": "Body-composition smart scale", "url": ""}, {"name": "Skinfold caliper", "url": ""}],
    "ffmi":      [{"name": "Body-composition smart scale", "url": ""}, {"name": "Creatine monohydrate", "url": ""}],
    "steps":     [{"name": "Step counter / pedometer", "url": ""}, {"name": "Fitness tracker", "url": ""}],
    "pace":      [{"name": "GPS running watch", "url": ""}, {"name": "Running shoes", "url": ""}],
    "plates":    [{"name": "Olympic weight plates", "url": ""}, {"name": "Barbell collars", "url": ""}],
    "warmup":    [{"name": "Olympic barbell", "url": ""}, {"name": "Lifting shoes", "url": ""}],
    "standards": [{"name": "Power rack", "url": ""}, {"name": "Olympic barbell", "url": ""}],
    "dots":      [{"name": "Powerlifting belt", "url": ""}, {"name": "Knee sleeves", "url": ""}],
    "rpe":       [{"name": "Training log notebook", "url": ""}, {"name": "Lifting straps", "url": ""}],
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

def load_field(id_, label, ph_kg="", ph_lb=""):
    """A barbell load input that is read in kg or lb, following the unit toggle."""
    return (f'<div class="field"><label for="{id_}">{label}</label><div class="suffix">'
            f'<input id="{id_}" type="number" min="0" step="0.25" inputmode="decimal" data-ph-kg="{ph_kg}" data-ph-lb="{ph_lb}" placeholder="{ph_kg}">'
            '<em class="m-only">kg</em><em class="i-only">lb</em></div></div>')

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
  {
    "slug": "protein-calculator", "key": "protein", "units": True, "cat": "nutrition",
    "nav": "Protein Calculator",
    "title": "Protein Calculator: How Much Protein Do I Need Per Day?",
    "h1": "Protein Calculator",
    "desc": "Find out how much protein you need per day for your goal: general health, building muscle, losing fat or healthy aging. Results in grams per day and per meal.",
    "card": "Find your daily protein target in grams, and how much to eat per meal.",
    "lead": "Find out how many grams of protein to eat each day for your goal, and how to split it across your meals.",
    "form": weight_field()
            + select("ptype", "Goal", [("sedentary", "General health, not very active"), ("active", "Active or endurance training"),
                                       ("muscle", "Building muscle"), ("fatloss", "Losing fat, keeping muscle"), ("older", "Healthy aging (65+)")], "muscle")
            + select("meals", "Meals per day", [("3", "3"), ("4", "4"), ("5", "5"), ("6", "6")], "4") + GO,
    "content": """
<h2>How much protein do you need?</h2>
<p>The official minimum (the RDA) is <strong>0.8 g of protein per kg of body weight</strong> per day, about 0.36 g per lb. That is enough to prevent deficiency in inactive adults, but research shows that active people, people building muscle and older adults do better with more.</p>
<ul><li><strong>Active or endurance training:</strong> 1.2 to 1.6 g/kg</li><li><strong>Building muscle:</strong> 1.6 to 2.2 g/kg</li><li><strong>Losing fat while keeping muscle:</strong> 1.8 to 2.4 g/kg, because a calorie deficit raises protein needs</li><li><strong>Adults over 65:</strong> 1.0 to 1.2 g/kg to slow age-related muscle loss</li></ul>
<h2>Spread it across the day</h2>
<p>Your body uses protein best when it comes in several meals of roughly 20 to 40 g each, rather than one large serving. The calculator divides your target across the number of meals you choose.</p>
<h2>Good protein sources</h2>
<p>Lean meat, fish, eggs, Greek yogurt, cottage cheese, tofu, tempeh, lentils and beans are all good options. Protein powder is a convenient way to fill gaps. To fit protein into your full diet, use the <a href="macro-calculator.html">macro calculator</a>.</p>
<p>People with kidney disease are often advised to limit protein. Check with your doctor if that applies to you.</p>
""",
    "faq": [
      ("How much protein do I need to build muscle?", "Most research supports 1.6 to 2.2 g of protein per kg of body weight per day (about 0.7 to 1 g per lb) when combined with strength training."),
      ("Is too much protein bad for you?", "For healthy adults, intakes up to about 2.5 g per kg per day appear safe. People with kidney disease should follow their doctor's advice."),
      ("Should I use my current weight or goal weight?", "Use your current weight unless you have a lot of weight to lose. In that case, using your goal weight gives a more realistic target."),
    ],
    "related": ["macro-calculator", "calorie-calculator", "lean-body-mass-calculator"],
  },
  {
    "slug": "calories-burned-calculator", "key": "burned", "units": True, "cat": "training",
    "nav": "Calories Burned Calculator",
    "title": "Calories Burned Calculator for Walking, Running, Cycling and More",
    "h1": "Calories Burned Calculator",
    "desc": "Estimate how many calories you burn walking, running, cycling, swimming, lifting weights and 20+ other activities, based on your weight and workout time.",
    "card": "See how many calories you burn in 28 different activities.",
    "lead": "Estimate the calories you burn during exercise and everyday activities, based on your weight and how long you do it.",
    "form": weight_field()
            + select("activity_met", "Activity", [
                ("2.8", "Walking, slow (2 mph / 3.2 km/h)"), ("3.5", "Walking, moderate (3 mph / 4.8 km/h)"), ("4.3", "Walking, brisk (3.5 mph / 5.6 km/h)"),
                ("6.0", "Hiking"), ("8.3", "Running, 5 mph (12:00 per mile)"), ("9.8", "Running, 6 mph (10:00 per mile)"),
                ("11.0", "Running, 7 mph (8:34 per mile)"), ("11.8", "Running, 8 mph (7:30 per mile)"),
                ("4.0", "Cycling, leisurely (under 10 mph)"), ("8.0", "Cycling, moderate (12 to 14 mph)"), ("10.0", "Cycling, fast (14 to 16 mph)"),
                ("6.8", "Stationary bike, moderate"), ("6.0", "Swimming, leisurely"), ("9.8", "Swimming laps, vigorous"),
                ("5.0", "Elliptical trainer, moderate"), ("7.0", "Rowing machine, moderate"), ("11.8", "Jumping rope"),
                ("3.5", "Weight training, moderate"), ("6.0", "Weight training, vigorous"), ("8.0", "Circuit training or HIIT"),
                ("2.5", "Yoga"), ("3.0", "Pilates"), ("7.3", "Aerobics or dance class"), ("8.0", "Basketball game"),
                ("7.0", "Soccer, casual"), ("8.0", "Tennis, singles"), ("3.8", "Gardening"), ("3.3", "House cleaning")], "4.3")
            + '<div class="field"><label for="minutes">Duration</label><div class="suffix"><input id="minutes" type="number" min="1" max="600" inputmode="numeric" placeholder="30"><em>min</em></div></div>'
            + GO,
    "content": """
<h2>How calories burned are calculated</h2>
<p>This calculator uses <strong>MET values</strong> (metabolic equivalents) from the Compendium of Physical Activities, a research database used by exercise scientists. One MET is the energy you use sitting quietly. An activity with a MET of 8 burns about eight times as much.</p>
<p>The formula is <code>calories = MET × 3.5 × weight in kg ÷ 200 × minutes</code>. A 70 kg (154 lb) person walking briskly (4.3 METs) for 30 minutes burns about 158 calories.</p>
<h2>Why your number may differ</h2>
<ul><li>Fitness level, body composition and technique all change how much energy an activity takes.</li><li>Intensity matters more than the activity name: an easy swim and a hard swim are very different.</li><li>The result is gross calories. It includes the roughly 1 MET you would have burned anyway at rest.</li></ul>
<h2>Using this for weight loss</h2>
<p>Exercise helps, but it is easy to overestimate. Many people find it simpler to set their food intake with the <a href="calorie-calculator.html">calorie calculator</a> and treat exercise as a bonus rather than "earning" extra food.</p>
""",
    "faq": [
      ("Does walking or running burn more calories?", "Per minute, running burns roughly twice as much. Per mile, the difference is smaller, because walking a mile takes much longer."),
      ("How accurate are fitness tracker calorie counts?", "Studies find wrist trackers are often off by 20 to 40% for calories burned. Treat any number, including this one, as an estimate."),
      ("Do heavier people burn more calories?", "Yes. Moving a heavier body takes more energy, so calories burned rise in proportion to body weight."),
    ],
    "related": ["calorie-calculator", "steps-to-miles-calculator", "heart-rate-zone-calculator"],
  },
  {
    "slug": "ideal-weight-calculator", "key": "idealweight", "units": True, "cat": "body",
    "nav": "Ideal Weight Calculator",
    "title": "Ideal Weight Calculator: Healthy Weight for Your Height",
    "h1": "Ideal Weight Calculator",
    "desc": "Find your ideal body weight for your height and sex using the Devine, Robinson, Miller and Hamwi formulas, plus your healthy BMI weight range.",
    "card": "See your ideal weight by four formulas, plus a healthy weight range.",
    "lead": "Estimate a healthy target weight for your height using four well-known formulas and the healthy BMI range.",
    "form": sex_field() + height_field() + GO,
    "content": """
<h2>How ideal weight is calculated</h2>
<p>Ideal body weight (IBW) formulas were developed mainly to calculate medication doses, and they are still widely used as a reference point. Each starts with a base weight for a height of 5 feet (152.4 cm) and adds a fixed amount for every inch above that:</p>
<ul><li><strong>Devine (1974):</strong> men 50 kg + 2.3 kg per inch; women 45.5 kg + 2.3 kg per inch</li><li><strong>Robinson (1983):</strong> men 52 kg + 1.9 kg per inch; women 49 kg + 1.7 kg per inch</li><li><strong>Miller (1983):</strong> men 56.2 kg + 1.41 kg per inch; women 53.1 kg + 1.36 kg per inch</li><li><strong>Hamwi (1964):</strong> men 48 kg + 2.7 kg per inch; women 45.5 kg + 2.2 kg per inch</li></ul>
<h2>Think in ranges, not a single number</h2>
<p>No formula knows your frame size, muscle mass or age. The <strong>healthy BMI range</strong> (BMI 18.5 to 24.9) shown with your result is a broader and more useful target. Athletes and people with a lot of muscle may sit above all of these numbers and still be lean; check with the <a href="body-fat-calculator.html">body fat calculator</a>.</p>
""",
    "faq": [
      ("Which ideal weight formula is most accurate?", "None is clearly best. They give similar results for average heights and differ more for very short or tall people, which is why we show all four and their average."),
      ("Does ideal weight depend on age?", "The formulas ignore age. Some research suggests a slightly higher BMI may be healthier for adults over 65."),
      ("Why is my ideal weight lower than I expected?", "These formulas date from the 1960s to 1980s and do not account for muscle. If you strength train, your healthy weight may be higher."),
    ],
    "related": ["bmi-calculator", "body-fat-calculator", "calorie-calculator"],
  },
  {
    "slug": "heart-rate-zone-calculator", "key": "hrzones", "units": False, "cat": "training",
    "nav": "Heart Rate Zone Calculator",
    "title": "Heart Rate Zone Calculator: Your 5 Training Zones",
    "h1": "Heart Rate Zone Calculator",
    "desc": "Calculate your maximum heart rate and your five heart rate training zones from your age, with optional resting heart rate for the more accurate Karvonen method.",
    "card": "Get your max heart rate and five training zones in beats per minute.",
    "lead": "Find your maximum heart rate and the five training zones that help you run, ride and train at the right effort.",
    "form": age_field()
            + '<div class="field"><label for="rhr">Resting heart rate <span class="hint">(optional)</span></label><div class="suffix"><input id="rhr" type="number" min="30" max="120" inputmode="numeric" placeholder="60"><em>bpm</em></div>'
              '<div class="hint">Count your pulse for 60 seconds right after waking up.</div></div>' + GO,
    "content": """
<h2>How your heart rate zones are calculated</h2>
<p>First we estimate your <strong>maximum heart rate</strong> with the Tanaka formula, <code>208 − 0.7 × age</code>, which research has found to be more accurate than the older <code>220 − age</code> rule, especially for people over 40.</p>
<p>If you enter your resting heart rate, we use the <strong>Karvonen method</strong>, which bases the zones on your heart rate reserve (max minus resting). It adjusts for your fitness, because fitter people usually have a lower resting heart rate.</p>
<h2>What each zone is for</h2>
<ul><li><strong>Zone 1 (50 to 60%):</strong> very easy. Warm-ups, cool-downs and recovery.</li><li><strong>Zone 2 (60 to 70%):</strong> easy, conversational pace. Builds your aerobic base and endurance; most training should be here.</li><li><strong>Zone 3 (70 to 80%):</strong> moderate. Improves aerobic fitness.</li><li><strong>Zone 4 (80 to 90%):</strong> hard. Raises your lactate threshold and race pace.</li><li><strong>Zone 5 (90 to 100%):</strong> all-out efforts of a few minutes or less.</li></ul>
<p>Many coaches recommend spending about 80% of training time in zones 1 and 2. For runners, pair this with the <a href="running-pace-calculator.html">running pace calculator</a>.</p>
<p>Age-based formulas can be off by 10 or more beats per minute for an individual. Some medications, such as beta blockers, also lower heart rate. Ask your doctor before starting hard exercise if you have a heart condition.</p>
""",
    "faq": [
      ("What is a good resting heart rate?", "For most adults, 60 to 100 beats per minute is normal. Well-trained athletes often have resting rates in the 40s or 50s."),
      ("What is zone 2 training?", "Zone 2 is easy aerobic exercise, at roughly 60 to 70% of your maximum heart rate, where you can still hold a conversation. It builds endurance with little fatigue."),
      ("How can I find my true max heart rate?", "The most accurate way is a supervised exercise test. Formulas give a reasonable estimate for most healthy people."),
    ],
    "related": ["running-pace-calculator", "calories-burned-calculator", "calorie-calculator"],
  },
  {
    "slug": "waist-to-hip-ratio-calculator", "key": "whr", "units": True, "cat": "body",
    "nav": "Waist-to-Hip Ratio Calculator",
    "title": "Waist-to-Hip Ratio Calculator and Health Risk Chart",
    "h1": "Waist-to-Hip Ratio Calculator",
    "desc": "Calculate your waist-to-hip ratio (WHR) and see what it means for your health risk, with charts for men and women based on WHO guidance.",
    "card": "Check your waist-to-hip ratio and what it says about health risk.",
    "lead": "Measure your waist and hips to find your waist-to-hip ratio, a simple indicator of where your body stores fat.",
    "form": sex_field()
            + length_field("waist", "Waist", "At the narrowest point, or just above the navel.")
            + length_field("hip", "Hips", "At the widest point of the buttocks.") + GO,
    "content": """
<h2>What is waist-to-hip ratio?</h2>
<p>Waist-to-hip ratio (WHR) is your waist measurement divided by your hip measurement. It shows how much fat you carry around your middle. Fat stored around the organs in the abdomen is linked to a higher risk of heart disease, type 2 diabetes and stroke than fat stored on the hips and thighs.</p>
<h2>Waist-to-hip ratio chart</h2>
<ul><li><strong>Men:</strong> 0.95 or below is low risk, 0.96 to 1.0 is moderate, above 1.0 is high.</li><li><strong>Women:</strong> 0.80 or below is low risk, 0.81 to 0.85 is moderate, above 0.85 is high.</li></ul>
<p>The World Health Organization uses 0.90 for men and 0.85 for women as cutoffs for substantially increased risk of metabolic problems.</p>
<h2>How to measure</h2>
<ul><li>Stand up straight and breathe out normally.</li><li>Measure your waist at its narrowest point, or just above your belly button if there is no obvious narrowing.</li><li>Measure your hips around the widest part of your buttocks.</li><li>Keep the tape level and snug, without pressing into the skin.</li></ul>
<p>WHR works well alongside <a href="bmi-calculator.html">BMI</a>, because two people with the same BMI can store fat very differently.</p>
""",
    "faq": [
      ("What is a healthy waist-to-hip ratio?", "For men, 0.90 or below; for women, 0.85 or below, according to the World Health Organization."),
      ("Is waist-to-hip ratio better than BMI?", "It captures something BMI misses: where fat is stored. Several large studies found it predicts heart disease risk better than BMI alone."),
      ("How can I lower my waist-to-hip ratio?", "Losing body fat through diet and regular exercise reduces abdominal fat. You cannot target fat loss to one spot, but abdominal fat often responds well to overall fat loss."),
    ],
    "related": ["body-fat-calculator", "bmi-calculator", "ideal-weight-calculator"],
  },
  {
    "slug": "lean-body-mass-calculator", "key": "lbm", "units": True, "cat": "body",
    "nav": "Lean Body Mass Calculator",
    "title": "Lean Body Mass Calculator (Boer, James and Hume Formulas)",
    "h1": "Lean Body Mass Calculator",
    "desc": "Estimate your lean body mass (everything except fat) from your height and weight using the Boer, James and Hume formulas, or from your body fat percentage.",
    "card": "Estimate how much of your weight is muscle, bone and organs.",
    "lead": "Estimate your lean body mass: the weight of everything in your body except fat.",
    "form": sex_field() + height_field() + weight_field()
            + '<div class="field"><label for="bf">Body fat <span class="hint">(optional)</span></label><div class="suffix"><input id="bf" type="number" min="3" max="60" step="0.1" inputmode="decimal" placeholder="20"><em>%</em></div>'
              '<div class="hint">If you know it, this gives the most accurate result. Estimate it with our <a href="body-fat-calculator.html">body fat calculator</a>.</div></div>' + GO,
    "content": """
<h2>What is lean body mass?</h2>
<p>Lean body mass (LBM) is your total weight minus your fat. It includes muscle, bone, organs, skin and water. Knowing it helps you set protein targets, track whether you are losing fat or muscle, and calculate some medication doses.</p>
<h2>The formulas</h2>
<p>When you do not know your body fat, LBM is estimated from height (cm) and weight (kg):</p>
<ul><li><strong>Boer:</strong> men <code>0.407W + 0.267H − 19.2</code>; women <code>0.252W + 0.473H − 48.3</code></li><li><strong>James:</strong> men <code>1.1W − 128(W/H)²</code>; women <code>1.07W − 148(W/H)²</code></li><li><strong>Hume:</strong> men <code>0.3281W + 0.33929H − 29.5336</code>; women <code>0.29569W + 0.41813H − 43.2933</code></li></ul>
<p>The Boer formula is generally considered the most accurate of the three. The James formula becomes unreliable at high body weights.</p>
<p>If you enter your body fat percentage, the calculator uses the simple and more personal method: <code>LBM = weight × (1 − body fat %)</code>.</p>
<h2>Using your lean body mass</h2>
<p>Some coaches set protein targets from lean mass (about 2.2 to 2.6 g per kg of LBM) rather than total weight, which avoids overestimating protein needs for people with more body fat. See the <a href="protein-calculator.html">protein calculator</a> for more.</p>
""",
    "faq": [
      ("Is lean body mass the same as muscle mass?", "No. Lean body mass includes muscle plus bone, organs, skin and water. Muscle is typically around half of it."),
      ("What is a normal lean body mass percentage?", "Lean mass is commonly about 75 to 90% of body weight for men and 65 to 80% for women, depending on body fat."),
      ("How can I increase lean body mass?", "Regular strength training with enough protein and calories is the most effective way to add muscle and lean mass."),
    ],
    "related": ["ffmi-calculator", "body-fat-calculator", "protein-calculator"],
  },
  {
    "slug": "ffmi-calculator", "key": "ffmi", "units": True, "cat": "body",
    "nav": "FFMI Calculator",
    "title": "FFMI Calculator: Fat-Free Mass Index for Muscularity",
    "h1": "FFMI Calculator",
    "desc": "Calculate your fat-free mass index (FFMI), a measure of muscularity that adjusts for height, with a height-normalized score and a rating chart for men and women.",
    "card": "Measure your muscularity with the fat-free mass index.",
    "lead": "Find your fat-free mass index (FFMI): a measure of how much muscle you carry for your height.",
    "form": sex_field() + height_field() + weight_field()
            + '<div class="field"><label for="bf">Body fat</label><div class="suffix"><input id="bf" type="number" min="3" max="60" step="0.1" inputmode="decimal" placeholder="15"><em>%</em></div>'
              '<div class="hint">Don\'t know it? Estimate it with our <a href="body-fat-calculator.html">body fat calculator</a>.</div></div>' + GO,
    "content": """
<h2>What is FFMI?</h2>
<p>Fat-free mass index (FFMI) is like BMI, but it only counts the non-fat part of your weight. That makes it a much better measure of muscularity: two people with the same BMI can have very different FFMIs if one is muscular and the other carries more fat.</p>
<h2>How FFMI is calculated</h2>
<ul><li><code>Fat-free mass = weight × (1 − body fat %)</code></li><li><code>FFMI = fat-free mass (kg) ÷ height (m)²</code></li><li><code>Adjusted FFMI = FFMI + 6.1 × (1.8 − height in m)</code></li></ul>
<p>The adjusted score normalizes everyone to a height of 1.8 m (5 ft 11 in), so you can compare across heights.</p>
<h2>FFMI ratings</h2>
<ul><li><strong>Men:</strong> below 18 below average, 18 to 20 average, 20 to 22 above average, 22 to 23 excellent, 23 to 26 superior, above 26 rare without drugs.</li><li><strong>Women:</strong> below 14 below average, 14 to 16 average, 16 to 17 above average, 17 to 18 excellent, 18 to 21 superior, above 21 exceptional.</li></ul>
<p>A well-known 1995 study of male athletes found that an adjusted FFMI of about 25 was the upper limit for most drug-free men. Accurate results depend on an accurate body fat percentage.</p>
""",
    "faq": [
      ("What is a good FFMI?", "For men, an adjusted FFMI of 20 to 22 is above average and 22 or higher is excellent. For women, 16 to 17 is above average."),
      ("Is an FFMI of 25 the natural limit?", "Research suggests about 25 is near the upper limit for most drug-free men, but some genetically gifted people exceed it."),
      ("Why do I need my body fat percentage?", "FFMI only counts fat-free mass, so it needs body fat to separate fat from everything else. Small errors in body fat change the result."),
    ],
    "related": ["lean-body-mass-calculator", "body-fat-calculator", "one-rep-max-calculator"],
  },
  {
    "slug": "steps-to-miles-calculator", "key": "steps", "units": True, "cat": "training",
    "nav": "Steps to Miles Calculator",
    "title": "Steps to Miles Calculator: Convert Steps to Miles and Kilometers",
    "h1": "Steps to Miles Calculator",
    "desc": "Convert your daily step count to miles or kilometers based on your height or stride length. See how far 5,000, 10,000 and 15,000 steps are.",
    "card": "Convert your step count into miles or kilometers.",
    "lead": "Convert your step count into distance, based on your height or your measured stride length.",
    "form": '<div class="field"><label for="steps">Steps</label><input id="steps" type="number" min="1" inputmode="numeric" placeholder="10000"></div>'
            + sex_field() + height_field()
            + length_field("stride", "Stride length (optional)", "Walk 10 steps, measure the distance and divide by 10. Leave blank to estimate it from your height.")
            + GO,
    "content": """
<h2>How many steps are in a mile?</h2>
<p>For most adults, a mile is roughly <strong>2,000 to 2,500 walking steps</strong>, and a kilometer is about 1,250 to 1,550. Taller people take longer strides and need fewer steps. Running strides are longer, so running a mile takes fewer steps than walking it.</p>
<h2>How the calculator works</h2>
<p>Distance is your number of steps times your stride (step) length. If you do not enter a stride length, we estimate it from your height: about 41.5% of height for men and 41.3% for women. For the best accuracy, measure your own stride: walk 10 normal steps, measure the distance, and divide by 10.</p>
<h2>Is 10,000 steps a day the right goal?</h2>
<p>The 10,000-step target began as a marketing slogan, but research supports the idea behind it. Large studies have found health benefits rising steadily up to around 7,000 to 10,000 steps a day for most adults. If you are starting from a low number, adding 1,000 to 2,000 steps a day is a great first goal.</p>
<p>Want to know how much energy your walks use? Try the <a href="calories-burned-calculator.html">calories burned calculator</a>.</p>
""",
    "faq": [
      ("How many miles is 10,000 steps?", "For an average adult, 10,000 steps is about 4 to 5 miles (6.5 to 8 km), depending on height and stride length."),
      ("How many steps do I need to walk a mile?", "Most people take between 2,000 and 2,500 steps per mile when walking."),
      ("Are running steps the same as walking steps?", "No. Running strides are longer, so you cover more distance per step. Measure your running stride separately for running distances."),
    ],
    "related": ["calories-burned-calculator", "running-pace-calculator", "heart-rate-zone-calculator"],
  },
  {
    "slug": "plate-calculator", "key": "plates", "units": True, "cat": "strength",
    "nav": "Plate Calculator",
    "title": "Barbell Plate Calculator: What Plates to Load on Each Side",
    "h1": "Barbell Plate Calculator",
    "desc": "Enter a target weight and see exactly which plates to load on each side of the barbell, in kg or lb, with a picture of the loaded bar.",
    "card": "See exactly which plates go on each side of the bar.",
    "lead": "Enter the weight you want to lift and see exactly which plates to put on each side of the bar.",
    "form": load_field("target", "Target weight", "140", "315")
            + '<div class="field m-only"><label for="bar_kg">Barbell</label><select id="bar_kg"><option value="20" selected>20 kg (men\'s Olympic bar)</option><option value="15">15 kg (women\'s Olympic bar)</option><option value="10">10 kg (technique bar)</option><option value="25">25 kg (squat or safety bar)</option></select></div>'
            + '<div class="field i-only"><label for="bar_lb">Barbell</label><select id="bar_lb"><option value="45" selected>45 lb (standard Olympic bar)</option><option value="35">35 lb (women\'s bar)</option><option value="55">55 lb (safety squat bar)</option><option value="25">25 lb (EZ curl bar)</option></select></div>'
            + '<div class="field m-only"><label for="collars">Collars</label><select id="collars"><option value="0" selected>None or light clips</option><option value="2.5">Competition collars (2.5 kg each)</option></select></div>'
            + GO,
    "content": """
<h2>How to use the plate calculator</h2>
<p>Type the total weight you want on the bar, choose your barbell, and the calculator works out the plates for <strong>one side</strong>. Load the same plates on the other side. Heaviest plates go on first, closest to the middle of the bar.</p>
<h2>Plates used</h2>
<ul><li><strong>Kilograms:</strong> 25, 20, 15, 10, 5, 2.5 and 1.25 kg (standard competition colors: red, blue, yellow, green, white, black and silver)</li><li><strong>Pounds:</strong> 45, 35, 25, 10, 5 and 2.5 lb</li></ul>
<p>If a weight can't be made exactly with these plates, the calculator shows the closest weight below your target and how much is left over.</p>
<h2>Know your bar</h2>
<p>Most gym barbells weigh 20 kg or 45 lb, but not all. Women's bars are usually 15 kg (35 lb), and specialty bars such as safety squat bars, trap bars and EZ bars vary a lot. If you're not sure, weigh it or check the end cap. Planning your session? Work out your <a href="warm-up-calculator.html">warm-up sets</a> next.</p>
""",
    "faq": [
      ("How much does an Olympic barbell weigh?", "A men's Olympic barbell weighs 20 kg (about 44 lb), usually rounded to 45 lb in US gyms. A women's Olympic bar weighs 15 kg (about 33 lb, often listed as 35 lb)."),
      ("Do I count the collars?", "In competition, yes: competition collars weigh 2.5 kg each. Light spring clips in most gyms weigh so little that you can ignore them."),
      ("Why put the heaviest plates on first?", "Heavier plates closest to the middle keep the load balanced and make it easier to change weights between sets."),
    ],
    "related": ["warm-up-calculator", "one-rep-max-calculator", "rpe-calculator"],
  },
  {
    "slug": "warm-up-calculator", "key": "warmup", "units": True, "cat": "strength",
    "nav": "Warm-Up Calculator",
    "title": "Warm-Up Set Calculator for Squat, Bench and Deadlift",
    "h1": "Warm-Up Set Calculator",
    "desc": "Get warm-up sets for your working weight on squat, bench press, deadlift or overhead press, with the plates to load for every set.",
    "card": "Get warm-up sets and plates for any working weight.",
    "lead": "Enter your working weight and get a warm-up that prepares you without tiring you out, with the plates to load for each set.",
    "form": load_field("work", "Working set weight", "100", "225")
            + '<div class="field m-only"><label for="bar_kg">Barbell</label><select id="bar_kg"><option value="20" selected>20 kg</option><option value="15">15 kg</option></select></div>'
            + '<div class="field i-only"><label for="bar_lb">Barbell</label><select id="bar_lb"><option value="45" selected>45 lb</option><option value="35">35 lb</option></select></div>'
            + select("wu_style", "Warm-up style", [("standard", "Standard (4 to 5 sets)"), ("short", "Short (3 sets, for lighter lifts)"), ("heavy", "Heavy single day (more, smaller jumps)")], "standard")
            + GO,
    "content": """
<h2>Why warm up with the bar?</h2>
<p>Warm-up sets raise your body temperature, rehearse the movement and let you check how you feel before the weight gets heavy. A good warm-up climbs steadily toward your working weight while the reps drop, so you arrive ready but not tired.</p>
<h2>How the warm-up is built</h2>
<p>The standard warm-up is: empty bar × 10, then about 40% × 5, 60% × 3, 80% × 2 and, for heavy weights, 90% × 1 of your working weight. Weights are rounded to loads you can make with standard plates. For light working weights, sets that would be no heavier than the bar are skipped.</p>
<ul><li><strong>Short:</strong> for accessory lifts or light days.</li><li><strong>Heavy single day:</strong> more, smaller jumps before a max attempt or a heavy single.</li></ul>
<h2>Tips</h2>
<ul><li>Rest about 1 to 2 minutes between warm-up sets, and a little longer before your first working set.</li><li>Move every rep with the same technique you will use on your working sets.</li><li>Not sure what your working weight should be? Start from your <a href="one-rep-max-calculator.html">one rep max</a> or use the <a href="rpe-calculator.html">RPE calculator</a>.</li></ul>
""",
    "faq": [
      ("How many warm-up sets should I do?", "Most lifters do 3 to 5 warm-up sets for a main lift. Heavier working weights need more sets with smaller jumps."),
      ("Should I warm up for every exercise?", "Your first big lift needs a full warm-up. Later exercises that use similar muscles usually need only one or two lighter sets."),
      ("Do warm-up sets tire you out?", "Not if the reps drop as the weight rises, as they do here. The goal is to practice the movement, not to fatigue the muscles."),
    ],
    "related": ["plate-calculator", "one-rep-max-calculator", "strength-standards-calculator"],
  },
  {
    "slug": "strength-standards-calculator", "key": "standards", "units": True, "cat": "strength",
    "nav": "Strength Standards Calculator",
    "title": "Strength Standards: How Strong Am I for My Bodyweight?",
    "h1": "Strength Standards Calculator",
    "desc": "Compare your squat, bench press, deadlift or overhead press to strength standards for your sex and bodyweight, from beginner to elite.",
    "card": "See if your squat, bench or deadlift is beginner, intermediate or elite.",
    "lead": "Compare your lift to strength standards for your bodyweight and see what it takes to reach the next level.",
    "form": sex_field()
            + select("std_lift", "Lift", [("squat", "Squat"), ("bench", "Bench press"), ("deadlift", "Deadlift"), ("ohp", "Overhead press")], "bench")
            + weight_field().replace("Weight", "Bodyweight", 1)
            + load_field("std_load", "Weight lifted", "80", "185")
            + select("std_reps", "Reps", [(str(i), str(i)) for i in range(1, 11)], "1") + GO,
    "content": """
<h2>How strong should I be?</h2>
<p>Strength standards compare your best lift to your bodyweight. A 100 kg bench press is impressive for a 60 kg lifter and much more common for a 110 kg lifter, so comparing ratios is fairer than comparing raw numbers.</p>
<p>If you enter a set of more than one rep, we first estimate your one rep max using the Epley and Brzycki formulas (the same as our <a href="one-rep-max-calculator.html">one rep max calculator</a>).</p>
<h2>What the levels mean</h2>
<ul><li><strong>Beginner:</strong> can perform the lift with good technique; typical in the first months of training.</li><li><strong>Novice:</strong> stronger than an untrained person; typical after several months of consistent training.</li><li><strong>Intermediate:</strong> typical after one to two years of regular training.</li><li><strong>Advanced:</strong> typical after several years of dedicated training.</li><li><strong>Elite:</strong> competitive strength athletes.</li></ul>
<h2>Take the levels with a grain of salt</h2>
<p>These standards are approximate bodyweight ratios commonly used by coaches, not results from a single scientific study. Real strength also depends on age, height, limb length and training history. Lighter lifters tend to lift more relative to bodyweight than heavier lifters. The most useful comparison is with your own past numbers. Powerlifters can compare across weight classes with <a href="dots-wilks-calculator.html">DOTS and Wilks scores</a>.</p>
""",
    "faq": [
      ("What is a good bench press for my weight?", "For men, benching your bodyweight is a common intermediate milestone; for women, about three-quarters of bodyweight is a similar milestone."),
      ("What is a good squat for my weight?", "A squat of about 1.5 times bodyweight for men, or 1.25 times bodyweight for women, is typical of an intermediate lifter."),
      ("How long does it take to reach the intermediate level?", "With consistent training and good nutrition, many lifters reach intermediate standards within one to two years."),
    ],
    "related": ["one-rep-max-calculator", "dots-wilks-calculator", "ffmi-calculator"],
  },
  {
    "slug": "dots-wilks-calculator", "key": "dots", "units": True, "cat": "strength",
    "nav": "DOTS and Wilks Calculator",
    "title": "DOTS, Wilks and IPF GL Calculator for Powerlifting",
    "h1": "DOTS, Wilks and IPF GL Calculator",
    "desc": "Calculate your powerlifting DOTS score, Wilks score and IPF GL points from your bodyweight and your squat, bench press and deadlift.",
    "card": "Score your powerlifting total with DOTS, Wilks and IPF GL points.",
    "lead": "Compare your powerlifting total across weight classes with DOTS, Wilks and IPF GL points.",
    "form": sex_field()
            + weight_field().replace("Weight", "Bodyweight", 1)
            + load_field("pl_squat", "Squat", "", "")
            + load_field("pl_bench", "Bench press", "", "")
            + load_field("pl_dead", "Deadlift", "", "")
            + '<p class="hint">Only lift one of these? Enter just that lift to score it alone.</p>' + GO,
    "content": """
<h2>Why use a points score?</h2>
<p>Heavier lifters can lift more weight, so a raw total doesn't tell you who is stronger <em>for their size</em>. Points formulas adjust your total for bodyweight so lifters of any size can be compared. They are used to pick "best lifter" at powerlifting meets.</p>
<h2>DOTS, Wilks and IPF GL</h2>
<ul><li><strong>DOTS</strong> (2019) is the most widely used formula today, adopted by many federations because it treats lifters of every weight class fairly.</li><li><strong>Wilks</strong> (1994) was the standard for decades. Its original version is shown here; many lifters still know their Wilks score.</li><li><strong>IPF GL points</strong> (2020) are the International Powerlifting Federation's official formula. Shown here for classic (raw) full powerlifting.</li></ul>
<p>Each formula multiplies your total in kg by a coefficient based on your bodyweight and sex. For reference, a DOTS score in the 300s is a solid score at a local meet, and world-class lifters score well over 500.</p>
<h2>Plan your meet</h2>
<p>Use the <a href="one-rep-max-calculator.html">one rep max calculator</a> to estimate your maxes from training, and the <a href="rpe-calculator.html">RPE calculator</a> to plan your training weights.</p>
""",
    "faq": [
      ("What is a good DOTS score?", "Roughly 200 to 300 is typical of newer competitors, 300 to 400 is competitive at local meets, 400 to 500 is strong at national level, and over 500 is world class."),
      ("What is the difference between DOTS and Wilks?", "Both adjust your total for bodyweight. DOTS is newer and was designed to fix Wilks's bias toward some weight classes, which is why many federations switched."),
      ("Which formula does the IPF use?", "The International Powerlifting Federation has used IPF GL points since 2020 to rank lifters across weight classes."),
    ],
    "related": ["strength-standards-calculator", "one-rep-max-calculator", "rpe-calculator"],
  },
  {
    "slug": "rpe-calculator", "key": "rpe", "units": True, "cat": "strength",
    "nav": "RPE Calculator",
    "title": "RPE Calculator: Estimate 1RM and Training Weights from RPE",
    "h1": "RPE Calculator",
    "desc": "Use RPE (rate of perceived exertion) to estimate your one rep max from any set and work out the right weight for your next sets, with a full RPE chart.",
    "card": "Turn RPE into an estimated max and your next training weights.",
    "lead": "Enter a set you did and how hard it felt (RPE). We estimate your max and work out the weight for your next sets.",
    "form": '<h3 style="margin-top:0">The set you did</h3>'
            + load_field("rpe_load", "Weight", "100", "225")
            + '<div class="row">' + select("rpe_reps", "Reps", [(str(i), str(i)) for i in range(1, 11)], "5")
            + select("rpe_val", "RPE", [(v, v) for v in ["10", "9.5", "9", "8.5", "8", "7.5", "7", "6.5", "6"]], "8") + '</div>'
            + '<h3>Your next set</h3><div class="row">'
            + select("rpe_treps", "Reps", [(str(i), str(i)) for i in range(1, 11)], "3")
            + select("rpe_tval", "Target RPE", [(v, v) for v in ["10", "9.5", "9", "8.5", "8", "7.5", "7", "6.5", "6"]], "8") + '</div>'
            + GO,
    "content": """
<h2>What is RPE?</h2>
<p>RPE (rate of perceived exertion) rates how hard a set was by how many more reps you could have done:</p>
<ul><li><strong>RPE 10:</strong> maximum effort; no more reps possible.</li><li><strong>RPE 9:</strong> one more rep left in the tank.</li><li><strong>RPE 8:</strong> two reps left.</li><li><strong>RPE 7:</strong> three reps left.</li><li><strong>Half points</strong> (such as 8.5) mean you could maybe have done one more.</li></ul>
<p>Training by RPE lets your weights move with how you feel on the day, which many coaches use to manage fatigue and keep progressing.</p>
<h2>How the calculator works</h2>
<p>It uses the widely used RPE chart popularized by powerlifting coach Mike Tuchscherer, which links reps and RPE to a percentage of your one rep max. For example, 5 reps at RPE 8 is about 81% of your max. Your set gives an estimated max, then the chart gives the weight for your next set, rounded to a loadable weight. Values outside the main chart (very low RPE with many reps) are extended estimates.</p>
<p>RPE takes practice. Your ratings get more accurate after a few weeks, especially near RPE 8 to 10. Load the result with the <a href="plate-calculator.html">plate calculator</a>.</p>
""",
    "faq": [
      ("What RPE should I train at?", "Most strength programs use RPE 6 to 9 for most sets, saving RPE 10 for occasional tests. Beginners often do well staying around RPE 7 to 8."),
      ("Is RPE the same as RIR?", "Closely related. RIR (reps in reserve) counts the reps left; RPE 8 equals 2 RIR, RPE 9 equals 1 RIR, and so on."),
      ("How accurate is an estimated max from RPE?", "Quite accurate for sets of 1 to 5 reps at RPE 8 or higher. Less accurate for high reps or low RPE, where it is harder to judge how many reps you had left."),
    ],
    "related": ["one-rep-max-calculator", "warm-up-calculator", "plate-calculator"],
  },
]
CATEGORIES = [
    ("strength", "Strength training"),
    ("body", "Body composition"),
    ("nutrition", "Nutrition"),
    ("training", "Cardio &amp; activity"),
]
DEFAULT_CAT = {"bmi": "body", "bodyfat": "body", "calories": "nutrition", "macros": "nutrition",
               "water": "nutrition", "pace": "training", "onerepmax": "strength"}
for _c in CALCS:
    _c.setdefault("cat", DEFAULT_CAT.get(_c["key"], "body"))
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
    nav = "".join(f'<a href="{s}.html">{label}</a>' for s, label in
                  [("one-rep-max-calculator", "1RM"), ("plate-calculator", "Plates"), ("warm-up-calculator", "Warm-up"),
                   ("strength-standards-calculator", "Standards")])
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
<a class="logo" href="index.html">{escape(C["logo"][0])}<span>{escape(C["logo"][1])}</span></a>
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
    def cards(cat):
        return "".join(f'<a class="tool card" href="{c["slug"]}.html"><h3>{c["nav"]}</h3><p>{c["card"]}</p></a>'
                       for c in CALCS if c["cat"] == cat)
    groups = "".join(f'<h2>{name}</h2><div class="grid">{cards(cat)}</div>' for cat, name in CATEGORIES)
    body = f"""
<section class="hero"><h1>Free calculators for lifters</h1>
<p class="lead">Load the bar, plan your warm-ups, estimate your max and see how strong you really are. {len(CALCS)} free tools that work in kg and lb, with no sign-up and no data sent anywhere.</p></section>
{ad(C["adsense_slot_top"])}
<div id="all">{groups}</div>
<article class="content">
<h2>Why use {escape(C['site_name'])}?</h2>
<p>Built for people who lift. Each tool uses established, published formulas, such as Epley and Brzycki for one rep max, DOTS and IPF GL for powerlifting scores, and Mifflin-St Jeor for calories. Every page explains how its numbers are worked out, so you can see exactly where they come from. All tools work in metric and US units, on phone or desktop.</p>
<p class="note">These calculators provide estimates for general information only and are not medical advice.</p>
</article>
"""
    schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": C["site_name"], "url": f'{C["base_url"]}/'}]
    return page("index.html", f'{C["site_name"]}: {C["tagline"]}', "Free calculators for lifters: one rep max, plate loading, warm-up sets, strength standards, DOTS and Wilks, RPE, plus macros, protein and body fat. Works in kg and lb.", body, schema)

def simple_page(slug, title, html):
    return page(f"{slug}.html", f"{title} | {C['site_name']}", f"{title} for {C['site_name']}.", f'<article class="content"><h1>{title}</h1>{html}</article>')

def legal_pages():
    n, e = escape(C["site_name"]), escape(C["contact_email"])
    return {
        "about": ("About", f"""<p>{n} offers free, easy-to-use calculators for strength training, nutrition and body composition, built for people who lift. Our goal is to make reliable, research-based formulas accessible to everyone, with clear explanations of how each result is calculated.</p>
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
