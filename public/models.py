"""Models for A field guide to the universe. Run with Python 3. No dependencies.

SI units unless specified. The trip is a flat-spacetime thought experiment.
The redshift calculation separately assumes a homogeneous flat FLRW model.
"""
from math import acosh, asinh, cosh, exp, isclose, sinh, sqrt

C = 299_792_458.0
YEAR = 365.25 * 86400
G0 = 9.80665


def flight(distance_ly, fraction, mass=1.0, acceleration=G0):
    """Sample a trip at a fraction of total onboard time, starting at rest."""
    if distance_ly <= 0 or not 0 <= fraction <= 1 or mass <= 0 or acceleration <= 0:
        raise ValueError("Check distance, time fraction, mass, and acceleration")
    r = C / (acceleration * YEAR)
    peak = 2 * asinh(sqrt(distance_ly / (4 * r)))
    eta = 2 * peak * min(fraction, 1 - fraction)
    gamma = cosh(eta)
    excess = 2 * sinh(eta / 2) ** 2
    t_half = r * sinh(peak)
    t = r * sinh(eta)
    x = r * excess
    if fraction > 0.5:
        t = 2 * t_half - t
        x = distance_ly - x
    # Retain c minus v separately even if v rounds to c in floating point.
    gap = 2 * C * exp(-2 * eta) / (1 + exp(-2 * eta))
    return dict(earth_years=t, onboard_years=2*r*peak*fraction, distance_ly=x,
                gap_m_s=gap, gamma=gamma, mass_kg=mass, kinetic_J=mass*C**2*excess,
                energy_J=mass*C**2*gamma, momentum_kg_m_s=mass*C*sinh(eta))


def age_gyr(z, steps=20000):
    """Illustrative Planck-like parameters, constant effective radiation.
    Integrate dt = da/(a H) by composite Simpson quadrature.
    Not a fit to the data. Neutrino mass transitions are neglected.
    """
    if z < 0 or steps <= 0 or steps % 2:
        raise ValueError("Use z >= 0 and a positive even number of intervals")
    matter, radiation = 0.315, 9.2e-5
    vacuum = 1 - matter - radiation
    h0 = 67.4 * 1000 / 3.085677581491367e22
    step = 1 / (1 + z) / steps

    def integrand(a):
        return a / sqrt(radiation + matter*a + vacuum*a**4)

    total = integrand(0) + integrand(steps*step)
    total += sum((4 if j % 2 else 2)*integrand(j*step) for j in range(1, steps))
    return total * step / (3*h0*YEAR*1e9)


def reply_years(u, v, separation_ly=1):
    """Hypothetical signals at u times c in each emitter frame, v in c units."""
    if not (u > 1 and 0 < v < 1 and separation_ly > 0):
        raise ValueError("Assume u > 1, 0 < v < 1 and positive separation")
    received = separation_ly / (u - v)
    return received + u*received*(1-u*v)/(u-v)


if __name__ == "__main__":
    for d in (4.24, 1e6, 1e9):
        mid, end = flight(d, 0.5), flight(d, 1)
        assert isclose(mid["distance_ly"], d/2)
        assert end["kinetic_J"] == 0 and mid["gap_m_s"] > 0
        # Independent check using the inverse hyperbolic cosine.
        r = C/(G0*YEAR)
        assert isclose(end["onboard_years"], 2*r*acosh(1+d/(2*r)))
        print(f'{d:g} ly | Earth {end["earth_years"]:,.4f} yr | probe '
              f'{end["onboard_years"]:.4f} yr | peak K {mid["kinetic_J"]:.4g} J/kg')
    assert isclose(reply_years(4, 0.8), -0.546875)
    print(f'Alice reply at {reply_years(4, 0.8):.6f} yr')
    z = 10.6
    age = age_gyr(z)
    assert isclose(age, age_gyr(z, 40000), rel_tol=1e-7)
    print(f'z={z} | {164*(1+z):.1f} nm | {100/(1+z):.3f}% energy')
    print(f'Age {age*1000:.2f} Myr | lookback {age_gyr(0)-age:.3f} Gyr')
