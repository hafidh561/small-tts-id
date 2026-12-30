# small-tts-id, Indonesian adaptation of small-tts (Vox Lilt). One character per phone, space for silence.
P = ' iIeaAOoUuV@REywrlmnNszSZfvTDhpbtdkgYWQBC'
V = 'iIeaAOoUuV@REYWQ'

def table(s):
  return dict(pair.split(':') for pair in s.split())

# Pengecualian kamus: terutama e-taling (e), kata serapan, dan diftong/hiatus khusus.
words = table("""
agen:Agen ai:EY aneh:Aneh area:AreA bebas:bebAs beda:bedA bela:belA bengkel:beNkel
besok:besok bebek:bebek becek:beBek cetak:BetAk daerah:dAerAh desa:desA desain:desAin
desember:desemb@r detail:detAil dewa:dewA dewasa:dewAsA efek:efek ekor:ekor
ekonomi:ekonomi eksis:eksis elegan:el@gAn elemen:el@men email:imel empat:empAt enak:enAk
energi:en@rgi era:erA eropa:eropA es:es esok:esok etika:etikA evaluasi:efAluAsi
fase:fAse februari:februAri file:fYl film:fil@m fonem:fonem generasi:gen@rAsi
hebat:hebAt hemat:hemAt hewan:hewAn hotel:hotel ide:ide ideal:ideAl indonesia:indonesiA
internet:int@rnet jendela:C@ndelA kafe:kAfe kalau:kAlW kereta:k@retA kesehatan:k@sehAtAn
kode:kode koleksi:koleksi komputer:komput@r koneksi:koneksI konsep:konsep kreatif:kreAtif
lebar:lebAr leher:leh@r lewat:lewAt medan:medAn media:mediA mei:mei meja:meCA memang:memAN
memori:memori mental:mentAl merah:merAh mereka:m@rekA merdeka:m@rdekA metode:metode
meter:met@r mewah:mewAh model:model modern:mod@rn momen:momen nenek:nenek november:nofemb@r
objek:obCek oktober:oktob@r oleh:oleh operasi:operAsi paket:pAket pendek:pendek perak:perAk
periode:periode pesta:pestA peta:petA populer:popul@r presiden:presiden proyek:proyek
reaksi:reAksi real:reAl rela:relA rencana:r@nBAnA respon:respon restoran:restorAn rute:rute
saudara:sWdArA sehat:sehAt sektor:sektor sepak:sepAk sepeda:s@pedA september:septemb@r
serius:serius sintesis:sintesis sore:sore sukses:sukses target:tArget teknik:teknik
teknologi:teknologi teks:teks telepon:telepon tema:temA tempe:tempe tempo:tempo
teori:teori teras:terAs teh:teh tipe:tipe tts:tities versi:fersi video:fideo
deh:deh eh:eh eksekutif:eksekutif kakek:kAkek kue:kue merek:merek offline:oflYn online:onlYn pempek:pempek
""")

rules = table("""
ai_:Y au_:W oi_:Q ng:N ny:ny sy:S kh:h dz:z e_:e
a:A b:b c:B d:d e:@ f:f g:g h:h i:i j:C k:k l:l m:m
n:n o:o p:p q:k r:r s:s t:t u:u v:f w:w x:ks y:y z:z
""")

PREFIXES = (
  ('meng','m@N'),('meny','m@ny'),('mem','m@m'),('men','m@n'),('me','m@'),
  ('peng','p@N'),('peny','p@ny'),('pem','p@m'),('pen','p@n'),('per','p@r'),
  ('ber','b@r'),('ter','t@r'),('di','di'),('ke','k@'),('se','s@'),
)

