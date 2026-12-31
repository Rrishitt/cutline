import nbformat as nb,contextlib,io
book=nb.v4.new_notebook(metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}})
env={};count=0
def md(s):book.cells.append(nb.v4.new_markdown_cell(s))
def code(s):
 global count
 count+=1
 with contextlib.redirect_stdout(io.StringIO()) as buf:exec(s,env)
 book.cells.append(nb.v4.new_code_cell(s,execution_count=count,outputs=[nb.v4.new_output('stream',name='stdout',text=buf.getvalue())]))
md(r"""# Cutline / What is one more piece worth?
A pen-and-paper companion to the inventory simulator. Run all cells in Python 3 without packages. The optional last cell reads the repository experiment table.

## 1 · Choose a quantity before seeing demand
Suppose demand is 10, 20 or 30 with probabilities 0.2, 0.5, 0.3. Price is 100, cost 60 and salvage 20. Ignore carrying cost. The marginal gain is
$$ (100-60)(1-F(Q))-(60-20)F(Q). $$
This falls to zero at $F(Q)=0.5$. Cumulative mass is 0.2 at 10 and 0.7 at 20, so choose 20. At 20, low demand pays 1000 + 200 − 1200 = 0. Other outcomes pay 800. The expectation is 640.""")
code("""D=[10,20,30]
prob=[.2,.5,.3]
def value(q,d,p=100,c=60,s=20):
    return p*min(q,d)+s*max(0,q-d)-c*q
def expected(q):
    return sum(w*value(q,d) for d,w in zip(D,prob))
for q in D: print(q,[value(q,d) for d in D],expected(q))
assert max(range(41),key=expected)==20""")
md("""## 2 · Learn from a sellout
Two equally probable worlds have Poisson means 2 and 6. Selling all four pieces implies at least four requests. Compute P(D ≥ 4) by subtracting the first four masses from one. Compare with treating the count as exactly four.""")
code("""from math import exp, factorial
def pmf(k,m):return exp(-m)*m**k/factorial(k)
def posterior_high(likelihood):
    a,b=[.5*likelihood(m) for m in (2,6)]
    return b/(a+b)
exact=posterior_high(lambda m:pmf(4,m))
tail=posterior_high(lambda m:1-sum(pmf(i,m) for i in range(4)))
print(f'Exact count: {exact:.3f}  Sellout: {tail:.3f}')
assert tail>exact""")
md("""## 3 · Trend survival and forecast uncertainty
An item still trending at week 4 has probability S(6)/S(4) of surviving to week 6. With 14% residual appeal, expected demand scales by 0.14 + 0.86 times this probability. Simulate the entire distribution, because its mean cannot reveal downside risk.""")
code("""from random import Random
r=Random(41)
S=lambda t:exp(-(t/8)**2)
live=S(6)/S(4)
def poisson(m):
    prod=1; k=0
    while True:
        prod*=r.random()
        if prod<=exp(-m):return k
        k+=1
samples=sorted(poisson(30 if r.random()<live else 4.2) for _ in range(10000))
print('Survival',round(live,3),'Mean',round(sum(samples)/len(samples),2))
print('P10 / P50 / P90',[samples[i] for i in (999,4999,8999)])""")
md("""## 4 · Place orders where they matter
Seed 41, week 3, Saket box tee. Target 87 minus 55 opening minus 20 already due leaves 12. The engine assumes unlimited capacity. As an extension, try splitting 3 units between two stores when supply binds. With separable concave expected profits, each next unit goes to the largest remaining marginal gain.""")
code("""print('Order',max(0,87-55-20))
gains=[[70,30,10],[60,50,5]]
allocation=[0,0]
for _ in range(3):
    j=max(range(2),key=lambda j:gains[j][allocation[j]])
    allocation[j]+=1
print('Constrained example',allocation)""")
md("""## 5 · A discount changes both margin and volume
Under constant elasticity 2, a 15% discount multiplies demand by 1/0.85². Value 30 pieces already paid for. Recover 9 per unsold item and ignore holding. Vary stock to see why price cuts can destroy value when inventory is scarce.""")
code("""def clearance(stock,d):
    sold=min(stock,20*(1-d)**-2)
    return 100*(1-d)*sold+9*(stock-sold)
for stock in (15,30,60):
    values={d:round(clearance(stock,d),2) for d in (0,.15,.3,.45)}
    print(stock,values,'best',max(values,key=values.get))""")
md("""## 6 · Different questions, different denominators
Use the holdout results. The confidence interval describes uncertainty about the average difference conditional on the simulation. It cannot predict a single real retailer's profit. The joint win rate counts strict improvements in both outcomes on the same seed.""")
code("""from pathlib import Path
import csv
if Path('experiments.csv').exists():
    with open('experiments.csv') as f:
        a,b,c=[row for row in csv.DictReader(f) if row['label']=='validation']
else:
    a=dict(made=6140.298,profit=6278282.0634)
    b=dict(made=6300,profit=5967643.116,gap=310638.9474,margin=44047.6176,both=.42)
    c=dict(made=5525.38,profit=5511185.771,gap=767096.2924,margin=25396.2813,both=0)
for benchmark in [b,c]:
    print('Change in production and contribution',*[f'{float(a[k])/float(benchmark[k])-1:+.2%}' for k in ('made','profit')])
    gap,margin=float(benchmark['gap']),float(benchmark['margin'])
    print('Mean gap interval',round(gap-margin),round(gap+margin),'Joint wins',round(float(benchmark['both'])*500))""")
md("""## Defend the model
Why can fewer leftovers coexist with more manufacturing? More sales absorb the difference. Why can a sellout be misleading? Stock truncates observations. Why avoid causal claims? The demand process uses assumed elasticities and the benchmarks change several decisions together. Re-run the experiment with a slower supplier before pitching a pilot.""")
nb.validate(book);nb.write(book,'Intuition.ipynb')
