# SPY call prices and historical volatility

## Introduction and background

How much does the historical volatility window change an option's calculated price, and which window comes closest to the same market quotes? We compare 21, 63, 126, and 252 daily returns using seven SPY calls from November 13, 2026.

SPY is an ETF tracking the S&P 500 before expenses. A call gives its holder the right to buy a share at strike `K`; its expiration payoff is `max(S_T − K, 0)`. Payoff differs from profit because the buyer pays a premium. Historical volatility describes past return variability. Implied volatility is the input that makes a specified pricing model reproduce a market quote. We use historical estimates as inputs and quotes as benchmarks.

A call can have value even when exercising today would pay nothing: the underlying can rise before expiration, while the holder can let the option expire if buying at the strike is unfavorable. European-style options allow exercise only at expiration; American-style options also allow earlier exercise. SPY calls are American-style.

## Data and fixed inputs

The saved Yahoo history contains 509 adjusted prices through November 12, 2026, producing 508 log returns. Excluding the November 13 close avoids using information unavailable at the intraday quote time. The Cboe snapshot contains seven calls with positive bids, noncrossed spreads, strikes $750–$756, and one November 30 expiration.

| Input | Value |
|---|---|
| Snapshot | November 13, 2026, 14:45 EST |
| Underlying `S0` | $753.575, displayed bid–ask midpoint |
| Rate `r` | 0.0405, approximate continuous annual Treasury proxy |
| Remaining time `T` | 17.0625 calendar days; ACT/365 fixed |
| Endpoint | November 30 at 16:15 US Eastern, a modeling convention |
| Tree steps `n` | 2,000 after comparison with 1,000 |

The next scheduled SPY ex-dividend date—the date after which a new buyer is not entitled to the upcoming cash distribution—is after expiration. With no interim dividend and nonnegative rates, the model gives no benefit from early exercise, so the European-call calculation provides the American call value under those assumptions. The one-month Treasury yield approximates borrowing/lending over the roughly 17-day option life, rather than being matched exactly to that period. The rate and endpoint are approximations, individual contract quote times are unavailable, and vendor-adjusted history is not an audited historical vintage. Sources and preparation are in [data/README.md](../data/README.md).

## Estimating volatility

For adjusted price `P_t`, calculate the log return `R_t = log(P_t / P_(t−1))`. For the latest `w` returns:

$$\bar R_w=\frac1w\sum R_i,\qquad s_w^2=\frac{1}{w-1}\sum(R_i-\bar R_w)^2,\qquad\widehat\sigma_w=s_w\sqrt{252}.$$

The mean `R_bar` centers the observations; variance `s²` measures squared deviations and its square root `s` restores return units. Using `w−1` accounts for estimating the mean from the same sample and makes sample variance unbiased under independent observations with a common mean and variance. We use `w = 21, 63, 126, 252` and the same final observation for all windows.

The square-root rule comes from the variance of a sum: with a common daily variance and zero serial covariances, `m` daily returns have `m` times the variance and `sqrt(m)` times the standard deviation. We use 252 trading days per year. Changing daily variance or serial dependence weakens the approximation. The windows overlap, so they are not independent estimates. A 252-return estimate needs 253 prices.

## Pricing calls

The Cox–Ross–Rubinstein (CRR) model converts the selected volatility and fixed contract inputs into a theoretical call value. It divides the remaining life into `n` steps. The other terms are current share price `S0`, strike `K`, annual continuous risk-free rate `r`, annual volatility `sigma`, and remaining years `T`. The model assumes constant rate and volatility, no interim dividends, and frictionless trading, omitting costs and restrictions.

$$\Delta t=T/n,\qquad u=e^{\sigma\sqrt{\Delta t}},\qquad d=1/u,\qquad q=\frac{e^{r\Delta t}-d}{u-d}.$$

`u` and `d` multiply the share price after an up or down move; `q` is the up probability used for pricing. It gives expected growth consistent with the risk-free rate, rather than the observed fraction of positive returns. No-arbitrage rules out a riskless positive payoff at zero initial cost; the code requires `0 ≤ q ≤ 1`.

With continuous compounding, one dollar grows to `exp(rT)` after `T` years. Reversing this gives the current value of one future dollar, `exp(−rT)`. This is discounting.

