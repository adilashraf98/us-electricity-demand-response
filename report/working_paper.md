# Electricity demand response across U.S. states

Reported enrollment, delivered peak reductions, and retail price associations, 2013–2025

**Working paper · December 2026**

## Abstract

This paper studies how reported electricity demand response enrollment and peak reductions vary across U.S. states. It reconstructs a 50-state panel from annual Form EIA-861 respondent files, harmonizes spreadsheet vintages, and resolves overlapping retail account and volume records. The resulting panel contains 650 state-year keys and 617 numeric enrollment measures. Fifty-state enrollments rose from 9.17 million in 2013 to 11.70 million in 2025. The top five states accounted for 45.2 percent of reported enrollment in 2025, down from 64.7 percent in 2013. Residential programs represented about 98 percent of enrollment in 2025. Reported actual and potential peak reductions totaled 13.40 and 31.80 GW, respectively, across state filings. These measures reflect reporter-specific peak conditions. In a two-way fixed-effects model for 2017–2025, an additional cent per kWh in average retail price was associated with 0.48 fewer enrollments per 100 retail accounts (95 percent confidence interval −1.04 to 0.09). A customer-weighted estimate was more negative, while alternative outcomes and period splits were imprecise. The results distinguish the growth in reported enrollment from the capacity available at particular system hours. The state-year data support descriptive monitoring and comparative analysis, while assessing dispatch performance would require linked event, location and measurement records.

---

## 1. Introduction and policy motivation

Peak loads drive investments in generation, transmission and distribution. Demand response can give operators another way to manage peak load by compensating participants for curtailment or shifting consumption. A program may enroll many small customers, contract with a few large facilities, or combine both. Each design implies a different relation between the number of participants and the capacity available when a grid operator needs it.

This study asks how reported enrollment changed between 2013 and 2025, where enrollment is concentrated, and whether prices, sector composition and demand intensity are associated with enrollment. A separate descriptive analysis asks how realized peak reductions compare with the potential amounts reported by the same sector and respondent schedules. The analysis uses enrollment per 100 retail accounts to support comparisons across states with different numbers of customers.

### Institutional background

The EIA-861 long form collects demand response enrollment, energy savings, potential and actual peak demand savings, and costs. Responses can be split by customer sector and balancing authority. Dynamic pricing appears on a separate schedule. The Federal Energy Regulatory Commission’s annual assessment describes retail demand response alongside wholesale programs and advanced metering. Retail and wholesale figures are measured on different reporting bases, and a participant may be represented in more than one program or administrative source.

By construction, potential savings represent the available reduction at a respondent's annual system peak if the available response were called. Actual savings record the achieved reduction at that peak (*Form EIA-861 Instructions* 16). An annual ratio therefore incorporates dispatch decisions, event timing and reporting choices. A summed MW total can describe reporting scale across firms, while resource adequacy requires coincident availability and delivery.

---

## 2. Literature and hypotheses

In a randomized electricity pricing experiment, Fowlie et al. show that enrollment defaults can materially shift participation. This makes program design a plausible driver of state differences. State fixed effects absorb stable differences in regulatory and program arrangements. Changes in those arrangements remain a source of confounding.

Ito finds that households can respond to average electricity prices under nonlinear tariffs in a specific institutional setting (537). The price used here is aggregate revenue per unit of retail sales. It measures a broad price environment and incorporates energy and delivery charges. It gives no direct information about the payment offered for responding to a particular event.

### Economic mechanisms

Higher average prices may increase the value of shifting consumption where tariffs reward flexibility. Price changes can also coincide with changes in fuel costs, customer composition, demand or regulation. The hypothesized price association is therefore two-sided.

Industrial and commercial customers can contribute substantial MW with relatively few accounts. Greater industrial or commercial shares of sales could coincide with lower account-based enrollment when programs emphasize large facilities. Targeted recruitment could raise enrollment within those sectors, so the sign is ambiguous. Higher MWh per account may indicate more load to shift and greater variation in the composition of customer accounts. The regression includes industrial and commercial shares and log annual MWh per account to compare price associations conditional on those observables.

Incentives can influence willingness to enroll. Utilities choose incentive schedules, enrollment targets and dispatch rules together, and annual spending can grow mechanically with participant counts. Incentives enter the descriptive analysis as payment and cost ratios and a state-level scatterplot. The price regression excludes contemporaneous incentives for this reason. The hypotheses organize an exploratory analysis of public administrative data.

