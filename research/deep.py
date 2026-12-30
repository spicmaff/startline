"""Historical excerpt. See research/README.md for dependencies and provenance."""

class Joint(nn.Module):
 def __init__(self,body):
  super().__init__()
  self.body=body;self.body.head[-1]=nn.Identity()
  self.outputs=nn.Conv1d(96,5,1)
  self.adapt=nn.Sequential(nn.Conv1d(96,12,1),nn.GELU(),nn.Conv1d(12,96,1))
  nn.init.zeros_(self.adapt[-1].weight);nn.init.zeros_(self.adapt[-1].bias)
  self.left=nn.Conv1d(96,8,1);self.right=nn.Conv1d(96,8,1)
  self.gram=nn.Conv1d(8,1,1,bias=False);nn.init.zeros_(self.gram.weight)
  self.spatial=nn.Conv1d(96,1,5,padding=2);nn.init.zeros_(self.spatial.bias);nn.init.zeros_(self.spatial.weight)
  nn.init.constant_(self.outputs.bias,-7)
 def forward(self,x,mask,ablate=''):
  h=self.body(x)
  h=h+self.adapt(h)
  a=self.left(h[:,:,:-2]);b=self.right(h[:,:,2:])
  grammar=fn.pad(self.gram(torch.tanh(a)*torch.tanh(b)),(1,1))[:,0,K:-K].float()
  rho=self.spatial(h)[:,0,K:-K].float().clamp(-4,4)
  dep,pres,lograte,g1,g2=self.outputs(h)[:,:,K:-K].float().unbind(1)
  if ablate=='gram':grammar=grammar*0
  if ablate=='space':rho=rho*0
  lograte=lograte.clamp(-18,14)
  rate=lograte.exp();num=(rate*rho.exp()*mask).reshape(len(x),-1,256).sum(-1)
  den=(rate*mask).reshape(len(x),-1,256).sum(-1)
  off=((num+1e-14)/(den+1e-14)).log().repeat_interleave(256,-1)
  delta=rho-off
  return dep+grammar+.25*delta,pres+grammar,lograte+delta,g1,g2

def loss(result,y,m):
 dep,pres,z,g1,g2=result
 n=m.sum().clamp(min=1)
 def b(a,t):return (fn.binary_cross_entropy_with_logits(a,t,reduction='none')*m).sum()/n
 detected=(y>0).float()
 total=b(dep,.5*(detected+1-.875**y))+.35*b(pres,detected)+.15*(b(g1,1-.96875**y)+b(g2,1-.5**y))
 total=total+.04*((z.exp()-y*z)*m).sum()/n
 for size in (32,128,512,1024):
  s=(z.exp()*m).reshape(len(y),-1,size).sum(-1)
  u=(y*m).reshape(len(y),-1,size).sum(-1)
  total=total+.003*((s-u*s.clamp_min(1e-12).log()).sum()/n)
 return total

def deploy(i):
 k=J(folder(i)/'deep.json')['chosen']
 if k=='ensemble':
  a=predict(make(i,'seed2',False));b=predict(make(i,'joint',False))
  return lambda x,m:(a(x,m)+b(x,m))*.5
 return predict(make(i,k,False))