For a separate two-outcome example, suppose a $100 share will become $120 or $80, a $100-strike call will pay $20 or $0, and a risk-free dollar grows to $1.05. Buy half a share for $50 and borrow $40 / 1.05 = $38.0952, owing $40 at the end. The net cost is $11.9048. The position then pays `0.5 × 120 − 40 = 20` or `0.5 × 80 − 40 = 0`, exactly matching the call. This is replication: identical payoffs must have identical prices under the model's costless trading and common borrowing/lending rate.

The valuation probability is `q = (1.05 − 0.8) / (1.2 − 0.8) = 0.625`. Discounting its weighted payoff gives `(0.625 × 20 + 0.375 × 0) / 1.05 = $11.9048`, the same replication cost. No forecast of the actual up probability is needed. “Risk-neutral” describes these valuation weights, not investors' preferences. CRR repeats this reasoning with its own up/down factors.

Each modeled up move is a Bernoulli outcome, so the number of up moves `X` in `n` independent steps is binomial:

$$Q(X=j)=\binom nj q^j(1-q)^{n-j}.$$

The coefficient counts paths ending at the same price `S0 u^j d^(n−j)`. Apply the call payoff to those terminal prices, average using the binomial probabilities, and discount by `exp(−rT)`. This is the expectation of a function of a random variable.

The implementation works backward instead: each node averages its two successor values using `q` and `1−q`, then discounts one step. That average is a conditional expectation. Repeated conditional averaging gives the terminal expected payoff by the law of iterated expectations. The [LaTeX write-up](final_report.tex) gives the formulas and inline ProbabilityCourse references.

## Analysis

For each contract, the experiment holds the underlying, strike, rate, maturity, and numerical settings fixed and changes only the volatility estimate. Signed error equals model price minus market midpoint. MAE averages absolute errors across the seven contracts; RMSE is the square root of the average squared error. Positive mean error indicates average overpricing relative to the midpoint.

| Returns in window | Annualized volatility | MAE | Mean signed error | RMSE | Inside bid–ask |
|---|---:|---:|---:|---:|---:|
| 21 | 22.05% | $5.4155 | $5.4155 | $5.4200 | 0% |
| 63 | 14.73% | $0.6809 | $0.6809 | $0.7079 | 0% |
| 126 | 14.29% | $0.4033 | $0.4033 | $0.4465 | 0% |
| 252 | 13.73% | $0.1678 | $0.0405 | $0.1928 | 0% |

The best-window prices and their individual errors are:

| Strike | Bid | Ask | Midpoint | CRR price | Signed error |
|---|---:|---:|---:|---:|---:|
| $750 | $11.790 | $11.890 | $11.840 | $11.6151 | $-0.2249 |
| $751 | $11.170 | $11.230 | $11.200 | $11.0422 | $-0.1578 |
| $752 | $10.530 | $10.570 | $10.550 | $10.4869 | $-0.0631 |
| $753 | $9.900 | $9.930 | $9.915 | $9.9493 | $+0.0343 |
| $754 | $9.280 | $9.310 | $9.295 | $9.4294 | $+0.1344 |
| $755 | $8.680 | $8.710 | $8.695 | $8.9273 | $+0.2323 |
| $756 | $8.100 | $8.130 | $8.115 | $8.4430 | $+0.3280 |

The 252-return mean signed error of $0.0405 is much smaller than its MAE because positive and negative errors cancel in the mean. All four windows have zero bid–ask coverage. Thus, ranking by average error alone understates the remaining mismatch with the observed quotes. The 21-return window's higher historical variability translates into much higher call values.

![SPY call prices and errors by volatility window](../figures/spy_option_market_comparison.png)

The left panel compares theoretical prices with market midpoints and bid–ask intervals. The right panel shows the sensitivity of MAE to the estimation window. A midpoint is a valuation benchmark, not a guaranteed executable price.

### What drives the volatility difference

The 21-return estimate is **1.6062 times** the 252-return estimate. The sharpest change is between 21 and 63 returns: annualized volatility drops about 7.33 percentage points, compared with only 0.43 points from 63 to 126 returns.