def read(w):
  if w in words: return words[w]
  for suf,ph in (('nya','nyA'),('lah','lAh'),('kah','kAh'),('pun','pun')):
    if len(w)>len(suf)+2 and w.endswith(suf):
      return read(w[:-len(suf)])+ph
  for suf,ph in (('kan','kAn'),('ku','ku'),('mu','mu'),('an','An'),('i','i')):
    if len(w)>len(suf)+2 and w.endswith(suf) and w[:-len(suf)] in words:
      return read(w[:-len(suf)])+ph
  for pre,ph in PREFIXES:
    if len(w)>len(pre)+2 and w.startswith(pre) and w[len(pre):] in words:
      return ph+read(w[len(pre):])

  # Longest match first. The underscore marks a word ending.
  out = ''
  w += '_'
  while len(w)>1:
    a,b = w[0],w[1]
    n = next((k for k in (3,2) if w[:k] in rules),1)
    if n>1: p = rules[w[:n]]
    elif a=='e' and b in 'aiou': p = 'e'
    elif a=='o' and b not in 'aeiou_': p = 'O'
    else:
      p = rules.get(a,'')
      n += a==b and a not in 'aeiou'
    out += p
    w = w[n:]
  return out

def phones(ws):
  result = []
  weak_words = 'di ke dari yang dan atau untuk pada dengan dalam ini itu adalah sebagai oleh juga sudah akan telah tidak belum bisa dapat harus sangat lebih masih saja pun lah kah nya'.split()
  for j,w in enumerate(ws):
    p = read(w)
    vs = [i for i,c in enumerate(p) if c in V]
    # Penultimate stress for Indonesian; shift to final vowel if penultimate is schwa.
    if len(vs)>=2:
      k = vs[-1] if p[vs[-2]]=='@' else vs[-2]
    else:
      k = vs[0] if vs else 0
    weak = w in weak_words
    for i,c in enumerate(p):
      def dist(x): return abs(x-i)+.3*(x<i)
      stress = abs(k-i)<=2 and p[k]!='@' and all(dist(x)>=dist(k) for x in vs[-4:])
      result.append((P.index(c),(i==0)-.5,(i+1==len(p))-.5,stress-.5,j==len(ws)-1,weak,i==k,j))
  return result

def phrases(text):
  ws = []
  w = ''
  for c in text.lower().strip()+'.':
    if 'a'<=c<='z':
      w += c
    elif c not in "'’":
      ws.extend(w[i:i+80] for i in range(0,len(w),80))
      w = ''
      if c in '0123456789':
        ws.append('nol satu dua tiga empat lima enam tujuh delapan sembilan'.split()[int(c)])
      if ws and (c in '.,!?;:\n' or len(ws)>28):
        yield ws,c
        ws = []

# Hand-built Indonesian acoustic & prosody weights (formant physics, no training).
def unpack(data,freq):
  lut = []
  for i,n in enumerate(freq):
    lut.extend([(i-31,n,len(lut))]*n)
  state = 0
  stream = iter(data)
  def row(size):
    nonlocal state
    out = []
    for _ in range(size):
      while state < 1<<24:
        c = next(stream)
        state = state*92 + c-33-(c>34)-(c>92)
      block,offset = divmod(state,4096)
      value,n,start = lut[offset]
      state = block*n+offset-start
      out.append(value)
    return out
  return [[row(n) for _ in range(m)] for m,n in ((210,44),(40,44),(41,40),(141,18))]

