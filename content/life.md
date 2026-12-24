The rocky planet [TRAPPIST-1 e](https://science.nasa.gov/exoplanet-catalog/trappist-1-e/) crosses its star roughly every 6.1 days. A tiny extra dip at a particular wavelength could be due to atmospheric absorption. The star’s own surface can imitate the effect.

## A proposed comparison

Use visits that contain nearby transits of planets e and b. The [paired-transit observing program](https://arxiv.org/abs/2512.07695) offers a way to estimate stellar contamination. Account for uncertainty in planet b and the possibility that the stellar surface changes between transits.

We propose comparing equal weighting of visits with weighting based on the change in stellar color outside transit. Keep entire visits out of training. Inject both zero-atmosphere examples and known carbon dioxide signals into real stellar residuals without revealing the labels to the analyst.

Freeze the false-alarm rate at 1% in calibration data. On held-out visits, compare the recovery rate and quantify uncertainty at the visit level. If the weighted method produces spurious signals or fails to improve recovery, report that failure.

## From a molecule to a living world

A habitable orbit permits some surface-water scenarios. It does not establish an atmosphere or life. Hydrogen escape and photochemistry can leave oxygen. Rock and water reactions can produce methane. We need to compare production and destruction rates under the measured stellar spectrum, with [abiotic explanations](https://arxiv.org/abs/1705.07560) given a fair chance.

[Explore the wider astrobiology program](/guide#h10) and [two additional research proposals](/guide#h12).

## A first simulation

We [tested the weighting assumption on synthetic data](/transit). A reliable estimate of scatter helped recovery in that model. A reversed estimate made it worse. Applying the idea to a star will require independent measurements of how well the proxy works.
