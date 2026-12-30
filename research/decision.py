"""Historical excerpt. See research/README.md for dependencies and provenance."""

def order(i):
 recipe=J(folder(i)/'oof.json')['chosen']
 return [('CNN',.6),('presence',.6),('count',.6),('U0',.45),('U0',.75),('recipe',float(recipe.split('@')[1])),('wide',.6),('bag',.6),('deep',.6)]

def decide(i):
 d=folder(i);base=J(root(i)/'train_U0_metrics.json');tests=[]
 chosen=None
 for k,p in order(i):
  s=J(d/('score_'+k+'.json'))['results'][str(p)]
  c=compare(s['values'],base);assert c==s['comparison']
  vals=[v for v in c['omitted_deltas'] if v is not None];n=len(vals)
  ci=None
  if n>=2 and c['delta'] is not None and n==len(base['omit']):
   width=np.std(vals,axis=0)*np.sqrt(n-1)*student.ppf(.975,n-1)
   ci=np.column_stack([np.array(c['delta'])-width,np.array(c['delta'])+width]).tolist()
  tests.append(dict(key=k,p=p,full=s['values']['full'],delta=c['delta'],passed=c['passed'],informative=n,jackknife95_descriptive=ci))
  if chosen is None and c['passed']:chosen=[k,p]
 return dict(chosen=chosen or ['U0',.6],base=base['full'],tests=tests,scope='exploratory DEV, clustered leave-one-record-out sensitivity, no selection correction')