A,U,O,H = unpack(
 b"#)6vXh1,fB/Mr86h@KWcsL,<is+^&h=YozvcD4=7aEPq<{jJE&[75j.@g%7reW6:}1/:=o,=*-MUw$F9=kC=+L`n6'dZZ!GM=SD;m)Rr9rvhSVy1N~jKYRNq"
 b"(s*e&ViK4]<D.klm%c7%hviA<4~>l8G[x;zHDHAPK;,gu&X<LHEGm!6bm?EA]TYg}CIju1F#4}NxH~5`$5?b1&)EGd5c_1lyuBT09@I3;>sZ8*_dRml[y3f["
 b"Z%?G?KBe%0_<]BoNR:rvR(+r01]#|d-H|W05>v#sOZs)}mMy%sMs$mC?59I.rNB^?q4jiw^?i{|7iq^'j.*9$4!*|69<O:]YRhJ|Vq1`kS5=!,-w24)hYZqI"
 b"5^l.0Msr</0kI6r2?W&SG|DnmD%?RHNVTjA_J!K9!={[|gR{xQPUHt{d%w0E9w-#QswqrS7*lLrBH;$y`g0Il4VO5wP[T2I+c([?(+cf`+rdj.:*n*UD8~BZ"
 b"=XDer:5X2w~q/=g/m8Zk0UudZY3m!%wq{h&q1&1!tVpP8UmE2.ZclC8<zt<]-@be+#y3-<AEQrZZl:2>AAg3@:0:coxw(TKc?Bgy<D(;7Bv0*{]G!@3Fv@73"
 b"y%Y^doJq?NhQrFGJ&))i[:MFtf@8M~o]=a&N5^1%M;}b^6CY/.^'Gy^fP6GS$yo3aB)TVrFj3i&]?ne@42:X6NEsepu7~0XkGl48S*Hdgos.2exw~<4m'g5u"
 b"Kp5QiaE6G-rk*b>^qR|GoooFK%XT{R6WKjp*N]IIL{orMkSY6hm:aY72MDFbq&b%nEJYN0Ojp.OF_#zVn:4Vn(|KN>a+r.Qn~1T!d_KJ50YX9DGy*W*5U-H^"
 b"Qnj.0'j8.eny&]8`1!_6@m7~FaFM&,uT<%idQQh-*:C~gJ9G'/paq}B/QHKO@I7*^ZI=uJxw:$W=aDj,@=;Z;FwaDEu4Wm#@*?Y_Hw#nw<H;yE^`!v4N/pC6"
 b">ed}I5ge~7CsEaS@Ps0/L6y26VmDH5:BEO'$Kx9Ni#mU)'p;.CJ}{_j5!>@qkB-y-?x]HvU8tyulre$c;M-[:M*g_UjT<|GV=ZBv)JZ<w~|ZXyzinc&Nm5O="
 b"RRTkg@szZlRKW7_f^nx?c137tWrH#~]<YcmF?K>*ZU7vhu~W=hBfUUX(<q-5l6&v.ft+CW$S2^Qa?:U_uo1)Y<0&7^LLg4i&'3JJ}7s:n5|M}{95mh%-}DzY"
 b"e1K9ZQ5=W*nCsfnAsL}dfLNZHp;R^1[<hjq$#-`R}r}+'o(cWZg)J{]e[K/oU7&l(hm:7O$J3qj|Tw%e||<h4`u63>$|H@fZuKVTv*{aGpcsB/YncW$#Vx~B"
 b"9Lm%Y2MZM@s!hbPt~H)5%bS@+{-'G![-%xawNAdq@+1&:)O$nal=k/S`C[t}pdco5OT*FPd:bfkICQof^7Qm1iIa=1^|DTwB*$OMD]KSWmFwK-zt@OU[Y?P9"
 b"PC!z#pdjs5[],KB;m,vm>0&jul_Z|eCZo!MSVs_Z0|$|kGS4Kr'o&C8%mubps$AAFi,e.dMQ]zN)(%h^tAgi&;(#_#QK&FJthK.t`s+i<*_P]-81g9)Ec~2|"
 b"M>^fa-N#n)w9:CPcuROYdt^bJfho|G?b?z>a5{.i(v=:b#2Ve)Mb^u>9!_,LI!o=HFTn?NAj`lz-nP[SuI4)#>UiY7N'UP.NEs=%Gc~WsY6V=bjVr+n&#q]."
 b"H!,>N,HoM8R^]+_.QnnZ$tJqClh>1A(qxe~,FV!/a8+-YNTpos8re7$TVNF#7(j*!~U57rP^I9w$evm%zSxxQo-]eSrvap2.,'oIfPJg>OYc{O/i[<M}d1Zj"
 b":sW_~wO/%2/12Wr!!k|VB,}j2/I)HlL]JYq$(B<^^<6?KUO~guozdb'(BL/*Rr0}Bq%Vdv0Z=Kz.%9Fb<J~!SAfdTgDgTXPive;j2FCV|JW'1BNw}hz2aKpd"
 b"#||*@~wXls~gK0n:x[)~,C_pqX(Gc'~p*R7:gi'CHE9Vs,UW7kIwa='[sKX3j</=/S8p60]@6Cp|MbXp~:tluxR;1uYo}LMZquQs$1!gw9YO&|jQh)C{Vm`|"
 b"N8;4]RcpO#HifvWNDt%qO#$':Fx>hZ$=Cv?&.`[$W~/sGT`m.xB'MIKtCTVM,t'!dF!RJO[]Js=A9[}]JSy:?jQ[{/P&eYvE9_b{D'N(}-qyWRaE[EGY@oGg"
 b"OY%1A{cYs@6yFC/g%~N`c~a7{`/dGqr9PW5K&jT$@@FBb|o;7O<2cernDA&S$vBwH!qSV.>iG~*)jU[wcu`!&T:).+i+_ndWOX<*1+SB$]wX&tgA9+aZ9yd`"
 b"bq.6BTdL(CJ[<M'#UU]+w'TF^=p(9xMHdane[}h>z'v{dgTTyQ-HQwR!uD]{j%^IyIl6wKkv[!o5Ug1v$tZ4)|?FAHFAv?7Y@K3w2kM2I9b)ezst6gi@~gG|"
 b"d_l894o/W2:zN%,|N8aqzyCTq2LdH0VjHNcotXr0$v]d%ch};3k=FD{{6vP1O5~`FSR5[-8#$nyGr%ra_r$khRf,_zGed-ujC'gU;yx:~D0}kc)md'v]N__P"
 b"N-?1gMZM@s!hbPt|~;jO1>R[E!@,|qjL'vx{!tBDv/a66&sj{+D.,h4f.(*m[&1paI'h}E*A?QettX{f}cbJ:GOuN2[sY>tY@%zb0szjVf0+I{wdsS'@NvWC"
 b"1X,LF~^aXBpM-QT<e6mN$IzX4'gAArsatJKD5=KA{&%Urck4$y8&NHNXbXjW`{$<p0Pxp1/t%uU#I'4y76a/}Gq3Fi;;9W`<JP/*,5oK`&|:<wo4y,`6n:L_"
 b"?OL7#jwPi|9xESQ)Pb-e>Cds&%C5(uxRJvg+EmFs$OJm:c)VPT7,_4ZYJv`/7mSRiT8R5lWL?y]Q4%t7W&G@K!T!~Q|e;HR#A|Y0,s;$]X*x2:*UGK^Nmx7;"
 b"1KA*|)9'o;s[xPgR7.#O^Eh>l)4evp;Wl6Q*RMK4SV<WAWy(@$bR7>Bv9^m#_z].|NhgZt)d*usnFuI-bOhD-V,h14st'zFhX{1ge$X8Z&$9G.bjrYdX}Nk9"
 b"@?;RelGQBED6|PLOH<n{?gj%u/5dn(*1S`>%&,z!]hiaw3[Z+N}{.5v}~;6OE<czyKP*+nLc(9>^mT%AKKfW_%_QN`5:prWgvN8*93-_-9GA%I-RO[x6bFBk"
 b"jSUAY53w._,cx/B~#7mt%iF$ig1QSu8vpVE]JjBm__K]8#RU`e{Vy!]*4|zn*Gy4<7U2_9}(Nu`<>D!gM6IzO?9O/=7E.(cerGJ1MoYs>i[*.2mnd,m&g2+="
 b"?Zq>UaB<fl",
 [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 54, 3, 1, 2, 5, 4, 9, 15, 32, 92, 91, 3303, 140, 73, 48, 22, 21, 26, 19, 13, 7, 6, 21, 10, 4, 3, 32, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1])

