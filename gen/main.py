"""Computes statistics in Python with exact fractions and 60 digits.

A line is `sample` with its numbers, or the name of a function with its numbers
and the result. Samples are followed by what is known about them.
"""

import os
import random
from decimal import Decimal as D, getcontext
from fractions import Fraction as F

getcontext().prec = 60
random.seed(6)
HERE = os.path.dirname(os.path.abspath(__file__))
PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def dec(value):
    return D(value.numerator) / D(value.denominator)


def moments(values):
    values = [F(value) for value in values]
    count = len(values)
    mean = sum(values) / count
    return mean, *(sum((value - mean) ** power for value in values) / count for power in (2, 3, 4))


def gamma(double):
    """Returns the gamma function of half a whole number."""
    if double == 1:
        return PI.sqrt()
    return D(1) if double == 2 else gamma(double - 2) * (double - 2) / 2


def gamma_below(double, value):
    shape, value = D(double) / 2, D(value)
    term = total = 1 / shape
    while term > D(10) ** -58 * total:
        shape += 1
        term = term * value / shape
        total += term
    return total * (value.ln() * D(double) / 2 - value).exp() / gamma(double)


def beta_below(first, second, value):
    """Sums the series, for halves of whole numbers."""
    value = D(value)
    if value > D("0.5"):
        return 1 - beta_below(second, first, 1 - value)
    a, b = D(first) / 2, D(second) / 2
    term, total, n = D(1), D(0), 0
    while n < 5 or abs(term) > D(10) ** -58:
        total += term / (a + n)
        n += 1
        term = term * (n - b) / n * value
    return total * (a * value.ln()).exp() * gamma(first + second) / gamma(first) / gamma(second)


def student_below(value, degrees):
    x = D(degrees) / (D(degrees) + D(value) ** 2)
    tail = beta_below(degrees, 1, x) / 2
    return 1 - tail if value > 0 else tail


with open(os.path.join(HERE, "..", "testdata", "cases.txt"), "w", encoding="ascii") as out:

    def put(name, *numbers):
        out.write(" ".join([name, *(repr(float(number)) for number in numbers)]) + " \n ")

    for at in range(60):
        far = random.choice([0, 0, 1e6])
        size = random.randint(3, 40)
        one = [round(random.gauss(far, 3), random.randint(0, 6)) for _ in range(size)]
        two = [round(value * 0.5 + random.gauss(0, 2), 4) for value in one]
        put("sample", *one)
        put("other", *two)
        mean, second, third, fourth = moments(one)
        put("mean", mean)
        put("variance", second * size / (size - 1))
        put("skewness", dec(third) / dec(second) ** D("1.5"))
        put("kurtosis", fourth / second**2 - 3)
        order = sorted(map(F, one))
        for part in (F(1, 2), F(1, 4), F(7, 8), F(0), F(1)):
            place = part * (size - 1)
            low = int(place)
            high = min(low + 1, size - 1)
            put("quantile", part, order[low] + (order[high] - order[low]) * (place - low))
        mean2, square2, *_ = moments(two)
        cross = sum((F(a) - mean) * (F(b) - mean2) for a, b in zip(one, two))
        put("covariance", cross / (size - 1))
        put("correlation", dec(cross / size) / dec(second * square2).sqrt())
        put("line", cross / size / second, mean2 - cross / size / second * mean)
        left, right = second / (size - 1), square2 / (size - 1)
        put("same", dec(mean - mean2) / dec(left + right).sqrt(), (left + right) ** 2 * (size - 1) / (left**2 + right**2))
    for _ in range(150):
        degrees = random.choice([1, 2, 3, 5, 10, 31, 100])
        value = round(random.uniform(-6, 6), 3)
        put("student", value, degrees, student_below(value, degrees))
        value = round(random.uniform(0.01, 3) * degrees, 3)
        put("chi", value, degrees, gamma_below(degrees, D(value) / 2))
        low = random.choice([1, 2, 4, 9, 40])
        value = round(random.uniform(0.01, 5), 3)
        x = D(degrees) * D(value)
        put("fisher", value, degrees, low, beta_below(degrees, low, x / (x + low)))
        value = round(random.uniform(-8, 5), 3)
        tail = (1 - gamma_below(1, D(value) ** 2 / 2)) / 2 if value else D("0.5")
        put("normal", value, 1 - tail if value > 0 else tail)
        tries, chance = random.randint(1, 60), F(random.randint(1, 99), 100)
        count = random.randint(0, tries)
        total, term = F(0), (1 - F(float(chance))) ** tries
        for k in range(count + 1):
            total += term
            term = term * (tries - k) / (k + 1) * F(float(chance)) / (1 - F(float(chance)))
        put("binomial", count, tries, chance, total)
        mean = round(random.uniform(0.1, 30), 2)
        term = total = D(1)
        for k in range(1, count + 1):
            term = term * D(mean) / k
            total += term
        put("poisson", count, mean, total * (-D(mean)).exp())
