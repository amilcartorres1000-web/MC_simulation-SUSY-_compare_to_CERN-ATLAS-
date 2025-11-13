# SUSY Anomaly Detection in ATLAS Open Data  Neutralino Search
![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![ROOT](https://img.shields.io/badge/ROOT-Analysis-3776AB?logo=cern&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-orange?logo=scikitlearn&logoColor=white)
![ATLAS](https://img.shields.io/badge/ATLAS-Open%20Data-black)
![Status](https://img.shields.io/badge/Status-Active-green)

---

## Overview

This project explores the **search for Supersymmetry (SUSY)** using **ATLAS Open Data**, focusing on the detection and interpretation of **anomalous high-energy events** that could indicate new physics beyond the Standard Model.

After training an **unsupervised autoencoder** to detect anomalies in real collision data (Run 2, 13 TeV), these anomalous events are now **compared with simulated SUSY Monte Carlo (MC) samples** to investigate whether their kinematic properties resemble expected SUSY signatures particularly **neutralino** production, which would result in **large missing transverse energy (MET)**.

---
## Objectives
Found anomalies as Neutralinos


## Proton–Proton Collisions and Supersymmetric Particle Production

At the **Large Hadron Collider (LHC)**, protons are accelerated and collided at center-of-mass energies up to **√s = 13 TeV**.  
However, protons are **composite particles**  they consist of quarks and gluons (partons).  
When two protons collide, it is their partons that actually interact through the **strong force (Quantum Chromodynamics, QCD)** or sometimes through electroweak interactions.

In **Supersymmetry (SUSY)**, these same proton–proton collisions can produce **supersymmetric partners** of the Standard Model particles  such as squarks and gluinos   if enough energy is available.

At the detector level, these new particles decay into **jets, leptons, and large missing transverse energy (MET)** due to the **lightest supersymmetric particle (LSP)**, usually the neutralino, escaping undetected.

$$
p + p \;\; \rightarrow \;\; \tilde{g}\,\tilde{g} \;\; \rightarrow \;\; q\,q\,\tilde{\chi}_1^0 \;+\; X \;\; \rightarrow \;\; \text{Jets + MET (detected)}
$$

| Symbol | Description |
|:--------|:-------------|
| p | proton |
| q | quark |
| gˉ | gluino (SUSY partner of gluon) |
| xˉ | lightest neutralino (LSP) |
| X | additional hadronic activity or radiation |
| MET | missing transverse energy from invisible LSP |

After the hard scattering:
- Partons (and possibly SUSY particles) **radiate gluons** and decay into lighter states.
- **Hadronization** converts outgoing quarks and gluons into **jets** of hadrons.
- Invisible particles (like Xˉ) **escape detection**, leaving **missing energy**.
- The **ATLAS detector** reconstructs the final-state objects: jets, leptons.

Thus, **an excess of events with high MET and jet activity** could signal the presence of new physics such as Supersymmetry.


## Methodology

- Load and preprocess **susy_candidates  previous ATLAS real data (2J2LMET30) worked** and **SUSY Monte Carlo** samples (GMSB or mSUGRA).
- Extract high-level physics observables from ROOT files using **uproot** and **awkward-array**.
- Compare **real anomalies** vs **simulated SUSY** in variables such as `MET`, `HT`, `m_ll`, `meff`, and `n_jets`.
- Use statistical metrics (Kolmogorov–Smirnov and Wasserstein) to quantify distribution differences.
- Visualize regions of phase space (e.g. MET–HT plane) where anomalies and SUSY signals overlap or differ.

---

## Dataset

**Sources:**

- [ATLAS DAOD_PHYSLITE format MC simulation SUSY signal samples](https://opendata.cern.ch/record/80016)

Download `DAOD_PHYSLITE.38693863._000001.pool.root.1` all files from this link and copy into data



| Property | Description |
|-----------|-------------|
| Experiment | ATLAS |
| Run Period | 13 TeV (Run 2) |
| Event Type | 2 Leptons + Jets + MET |
| MC Model | GMSB / mSUGRA |
| Key Branches | `AnalysisJetsAuxDyn.pt`, `AnalysisElectronsAuxDyn.pt`, `METAssoc_AnalysisMETAux.calpx`, `calpy` |

These samples allow comparing **measured ATLAS anomalies** to **SUSY signal hypotheses** in a consistent physics framework.

---

## Variables Extracted

| Variable | Description |
|-----------|-------------|
| `met` | Missing transverse energy [GeV] |
| `ht` | Scalar sum of jet \( p_T \) [GeV] |
| `m_ll` | Invariant mass of leading leptons [GeV] |
| `meff` | Effective mass = \( HT + MET + \sum p_T^{leptons} \) |
| `n_jets` | Jet multiplicity |
| `n_bjets` | b-jet count (set to 0 in PHYSLITE) |
| `j1_pt`, `j2_pt` | Leading jet transverse momenta [GeV] |

All observables are computed event-by-event using **uproot** and **awkward-array**.

---

## Statistical Comparison

Two statistical tests were used:

- **Kolmogorov–Smirnov (KS)** test → measures if distributions are statistically similar.
- **Wasserstein distance** → quantifies average shape difference between distributions.

Example results:

| Variable | KS p-value | Wasserstein Distance |
|-----------|-------------|----------------------|
| MET | 0.000 | 271.47 |
| HT | 0.000 | 757.73 |
| m_ll | 0.000 | 72.11 |
| meff | 0.000 | 999.31 |
| n_jets | 0.000 | 0.97 |

Low p-values indicate that **anomalies and SUSY simulations differ significantly** in kinematic shape.

---

# Results
The comparison shows that the anomalous events exhibit higher MET and HT than simulated SUSY signals, suggesting that:

**They are unlikely to originate from the SUSY benchmark models tested.**

**Their high energy tails may arise from rare Standard Model processes, detector effects, or autoencoder bias.**

**No significant overlap with the expected SUSY phase space was observed**

# Conclusion
> [!NOTE] 
While the autoencoder-detected anomalies are energetically interesting, they do not align with SUSY Monte Carlo predictions for neutralino or gluino production in the tested models.

Exhibit higher MET and HT than simulated SUSY signals doesnt meand these are particles more charged

So far, no clear excess consistent with SUSY signals has been observed in this energy regime.  
This suggests that the **current LHC energy (13 TeV)** may still be **too low to produce supersymmetric particles** within the accessible mass range.  
In other words, *we may need higher collision energies to uncover evidence of Supersymmetry*.