---

## 3. Data construction and validation

The source is the final Form EIA-861 annual respondent archive for each year from 2013 through 2025 (*Annual Electric Power Industry Report*). The original project export contained 462 rows. Of these, 450 belonged to the 50 states over 2015–2023. Nine DC rows, two CN codes and one literal NAN key accounted for the remaining rows. The 2013 and 2014 workbooks supplied DR and sales as .xls, and the operational sheets used a different retail-sales header. The pipeline parses both workbook formats and validates semantic headers at ingestion.

The rebuilt state panel contains all 650 distinct state-year keys. It links DR and retail schedules one-to-one after aggregating respondent records. All state-years have a positive retail denominator. Thirty-two have no DR record and one has a filing with blank total enrollment, producing 617 usable enrollment rates. Two of the 617 are reported zeros. A state-year with no filing carries a missing enrollment value throughout the main analysis. Contributor counts help flag state totals assembled from incomplete reporting.

### Retail and reporting adjustments

The competitive retail records repeat account counts and volumes across energy and delivery service. We count bundled and delivery accounts and sum bundled and energy-only sales volumes. We sum all retail revenue components because energy and delivery charges cover separate services. National account counts reconcile exactly in 2015–2025. All-service counting in the 50-state 2025 data would inflate the denominator by 10.5 percent.

We identified four pre-2017 utility-state keys with distinct published rows under the same visible identifier. We retain these rows under the surveyed reporting grain and audit the pseudonymous withheld and adjustment records in the retail files. Benchmark validation covers 107 published values, with exact enrollment and account counts where available and agreement within rounding units for other measures. Public records lack identifiers to link individual customers across operators.

### Time comparability

The DR schedule begins in 2013, with balancing authority in the published DR sheets from 2017. EIA expanded the use of the short form in 2020. EIA also documents a change in how energy savings were classified in the 2023 filings. The analysis uses enrollment and MW for its main comparisons and reports energy savings separately. The audit records the archive hash and exceptions for every year.

---

## 4. Descriptive findings

![Annual enrollment](../outputs/figures/01_enrollment.png)

Reported enrollment for the 50 states rose from 9.17 million in 2013 to 11.70 million in 2025, about 28 percent. Counts reached 11.64 million in 2020 and subsequently fell before returning to a similar level in 2025. The account-weighted state rate among 48 states with numeric enrollment rose from 6.44 to 7.13 enrollments per 100 accounts between 2013 and 2025. The unweighted state mean in 2025 was 7.33. These summaries use different weights and the matched account denominator only for the jurisdictions reporting numeric enrollment.

The top five states accounted for 45.2 percent of 2025 enrollment, compared with 64.7 percent in 2013. Minnesota, Maryland and Colorado had the highest 2025 normalized rates at 43.0, 38.2 and 34.2 per 100 accounts. Florida and Texas also ranked in the top five on counts. The level and change maps make these comparisons visible. The filing cohort table identifies states with positive reports by 2015, first positive reports after 2015 and no observed positive report. It describes reporting history in this window. Programs already operating in 2013 are left-censored.

Twenty-two states reached five enrollments per 100 accounts by 2016. Their mean observed rate in 2017–2025 was 12.44, compared with 5.80 in the nine states that first reached five later. The remaining 19 states averaged 1.16 across available rates. The comparison describes groups defined by observed thresholds. It inherits selection by construction.

---

## 5. Sector composition and reported reductions

![Actual and potential peak reduction](../outputs/figures/02_peak_savings.png)

Residential programs contributed 11.45 million reported enrollments in 2025, about 97.8 percent of the total. Commercial programs recorded roughly 209,000 and industrial programs 46,000. The EIA aggregate peak table shows the industrial sector supplied more than 5.7 GW of actual reduction in 2025 (*Electric Power Annual*, table 10.3). The comparison highlights that the number of participants and load reduction reflect different margins.

Reported actual peak savings reached 13.40 GW in the 50-state 2025 sum, against 31.80 GW of potential, a quotient near 42 percent. The ratio rises to 50 percent using only respondent records with positive potential and observed actual savings. Seven state-years have actual totals above potential, including New Hampshire in five years. The audit retains those observations. These differences motivate closer scrutiny of program definitions and dispatch conditions.

