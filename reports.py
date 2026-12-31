import fitz, csv, os, textwrap
from pathlib import Path
Path('reports').mkdir(exist_ok=True)
rows=list(csv.DictReader(open('experiments.csv')))
ink=(.11,.24,.20);grey=(.27,.33,.3);lime=(.87,.94,.76);white=(1,1,1)
def txt(x,y,t,size=11,font='helv',color=ink):
 assert fitz.get_text_length(t,fontname=font,fontsize=size)+x<588,(t,x)
 p.insert_text((x,y),t,fontsize=size,fontname=font,color=color)
def page(title,sub):
 global p,y
 p=doc.new_page(width=595,height=842)
 p.draw_rect((0,0,595,53),fill=ink,color=None)
 txt(42,35,'Cutline /',22,'tibi',white);txt(360,32,series,10,'hebo',lime)
 txt(42,90,sub.upper(),10,'hebo');txt(42,133,title,29,'tiro')
 p.draw_line((42,790),(553,790),color=grey,width=.55)
 txt(42,811,'RISHIT JAIN     /     DECISION SCIENCE     /     SYNTHETIC RETAIL STUDY',8,'hebo')
 txt(520,811,'%02d'%len(doc),10,'hebo');y=165
def h(t):
 global y
 txt(42,y+6,t,16,'hebo');y+=29
def para(t):
 global y
 s=''
 for word in t.split():
  if fitz.get_text_length(s+' '+word,fontsize=11)>505:
   txt(42,y,s,11,'helv',grey);y+=16;s=''
  s=(s+' '+word).strip()
 txt(42,y,s,11,'helv',grey);y+=29;assert y<801,y
def box(t):
 global y
 p.draw_rect((42,y-11,553,y+28),fill=lime,color=None)
 txt(54,y+13,t,11,'hebo');y+=52
def table(data,pos):
 global y
 for i,row in enumerate(data):
  if not i or i%2:p.draw_rect((42,y-13,553,y+11),fill=ink if not i else (.95,.96,.93),color=None)
  for x,v in zip(pos,row):txt(x,y+3,v,10,'hebo' if not i else 'helv',white if not i else ink)
  y+=25
 y+=15
def results():
 table([['Policy','Made','Sold','Left','Lost','INR lakh']]+[[r['policy']]+[f'{float(r[k]):,.0f}' for k in ('made','sold','left','lost')]+[f"{float(r['profit'])/1e5:.2f}"] for r in rows if r['label']=='validation'],[51,160,242,315,390,472])
def stress():
 table([['Change','Units made','Gain (lakh)','Both goals']]+[[title,f"{float(a['made']):,.0f}",f"{float(b['gap'])/1e5:+.2f}",f"{float(b['both']):.0%}"] for key,title in [('slump','Demand falls 30%'),('boom','Demand rises 30%'),('slow','Four-week lead'),('expensive','40% reorder premium'),('competition','Rival cuts prices 25%'),('volatile','Log demand SD 0.60')] for a,b in [[r for r in rows if r['label']==key][:2]]],[51,240,348,467])
def save(name):
 doc.save(''+name+'.pdf',deflate=True)
 for i,pg in enumerate(doc):
  print(name,i,len(pg.get_text()),max(b[3] for b in pg.get_text('blocks') if b[1]<780))
 doc.close()
