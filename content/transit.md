## Research question

If some telescope visits are noisier than others, how much does it matter whether we can identify them? This simulation tests one assumption behind our [TRAPPIST-1 e proposal](/life). It uses artificial numbers throughout. No telescope measurements enter the calculation.

## Background and hypothesis

[Allen and colleagues](https://arxiv.org/abs/2512.07695) describe how stellar flares can complicate comparisons between nearby transits. We test a narrower statistical hypothesis. Giving quiet visits more weight should improve the recovery of a weak signal if the estimated noise tracks the true scatter. A misleading estimate could make the result worse.

## Simulation design

Each trial contains twelve independent scalar measurements. Eight have Gaussian noise with standard deviation 1 and four have standard deviation 3. We measure everything in units of the quieter group’s standard deviation. We compare a simple mean with a weighted mean, Σ(wᵢ xᵢ) / Σwᵢ, where each weight is the reciprocal of the estimated variance.

In the aligned scenario the noise estimates are exact. In the uninformative scenario all visits have the same weight. In the reversed scenario the high and low estimates are swapped. We draw a fresh sample for each scenario. The two methods share the draws within each scenario.

For each method and scenario, sort 20,000 signal-free calibration scores and set the cutoff at rank 19,800, counting from one. A detection requires a score strictly above that cutoff. On 20,000 new draws, count false alarms and repeat on the same noise with a constant signal of 1.2 added to each visit. Recovery is the fraction of injected signals detected.

## Results

{{results}}

Relative to equal weights, accurate weights improved recovery by 43.59 percentage points. Reversing the noise estimates reduced recovery by 34.39 points. Equal weights in both methods produced identical decisions, a check on the implementation.

The paired Monte Carlo standard errors for the two changes were 0.36 and 0.34 percentage points. We computed the sample standard deviation of the paired detection differences and divided by the square root of 20,000. These errors condition on the fitted cutoffs. They omit calibration uncertainty and uncertainty in the model itself.

## Limits and next test

Perfect noise estimates give the weighted method information unavailable in practice. Independent Gaussian errors ignore stellar variability, systematic bias, correlations across wavelengths and changes between transits. A change in color may track a bias instead of noise. The simulation cannot determine whether this planet has an atmosphere.

A useful next test would estimate the relationship between color and residual scatter on separate observations, keep entire visits out of calibration and compare both methods on blinded injections. A reversal on held-out visits would count against using the proxy.

## Reproduce the study

Run `python3 transit.py` with Python 3.11. The random seed is 1729. The script writes six rows to transit.csv, including the cutoffs, counts of false alarms and recovered signals. Divide each count by 20,000 for the corresponding rate.

[Download Python source](/data/transit.py) · [Download the results](/data/transit.csv)
