"""Check a one-stock ODE with piecewise-constant synthetic inputs."""

from math import exp, expm1, isclose


def exact_step(stock, rate, tau, dt=1.0):
    return stock + (tau * rate - stock) * (-expm1(-dt / tau))


def rk4_year(stock, rate, tau, steps):
    """Split each year separately so no RK stage crosses an input change."""
    h = 1.0 / steps

    def rhs(value):
        return rate - value / tau

    for _ in range(steps):
        k1 = rhs(stock)
        k2 = rhs(stock + h * k1 / 2)
        k3 = rhs(stock + h * k2 / 2)
        k4 = rhs(stock + h * k3)
        stock += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return stock


def trajectory(rates, tau, steps=None):
    stocks = [0.0]
    for rate in rates:
        if steps is None:
            value = exact_step(stocks[-1], rate, tau)
        else:
            value = rk4_year(stocks[-1], rate, tau, steps)
        stocks.append(value)
    return stocks


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    tau, limit = 4.0, 30.0
    for step in (exact_step, lambda b, q, t: rk4_year(b, q, t, 8)):
        check(isclose(step(30, 0, tau), 30 * exp(-1 / tau), abs_tol=1e-7),
              "zero-input decay failed")
        check(isclose(step(limit, limit / tau, tau), limit, abs_tol=1e-12),
              "equilibrium failed")
    check(isclose(exact_step(100000, 100000 / 4.5, 4.5), 100000),
          "B05 equilibrium failed")
    print("B05 equilibrium rate: %.2f t/year" % (100000 / 4.5))
    print("case          peak_t  year   end_t     err_h=1/4  err_h=1/8  verdict")
    for case, rates, peak_year, expected_breach in (
        ("front-loaded", [20, 20, 0, 0], 2, True),
        ("uniform", [10, 10, 10, 10], 4, False),
    ):
        check(sum(rates) == 40, "unequal four-year inputs")
        ref = trajectory(rates, tau)
        peak = max(ref)
        check(ref.index(peak) == peak_year, f"{case}: peak year changed")
        check((peak > limit) == expected_breach and ref[-1] < limit,
              f"{case}: peak or terminal constraint changed")
        errors = []
        for steps in (4, 8):
            trial = trajectory(rates, tau, steps)
            errors.append(max(abs(a - b) for a, b in zip(ref, trial)))
        coarse, fine = errors
        check(0 < fine < 1e-6 and 12 < coarse / fine < 20,
              f"{case}: RK4 accuracy or step-halving check failed")
        verdict = "OVER" if peak > limit else "WITHIN"
        print(f"{case:12} {peak:7.4f} {peak_year:5} {ref[-1]:8.4f}"
              f"  {coarse:9.2e}  {fine:9.2e}  {verdict}")
    print("PASS: both scenarios matched their expected outcomes.")


if __name__ == "__main__":
    main()