series='EXECUTIVE BRIEF     /     01'
doc=fitz.open()
page('Buy less upfront. Keep the option to reorder.','Decision for merchandising and sourcing')
box('Pilot flexible production only where replenishment is fast and affordable.')
para('A buyer commits cash before learning which styles will sell. A smaller first order reduces exposure to unpopular designs. It also risks empty shelves while the next batch is in transit. We tested whether the option to reorder pays for itself.')
h('What happened in 500 simulated seasons')
results()
para('Against a single seasonal buy, the adaptive policy made 160 fewer pieces on average and increased contribution by INR 3.11 lakh, or 5.2%. It sold 300 more pieces and ended with 460 fewer. The accounting is simple. Those 460 pieces split into 300 extra sales and 160 avoided purchases.')
box('Both outcomes occurred together in 210 of 500 seasons. Averages hide that risk.')
h('The benchmark changes the answer')
para('A team already reordering from recent sales faces a different choice. Adaptive earned INR 7.67 lakh more on average but made 615 extra units. It never improved both measures together against that policy in this sample.')
h('What the numbers mean')
para('Contribution deducts manufacturing and holding costs and credits residual stock. It excludes overhead, taxes and returns. Lost units are simulated unmet demand. Unsold clothes are not necessarily discarded. No data from Zara or H&M were used.')
page('Where the business case breaks','Operating limits and pilot design')
para('Each row changes one assumption for 100 matched seasons. Gain compares adaptive contribution with the seasonal buy in INR lakh. Both goals requires strictly lower total production and higher contribution in the same season.')
stress()
h('The supplier contract comes first')
para('At a 40% reorder premium the policy lost INR 8.65 lakh on average. With four weeks of lead time it made more units for an uncertain gain. A demand boom can be profitable precisely because more units are sold. Set a production ceiling separately if it is binding.')
h('A pilot the buying team can audit')
para('1. Collect daily stock snapshots, prices, receipts, returns, promotion calendars and supplier invoices. Reconstruct days without stock. Confirm rush fees and delivery reliability with sourcing.')
para('2. Run recommendations in shadow mode. Then randomise matched store clusters, keeping substitutes together. Use the incumbent process as control. Predefine the minimum detectable gain and size the trial from historical variation.')
para('3. Reconcile contribution after returns, total units ordered and availability. Scale only if the lower confidence bound on incremental contribution is positive, production falls and service stays within an agreed tolerance. Log every buyer override.')
save('Executive-Brief')
series='TECHNICAL PAPER     /     01'
doc=fitz.open()
page('Can a shorter commitment improve margin?','01    /    Abstract and decision model')
para('A computational study of rolling replenishment for a synthetic fashion collection. In 500 matched holdout seasons the proposed rule increased mean contribution by INR 310,639 while lowering mean production by 2.54% relative to a single seasonal order. The joint success rate was 42%. Relative to a reactive competitor it increased both contribution and production. These are conditional simulation results.')
h('Question and estimands')
para('Merchandisers choose a launch buy before style popularity is observed. A stockout sacrifices margin and obscures demand. An excess unit ties up cash and may require clearance. We test a policy at the collection level, with 8 styles, 4 illustrative Delhi NCR stores and 12 weekly reviews. All quantities are pieces and currency is INR.')
box('Contribution = sum(price x sales - order cost - 4 x closing stock) + recovery')
para('Recovery is 15% of standard cost on week-12 leftovers. Launch orders arrive immediately. Later orders cost 12% extra by default and arrive two weeks later. Costs are booked at commitment. No final orders can arrive beyond the horizon. End stock equals cumulative orders less cumulative sales.')
h('Two questions that need different statistics')
para('Let G be adaptive contribution less benchmark contribution. Let U be the corresponding difference in total production. Compare mean G and mean U, then separately average the indicator of G > 0 and U < 0. A good season can generate enough additional sales to raise both G and U. A mean improvement on two axes therefore need not be typical.')
h('Scope')
para('The decision maker observes current market conditions, stock, orders in transit and past sales. Latent demand and the trend failure date stay hidden. No supplier capacity, assortment substitution across stores, size curves, taxes, fixed overhead or returns enter the objective.')
page('Demand, trend survival and learning','02    /    Generative process')
h('Why a count model?')
para('Conditional on local appeal, weekly arrivals are Poisson counts. A lognormal random effect creates additional variance and dependence. For independent standard normals Z shared by style and E unique to store-style, appeal is exp(v(0.8Z + 0.6E) - v²/2), with v = 0.35. The correction gives mean one. It also shares style shocks across stores.')
box('Mean = base x local mix x season x growth x appeal x price effect x trend state x mix')
para('At zero-based week t, season is 1 + 0.25 cos(0.62t + 0.23i), growth is exp(g t), and local mix scales store traffic by 1 + 0.15 cos(2j + i). Engine parameters define base, growth and elasticity by style i. The price effect is [(1 - own discount)/(1 - rival discount)] raised to minus elasticity. The market shock multiplies demand from week 5.')
h('Trend survival and competing styles')
para('We sample a shared style lifetime T with survival S(t) = exp(-(t/life)²). A rising hazard represents fashion ageing. After expiry 14% of demand persists. For each adjacent style pair, an empty alternative raises demand by 12%. Otherwise its discount d multiplies demand by 1 - 0.35d. This is local substitution without a conserved shopper pool.')
h('Censored observations')
para('Sales Y = min(D, I) for opening stock I. For each of 15 candidate appeal multipliers f, multiply the prior mass by P(D = Y | f) if Y < I, otherwise by P(D >= I | f). Normalise. No stock provides no information. Mix 4% fresh prior after an observed week to allow adaptation. The prior uses Gaussian weights on log multipliers, a discrete approximation.')
para('A Poisson mass recurrence evaluates the tail. The likelihood floor avoids numerical collapse. The posterior approximates current appeal after a trend dies. It does not fit a separate hidden survival state. Model coefficients are assumed throughout.')
page('From a forecast to a purchase order','03    /    Rolling stochastic policy')
h('Newsvendor from marginal value')
para('With price p, cost c and residual value s, an extra piece earns p - c if sold and loses c - s otherwise. For demand CDF F, expected marginal gain equals (p - c) - (p - s)F(Q). Buy until this turns nonpositive. This result assumes a single period, constant price and no fixed order cost.')
box('q = max(0, forecast quantile at adjusted (p - c)/(p - s) - stock - pipeline)')
para('The implementation adds a percentage-point adjustment and clips the probability to [0.05, 0.98]. It uses order statistic floor(31 x probability) with zero indexing. With weekly reviews, demand until the next possible replenishment spans lead time plus one week, truncated at season end. Each store orders independently. This assumes unconstrained supply.')
h('Scenario construction')
para('Use 32 stratified posterior draws and conditional survival S(a)/S(t) for future week a. Approximate Poisson counts by rounded nonnegative Gaussian draws with equal mean and variance. Current shocks persist. Future substitution is omitted. Reusing random numbers across settings reduces comparison noise. Small counts and abrupt changes can still bias the tail.')
h('Pricing and retirement')
para('From week 3 enumerate feasible permanent discounts of 0%, 15%, 30% and 45%. For remaining inventory B including transit, approximate sales as min(B, full-price scenario demand times (1-d)^(-elasticity)). Maximise mean discounted receipts plus unsold units times residual value less INR 4 per remaining week. Purchase cost is sunk for existing inventory.')
para('Discounting cancels the proposed reorder and prevents future replenishment. From week 4 retire a store-style permanently if expected remaining full-price gross margin at reorder cost is below INR 1,800. Existing stock can still sell. The hurdle is illustrative. Pricing ignores arrival timing and the option to reorder. This sequential rule has no global optimality guarantee.')
page('An auditable example and comparison','04    /    Worked calculation and protocol')
h('One period by hand')
para('Demand is 10, 20 or 30 with probabilities 0.2, 0.5 and 0.3. Price is 100, cost 60 and salvage 20. Omit holding cost. Underage and overage both cost 40, so the critical ratio is 0.5. Cumulative probability rises from 0.2 to 0.7 at 20. Choose 20.')
table([['Buy','D = 10','D = 20','D = 30','Expected'],['10','400','400','400','400'],['20','0','800','800','640'],['30','-400','400','1,200','480']],[52,155,252,349,456])
para('For Q = 20 and D = 10, receipts of 1,000 plus recovery of 200 exactly cover cost of 1,200. For Q = 30, expected contribution is -80 + 200 + 360 = 480. This miniature isolates the one-period theorem.')
h('Trace the actual engine')
para('Seed 41, Box tee in Saket. Launch 101 and sell 27, leaving 74. Week 2 target is 94, so order 20 for week 4. After 19 sales, week 3 opens at 55 with 20 in transit. The target is 87, hence buy 12. Only 27 are available in week 6 and all sell. The planner observes a lower bound of 27. The simulator records 54 requested.')
h('Comparators and sample separation')
para('Seasonal rounds expected full-price demand, including survival, once per store-style. Reactive orders through week 8 using a 15% buffer on the last three available sales weeks, with the launch forecast as fallback. Both mark down 15% in week 9 and 30% in week 11. These policies differ in several decisions, so gains cannot be attributed to Bayesian learning alone.')
para('Development uses seeds 41-140. Evaluation uses 10001-10500. Stress tests reuse 20001-20100 across settings. Within each seed, policies share latent shocks and count random streams. Realised demand can differ through price and availability.')
page('Higher mean contribution, uneven wins','05    /    Results and uncertainty')
results()
para('Holdout means above are rounded to pieces. Contribution is in INR lakh. Relative to Seasonal the mean difference is +3.106 lakh. A paired normal approximation, mean difference plus or minus 1.96 times its sample standard error, gives [2.666, 3.547] lakh. Against Reactive the estimate is +7.671 lakh [7.417, 7.925]. These intervals measure Monte Carlo uncertainty conditional on this simulator.')
box('Joint success versus Seasonal = 210/500. Approximate 95% Wilson interval 37.8-46.4%.')
para('Adaptive increased receipts by about INR 5.58 lakh versus Seasonal. Expenses rose INR 1.91 lakh and recovery fell INR 0.56 lakh. Less stock alone did not pay the bills. Better sales more than covered flexible sourcing. Against Reactive the joint win count was zero.')
h('Development sensitivity to quantile adjustment')
table([['Points','Produced','Lost units','Mean lakh','P10 lakh']]+[[r['risk']]+[f"{float(r[k]):,.0f}" for k in ('made','lost')]+[f"{float(r[k])/1e5:.2f}" for k in ('profit','p10')] for r in rows if r['label']=='development' and r['policy']=='Adaptive'],[52,153,254,350,461])
para('The -15 point setting was chosen after early exploratory simulations. It also maximises mean contribution in this grid under an illustrative 6,100-unit mean ceiling. This is a retrospective rationale. Holdout production exceeded that ceiling by 40 pieces. A binding cap needs an explicit allocation constraint. P10 is the empirical tenth percentile of seasonal contribution.')
page('Failures, threats and next tests','06    /    Robustness and limitations')
stress()
para('Each row compares with Seasonal over 100 paired seeds. Gain is incremental contribution in INR lakh. Demand and rival interventions start in week 5. All other settings stay at defaults. The slow case gives a gain near INR 5,730 with a 95% half-width around INR 101,579. The sign is uncertain.')
h('Failure mechanisms')
para('A high rush fee taxes much of the adaptive buy. Longer lead time increases exposure before new information can help. At -30 percentage points in development, buying too little lost contribution relative to Seasonal. At zero adjustment, adaptive made more units. Choosing a flattering comparison would conceal these failures.')
h('What remains unresolved')
para('Can a constrained allocator shift a fixed factory budget to higher marginal returns? Does the posterior remain calibrated after trend collapse? Test quantile coverage on uncensored holdouts, compare against a joint price-order optimiser and isolate each component by ablation. Refit survival with right-censored lifetimes and estimate elasticities using randomised prices or credible exogenous variation.')
para('This is a simulation study with known structure, not empirical evidence for a brand. Real supply contracts, returns, cross-channel spillovers and carbon impacts need separate data. Validate in shadow mode before a cluster-randomised pilot. See study.js, experiments.csv, ledger.csv and the executable notebook for replication.')
save('Technical-Paper')