The incentive plots describe annual nominal payments and reported peak reductions where both values are positive. A payment per actual MW combines annual spending with a peak-hour quantity. Comparisons of realized costs require comparable contracted capacity, dispatch duration and avoided costs.

---

## 6. Empirical methodology

The dependent variable is the reported enrollment count per 100 retail accounts. The main estimation period is 2017–2025, when the DR data expose balancing authority and no legacy 40211 key exception appears. The pooled model uses variation across states and years. The state fixed-effects model removes stable state differences. The two-way fixed-effects model relates within-state changes to price changes after removing common year effects and partialling out the demand variables.

**Enrollment rate(state, year) = price × coefficient + industry share × coefficient + commercial share × coefficient + log MWh per account × coefficient + state effects + year effects + error.**

Retail price is measured in nominal cents per kWh. A price coefficient of −0.48 indicates 0.48 fewer reported enrollments per 100 accounts associated with one additional cent per kWh, conditional on the model. Year effects absorb common level shifts. State-specific changes in real purchasing power, rates and market design can still alter the comparison.

We use complete cases and state-clustered CR1 standard errors with a t reference based on the number of state clusters less one. Clustering permits arbitrary correlation within a state's error sequence under an assumption of independence across states. Regional shocks can violate that assumption. The sample includes 49 clusters in the main regression. The identical sample for the pooled, state-only and two-way models separates the choice of fixed effects from changes in the available data in those comparisons.

### Predictor variation

Average price has a pooled standard deviation of 4.92 cents per kWh and a two-way residualized standard deviation of 1.05. The latter gives the scale of price differences after state and year means have been removed. The largest two-way residualized VIF is approximately 4.04, for the commercial sales share. Shares and demand intensity move together and within-state variation is modest. Their individual coefficients should be read with the accompanying uncertainty.

---

## 7. Econometric results

| Model | Retail price coefficient | 95% clustered CI | Rows | State clusters |
| --- | --- | --- | --- | --- |
| Pooled price only | −0.125 | [−0.349, 0.100] | 428 | 49 |
| Pooled adjusted | −0.176 | [−0.763, 0.410] | 428 | 49 |
| State fixed effects | −0.200 | [−0.590, 0.191] | 428 | 49 |
| Two-way fixed effects | −0.476 | [−1.045, 0.093] | 428 | 49 |
| Customer-weighted two-way | −1.083 | [−1.605, −0.561] | 428 | 49 |

The unweighted price estimate becomes more negative after absorbing state and year effects. A five-cent difference corresponds to about 2.38 fewer enrollments per 100 accounts in the main specification. Its confidence interval is approximately −5.22 to 0.47. The data remain consistent with little association as well as a substantially negative relationship.

Industrial and commercial sales shares have main-model coefficients of 0.289 and 0.284 enrollment points per percentage point of the respective shares. Their confidence intervals are [−0.296, 0.874] and [−0.270, 0.839]. The coefficient on log MWh per account is −14.64 with a 95 percent interval of [−33.09, 3.81]. These estimates provide limited evidence about sector mix or intensity as determinants of enrollment.

The account-weighted estimate assigns larger influence to large retail markets. It is more negative and its interval excludes zero. That result is conditional on the weighting scheme and may reflect differences in the relationship across state sizes or the influence of large states. Equal state-year weights remain the primary comparison because the study's unit of analysis is the state.

---

## 8. Robustness and limitations

| Sensitivity | Price coefficient | 95% clustered CI | Rows |
| --- | --- | --- | --- |
| Balanced 2017–2025 reporters | −0.458 | [−1.032, 0.117] | 405 |
| Full 2013–2025 window | −0.466 | [−1.046, 0.114] | 617 |
| 2017–2019 only | −0.548 | [−2.283, 1.187] | 141 |
| 2020–2025 only | −0.587 | [−1.234, 0.060] | 287 |
| No filing treated as zero | −0.445 | [−0.952, 0.061] | 450 |
| Prior-year retail price | −0.406 | [−0.927, 0.114] | 381 |

Leaving out one state at a time produces price estimates from −0.683 (excluding Hawaii) to −0.282 (excluding California). All variants are reported in the tables. The transformed enrollment outcome and the residential-specific model remain imprecise. The price coefficient for potential kW per account is slightly positive with a confidence interval spanning zero. These results support caution when extending an enrollment finding to load capacity.