def dot(x,y): return sum(a*b for a,b in zip(x,y))
def tanh(x): return 2/(1+2.718281828**(-2*x))-1

# One duration and two pitch targets per phone. Each frame is 5 ms.
def plan(ws,punc):
  ps = phones(ws)
  spans,pitch,beats = [],[],[]
  for i,(c,b,e,s,last,weak,peak,j) in enumerate(ps):
    l = ps[i-1][0] if i else 0
    d = len(ps)-1-i
    r = ps[i+1][0] if d else 0
    q = punc=='?'
    g = (b,e,s,last,weak,peak,j==0,i/len(ps)-.5,1/(1+i*.4),1/(1+d*.4),
         d<3,q,q/(1+d*.3),P[c] in V,1)
    h = [tanh((x+y+z+dot(g,t))/16) for x,y,z,*t in zip(H[c],H[41+l],H[82+r],*H[123:-3])]
    logdur,a,u = [dot(h,k)/16 for k in H[-3:]]
    n = max(6,min(47,round(16*2**(logdur/1.7)*(1-.14*weak)+1.5)))
    spans.append((l,c,r,b,e,s,n,weak))
    if peak and not weak: beats.append((len(pitch)+n*.47,(1j**(j*1.38)).real))
    pitch.extend(a+(u-a)*((k+.5)/n-.26)*2 for k in range(n))

  size = len(pitch)
  for _ in range(3):
    x = pitch[:1]*6+pitch+pitch[-1:]*6
    pitch = [sum(x[j:j+13])/13 for j in range(size)]
  for j,y in beats:
    for k in range(max(0,int(j)-61),min(size,int(j)+62)):
      pitch[k] += (.18+.41*y)*2.71828**(-((k-j)/25)**2)
  return spans,pitch

