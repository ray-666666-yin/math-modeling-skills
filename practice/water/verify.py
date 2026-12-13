"""Recalculate the three B02 water balances. Requires only the standard library."""

from decimal import Decimal, ROUND_HALF_UP


POPULATION = 100_000
DAYS = 365
KG_PER_LITRE = Decimal("1")
KG_PER_TONNE = 1_000
USEFUL_TONNES_PER_YEAR = Decimal("537000") / 3

# Inputs and reference losses/masses from Table 4. Shares are our derived checks.
# Name, L/person/day, recovery fraction, loss in L/person/day, t/year, share in %.
CASES = (
    ("low", 25, "0.99", "0.25", 9_125, "5.10"),
    ("base", 100, "0.97", "3.00", 109_500, "61.17"),
    ("high", 200, "0.95", "10.00", 365_000, "203.91"),
)


def water_balance(daily_litres, recovery):
    if daily_litres < 0 or not 0 <= recovery <= 1:
        raise ValueError("Expected nonnegative circulation and recovery in [0, 1].")
    loss = daily_litres * (1 - recovery)
    tonnes = POPULATION * DAYS * loss * KG_PER_LITRE / KG_PER_TONNE
    return loss, tonnes, 100 * tonnes / USEFUL_TONNES_PER_YEAR


def display(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def main():
    print("B02     loss_L/person/day  tonnes/year  useful_capacity_share")
    for label, daily, recovery, net, tonnes, share in CASES:
        loss, mass, pct = water_balance(daily, Decimal(recovery))
        if loss != Decimal(net) or mass != tonnes or display(pct) != Decimal(share):
            raise ValueError(f"{label}: check recovery, units and capacity denominator")
        print(f"{label:6} {loss:18.2f} {mass:12.0f} {display(pct):21.2f}%")

    # With full recovery we need no replacement water. Check the opposite limit too.
    if water_balance(100, Decimal("1"))[1] != 0:
        raise ValueError("Full recovery must give zero annual make-up mass.")
    if water_balance(100, Decimal("0"))[1] != 3_650_000:
        raise ValueError("Check litres-to-tonnes conversion at zero recovery.")

    # A separate teaching example: an overloaded system can display as 100.00%.
    _, mass, pct = water_balance(100, Decimal("0.950958"))
    if mass <= USEFUL_TONNES_PER_YEAR or display(pct) != Decimal("100.00"):
        raise ValueError("The rounding counterexample no longer straddles the limit.")
    print(f"Extra case: {mass:.2f} t/year, displayed {display(pct):.2f}%, OVER capacity")
    print("PASS: B02 scenario arithmetic, units, limits and rounding.")


if __name__ == "__main__":
    main()