Splitting the last 252 returns into the latest 21 and preceding 231 gives annualized standard deviations of **22.05% and 12.77%**. The recent group contains 8.33% of observations but contributes **20.56%** of the full 252-return sum of squared deviations through its within-group variation. The contribution from the difference between the groups' means is only **0.18%**. The contrast therefore mainly reflects fluctuations within periods rather than a shift in average daily return.

The November 5 log return of approximately **−4.51%** accounts for **50.87%** of the recent group's within-window squared deviations. This explains the short estimate's sensitivity to a large movement; it does not establish that the observation is erroneous or justify removing it.

![Volatility windows and recent daily returns](figures/spy_volatility_analysis.png)

### How the estimates affect dollar prices

For the $753 strike, the 21-return model price is $15.3384, compared with $9.9493 using 252 returns—a **$5.3892 per-share difference** with other inputs fixed. Across successive pairs of volatility inputs, the average call-price change is about **$0.644–$0.646 per volatility percentage point**. These are finite-difference sensitivities over this sample, not universal derivatives or forecasts of market movements.

The higher volatility changes the modeled distribution of terminal payoffs while expected stock growth under the pricing measure remains tied to the same rate. The payoff's upside participation and zero lower bound explain why greater dispersion increases these model call prices. The risk-neutral probability is recalculated for each volatility input.

The 252-return MAE is **96.90% lower** than the 21-return MAE. Both MAE and RMSE select the same window here. However, MAE reduction and average price reduction are different: once a model price crosses a midpoint, lowering it further can increase that contract's absolute error.

### Average offset versus errors across strikes

All errors for the 21-, 63-, and 126-return inputs are positive, so MAE equals mean signed error. For the 21-return input, the squared mean error accounts for **99.83%** of mean squared error. For the 252-return input, it accounts for only **4.40%**. The remaining discrepancy is therefore largely a pattern across contracts, even though the average signed error is close to zero. This describes sample errors, not the statistical bias of the volatility estimator.

The 252-return signed error rises from **−$0.2249 at strike $750** to **+$0.3280 at $756**. Over that interval, market midpoints decline by about **$0.6208 per dollar of strike**, whereas model prices decline by only **$0.5287**. The model curve is flatter, so subtracting the same amount from every model price cannot eliminate the mismatch. Call-price differences across strikes depend on the modeled upper-tail payoffs; these differences expose a distributional limitation without uniquely identifying its cause.

### Agreement with quoted spreads

For the best window, the closest price remains approximately **$0.0193 above the $753 call's ask**. At $756, the model exceeds the ask by **$0.3130**, or **10.43 full quoted spreads**. At $750, it falls below the bid by about **$0.1749**. Thus the zero bid–ask coverage is meaningful relative to the quote widths, even when MAE looks small in dollar terms. Spread multiples express the discrepancy relative to the width of each quoted range.

![Residual pattern and distances outside quote ranges](figures/spy_residual_analysis.png)

### Sensitivity to contract selection

The 126-return input is closest to the midpoint at strike $750; the 252-return input is closest at the other six strikes. Omitting each strike in turn leaves the 252-return window with the smallest six-contract MAE in all seven cases. Its MAE ranges from **$0.1411 to $0.1901** across these omissions.

This check shows that no single observed strike reverses the aggregate ranking. It is not out-of-sample validation: every omission uses the same date and shared inputs, and no new market observations are introduced.

## Discussion and caveats


### What the best-fitting window tells us
The strongest finding is that the volatility estimate materially changes the calculated prices even when every other input is fixed. Replacing 21 returns with 252 reduces MAE from $5.4155 to $0.1678, a 96.90% improvement. The 252-return choice also has the lowest RMSE and remains best when any one strike is omitted. These checks support a specific conclusion: **among the four tested windows, 252 returns best reproduce the average price level of these seven calls at this snapshot.**

That conclusion concerns agreement with current quotes. We do not observe the remaining option life's realized volatility in this analysis or evaluate forecasts on later dates. A window can match today's option prices without being the best predictor of future return variability. Likewise, choosing the winner after comparing all four windows on the same quotes gives a descriptive ranking, not a performance estimate on new observations. The 96.90% improvement is relative to the poorest-fitting candidate here; it does not measure an improvement over every possible volatility estimate or pricing approach.

