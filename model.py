def calculate_unit_costs(E, s, D, V, r=10.49, calibrated=True):
    if calibrated:
        if s == 0.45:
            Cout, Cin = 35.72, 374.80
        elif s == 0.55:
            Cout, Cin = 43.65, 458.09
        elif s == 0.65:
            Cout, Cin = 51.59, 541.38
        else:
            Cout = 43.65 * (s / 0.55)
            Cin = Cout * r
    else:
        Cout = (s * E) / (r * D + V)
        Cin = r * Cout
    return Cout, Cin


def disease_cost(total_op, total_bed, Cout, Cin):
    return (total_op * Cout) + (total_bed * Cin)


def projection(cost, years=5, growth_rate=0.03):
    values = []
    current = cost
    for _ in range(years):
        current *= (1 + growth_rate)
        values.append(round(current, 2))
    return values


def policy_adjusted_projection(cost, years=5, growth_rate=0.03, investment_effect=0.05):
    values = []
    current = cost
    for _ in range(years):
        current *= (1 + growth_rate)       # natural increase
        current *= (1 - investment_effect) # efficiency/prevention effect
        values.append(round(current, 2))
    return values