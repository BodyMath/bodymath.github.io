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
    }
  };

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