### Responsiveness versus averaging in volatility estimation
The 21-return estimate emphasizes recent observations, including the November 5 return of -4.51%, which contributes 50.87% of that window's squared deviations. The 252-return estimate averages that movement with a much longer history. The recent 21 returns have an annualized standard deviation of 22.05%, compared with 12.77% for the preceding 231. This explains why using a longer window lowers the volatility input in this dataset.

The choice involves a statistical tradeoff. Under independent returns with a common distribution and finite fourth moment, more observations reduce the sampling variability of sample variance. If return variability changes over time, however, older observations may describe conditions that are less relevant to the remaining option life. A short window can respond sooner to such changes while also reacting strongly to an isolated movement. These data alone cannot establish whether the large recent return reflects a persistent change in variability or a temporary event. Removing it merely because it worsens quote agreement would change the estimation rule after seeing the result; its influence is a reason to report sensitivity, not evidence that it is erroneous.

There is also a distinction between the probability distribution of actual returns and the pricing distribution `Q`. Historical sample variance describes past observed movements. The tree uses that estimate to construct pricing probabilities that satisfy the no-arbitrage condition; those probabilities are not estimated frequencies of future up moves ([binomial valuation reference](https://book.derivative-securities.org/Chapter_Trees.html)). Under the model, one volatility input connects these two roles. Better quote agreement does not establish that this connection fully captures the market's pricing of uncertainty.

### The remaining error has a pattern
The best window improves the overall price level but leaves the modeled curve too flat across strikes. Its prices are below the midpoints at strikes $750–$752 and above them at $753–$756. The mean signed error of only $0.0405 masks these opposing discrepancies. MAE and the contract-level residuals therefore give a more useful assessment of fit than the mean error alone.

This pattern matters because the model uses the same volatility for every strike. Reducing volatility to improve an overpriced higher-strike call also changes the lower-strike values, which are already below their midpoints. A common input can consequently improve an average without matching the full quote curve. The mismatch motivates examining whether the market quotes require different volatility inputs across strikes. We have not calculated those implied volatilities, so the residuals do not establish their shape or identify a unique explanation. Quote alignment and other fixed inputs could also contribute.

None of the 28 model values lies inside its corresponding bid–ask interval. Even with the best window, the $756 call exceeds the ask by $0.3130, or 10.43 full quoted spreads. Thus “best” remains a relative judgment among the four candidates. At the same time, a discrepancy from a theoretical value does not establish a trading profit: the model is an approximation, the displayed quotes may not be simultaneously executable, and this analysis does not evaluate trading costs or a complete trading strategy.

### Limits of the data and assumptions
The seven calls share an underlying, expiration, snapshot, and historical return series. They are related observations, not seven independent market experiments. The four return windows also overlap, so their estimates are related. Omitting one strike checks whether a single contract drives the ranking, but cannot show whether it survives a different date, maturity, or market condition. The narrow strike range further limits what we can say about calls far above or below the underlying price.

The data and fixed inputs introduce additional uncertainty. Page-level delayed quotes do not establish exact synchronization between each option and the underlying. Midpoints provide a consistent comparison rule but need not be available transaction prices. Adjusted daily closing prices measure variability over historical daily intervals, whereas these options have roughly 17 calendar days remaining. The square-root-of-252 conversion assumes a common daily variance and negligible covariance when used to describe accumulated return variance; it does not demonstrate that the resulting estimate is appropriate for this particular future horizon.

The pricing assumptions also matter: constant volatility and rate, the approximate Treasury-rate input, no interim dividend, and the stated expiration endpoint. The justification for using a European value for these American calls depends on the no-dividend and nonnegative-rate assumptions described in the data section. Numerical refinement and the 15-minute endpoint check produce changes much smaller than the observed pricing gaps. They help separate those particular computational and timing effects from the larger discrepancies, but neither validate the economic assumptions nor bound all input uncertainty.

### What would strengthen the conclusion
A next study should use synchronized snapshots across multiple dates and expirations, preserve a history cutoff before each snapshot, and specify the candidate windows and evaluation measures before comparing performance. Window selection could use an earlier period, followed by evaluation on later dates that played no role in that selection. Reporting MAE, signed errors by strike, and bid–ask coverage together would show whether an improvement reflects a better average level or better agreement throughout the curve.

Two different questions should then be evaluated separately. Comparing estimates with subsequently realized return variability would assess volatility forecasting; comparing calculated option values with quotes would assess pricing fit. Solving for a volatility input that matches each quote could help describe the observed curve, but matching the quotes used to obtain those inputs would not independently validate the model. For the present project, the supported conclusion is substantial sensitivity to the historical window and a clear within-snapshot advantage for 252 returns, alongside economically visible residual errors and limited evidence about generalization.


## Reproduce the results

With the original local data available, run from the project root:

```bash
python -m pip install -r requirements-report.txt
python scripts/run_analysis.py
python scripts/build_report_assets.py
python -m pytest -q
```

The four notebooks regenerate the price and return inputs, quotes, and valuations. The report asset script checks the summary calculations and records the descriptive decompositions and strike-omission checks in `report/generated/analysis_details.json`. Raw market data remain local and ignored by Git. See [report build instructions](README.md) to compile the LaTeX source or upload the source ZIP to Overleaf.

The numerical checks include an independent Black–Scholes call formula, which assumes continuous price movements, constant rate and volatility, no dividends, and frictionless trading. It is used to check CRR implementation, not to generate the SPY comparison. Its price is `C_BS = S0 Phi(d1) − K exp(−rT) Phi(d2)`, where `d1 = [log(S0/K) + (r + sigma²/2)T] / [sigma sqrt(T)]`, `d2 = d1 − sigma sqrt(T)`, and `Phi(z)` is the probability that a standard normal variable is at most `z`. The inputs have the same meanings as above. The full write-up gives the benchmark settings and results.

## Notation

Dollar quantities are USD per share unless stated otherwise. Returns and volatility inputs are decimals.

| Symbol | Meaning |
|---|---|
| `P_t`, `R_t` | Adjusted closing price and daily log return on trading date `t` |
| `w`, `R_bar_w` | Number of returns in a window and their sample mean |
| `s_w²`, `s_w` | Daily sample variance and standard deviation |
| `sigma_hat_w`, `sigma` | Annualized volatility estimate and pricing-model volatility input |
| `m`, `Var`, `Cov` | Number of days in the annualization explanation; variance and covariance |
| `S0`, `S_T` | Underlying price at valuation and modeled expiration price |
| `K`, `delta K` | Strike and positive difference between two strikes |
| `(x)+` | Positive part, `max(x, 0)` |
| `r`, `T` | Continuous annual risk-free rate and remaining time in years |
| `n`, `dt` | Number of tree steps and years per step, `dt = T/n` |
| `u`, `d` | Up and down price multipliers |
| `q`, `1−q`, `Q` | Up/down pricing probabilities and their probability distribution |
| `E_Q` | Expectation under the pricing distribution |
| `X_n`, `j` | Random number of up moves and one possible up-move count |
| `C0`, `V_(i,j)` | Current call value and its value after `i` tree steps and `j` up moves |
| `b_i`, `a_i`, `M_i` | Contract bid, ask, and midpoint |
| `C_(w,i)`, `C_bar_w` | Model price for window `w` and contract `i`, and its mean across contracts |
| `e_(w,i)`, `e_bar_w` | Signed model-minus-midpoint error and its mean |
| `MAE`, `RMSE`, `MSE` | Mean absolute, root mean squared, and mean squared pricing error; MSE has squared dollar-per-share units |
| `G_(a,b)` | Mean price change per volatility percentage point between windows `a` and `b` |
| `D_i` | Distance of the 252-return model price outside the quoted range |
| `s_R`, `s_E`, `R_bar_R`, `R_bar_E` | Daily sample standard deviations and means for the latest 21 and preceding 231 returns |
| `C_BS`, `d1`, `d2`, `Phi(z)` | Black–Scholes benchmark price, its dimensionless inputs to the standard normal cumulative probability function |

The index `i` denotes a contract in price-error summaries and a step in `V_(i,j)`. The label `R` for the recent group differs from the daily return variable `R_t`.
