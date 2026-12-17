(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var body = document.body;

  // ---------- unit system (metric / imperial), remembered between visits ----------
  function getUnits() { return body.getAttribute("data-units") || "metric"; }
  function setUnits(u) {
    body.setAttribute("data-units", u);
    try { localStorage.setItem("units", u); } catch (e) {}
    document.querySelectorAll(".units button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.units === u));
    });
    document.querySelectorAll("input[data-ph-kg]").forEach(function (el) {
      el.placeholder = u === "imperial" ? el.dataset.phLb : el.dataset.phKg;
    });
  }
  var saved = null;
  try { saved = localStorage.getItem("units"); } catch (e) {}
  if (!saved) saved = /^en-(US|LR|MM)$/.test(navigator.language || "") ? "imperial" : "metric";
  setUnits(saved);
  document.querySelectorAll(".units button").forEach(function (b) {
    b.addEventListener("click", function () { setUnits(b.dataset.units); if (lastRun) lastRun(); });
  });

  // ---------- helpers ----------
  function num(id) { var el = $(id); if (!el) return NaN; var v = parseFloat(el.value); return isFinite(v) ? v : NaN; }
  function val(id) { var el = $(id); return el ? el.value : ""; }
  var imp = function () { return getUnits() === "imperial"; };
  function heightCm() {
    if (imp()) { var ft = num("height_ft"), inch = num("height_in") || 0; return isNaN(ft) ? NaN : (ft * 12 + inch) * 2.54; }
    return num("height_cm");
  }
  function weightKg() { return imp() ? num("weight_lb") * 0.45359237 : num("weight_kg"); }
  function lenCm(name) { return imp() ? num(name + "_in") * 2.54 : num(name + "_cm"); }
  function fmt(n, d) { return Number(n).toLocaleString(undefined, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function wt(kg, d) { return imp() ? fmt(kg / 0.45359237, d || 0) + " lb" : fmt(kg, d === undefined ? 1 : d) + " kg"; }
  function ok() { for (var i = 0; i < arguments.length; i++) if (!(arguments[i] > 0)) return false; return true; }
  function show(html) { var r = $("result"); r.innerHTML = html; r.hidden = false; }
  function fail(msg) { show('<p class="error">' + msg + "</p>"); }
  function bmr(sex, age, cm, kg) { return 10 * kg + 6.25 * cm - 5 * age + (sex === "male" ? 5 : -161); }

  // ---------- calculators ----------
  var calcs = {
    bmi: function () {
      var cm = heightCm(), kg = weightKg();
      if (!ok(cm, kg)) return fail("Please enter your height and weight.");
      var m = cm / 100, bmi = kg / (m * m), cat;
      if (bmi < 18.5) cat = "Underweight"; else if (bmi < 25) cat = "Healthy weight";
      else if (bmi < 30) cat = "Overweight"; else cat = "Obesity";
      var lo = 18.5 * m * m, hi = 24.9 * m * m;
      var pos = Math.max(0, Math.min(100, (bmi - 15) / 25 * 100));
      show('<div class="sub">Your BMI</div><div class="big">' + fmt(bmi, 1) + '</div><p><strong>' + cat + '</strong></p>' +
        '<div style="height:10px;border-radius:5px;background:linear-gradient(90deg,#5dade2 0 14%,#58d68d 14% 40%,#f5b041 40% 60%,#ec7063 60%);position:relative;margin:10px 0 4px">' +
        '<span style="position:absolute;left:' + pos + '%;top:-5px;width:4px;height:20px;background:currentColor;border-radius:2px"></span></div>' +
        '<p class="sub">A healthy BMI range for your height is ' + wt(lo) + ' to ' + wt(hi) + '.</p>' +
        '<table><tr><th>BMI</th><th>Category</th></tr><tr><td>Below 18.5</td><td>Underweight</td></tr><tr><td>18.5 to 24.9</td><td>Healthy weight</td></tr><tr><td>25 to 29.9</td><td>Overweight</td></tr><tr><td>30 and above</td><td>Obesity</td></tr></table>');
    },

    calories: function () {
      var age = num("age"), cm = heightCm(), kg = weightKg(), act = parseFloat(val("activity")), sex = val("sex");
      if (!ok(age, cm, kg)) return fail("Please fill in age, height and weight.");
      var b = bmr(sex, age, cm, kg), t = b * act;
      var floor = sex === "male" ? 1500 : 1200;
      var rows = imp()
        ? [["Lose 1 lb/week", -500], ["Lose 0.5 lb/week", -250], ["Maintain weight", 0], ["Gain 0.5 lb/week", 250], ["Gain 1 lb/week", 500]]
        : [["Lose 0.5 kg/week", -550], ["Lose 0.25 kg/week", -275], ["Maintain weight", 0], ["Gain 0.25 kg/week", 275], ["Gain 0.5 kg/week", 550]];
      var html = '<div class="sub">Maintenance calories (TDEE)</div><div class="big">' + fmt(t) + ' kcal/day</div>' +
        '<p class="sub">Basal metabolic rate (BMR): ' + fmt(b) + ' kcal/day</p><table><tr><th>Goal</th><th>Calories per day</th></tr>';
      rows.forEach(function (r) {
        var c = t + r[1], warn = c < floor ? ' <span class="sub">(below ' + floor + ', not recommended without medical supervision)</span>' : "";
        html += "<tr><td>" + r[0] + "</td><td><strong>" + fmt(c) + "</strong>" + warn + "</td></tr>";
      });
      show(html + "</table>");
    },

    macros: function () {
      var age = num("age"), cm = heightCm(), kg = weightKg(), act = parseFloat(val("activity")), sex = val("sex");
      if (!ok(age, cm, kg)) return fail("Please fill in age, height and weight.");
      var goal = val("goal"), style = val("style");
      var adj = { lose: 0.8, maintain: 1, gain: 1.1 }[goal];
      var split = { balanced: [30, 40, 30], highprotein: [40, 30, 30], lowcarb: [35, 25, 40], keto: [25, 5, 70] }[style];
      var cal = bmr(sex, age, cm, kg) * act * adj;
      var p = cal * split[0] / 100 / 4, c = cal * split[1] / 100 / 4, f = cal * split[2] / 100 / 9;
      show('<div class="sub">Daily target</div><div class="big">' + fmt(cal) + ' kcal</div>' +
        '<table><tr><th>Macro</th><th>Grams/day</th><th>Share</th><th>Calories</th></tr>' +
        '<tr><td>Protein</td><td><strong>' + fmt(p) + ' g</strong></td><td>' + split[0] + '%</td><td>' + fmt(p * 4) + '</td></tr>' +
        '<tr><td>Carbs</td><td><strong>' + fmt(c) + ' g</strong></td><td>' + split[1] + '%</td><td>' + fmt(c * 4) + '</td></tr>' +
        '<tr><td>Fat</td><td><strong>' + fmt(f) + ' g</strong></td><td>' + split[2] + '%</td><td>' + fmt(f * 9) + '</td></tr></table>' +
        '<p class="sub">That is about ' + fmt(p / kg, 1) + ' g of protein per kg of body weight.</p>');
    },

    bodyfat: function () {
      var sex = val("sex"), h = heightCm(), neck = lenCm("neck"), waist = lenCm("waist"), hip = lenCm("hip");
      if (!ok(h, neck, waist) || (sex === "female" && !ok(hip))) return fail("Please fill in every measurement.");
      var bf;
      if (sex === "male") {
        if (waist <= neck) return fail("Waist must be larger than neck.");
        bf = 495 / (1.0324 - 0.19077 * Math.log10(waist - neck) + 0.15456 * Math.log10(h)) - 450;
      } else {
        if (waist + hip <= neck) return fail("Please check your measurements.");
        bf = 495 / (1.29579 - 0.35004 * Math.log10(waist + hip - neck) + 0.221 * Math.log10(h)) - 450;
      }
      if (!(bf > 1 && bf < 70)) return fail("Those measurements give an unrealistic result. Please check them.");
      var cats = sex === "male" ? [[6, "Essential fat"], [14, "Athletes"], [18, "Fitness"], [25, "Average"], [999, "Above average"]]
                                : [[14, "Essential fat"], [21, "Athletes"], [25, "Fitness"], [32, "Average"], [999, "Above average"]];
      var cat = cats.filter(function (c) { return bf < c[0]; })[0][1];
      var kg = weightKg(), extra = "";
      if (kg > 0) extra = '<p class="sub">Fat mass: ' + wt(kg * bf / 100) + ' &middot; Lean mass: ' + wt(kg * (1 - bf / 100)) + '</p>';
      show('<div class="sub">Estimated body fat</div><div class="big">' + fmt(bf, 1) + '%</div><p><strong>' + cat + '</strong></p>' + extra);
    },

    pace: function () {
      var d = num("distance"), unit = val("dist_unit");
      var secs = (num("t_h") || 0) * 3600 + (num("t_m") || 0) * 60 + (num("t_s") || 0);
      if (!ok(d, secs)) return fail("Please enter a distance and a finish time.");
      var km = unit === "mi" ? d * 1.609344 : d;
      function hms(s) {
        s = Math.round(s); var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
        return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(x).padStart(2, "0");
      }
      var perKm = secs / km, perMi = perKm * 1.609344, kph = km / (secs / 3600);
      var races = [["5K", 5], ["10K", 10], ["Half marathon", 21.0975], ["Marathon", 42.195]];
      var html = '<div class="sub">Your pace</div><div class="big">' + hms(perKm) + ' /km</div>' +
        '<p class="sub">' + hms(perMi) + ' per mile &middot; ' + fmt(kph, 1) + ' km/h &middot; ' + fmt(kph / 1.609344, 1) + ' mph</p>' +
        '<table><tr><th>Race</th><th>Predicted time</th><th>Pace</th></tr>';
      races.forEach(function (r) {
        var t = secs * Math.pow(r[1] / km, 1.06);
        html += "<tr><td>" + r[0] + "</td><td><strong>" + hms(t) + "</strong></td><td>" + hms(t / r[1]) + " /km</td></tr>";
      });
      show(html + '</table><p class="sub">Predictions use the Riegel formula and assume you have trained for the distance.</p>');
    },

    onerepmax: function () {
      var w = num("lift"), r = Math.round(num("reps")), u = val("lift_unit");
      if (!ok(w, r)) return fail("Please enter the weight and number of reps.");
      if (r > 12) return fail("For accurate estimates, use a set of 12 reps or fewer.");
      var epley = r === 1 ? w : w * (1 + r / 30), brzycki = w * 36 / (37 - r), orm = (epley + brzycki) / 2;
      var html = '<div class="sub">Estimated one-rep max</div><div class="big">' + fmt(orm) + " " + u + '</div>' +
        '<p class="sub">Epley: ' + fmt(epley) + ' ' + u + ' &middot; Brzycki: ' + fmt(brzycki) + ' ' + u + '</p>' +
        '<table><tr><th>% of 1RM</th><th>Weight</th><th>About how many reps</th></tr>';
      [[100, 1], [95, 2], [90, 4], [85, 6], [80, 8], [75, 10], [70, 12], [65, 15], [60, 20]].forEach(function (p) {
        html += "<tr><td>" + p[0] + "%</td><td><strong>" + fmt(orm * p[0] / 100) + " " + u + "</strong></td><td>" + p[1] + "</td></tr>";
      });
      show(html + "</table>");
    },

    water: function () {
      var kg = weightKg(), mins = num("exercise") || 0, hot = val("climate") === "hot";
      if (!ok(kg)) return fail("Please enter your weight.");
      var ml = kg * 35 + mins * 12 + (hot ? 500 : 0), oz = ml / 29.5735;
      show('<div class="sub">Suggested daily fluid intake</div><div class="big">' +
        (imp() ? fmt(oz) + " fl oz" : fmt(ml / 1000, 1) + " liters") + '</div>' +
        '<p class="sub">' + (imp() ? fmt(ml / 1000, 1) + " liters" : fmt(oz) + " fl oz") + ' &middot; about ' + fmt(ml / 240) + ' cups (8 oz / 240 ml)</p>' +
        '<p class="sub">This includes water from food, which usually covers about 20% of your needs.</p>');
    },

    protein: function () {
      var kg = weightKg();
      if (!ok(kg)) return fail("Please enter your weight.");
      var r = { sedentary: [0.8, 1.0], active: [1.2, 1.6], muscle: [1.6, 2.2], fatloss: [1.8, 2.4], older: [1.0, 1.2] }[val("ptype")];
      var lo = kg * r[0], hi = kg * r[1], meals = parseInt(val("meals"), 10) || 4;
      show('<div class="sub">Daily protein target</div><div class="big">' + fmt(lo) + " to " + fmt(hi) + ' g</div>' +
        '<p class="sub">' + r[0] + " to " + r[1] + ' g per kg of body weight (' + fmt(r[0] / 2.2046, 2) + " to " + fmt(r[1] / 2.2046, 2) + ' g per lb)</p>' +
        '<p>About <strong>' + fmt(lo / meals) + " to " + fmt(hi / meals) + ' g per meal</strong> across ' + meals + ' meals.</p>' +
        '<table><tr><th>Food</th><th>Protein</th></tr><tr><td>Chicken breast, cooked, 100 g (3.5 oz)</td><td>31 g</td></tr>' +
        '<tr><td>Greek yogurt, 170 g (6 oz)</td><td>17 g</td></tr><tr><td>Lentils, cooked, 1 cup</td><td>18 g</td></tr>' +
        '<tr><td>Firm tofu, 100 g (3.5 oz)</td><td>15 g</td></tr><tr><td>Egg, 1 large</td><td>6 g</td></tr><tr><td>Whey protein, 1 scoop</td><td>20 to 25 g</td></tr></table>');
    },

    burned: function () {
      var kg = weightKg(), mins = num("minutes"), met = parseFloat(val("activity_met"));
      if (!ok(kg, mins)) return fail("Please enter your weight and the duration.");
      var perMin = met * 3.5 * kg / 200, sel = $("activity_met");
      var html = '<div class="sub">Calories burned</div><div class="big">' + fmt(perMin * mins) + ' kcal</div>' +
        '<p class="sub">' + sel.options[sel.selectedIndex].text + ' &middot; about ' + fmt(perMin * 60) + ' kcal per hour &middot; MET value ' + met + '</p>' +
        '<table><tr><th>Duration</th><th>Calories</th></tr>';
      [15, 30, 45, 60, 90].forEach(function (m) { html += "<tr><td>" + m + " min</td><td>" + fmt(perMin * m) + " kcal</td></tr>"; });
      show(html + "</table>");
    },

    idealweight: function () {
      var cm = heightCm(), male = val("sex") === "male";
      if (!ok(cm)) return fail("Please enter your height.");
      var x = Math.max(0, cm / 2.54 - 60);
      var f = [["Devine", 50, 2.3, 45.5, 2.3], ["Robinson", 52, 1.9, 49, 1.7], ["Miller", 56.2, 1.41, 53.1, 1.36], ["Hamwi", 48, 2.7, 45.5, 2.2]];
      var res = f.map(function (r) { return [r[0], male ? r[1] + r[2] * x : r[3] + r[4] * x]; });
      var avg = res.reduce(function (s, r) { return s + r[1]; }, 0) / res.length, m = cm / 100;
      var html = '<div class="sub">Ideal weight (average of 4 formulas)</div><div class="big">' + wt(avg) + '</div>' +
        '<p class="sub">Healthy BMI range for your height: ' + wt(18.5 * m * m) + ' to ' + wt(24.9 * m * m) + '</p>' +
        '<table><tr><th>Formula</th><th>Ideal weight</th></tr>';
      res.forEach(function (r) { html += "<tr><td>" + r[0] + "</td><td><strong>" + wt(r[1]) + "</strong></td></tr>"; });
      html += "</table>";
      if (cm < 152.4) html += '<p class="sub">These formulas were designed for people 5 ft (152 cm) or taller, so the BMI range is a better guide for you.</p>';
      show(html);
    },

    hrzones: function () {
      var age = num("age"), rhr = num("rhr");
      if (!ok(age)) return fail("Please enter your age.");
      var max = 208 - 0.7 * age, k = rhr > 0 && rhr < max - 20;
      var bpm = function (p) { return Math.round(k ? rhr + (max - rhr) * p / 100 : max * p / 100); };
      var z = [["1", "Very light", "Warm-up and recovery", 50, 60], ["2", "Light", "Endurance base", 60, 70], ["3", "Moderate", "Aerobic fitness", 70, 80],
               ["4", "Hard", "Threshold and speed", 80, 90], ["5", "Maximum", "Short all-out efforts", 90, 100]];
      var html = '<div class="sub">Estimated maximum heart rate</div><div class="big">' + Math.round(max) + ' bpm</div>' +
        '<p class="sub">Tanaka formula. The older 220 − age rule gives ' + Math.round(220 - age) + ' bpm. Zones use the ' +
        (k ? "Karvonen method with your resting heart rate of " + Math.round(rhr) + " bpm." : "percentage of max heart rate method. Add your resting heart rate for more personal zones.") + '</p>' +
        '<table><tr><th>Zone</th><th>Heart rate</th><th>Use it for</th></tr>';
      z.forEach(function (r) { html += "<tr><td><strong>Zone " + r[0] + "</strong> " + r[1] + "<br><span class=\"sub\">" + r[3] + " to " + r[4] + "%</span></td><td><strong>" + bpm(r[3]) + " to " + bpm(r[4]) + "</strong> bpm</td><td>" + r[2] + "</td></tr>"; });
      show(html + "</table>");
    },

    whr: function () {
      var male = val("sex") === "male", w = lenCm("waist"), h = lenCm("hip");
      if (!ok(w, h)) return fail("Please enter your waist and hip measurements.");
      var r = w / h, t = male ? [0.95, 1.0] : [0.80, 0.85];
      var cat = r <= t[0] ? "Low health risk" : r <= t[1] ? "Moderate health risk" : "High health risk";
      show('<div class="sub">Your waist-to-hip ratio</div><div class="big">' + fmt(r, 2) + '</div><p><strong>' + cat + '</strong></p>' +
        '<table><tr><th>Ratio (' + (male ? "men" : "women") + ')</th><th>Health risk</th></tr>' +
        '<tr><td>' + fmt(t[0], 2) + ' or below</td><td>Low</td></tr><tr><td>' + fmt(t[0] + 0.01, 2) + ' to ' + fmt(t[1], 2) + '</td><td>Moderate</td></tr>' +
        '<tr><td>Above ' + fmt(t[1], 2) + '</td><td>High</td></tr></table>');
    },

    lbm: function () {
      var male = val("sex") === "male", cm = heightCm(), kg = weightKg(), bf = num("bf");
      if (!ok(cm, kg)) return fail("Please enter your height and weight.");
      var boer = male ? 0.407 * kg + 0.267 * cm - 19.2 : 0.252 * kg + 0.473 * cm - 48.3;
      var james = male ? 1.1 * kg - 128 * Math.pow(kg / cm, 2) : 1.07 * kg - 148 * Math.pow(kg / cm, 2);
      var hume = male ? 0.3281 * kg + 0.33929 * cm - 29.5336 : 0.29569 * kg + 0.41813 * cm - 43.2933;
      var useBf = bf > 0 && bf < 70, main = useBf ? kg * (1 - bf / 100) : boer;
      var pct = function (v) { return fmt(v / kg * 100) + "%"; };
      var html = '<div class="sub">Estimated lean body mass</div><div class="big">' + wt(main) + '</div>' +
        '<p class="sub">' + (useBf ? "Based on your body fat of " + fmt(bf, 1) + "%." : "Boer formula, usually the most accurate without a body fat measurement.") +
        ' That is ' + pct(main) + ' of your body weight; fat mass is about ' + wt(kg - main) + '.</p>' +
        '<table><tr><th>Method</th><th>Lean body mass</th><th>% of weight</th></tr>';
      if (useBf) html += "<tr><td>From body fat %</td><td><strong>" + wt(main) + "</strong></td><td>" + pct(main) + "</td></tr>";
      [["Boer", boer], ["James", james], ["Hume", hume]].forEach(function (r) {
        html += "<tr><td>" + r[0] + "</td><td><strong>" + wt(r[1]) + "</strong></td><td>" + pct(r[1]) + "</td></tr>";
      });
      show(html + "</table>");
    },

    ffmi: function () {
      var male = val("sex") === "male", cm = heightCm(), kg = weightKg(), bf = num("bf");
      if (!ok(cm, kg, bf)) return fail("Please enter your height, weight and body fat percentage.");
      if (bf >= 70) return fail("Please check your body fat percentage.");
      var m = cm / 100, ffm = kg * (1 - bf / 100), ffmi = ffm / (m * m), adj = ffmi + 6.1 * (1.8 - m);
      var cats = male ? [[18, "Below average"], [20, "Average"], [22, "Above average"], [23, "Excellent"], [26, "Superior"], [99, "Exceptional: rare without performance-enhancing drugs"]]
                      : [[14, "Below average"], [16, "Average"], [17, "Above average"], [18, "Excellent"], [21, "Superior"], [99, "Exceptional"]];
      var cat = cats.filter(function (c) { return adj < c[0]; })[0][1];
      show('<div class="sub">Your FFMI</div><div class="big">' + fmt(ffmi, 1) + '</div>' +
        '<p><strong>' + cat + '</strong> &middot; height-adjusted FFMI ' + fmt(adj, 1) + '</p>' +
        '<p class="sub">Fat-free mass: ' + wt(ffm) + ' &middot; Fat mass: ' + wt(kg - ffm) + '</p>');
    },

    steps: function () {
      var steps = num("steps"), cm = heightCm(), own = lenCm("stride");
      if (!ok(steps)) return fail("Please enter your number of steps.");
      var stride = own > 0 ? own : (ok(cm) ? cm * (val("sex") === "male" ? 0.415 : 0.413) : NaN);
      if (!ok(stride)) return fail("Please enter your height or your stride length.");
      var dist = function (s) { var km = s * stride / 100000; return imp() ? fmt(km / 1.609344, 2) + " mi" : fmt(km, 2) + " km"; };
      var html = '<div class="sub">Distance</div><div class="big">' + dist(steps) + '</div>' +
        '<p class="sub">' + (imp() ? fmt(steps * stride / 100000, 2) + " km" : fmt(steps * stride / 160934.4, 2) + " miles") +
        ' &middot; stride ' + (imp() ? fmt(stride / 2.54, 1) + " in" : fmt(stride, 1) + " cm") + (own > 0 ? "" : " (estimated from height)") +
        ' &middot; about ' + fmt(160934.4 / stride) + ' steps per mile</p><table><tr><th>Steps</th><th>Distance</th></tr>';
      [5000, 7500, 10000, 15000, 20000].forEach(function (s) { html += "<tr><td>" + fmt(s) + "</td><td>" + dist(s) + "</td></tr>"; });
      show(html + "</table>");
    },

    plates: function () {
      var t = num("target"), bar = parseFloat(imp() ? val("bar_lb") : val("bar_kg"));
      var col = imp() ? 0 : parseFloat(val("collars")) || 0;
      if (!ok(t)) return fail("Please enter the target weight.");
      if (t < bar + col * 2) return fail("That is less than the bar" + (col ? " and collars" : "") + " (" + fmt(bar + col * 2, 1) + " " + U() + ").");
      var r = loadPlates(t - col * 2, bar), side = r.plates;
      var html = '<div class="sub">Load on each side</div><div class="big">' + (side.length ? summarize(side) : "Just the bar") + '</div>' +
        barPic(side) + '<p class="sub">Bar ' + fmt(bar, 1) + " " + U() + (col ? " + collars " + fmt(col * 2, 1) + " " + U() : "") +
        ' + plates ' + fmt(2 * r.perSide, 2) + " " + U() + ' = <strong>' + fmt(r.total + col * 2, 2) + " " + U() + '</strong></p>';
      if (r.rem > 0.001) html += '<p class="error">' + fmt(t, 2) + " " + U() + " can't be made exactly with standard plates. Closest below: " + fmt(r.total + col * 2, 2) + " " + U() + ".</p>";
      show(html);
    },

    warmup: function () {
      var w = num("work"), bar = parseFloat(imp() ? val("bar_lb") : val("bar_kg"));
      if (!ok(w)) return fail("Please enter your working weight.");
      if (w <= bar) return fail("Your working weight is the empty bar, so no warm-up sets are needed with weight. Do a set or two of 10 with the bar.");
      var scheme = { standard: [[40, 5], [60, 3], [80, 2], [90, 1]], short: [[50, 5], [75, 3]], heavy: [[40, 5], [55, 3], [70, 2], [80, 1], [87, 1], [93, 1]] }[val("wu_style")];
      var inc = imp() ? 5 : 2.5, sets = [["Empty bar", bar, 10]], last = bar;
      scheme.forEach(function (s) {
        if (val("wu_style") === "standard" && s[0] === 90 && w < (imp() ? 225 : 100)) return;
        var x = Math.round(w * s[0] / 100 / inc) * inc;
        if (x > last && x < w) { sets.push([s[0] + "%", x, s[1]]); last = x; }
      });
      var html = '<div class="sub">Warm-up for ' + fmt(w, 1) + " " + U() + '</div><div class="big">' + sets.length + ' warm-up sets</div>' +
        '<table><tr><th>Set</th><th>Weight × reps</th><th>Plates per side</th></tr>';
      sets.forEach(function (s, i) {
        var p = loadPlates(s[1], bar).plates;
        html += "<tr><td>" + (i + 1) + ". " + s[0] + "</td><td><strong>" + fmt(s[1], 1) + " " + U() + " × " + s[2] + "</strong></td><td>" + (p.length ? summarize(p) : "none") + "</td></tr>";
      });
      var pw = loadPlates(w, bar).plates;
      html += '<tr><td>Work</td><td><strong>' + fmt(w, 1) + " " + U() + '</strong></td><td>' + (pw.length ? summarize(pw) : "none") + "</td></tr></table>";
      show(html);
    },

    standards: function () {
      var male = val("sex") === "male", bw = weightKg(), load = loadKg("std_load"), reps = parseInt(val("std_reps"), 10);
      if (!ok(bw, load)) return fail("Please enter your bodyweight and the weight you lifted.");
      var orm = reps === 1 ? load : (load * (1 + reps / 30) + load * 36 / (37 - reps)) / 2;
      var lift = val("std_lift"), names = { squat: "squat", bench: "bench press", deadlift: "deadlift", ohp: "overhead press" };
      var T = male ? { squat: [0.75, 1.25, 1.5, 2.25, 2.75], bench: [0.5, 0.75, 1.0, 1.5, 2.0], deadlift: [1.0, 1.5, 2.0, 2.5, 3.0], ohp: [0.4, 0.55, 0.8, 1.05, 1.35] }
                   : { squat: [0.5, 0.75, 1.25, 1.5, 2.0], bench: [0.25, 0.5, 0.75, 1.0, 1.5], deadlift: [0.5, 1.0, 1.25, 1.75, 2.5], ohp: [0.2, 0.35, 0.5, 0.75, 1.0] };
      var levels = ["Beginner", "Novice", "Intermediate", "Advanced", "Elite"], th = T[lift], ratio = orm / bw, lvl = -1;
      th.forEach(function (x, i) { if (ratio >= x) lvl = i; });
      var html = '<div class="sub">Your ' + names[lift] + (reps > 1 ? " (estimated 1RM " + wt(orm, 1) + ")" : "") + '</div><div class="big">' +
        (lvl < 0 ? "Below beginner" : levels[lvl]) + '</div><p class="sub">' + fmt(ratio, 2) + ' × bodyweight</p>';
      if (lvl < 4) html += '<p>Next level, <strong>' + levels[lvl + 1] + '</strong>: ' + wt(th[lvl + 1] * bw, 1) + ' (' + wt(Math.max(0, th[lvl + 1] * bw - orm), 1) + ' to go).</p>';
      html += '<table><tr><th>Level</th><th>× bodyweight</th><th>1RM at your weight</th></tr>';
      th.forEach(function (x, i) {
        var b = i === lvl ? ["<strong>", " ◀ you</strong>"] : ["", ""];
        html += "<tr><td>" + b[0] + levels[i] + b[1] + "</td><td>" + x + "×</td><td>" + wt(x * bw, 1) + "</td></tr>";
      });
      show(html + '</table><p class="sub">Approximate standards. Compare with your own progress first.</p>');
    },

    dots: function () {
      var male = val("sex") === "male", bw = weightKg();
      var total = (loadKg("pl_squat") || 0) + (loadKg("pl_bench") || 0) + (loadKg("pl_dead") || 0);
      if (!ok(bw, total)) return fail("Please enter your bodyweight and at least one lift.");
      var b = Math.min(Math.max(bw, 40), male ? 210 : 150);
      var d = male ? [-307.75076, 24.0900756, -0.1918759221, 0.0007391293, -0.000001093] : [-57.96288, 13.6175032, -0.1126655495, 0.0005158568, -0.0000010706];
      var dots = total * 500 / (d[0] + d[1] * b + d[2] * b * b + d[3] * Math.pow(b, 3) + d[4] * Math.pow(b, 4));
      var w = male ? [-216.0475144, 16.2606339, -0.002388645, -0.00113732, 7.01863e-6, -1.291e-8] : [594.31747775582, -27.23842536447, 0.82112226871, -0.00930733913, 4.731582e-5, -9.054e-8];
      var wb = Math.min(Math.max(bw, 40), male ? 201.9 : 154.53), den = 0;
      w.forEach(function (c, i) { den += c * Math.pow(wb, i); });
      var wilks = total * 500 / den;
      var g = male ? [1199.72839, 1025.18162, 0.00921] : [610.32796, 1045.59282, 0.03048];
      var gl = total * 100 / (g[0] - g[1] * Math.exp(-g[2] * bw));
      show('<div class="sub">DOTS score</div><div class="big">' + fmt(dots, 1) + '</div>' +
        '<p class="sub">Total ' + wt(total, 1) + ' at ' + wt(bw, 1) + ' bodyweight</p>' +
        '<table><tr><th>Formula</th><th>Score</th></tr><tr><td>DOTS</td><td><strong>' + fmt(dots, 1) + '</strong></td></tr>' +
        '<tr><td>Wilks (original)</td><td><strong>' + fmt(wilks, 1) + '</strong></td></tr>' +
        '<tr><td>IPF GL points (classic)</td><td><strong>' + fmt(gl, 1) + '</strong></td></tr></table>');
    },

    rpe: function () {
      var load = num("rpe_load"), reps = +val("rpe_reps"), rpe = +val("rpe_val"), tr = +val("rpe_treps"), trpe = +val("rpe_tval");
      if (!ok(load)) return fail("Please enter the weight of your set.");
      var e1rm = load / rpePct(reps, rpe), inc = imp() ? 5 : 2.5;
      var target = Math.round(e1rm * rpePct(tr, trpe) / inc) * inc;
      var html = '<div class="sub">Estimated one rep max</div><div class="big">' + fmt(e1rm, 1) + " " + U() + '</div>' +
        '<p class="sub">' + fmt(load, 1) + " " + U() + " × " + reps + " at RPE " + rpe + " is about " + fmt(rpePct(reps, rpe) * 100, 1) + '% of your max.</p>' +
        '<p>Next set: <strong>' + tr + " reps at RPE " + trpe + " → " + fmt(target, 1) + " " + U() + '</strong></p>' +
        '<table><tr><th>Reps</th><th>RPE 7</th><th>RPE 8</th><th>RPE 9</th><th>RPE 10</th></tr>';
      [1, 2, 3, 4, 5, 6, 8, 10].forEach(function (r) {
        html += "<tr><td>" + r + "</td>" + [7, 8, 9, 10].map(function (x) { return "<td>" + fmt(Math.round(e1rm * rpePct(r, x) / inc) * inc, 1) + "</td>"; }).join("") + "</tr>";
      });
      show(html + '</table><p class="sub">Weights in ' + U() + ', rounded to loadable weights, based on your estimated max.</p>');
    }
  };

  // ---------- lifting helpers ----------
  function U() { return imp() ? "lb" : "kg"; }
  function loadKg(id) { var v = num(id); return imp() ? v * 0.45359237 : v; }
  var PLATES = {
    kg: [[25, "#d62728", 120, 22], [20, "#1f5fbf", 120, 20], [15, "#e8c21a", 110, 16], [10, "#2e9e44", 100, 13], [5, "#f4f4f4", 72, 10], [2.5, "#222", 58, 8], [1.25, "#b5b5b5", 48, 6]],
    lb: [[45, "#3a3f47", 120, 22], [35, "#4a505a", 108, 18], [25, "#5a616c", 94, 14], [10, "#6b737f", 72, 10], [5, "#7c8592", 58, 8], [2.5, "#8e97a4", 48, 6]]
  };
  function loadPlates(total, bar) {
    var left = (total - bar) / 2, perSide = left, out = [];
    PLATES[U()].forEach(function (p) { while (left >= p[0] - 1e-9) { out.push(p); left -= p[0]; } });
    var used = perSide - left;
    return { plates: out, rem: left, perSide: used, total: bar + used * 2 };
  }
  function summarize(ps) {
    var c = {}, order = [];
    ps.forEach(function (p) { if (!c[p[0]]) { c[p[0]] = 0; order.push(p[0]); } c[p[0]]++; });
    return order.map(function (w) { return (c[w] > 1 ? c[w] + " × " : "") + w; }).join(" + ") + " " + U();
  }
  function barPic(ps) {
    var h = '<div style="display:flex;align-items:center;margin:16px 0 8px;overflow-x:auto" aria-hidden="true">' +
      '<div style="width:56px;height:12px;background:#9aa3ad;border-radius:2px"></div><div style="width:10px;height:34px;background:#7c858f;border-radius:2px"></div>';
    ps.forEach(function (p) {
      var dark = p[1] !== "#f4f4f4" && p[1] !== "#e8c21a" && p[1] !== "#b5b5b5";
      h += '<div title="' + p[0] + " " + U() + '" style="flex:none;width:' + p[3] + 'px;height:' + p[2] + 'px;background:' + p[1] +
        ';border:1px solid rgba(0,0,0,.35);border-radius:3px;margin-right:2px;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;font-size:11px;font-weight:700;color:' +
        (dark ? "#fff" : "#222") + '">' + (p[3] >= 10 ? p[0] : "") + "</div>";
    });
    return h + '<div style="flex:1;min-width:30px;height:12px;background:#9aa3ad;border-radius:0 3px 3px 0"></div></div>';
  }
  // RPE chart (Tuchscherer). Index = reps + (10 - RPE), in half steps from 1; beyond 11 is extrapolated.
  var RPE_PCT = [100, 97.8, 95.5, 93.9, 92.2, 90.7, 89.2, 87.8, 86.3, 85.0, 83.7, 82.4, 81.1, 79.9, 78.6, 77.4, 76.2, 75.1, 73.9, 72.3, 70.7, 69.4, 68.0, 66.7, 65.3, 64.0, 62.6, 61.3, 59.9];
  function rpePct(reps, rpe) { var i = Math.round((reps + 10 - rpe - 1) * 2); return RPE_PCT[Math.min(Math.max(i, 0), RPE_PCT.length - 1)] / 100; }

  // ---------- wire up the form on this page ----------
  var lastRun = null;
  var form = document.querySelector("form[data-calc]");
  if (form && calcs[form.dataset.calc]) {
    var run = function () { try { calcs[form.dataset.calc](); } catch (e) { fail("Something went wrong. Please check your inputs."); } };
    form.addEventListener("submit", function (e) { e.preventDefault(); run(); lastRun = run; $("result").scrollIntoView({ behavior: "smooth", block: "nearest" }); });
    form.addEventListener("change", function () { if (lastRun) run(); });
    // female-only fields
    var sexSel = $("sex"), toggleSex = function () {
      document.querySelectorAll(".female-only").forEach(function (el) { el.hidden = sexSel.value !== "female"; });
    };
    if (sexSel) { sexSel.addEventListener("change", toggleSex); toggleSex(); }
    // preset chips (e.g. race distances)
    document.querySelectorAll(".chips button").forEach(function (b) {
      b.addEventListener("click", function () {
        $(b.dataset.target).value = b.dataset.value;
        if (b.dataset.unit) $(b.dataset.unitTarget).value = b.dataset.unit;
      });
    });
  }
  var y = $("year"); if (y) y.textContent = new Date().getFullYear();
})();
