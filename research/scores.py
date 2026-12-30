"""Historical excerpt. See research/README.md for dependencies and provenance."""

def basic(h,cnn,w):
 return dict(U0=h@w[1,:-1]+w[1,-1],CNN=cnn,presence=h@w[0,:-1]+w[0,-1],count=h@w[2,:-1]+w[2,-1])

def views(v,r):
 z=v['U0'];p=v['presence'];c=v['CNN']
 if r in v:return v[r]
 if r=='avg':return (z+c)*.5
 if r=='geom':return (np.logaddexp(0,-z)+np.logaddexp(0,-c))*(-.5)
 if r=='prob':return expit(z)*.5+expit(c)*.5
 if r=='mix':return .5*z+.25*p+.25*c
 if r=='rank':return rankdata(z)+rankdata(c)
 if r=='bag':return .5*z+.25*c+.25*v['wide']
 raise ValueError(r)
