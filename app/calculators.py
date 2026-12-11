"""Arithmetic done in Python, never by the LLM.

Every calculator implements a model or formula that appears in the book. The LLM only
chooses a calculator and fills in its inputs (taken from the question and the retrieved
book text); Python computes and writes out the working so every step can be checked.

Each function returns {"value": ..., "working": "..."}.
"""
import math


class CalculationError(ValueError):
    """Inputs missing or invalid for the chosen calculator."""


def _num(x, name):
    try:
        v = float(x)
    except (TypeError, ValueError):
        raise CalculationError(f"'{name}' must be a number, got {x!r}")
    if math.isnan(v) or math.isinf(v):
        raise CalculationError(f"'{name}' must be a finite number")
    return v


def _fmt(v):
    return f"{v:,.4f}".rstrip("0").rstrip(".")


def linear_prediction(intercept, terms, unit=""):
    """Linear model (eq. 3.1.1 and the house-price model, 3.2):
    prediction = intercept + sum(weight x value).
    terms: [{"name": "area", "weight": 2.1, "value": 70}, ...]"""
    b = _num(intercept, "intercept")
    if not terms:
        raise CalculationError("'terms' must list at least one weight and value")
    total, parts = b, [_fmt(b)]
    for t in terms:
        w, x = _num(t.get("weight"), "weight"), _num(t.get("value"), "value")
        total += w * x
        sign = "-" if w < 0 else "+"
        parts.append(f"{sign} {_fmt(abs(w))} × {_fmt(x)}" + (f" ({t['name']})" if t.get("name") else ""))
    unit_txt = f" {unit}" if unit else ""
    return {"value": total, "working": f"{' '.join(parts)} = {_fmt(total)}{unit_txt}"}


def bayes_posterior(prior, sensitivity, false_positive_rate):
    """Bayes' theorem (eq. 2.2.1) for a test result:
    P(condition | positive) = sens x prior / (sens x prior + FPR x (1 - prior)). Inputs as fractions."""
    p, s, f = (_num(prior, "prior"), _num(sensitivity, "sensitivity"),
               _num(false_positive_rate, "false_positive_rate"))
    for v, n in [(p, "prior"), (s, "sensitivity"), (f, "false_positive_rate")]:
        if not 0 <= v <= 1:
            raise CalculationError(f"'{n}' must be a fraction between 0 and 1, got {v}")
    tp, fp = s * p, f * (1 - p)
    if tp + fp == 0:
        raise CalculationError("no positive results possible with these inputs")
    post = tp / (tp + fp)
    return {"value": post,
            "working": (f"true positives = {_fmt(s)} × {_fmt(p)} = {_fmt(tp)}; "
                        f"false positives = {_fmt(f)} × {_fmt(1 - p)} = {_fmt(fp)}; "
                        f"P = {_fmt(tp)} / ({_fmt(tp)} + {_fmt(fp)}) = {_fmt(post)} ≈ {post:.1%}")}


def sigmoid(z):
    """Sigmoid (eq. 4.1.1): 1 / (1 + e^(-z))."""
    z = _num(z, "z")
    v = 1 / (1 + math.exp(-z))
    return {"value": v, "working": f"1 / (1 + e^(-{_fmt(z)})) = {_fmt(v)}"}


def softmax(scores):
    """Softmax (4.3): e^score / sum of e^scores."""
    if not scores:
        raise CalculationError("'scores' must list at least one number")
    s = [_num(x, "score") for x in scores]
    m = max(s)
    exps = [math.exp(x - m) for x in s]
    tot = sum(exps)
    probs = [e / tot for e in exps]
    return {"value": probs,
            "working": "softmax(" + ", ".join(_fmt(x) for x in s) + ") = "
                       + ", ".join(f"{p:.1%}" for p in probs)}


def odds_multiplier(weight, change=1):
    """Logistic-regression odds (4.2): a change in a feature multiplies the odds by e^(weight x change)."""
    w, c = _num(weight, "weight"), _num(change, "change")
    v = math.exp(w * c)
    return {"value": v, "working": f"e^({_fmt(w)} × {_fmt(c)}) = e^{_fmt(w * c)} = {_fmt(v)}"}


def classification_metrics(tp, fp, fn, tn=None):
    """Table 5.3.2: accuracy, precision, recall, specificity, F1 from confusion-matrix counts."""
    tp, fp, fn = _num(tp, "tp"), _num(fp, "fp"), _num(fn, "fn")
    if min(tp, fp, fn) < 0:
        raise CalculationError("counts cannot be negative")
    out, lines = {}, []
    if tp + fp:
        out["precision"] = tp / (tp + fp)
        lines.append(f"precision = {_fmt(tp)} / ({_fmt(tp)} + {_fmt(fp)}) = {out['precision']:.1%}")
    if tp + fn:
        out["recall"] = tp / (tp + fn)
        lines.append(f"recall = {_fmt(tp)} / ({_fmt(tp)} + {_fmt(fn)}) = {out['recall']:.1%}")
    if "precision" in out and "recall" in out and out["precision"] + out["recall"]:
        p, r = out["precision"], out["recall"]
        out["f1"] = 2 * p * r / (p + r)
        lines.append(f"F1 = 2 × {p:.4f} × {r:.4f} / ({p:.4f} + {r:.4f}) = {out['f1']:.1%}")
    if tn is not None:
        tn = _num(tn, "tn")
        total = tp + fp + fn + tn
        out["accuracy"] = (tp + tn) / total
        lines.append(f"accuracy = ({_fmt(tp)} + {_fmt(tn)}) / {_fmt(total)} = {out['accuracy']:.1%}")
        if tn + fp:
            out["specificity"] = tn / (tn + fp)
            lines.append(f"specificity = {_fmt(tn)} / ({_fmt(tn)} + {_fmt(fp)}) = {out['specificity']:.1%}")
    if not out:
        raise CalculationError("not enough counts to compute any metric")
    return {"value": out, "working": "; ".join(lines)}


CALCULATORS = {
    "linear_prediction": linear_prediction,
    "bayes_posterior": bayes_posterior,
    "sigmoid": sigmoid,
    "softmax": softmax,
    "odds_multiplier": odds_multiplier,
    "classification_metrics": classification_metrics,
}

# Shown to the LLM so it knows which tools exist and what inputs they take.
CALCULATOR_GUIDE = """\
linear_prediction(intercept, terms, unit)   terms = [{"name": str, "weight": num, "value": num}]; unit e.g. "thousand dollars"
bayes_posterior(prior, sensitivity, false_positive_rate)   all as fractions (e.g. 10% -> 0.10): prior = base rate of condition, sensitivity = detection rate on true cases, false_positive_rate = false-alarm rate on negative cases
sigmoid(z)
softmax(scores)   scores = [num, ...]
odds_multiplier(weight, change)   change = how many units the feature increases (default 1)
classification_metrics(tp, fp, fn, tn)   tn optional; gives precision, recall, F1 (+ accuracy, specificity if tn given)"""

def run(name, args):
    if name not in CALCULATORS:
        raise CalculationError(f"unknown calculator '{name}'")
    if not isinstance(args, dict):
        raise CalculationError("calculator arguments must be an object")
    try:
        return CALCULATORS[name](**args)
    except TypeError as exc:                    # wrong or missing argument names
        raise CalculationError(f"bad arguments for {name}: {exc}")
