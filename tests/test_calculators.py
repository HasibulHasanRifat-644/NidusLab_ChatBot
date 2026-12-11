"""Calculator tests. Expected values are the book's own worked examples and exercises.

Run: python -m pytest tests -q
"""
import math

import pytest

from app import calculators as calc


def test_house_price_70m2_5yrs():            # 3.2 worked example model, Exercise 3.1 (PDF p.16, p.19)
    r = calc.linear_prediction(40, [{"name": "area", "weight": 2.1, "value": 70},
                                    {"name": "age", "weight": -1.5, "value": 5}], unit="thousand dollars")
    assert math.isclose(r["value"], 179.5)
    assert "179.5 thousand dollars" in r["working"]


def test_house_price_120m2_10yrs():
    r = calc.linear_prediction(40, [{"weight": 2.1, "value": 120}, {"weight": -1.5, "value": 10}])
    assert math.isclose(r["value"], 277.0)


def test_bayes_medical_test_1_percent():     # 2.2 worked example (PDF p.11): about 16%
    r = calc.bayes_posterior(0.01, 0.95, 0.05)
    assert math.isclose(r["value"], 95 / 590)


def test_bayes_medical_test_10_percent():    # Exercise 2.1 (PDF p.14)
    r = calc.bayes_posterior(0.10, 0.95, 0.05)
    assert math.isclose(r["value"], 0.095 / 0.14)


def test_sigmoid_zero_is_half():             # eq. 4.1.1 (PDF p.20)
    assert calc.sigmoid(0)["value"] == 0.5


def test_softmax_book_example():             # 4.3 (PDF p.22): about 66%, 24%, 10%
    p = calc.softmax([2.0, 1.0, 0.1])["value"]
    assert [round(x, 2) for x in p] == [0.66, 0.24, 0.10]
    assert math.isclose(sum(p), 1.0)


def test_odds_multiplier_credit_example():   # 4.2 (PDF p.21): e^0.4 about 1.5, e^-0.7 about 0.5
    assert round(calc.odds_multiplier(0.4)["value"], 2) == 1.49
    assert round(calc.odds_multiplier(-0.7)["value"], 2) == 0.50
    assert round(calc.odds_multiplier(0.4, 3)["value"], 2) == 3.32


def test_fraud_metrics():                    # 5.3 (PDF p.26): 99.4% accuracy, F1 about 0.73
    m = calc.classification_metrics(tp=80, fp=40, fn=20, tn=9860)["value"]
    assert math.isclose(m["accuracy"], 0.994)
    assert math.isclose(m["precision"], 80 / 120)
    assert math.isclose(m["recall"], 0.8)
    assert round(m["f1"], 3) == 0.727


def test_fraud_exercise_5_1():               # Exercise 5.1 (PDF p.28)
    m = calc.classification_metrics(tp=95, fp=205, fn=5)["value"]
    assert math.isclose(m["precision"], 95 / 300)
    assert math.isclose(m["recall"], 0.95)


def test_bad_inputs_raise_clear_errors():
    with pytest.raises(calc.CalculationError):
        calc.run("linear_prediction", {"intercept": "abc", "terms": [{"weight": 1, "value": 1}]})
    with pytest.raises(calc.CalculationError):
        calc.run("bayes_posterior", {"prior": 5, "sensitivity": 0.9, "false_positive_rate": 0.1})
    with pytest.raises(calc.CalculationError):
        calc.run("no_such_tool", {})
    with pytest.raises(calc.CalculationError):
        calc.run("sigmoid", {"x": 1})