Programs that operate in places with higher peak costs, hotter weather or supportive rules may expand for reasons correlated with contemporaneous retail prices. Enrollment may affect load and rates, and average price can change through shifts in the customer mix. A one-year lag changes timing without removing these channels. Reporting error can affect both the DR numerator and the retail denominator. Separate short-form coverage limits interpretation of missing DR rows. Treating them as zero is an explicit scenario.

The data lack a comprehensive eligibility denominator, consistently timed capacity measures across utilities, and consumer or event identifiers. The regressions omit state GDP, climate and regulatory changes. The design estimates conditional associations and does not identify causal responses.

---

## 9. Policy implications and conclusion

Enrollment gives planners a count of reported program reach. The strong residential share, combined with substantial industrial MW, shows why planners need sector-level participation and load measures. A virtual power plant developer may use account penetration to benchmark recruitment while a utility planning for a summer peak needs performance by location, availability window and dispatch conditions. The U.S. Department of Energy’s *Pathways to Commercial Liftoff* identifies aggregation as a path to scaling flexible demand. Program registries, event-level performance logs and consistent measurement rules would help connect that opportunity to accredited capacity.

The principal data contribution is a reproducible 2013–2025 panel with retail denominators validated against agency totals. The descriptive results indicate that reported enrollment grew and became less concentrated among the five largest state totals. The regression evidence varies with the estimand and offers limited guidance about which changes in retail prices would increase adoption. Collection of program eligibility, event timing and local market controls would permit sharper comparisons.

### Works Cited

Federal Energy Regulatory Commission. “[Reports on Demand Response and Advanced Metering](https://www.ferc.gov/power-sales-and-markets/demand-response/reports-demand-response-and-advanced-metering).” *Federal Energy Regulatory Commission*. FERC, n.d. Web. 17 Dec. 2026.

Fowlie, Meredith, et al. *[Default Effects and Follow-On Behavior: Evidence from an Electricity Pricing Program](https://www.nber.org/papers/w23553)*. Cambridge: National Bureau of Economic Research, 2017. NBER Working Paper 23553. Web. 17 Dec. 2026.

Ito, Koichiro. “[Do Consumers Respond to Marginal or Average Price? Evidence from Nonlinear Electricity Pricing](https://www.aeaweb.org/articles?id=10.1257/aer.104.2.537).” *American Economic Review* 104.2 (2014): 537–63. Web. 17 Dec. 2026.

United States. Department of Energy. *[Pathways to Commercial Liftoff: Virtual Power Plants 2025 Update](https://www.energy.gov/technologycommercialization/articles/us-department-energy-releases-new-reports-highlighting)*. Washington: Dept. of Energy, 2025. Web. 17 Dec. 2026.

United States. Energy Information Administration. *[Annual Electric Power Industry Report, Form EIA-861](https://www.eia.gov/electricity/data/eia861/)*. Respondent files, 2013–2025. Washington: EIA, n.d. Web. 17 Dec. 2026.

---. *Electric Power Annual*. Tables [1.2](https://www.eia.gov/electricity/annual/html/epa_01_02.html), [10.3](https://www.eia.gov/electricity/annual/html/epa_10_03.html), and [10.8](https://www.eia.gov/electricity/annual/html/epa_10_08.html). Washington: EIA, n.d. Web. 17 Dec. 2026.

---. *[Form EIA-861 Instructions](https://www.reginfo.gov/public/do/DownloadDocument?objectID=126696901#page=16)*. Schedule 6B. Washington: EIA, n.d. Web. 17 Dec. 2026.

---

## Technical appendix

![Price sensitivity](../outputs/figures/08_coefficients.png)

The model uses least squares with state and year indicators, dropping one level from each set. For weighted models, each observation is scaled by the square root of its retail account count before estimation. State scores aggregate the weighted design times the weighted residual over each cluster. Their cross-products are multiplied on both sides by the inverse weighted cross-product matrix and adjusted for residual degrees of freedom and the number of clusters.

The project includes sample exclusions, within-state diagnostics, all leave-one-state-out estimates and complete reporting counts. Source hashes pin the final survey archives. The machine-readable dictionary lists units, sector definitions and formula rules, including the positive-denominator rule. The audit documents workbook changes and row-grain exceptions. Tests verify the treatment of missing values and zeroes, historical and current parsing, the national reconciliation, and fixed-effects and clustered variance calculations against separate numerical checks.