def predict(l,c,r,b,e,s,d,t):
  rows = (A[c],A[41+c],A[82+c],A[123+l],A[164+r],*A[205:])
  h = [tanh((x+y*t+w*t*t+u*(1-t)**2/4+v*(1+t)**2/4+.65*(b*a+e*f+s*g)+d*m+j)*2.2/15)
       for x,y,w,u,v,a,f,g,m,j in zip(*rows)]
  h = [tanh(dot(row,h)*1.45/15) for row in U]
  return [dot(row,h)*1.7/15 for row in O]

def spectrum(c,t,s,out):
  v = 0 if c in 'psSktTfhB' else min(1,max(0,out[0]/7+.5))
  x = [a-min((i+1)*.39+1.75,6.3) for i,a in enumerate(out[1:])]
  return v,x,(sum(4**a for a in x)**.5+.3)**(-.15)

def phrase(ws,punc):
  spans,pitch = plan(ws,punc)
  i = 0
  for l,c,r,b,e,s,n,weak in spans:
    # Approximate log2(n/17) on a small interval around 1.
    g,j = n/17,0
    while g<.7: g*=2; j-=1
    while g>1.4: g/=2; j+=1
    d = .46*(j+2.88539*(g-1)/(g+1))
    for k in range(n):
      t = (k+.5)/n
      left = len(pitch)-i
      f = 179+pitch[i]*20+4*(1j**(i*.036)).imag
      f += max(0,1-left/69)**1.6*(49 if punc=='?' else 24 if punc==',' else -8)
      v,x,rms = spectrum(P[c],t,s,predict(l,c,r,b,e,s,d,t*2-1))
      rms *= .87+.19*(1j**(i*.029)).imag**2
      rms *= (1-.24*weak+.094*pitch[i]+.1*s)
      yield min(259,max(117,f)),v,x,rms*(1-.55*max(0,1-left/32)**2)
      i += 1

def frames(text):
  pause = (183,0,None,0)
  yield from [pause]*20
  found = False
  for ws,punc in phrases(text):
    found = True
    yield from phrase(ws,punc)
    yield from [pause]*(31 if punc in ',;:' else 57)
  if not found: raise ValueError('expected Indonesian text or digits')

# 256-point FFT. Reuse the bit reversal and twiddles for every frame.
rev = [int(f'{i:08b}'[::-1],2) for i in range(256)]
stages = [[1j**(i*2/n) for i in range(n)] for n in (1,2,4,8,16,32,64,128)]
window = [(1j**(i/128)).imag for i in range(256)]

