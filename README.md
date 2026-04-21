# A/B Test Analysis Engine

A fully interactive A/B testing engine built from scratch in Python — simulating a real e-commerce experiment, running two-proportion z-tests, computing confidence intervals and statistical power, and delivering a live Plotly Dash dashboard where parameters update all results in real time.

---

## Live Dashboard

Run locally:
```bash
source venv/bin/activate
python3 app.py
```
Then open `http://127.0.0.1:8050` in your browser.

---

## Experiment Summary

| Metric | Value |
|---|---|
| Control Conversion Rate | 9.6% |
| Treatment Conversion Rate | 11.3% |
| Relative Lift | 17.2% |
| Z-Statistic | 2.6374 |
| P-Value | 0.0084 |
| Statistically Significant | YES (p < 0.05) |
| 95% Confidence Interval | [0.43%, 2.89%] |
| Statistical Power | 74.9% |
| Revenue Lift per Visitor | $1.06 |

**Verdict:** Ship the treatment. The new checkout button drives a statistically significant 17.2% relative lift in conversions with only 0.84% probability the result is due to chance.

---

## What This Project Demonstrates

- Designing and simulating a controlled product experiment with realistic parameters
- Running a two-proportion z-test and interpreting p-values, confidence intervals, and statistical power
- Understanding the tradeoff between sample size, effect size, and experiment duration
- Building an interactive dashboard that answers the core DA question: "Should we ship this?"

---

## Dashboard Features

| Component | Description |
|---|---|
| Significance banner | Green/orange banner showing ship or keep running based on live p-value |
| KPI cards | Live conversion rates, lift, p-value, and power |
| Conversion rate chart | Side-by-side bar chart for control vs treatment |
| Confidence interval plot | Visual CI with no-effect reference line |
| Power vs sample size curve | Shows how power changes as n increases |
| MDE vs sample size curve | Shows required n for any minimum detectable effect |

All charts update instantly when sliders are adjusted — enabling real-time experiment planning.

---

## Sample Size Calculator

At a 9.6% baseline conversion rate:

| MDE | Per Group | Total | Days (1k/day) |
|---|---|---|---|
| 5% | 60,165 | 120,330 | 120.3 |
| 10% | 15,364 | 30,728 | 30.7 |
| 15% | 6,971 | 13,942 | 13.9 |
| 20% | 4,000 | 8,000 | 8.0 |
| 25% | 2,610 | 5,220 | 5.2 |
| 30% | 1,847 | 3,694 | 3.7 |

---

## Project Structure

```
AB-Test-Analysis/
│
├── notebooks/
│   └── 01_ab_test_analysis.ipynb   # Simulation, stats, visualizations
│
├── outputs/
│   ├── ab_test_data.csv            # Simulated experiment data (9,500 users)
│   ├── ab_test_summary.csv         # Statistical results summary
│   ├── power_curve.csv             # Power vs sample size data
│   ├── sample_size_table.csv       # Required n by MDE
│   └── ab_test_results.png         # 4-panel static chart output
│
├── app.py                          # Plotly Dash interactive dashboard
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python | Simulation and statistical analysis |
| NumPy | Random experiment data generation |
| Pandas | Data manipulation and export |
| SciPy | Statistical testing |
| Statsmodels | Z-test, power analysis, sample size calculation |
| Plotly | Interactive chart components |
| Dash | Web application framework |
| Matplotlib / Seaborn | Static EDA visualizations |
| Jupyter Notebook | Analysis documentation |
| Git | Version control |

---

## Statistical Methods

- **Two-proportion z-test** — tests whether the difference in conversion rates between groups is statistically significant
- **95% Confidence Interval** — quantifies the range of plausible true effects
- **Statistical Power** — probability of detecting a real effect given sample size and effect size
- **Minimum Detectable Effect** — smallest lift that can be reliably detected at a given sample size
- **Effect Size (Cohen's h)** — standardized measure of practical significance

---

## Key Insight

Running this experiment with ~4,700 users per group achieved 74.9% power — slightly below the industry standard of 80%. The sample size calculator shows that reaching 80% power for this effect size requires approximately 5,200 users per group. This is a real tradeoff product teams face: ship sooner with slightly underpowered results, or wait for the statistically ideal sample.

---

## Dataset

Fully simulated using NumPy's binomial distribution with parameters based on realistic e-commerce conversion benchmarks. Seed set to 42 for full reproducibility.

---

## Author

**Marcus Rodriguez**
[LinkedIn](https://linkedin.com/in/marcus-rodriguez-78345335a) | [GitHub](https://github.com/imamink)