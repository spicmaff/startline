"""Historical excerpt. See research/README.md for dependencies and provenance."""

def pack(f):
 x=np.memmap(f,mode='r',dtype='f4')
 n=len(x);assert 0<n<2**32
 while mem()<8*n/2**30+7:time.sleep(30)
 q=np.empty(n,np.uint64);valid=n
 for a in range(0,n,500000):
  r=x[a:a+500000].copy();r[r==0]=0
  assert not np.isnan(r).any() and not np.isposinf(r).any()
  valid-=int(np.isneginf(r).sum())
  u=r.view('u4')
  v=np.where(r<0,u,~(u^np.uint32(1<<31))).astype('u8')
  q[a:a+len(r)]=(v<<32)|np.arange(a,a+len(r),dtype='u8')
 return q,valid

def level(rank,p,valid):
 return np.where(rank<=valid,np.rint(1e5*np.exp(-p*np.log(rank.astype(float)))),0).astype('i4')
