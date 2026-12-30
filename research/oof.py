"""Historical excerpt. See research/README.md for dependencies and provenance."""

def extra(h,m):
 p=expit(h@m['p'][:-1]+m['p'][-1])
 a=h@m['coef'][:-1]+m['coef'][-1]
 a-=a.max(1,keepdims=True);a=np.exp(a);a/=a.sum(1,keepdims=True)
 vals=(a@m['table'])*p[:,None]
 return dict(wide=h@m['w'][:-1]+m['w'][-1],soft=link(.5*p+.5*vals[:,1]),low=link(.25*p+.75*vals[:,0]),high=link(.75*p+.25*vals[:,2]),multi=link(vals.mean(1)),gate=link(p))