def fft(x):
  y = [x[i] for i in rev]
  for roots in stages:
    n = len(roots)
    for j in range(0,256,2*n):
      for i,z in enumerate(roots,j):
        a,b = y[i],z*y[i+n]
        y[i],y[i+n] = a+b,a-b
  return y

def bands():
  edges = [*range(0,3201,100),3500,3800,4150,4600,5200,5900,6700,7600,8000]
  i = 0
  for j in range(129):
    f = 16000*j/256
    while edges[i+1]<f: i += 1
    a = (f-edges[i])/(edges[i+1]-edges[i])
    yield i,1-a,a,.998-min(.31,.30*(f/3500)**2)-.54*min(1,(f/4800)**2)

bins = list(bands())

def filter_frame(w,prev,x,nxt,v):
  x = [a*.30+b*.4+c*.30 for a,b,c in zip(prev or x,x,nxt or x)]
  x = [x[0]-2]+x+[x[-1]-1.6]
  g = [x[i]*l+x[i+1]*h for i,l,h,_ in bins]
  # Fold the real cepstrum to get a minimum-phase filter.
  cep = fft(g+g[-2:0:-1])
  env = fft([cep[0]/256]+[m.real/128 for m in cep[1:128]]+[cep[128]/256]+[0]*127)
  sig = fft([a*b for a,b in zip(window,w)])
  band = [0]
  for i in range(1,129):
    a,b = sig[i],sig[-i].conjugate()
    q = bins[i][3]*v**.73
    band.append(((a+b)*q**.5-1j*(a-b)*(1-q)**.5)*2**env[i])
  return fft(band+[h.conjugate() for h in band[-2:0:-1]])

def speak(text):
  """Return signed 16-bit little-endian mono PCM at 16 kHz."""
  z,phase,step = 123,0,1
  w,y = [0j]*128,[0.]*256
  buf = []
  out = bytearray()
  for f,v,x,r in frames(text):
    buf = (buf+[(f,v,x,r)])[-4:]
    # Pack pulses and noise into the real and imaginary channels.
    for _ in range(80):
      z = z*48271%2147483647
      w.append((z/1073741824-1)*1.73205j)
      phase += f/16000
      if phase>=step:
        phase -= step
        step = 1+.008*(z/1073741824-1)
        t = phase*16000/f
        a = (16000/f)**.5*(.90+.20*z/2147483648)
        w[-1] += a*(1-t)
        w[-2] += a*t
    if len(buf)<3: continue
    _,v,x,r = buf[-3]
    if x:
      cur = filter_frame(w,buf[0][2],x,buf[-2][2],v)
      for i,a in enumerate(window): y[i] += a*cur[-i].real*r*80/256**2
    for a in y[:80]:
      a *= 1.74
      a = min(.995,max(-.995,a/(1+.18*a*a)))
      out.extend(int(a*31700).to_bytes(2,'little',signed=True))
    y = y[80:]+[0.]*80
    w = w[80:]
  return bytes(out)

def save(pcm):
  def u32(n): return n.to_bytes(4,'little')
  header = (b'RIFF'+u32(len(pcm)+36)+b'WAVEfmt '+u32(16)+b'\x01\0\x01\0'
            +u32(16000)+u32(32000)+b'\x02\0\x10\0data'+u32(len(pcm)))
  i = 0
  while True:
    name = 'voice'+(str(i) if i else '')+'.wav'
    try:
      with open(name,'xb') as f:
        f.write(header)
        f.write(pcm)
      return name
    except FileExistsError:
      i += 1

if __name__=='__main__':
  try:
    with open(0,'rb',closefd=False) as stdin:
      text = input('> ') if stdin.isatty() else stdin.read().decode()
    print(save(speak(text)))
  except (ValueError,EOFError) as error:
    raise SystemExit(str(error) or 'expected Indonesian text or digits')
