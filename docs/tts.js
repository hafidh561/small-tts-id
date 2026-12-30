// small-tts-id: offline Indonesian text-to-speech in pure JavaScript (1:1 port of tts.py).
// Zero external dependencies. Runs entirely client-side in any modern browser or Node.js.
(function (global) {
  "use strict";

  const P = " iIeaAOoUuV@REywrlmnNszSZfvTDhpbtdkgYWQBC";
  const V = "iIeaAOoUuV@REYWQ";

  function table(s) {
    const out = Object.create(null);
    for (const pair of s.trim().split(/\s+/)) {
      const i = pair.indexOf(":");
      out[pair.slice(0, i)] = pair.slice(i + 1);
    }
    return out;
  }

  const words = table(`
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
`);

  const rules = table(`
ai_:Y au_:W oi_:Q ng:N ny:ny sy:S kh:h dz:z e_:e
a:A b:b c:B d:d e:@ f:f g:g h:h i:i j:C k:k l:l m:m
n:n o:o p:p q:k r:r s:s t:t u:u v:f w:w x:ks y:y z:z
`);

  const PREFIXES = [
    ["meng", "m@N"], ["meny", "m@ny"], ["mem", "m@m"], ["men", "m@n"], ["me", "m@"],
    ["peng", "p@N"], ["peny", "p@ny"], ["pem", "p@m"], ["pen", "p@n"], ["per", "p@r"],
    ["ber", "b@r"], ["ter", "t@r"], ["di", "di"], ["ke", "k@"], ["se", "s@"],
  ];

  const WEAK_WORDS = new Set(
    "di ke dari yang dan atau untuk pada dengan dalam ini itu adalah sebagai oleh juga sudah akan telah tidak belum bisa dapat harus sangat lebih masih saja pun lah kah nya".split(" ")
  );

  const DIGITS = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split(" ");

  function read(w) {
    if (w in words) return words[w];
    for (const [suf, ph] of [["nya", "nyA"], ["lah", "lAh"], ["kah", "kAh"], ["pun", "pun"]]) {
      if (w.length > suf.length + 2 && w.endsWith(suf)) {
        return read(w.slice(0, -suf.length)) + ph;
      }
    }
    for (const [suf, ph] of [["kan", "kAn"], ["ku", "ku"], ["mu", "mu"], ["an", "An"], ["i", "i"]]) {
      if (w.length > suf.length + 2 && w.endsWith(suf) && w.slice(0, -suf.length) in words) {
        return read(w.slice(0, -suf.length)) + ph;
      }
    }
    for (const [pre, ph] of PREFIXES) {
      if (w.length > pre.length + 2 && w.startsWith(pre) && w.slice(pre.length) in words) {
        return ph + read(w.slice(pre.length));
      }
    }

    let out = "";
    let s = w + "_";
    while (s.length > 1) {
      const a = s[0];
      const b = s[1];
      let n = 1;
      if (s.slice(0, 3) in rules) n = 3;
      else if (s.slice(0, 2) in rules) n = 2;

      let p;
      if (n > 1) p = rules[s.slice(0, n)];
      else if (a === "e" && "aiou".includes(b)) p = "e";
      else if (a === "o" && !"aeiou_".includes(b)) p = "O";
      else {
        p = a in rules ? rules[a] : "";
        if (a === b && !"aeiou".includes(a)) n += 1;
      }
      out += p;
      s = s.slice(n);
    }
    return out;
  }

  function phones(ws) {
    const result = [];
    for (let j = 0; j < ws.length; j++) {
      const w = ws[j];
      const p = read(w);
      const vs = [];
      for (let i = 0; i < p.length; i++) {
        if (V.includes(p[i])) vs.push(i);
      }
      let k;
      if (vs.length >= 2) {
        k = p[vs[vs.length - 2]] === "@" ? vs[vs.length - 1] : vs[vs.length - 2];
      } else {
        k = vs.length ? vs[0] : 0;
      }
      const weak = WEAK_WORDS.has(w) ? 1 : 0;
      const lastVs = vs.slice(-4);
      for (let i = 0; i < p.length; i++) {
        const dist = (x) => Math.abs(x - i) + (x < i ? 0.3 : 0);
        const dk = dist(k);
        const stress =
          Math.abs(k - i) <= 2 && p[k] !== "@" && lastVs.every((x) => dist(x) >= dk) ? 1 : 0;
        result.push([
          P.indexOf(p[i]),
          (i === 0 ? 1 : 0) - 0.5,
          (i + 1 === p.length ? 1 : 0) - 0.5,
          stress - 0.5,
          j === ws.length - 1 ? 1 : 0,
          weak,
          i === k ? 1 : 0,
          j,
        ]);
      }
    }
    return result;
  }

  function phrases(text) {
    const out = [];
    let ws = [];
    let w = "";
    const s = text.toLowerCase().trim() + ".";
    for (let idx = 0; idx < s.length; idx++) {
      const c = s[idx];
      if (c >= "a" && c <= "z") {
        w += c;
      } else if (c !== "'" && c !== "\u2019") {
        for (let i = 0; i < w.length; i += 80) ws.push(w.slice(i, i + 80));
        w = "";
        if (c >= "0" && c <= "9") ws.push(DIGITS[c.charCodeAt(0) - 48]);
        if (ws.length && (".,!?;:\n".includes(c) || ws.length > 28)) {
          out.push([ws, c]);
          ws = [];
        }
      }
    }
    return out;
  }

  function unpack(data, freq) {
    const lutVal = new Int8Array(4096);
    const lutN = new Int16Array(4096);
    const lutStart = new Int16Array(4096);
    let pos = 0;
    for (let i = 0; i < freq.length; i++) {
      const n = freq[i];
      const val = i - 31;
      for (let k = 0; k < n; k++) {
        lutVal[pos] = val;
        lutN[pos] = n;
        lutStart[pos] = pos - k;
        pos++;
      }
    }
    let state = 0;
    let si = 0;
    function row(size) {
      const r = new Array(size);
      for (let k = 0; k < size; k++) {
        while (state < 16777216) {
          const c = data.charCodeAt(si++);
          state = state * 92 + c - 33 - (c > 34 ? 1 : 0) - (c > 92 ? 1 : 0);
        }
        const offset = state % 4096;
        const block = (state - offset) / 4096;
        const val = lutVal[offset];
        const n = lutN[offset];
        const start = lutStart[offset];
        state = block * n + offset - start;
        r[k] = val;
      }
      return r;
    }
    const shapes = [[210, 44], [40, 44], [41, 40], [141, 18]];
    return shapes.map(([m, n]) => {
      const mat = new Array(m);
      for (let i = 0; i < m; i++) mat[i] = row(n);
      return mat;
    });
  }

  // WEIGHTS_BEGIN
  const [A, U, O, H] = unpack(
    "#)6vXh1,fB/Mr86h@KWcsL,<is+^&h=YozvcD4=7aEPq<{jJE&[75j.@g%7reW6:}1/:=o,=*-MUw$F9=kC=+L`n6'dZZ!GM=SD;m)Rr9rvhSVy1N~jKYRNq" +
    "(s*e&ViK4]<D.klm%c7%hviA<4~>l8G[x;zHDHAPK;,gu&X<LHEGm!6bm?EA]TYg}CIju1F#4}NxH~5`$5?b1&)EGd5c_1lyuBT09@I3;>sZ8*_dRml[y3f[" +
    "Z%?G?KBe%0_<]BoNR:rvR(+r01]#|d-H|W05>v#sOZs)}mMy%sMs$mC?59I.rNB^?q4jiw^?i{|7iq^'j.*9$4!*|69<O:]YRhJ|Vq1`kS5=!,-w24)hYZqI" +
    "5^l.0Msr</0kI6r2?W&SG|DnmD%?RHNVTjA_J!K9!={[|gR{xQPUHt{d%w0E9w-#QswqrS7*lLrBH;$y`g0Il4VO5wP[T2I+c([?(+cf`+rdj.:*n*UD8~BZ" +
    "=XDer:5X2w~q/=g/m8Zk0UudZY3m!%wq{h&q1&1!tVpP8UmE2.ZclC8<zt<]-@be+#y3-<AEQrZZl:2>AAg3@:0:coxw(TKc?Bgy<D(;7Bv0*{]G!@3Fv@73" +
    "y%Y^doJq?NhQrFGJ&))i[:MFtf@8M~o]=a&N5^1%M;}b^6CY/.^'Gy^fP6GS$yo3aB)TVrFj3i&]?ne@42:X6NEsepu7~0XkGl48S*Hdgos.2exw~<4m'g5u" +
    "Kp5QiaE6G-rk*b>^qR|GoooFK%XT{R6WKjp*N]IIL{orMkSY6hm:aY72MDFbq&b%nEJYN0Ojp.OF_#zVn:4Vn(|KN>a+r.Qn~1T!d_KJ50YX9DGy*W*5U-H^" +
    "Qnj.0'j8.eny&]8`1!_6@m7~FaFM&,uT<%idQQh-*:C~gJ9G'/paq}B/QHKO@I7*^ZI=uJxw:$W=aDj,@=;Z;FwaDEu4Wm#@*?Y_Hw#nw<H;yE^`!v4N/pC6" +
    ">ed}I5ge~7CsEaS@Ps0/L6y26VmDH5:BEO'$Kx9Ni#mU)'p;.CJ}{_j5!>@qkB-y-?x]HvU8tyulre$c;M-[:M*g_UjT<|GV=ZBv)JZ<w~|ZXyzinc&Nm5O=" +
    "RRTkg@szZlRKW7_f^nx?c137tWrH#~]<YcmF?K>*ZU7vhu~W=hBfUUX(<q-5l6&v.ft+CW$S2^Qa?:U_uo1)Y<0&7^LLg4i&'3JJ}7s:n5|M}{95mh%-}DzY" +
    "e1K9ZQ5=W*nCsfnAsL}dfLNZHp;R^1[<hjq$#-`R}r}+'o(cWZg)J{]e[K/oU7&l(hm:7O$J3qj|Tw%e||<h4`u63>$|H@fZuKVTv*{aGpcsB/YncW$#Vx~B" +
    "9Lm%Y2MZM@s!hbPt~H)5%bS@+{-'G![-%xawNAdq@+1&:)O$nal=k/S`C[t}pdco5OT*FPd:bfkICQof^7Qm1iIa=1^|DTwB*$OMD]KSWmFwK-zt@OU[Y?P9" +
    "PC!z#pdjs5[],KB;m,vm>0&jul_Z|eCZo!MSVs_Z0|$|kGS4Kr'o&C8%mubps$AAFi,e.dMQ]zN)(%h^tAgi&;(#_#QK&FJthK.t`s+i<*_P]-81g9)Ec~2|" +
    "M>^fa-N#n)w9:CPcuROYdt^bJfho|G?b?z>a5{.i(v=:b#2Ve)Mb^u>9!_,LI!o=HFTn?NAj`lz-nP[SuI4)#>UiY7N'UP.NEs=%Gc~WsY6V=bjVr+n&#q]." +
    "H!,>N,HoM8R^]+_.QnnZ$tJqClh>1A(qxe~,FV!/a8+-YNTpos8re7$TVNF#7(j*!~U57rP^I9w$evm%zSxxQo-]eSrvap2.,'oIfPJg>OYc{O/i[<M}d1Zj" +
    ":sW_~wO/%2/12Wr!!k|VB,}j2/I)HlL]JYq$(B<^^<6?KUO~guozdb'(BL/*Rr0}Bq%Vdv0Z=Kz.%9Fb<J~!SAfdTgDgTXPive;j2FCV|JW'1BNw}hz2aKpd" +
    "#||*@~wXls~gK0n:x[)~,C_pqX(Gc'~p*R7:gi'CHE9Vs,UW7kIwa='[sKX3j</=/S8p60]@6Cp|MbXp~:tluxR;1uYo}LMZquQs$1!gw9YO&|jQh)C{Vm`|" +
    "N8;4]RcpO#HifvWNDt%qO#$':Fx>hZ$=Cv?&.`[$W~/sGT`m.xB'MIKtCTVM,t'!dF!RJO[]Js=A9[}]JSy:?jQ[{/P&eYvE9_b{D'N(}-qyWRaE[EGY@oGg" +
    "OY%1A{cYs@6yFC/g%~N`c~a7{`/dGqr9PW5K&jT$@@FBb|o;7O<2cernDA&S$vBwH!qSV.>iG~*)jU[wcu`!&T:).+i+_ndWOX<*1+SB$]wX&tgA9+aZ9yd`" +
    "bq.6BTdL(CJ[<M'#UU]+w'TF^=p(9xMHdane[}h>z'v{dgTTyQ-HQwR!uD]{j%^IyIl6wKkv[!o5Ug1v$tZ4)|?FAHFAv?7Y@K3w2kM2I9b)ezst6gi@~gG|" +
    "d_l894o/W2:zN%,|N8aqzyCTq2LdH0VjHNcotXr0$v]d%ch};3k=FD{{6vP1O5~`FSR5[-8#$nyGr%ra_r$khRf,_zGed-ujC'gU;yx:~D0}kc)md'v]N__P" +
    "N-?1gMZM@s!hbPt|~;jO1>R[E!@,|qjL'vx{!tBDv/a66&sj{+D.,h4f.(*m[&1paI'h}E*A?QettX{f}cbJ:GOuN2[sY>tY@%zb0szjVf0+I{wdsS'@NvWC" +
    "1X,LF~^aXBpM-QT<e6mN$IzX4'gAArsatJKD5=KA{&%Urck4$y8&NHNXbXjW`{$<p0Pxp1/t%uU#I'4y76a/}Gq3Fi;;9W`<JP/*,5oK`&|:<wo4y,`6n:L_" +
    "?OL7#jwPi|9xESQ)Pb-e>Cds&%C5(uxRJvg+EmFs$OJm:c)VPT7,_4ZYJv`/7mSRiT8R5lWL?y]Q4%t7W&G@K!T!~Q|e;HR#A|Y0,s;$]X*x2:*UGK^Nmx7;" +
    "1KA*|)9'o;s[xPgR7.#O^Eh>l)4evp;Wl6Q*RMK4SV<WAWy(@$bR7>Bv9^m#_z].|NhgZt)d*usnFuI-bOhD-V,h14st'zFhX{1ge$X8Z&$9G.bjrYdX}Nk9" +
    "@?;RelGQBED6|PLOH<n{?gj%u/5dn(*1S`>%&,z!]hiaw3[Z+N}{.5v}~;6OE<czyKP*+nLc(9>^mT%AKKfW_%_QN`5:prWgvN8*93-_-9GA%I-RO[x6bFBk" +
    "jSUAY53w._,cx/B~#7mt%iF$ig1QSu8vpVE]JjBm__K]8#RU`e{Vy!]*4|zn*Gy4<7U2_9}(Nu`<>D!gM6IzO?9O/=7E.(cerGJ1MoYs>i[*.2mnd,m&g2+=" +
    "?Zq>UaB<fl",
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 54, 3, 1, 2, 5, 4, 9, 15, 32, 92, 91, 3303, 140, 73, 48, 22, 21, 26, 19, 13, 7, 6, 21, 10, 4, 3, 32, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1]
  );
  // WEIGHTS_END

  function dot(x, y) {
    let s = 0;
    for (let i = 0; i < x.length; i++) s += x[i] * y[i];
    return s;
  }

  function tanh(x) {
    return 2 / (1 + Math.pow(2.718281828, -2 * x)) - 1;
  }

  function plan(ws, punc) {
    const ps = phones(ws);
    const spans = [];
    let pitch = [];
    const beats = [];
    for (let i = 0; i < ps.length; i++) {
      const [c, b, e, s, last, weak, peak, j] = ps[i];
      const l = i ? ps[i - 1][0] : 0;
      const d = ps.length - 1 - i;
      const r = d ? ps[i + 1][0] : 0;
      const q = punc === "?" ? 1 : 0;
      const g = [
        b, e, s, last, weak, peak, j === 0 ? 1 : 0, i / ps.length - 0.5,
        1 / (1 + i * 0.4), 1 / (1 + d * 0.4), d < 3 ? 1 : 0, q, q / (1 + d * 0.3),
        V.includes(P[c]) ? 1 : 0, 1,
      ];
      const h = new Array(18);
      for (let u = 0; u < 18; u++) {
        let acc = H[c][u] + H[41 + l][u] + H[82 + r][u];
        for (let gi = 0; gi < 15; gi++) acc += g[gi] * H[123 + gi][u];
        h[u] = tanh(acc / 16);
      }
      const logdur = dot(h, H[138]) / 16;
      const a = dot(h, H[139]) / 16;
      const uVal = dot(h, H[140]) / 16;
      const n = Math.max(6, Math.min(47, Math.round(16 * Math.pow(2, logdur / 1.7) * (1 - 0.14 * weak) + 1.5)));
      spans.push([l, c, r, b, e, s, n, weak]);
      if (peak && !weak) beats.push([pitch.length + n * 0.47, Math.cos((Math.PI / 2) * j * 1.38)]);
      for (let k = 0; k < n; k++) pitch.push(a + (uVal - a) * ((k + 0.5) / n - 0.26) * 2);
    }

    const size = pitch.length;
    for (let pass = 0; pass < 3; pass++) {
      const next = new Array(size);
      for (let j = 0; j < size; j++) {
        let sum = 0;
        for (let o = -6; o <= 6; o++) {
          const idx = Math.max(0, Math.min(size - 1, j + o));
          sum += pitch[idx];
        }
        next[j] = sum / 13;
      }
      pitch = next;
    }
    for (const [j, y] of beats) {
      const lo = Math.max(0, Math.floor(j) - 61);
      const hi = Math.min(size, Math.floor(j) + 62);
      for (let k = lo; k < hi; k++) {
        const diff = (k - j) / 25;
        pitch[k] += (0.18 + 0.41 * y) * Math.pow(2.71828, -(diff * diff));
      }
    }
    return [spans, pitch];
  }

  function predict(l, c, r, b, e, s, d, t) {
    const h1 = new Array(44);
    const t2 = t * t;
    const lm = ((1 - t) * (1 - t)) / 4;
    const rm = ((1 + t) * (1 + t)) / 4;
    const r0 = A[c], r1 = A[41 + c], r2 = A[82 + c], r3 = A[123 + l], r4 = A[164 + r];
    const r5 = A[205], r6 = A[206], r7 = A[207], r8 = A[208], r9 = A[209];
    for (let k = 0; k < 44; k++) {
      const acc =
        r0[k] + r1[k] * t + r2[k] * t2 + r3[k] * lm + r4[k] * rm +
        0.65 * (b * r5[k] + e * r6[k] + s * r7[k]) + d * r8[k] + r9[k];
      h1[k] = tanh((acc * 2.2) / 15);
    }
    const h2 = new Array(40);
    for (let k = 0; k < 40; k++) h2[k] = tanh((dot(U[k], h1) * 1.45) / 15);
    const out = new Array(41);
    for (let k = 0; k < 41; k++) out[k] = (dot(O[k], h2) * 1.7) / 15;
    return out;
  }

  function spectrum(c, _t, _s, out) {
    const v = "psSktTfhB".includes(c) ? 0 : Math.min(1, Math.max(0, out[0] / 7 + 0.5));
    const x = new Array(40);
    let powSum = 0;
    for (let i = 0; i < 40; i++) {
      const val = out[i + 1] - Math.min((i + 1) * 0.39 + 1.75, 6.3);
      x[i] = val;
      powSum += Math.pow(4, val);
    }
    return [v, x, Math.pow(Math.sqrt(powSum) + 0.3, -0.15)];
  }

  function* phraseFrames(ws, punc) {
    const [spans, pitch] = plan(ws, punc);
    let i = 0;
    for (const [l, c, r, b, e, s, n, weak] of spans) {
      let g = n / 17;
      let j = 0;
      while (g < 0.7) { g *= 2; j -= 1; }
      while (g > 1.4) { g /= 2; j += 1; }
      const d = 0.46 * (j + (2.88539 * (g - 1)) / (g + 1));
      for (let k = 0; k < n; k++) {
        const t = (k + 0.5) / n;
        const left = pitch.length - i;
        let f = 179 + pitch[i] * 20 + 4 * Math.sin((Math.PI / 2) * i * 0.036);
        f += Math.pow(Math.max(0, 1 - left / 69), 1.6) * (punc === "?" ? 49 : punc === "," ? 24 : -8);
        const [v, x, rms0] = spectrum(P[c], t, s, predict(l, c, r, b, e, s, d, t * 2 - 1));
        const sinMod = Math.sin((Math.PI / 2) * i * 0.029);
        let rms = rms0 * (0.87 + 0.19 * sinMod * sinMod);
        rms *= 1 - 0.24 * weak + 0.094 * pitch[i] + 0.1 * s;
        rms *= 1 - 0.55 * Math.pow(Math.max(0, 1 - left / 32), 2);
        yield [Math.min(259, Math.max(117, f)), v, x, rms];
        i += 1;
      }
    }
  }

  function* allFrames(text) {
    const pause = [183, 0, null, 0];
    for (let k = 0; k < 20; k++) yield pause;
    const list = phrases(text);
    if (!list.length) throw new Error("Expected Indonesian text or digits");
    for (const [ws, punc] of list) {
      yield* phraseFrames(ws, punc);
      const pad = ",;:".includes(punc) ? 31 : 57;
      for (let k = 0; k < pad; k++) yield pause;
    }
  }

  // 256-point Radix-2 FFT (precomputed bit-reversal, twiddles, sine window)
  const rev = new Uint8Array(256);
  for (let i = 0; i < 256; i++) {
    let r = 0;
    for (let b = 0; b < 8; b++) r = (r << 1) | ((i >> b) & 1);
    rev[i] = r;
  }
  const stages = [1, 2, 4, 8, 16, 32, 64, 128].map((n) => {
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const ang = (Math.PI * i) / n;
      re[i] = Math.cos(ang);
      im[i] = Math.sin(ang);
    }
    return [re, im, n];
  });
  const win = new Float64Array(256);
  for (let i = 0; i < 256; i++) win[i] = Math.sin((Math.PI * i) / 256);

  function fft(reIn, imIn) {
    const re = new Float64Array(256);
    const im = new Float64Array(256);
    for (let i = 0; i < 256; i++) {
      const r = rev[i];
      re[i] = reIn[r];
      im[i] = imIn[r];
    }
    for (const [tre, tim, n] of stages) {
      const step = 2 * n;
      for (let j = 0; j < 256; j += step) {
        for (let k = 0; k < n; k++) {
          const i = j + k;
          const zr = tre[k], zi = tim[k];
          const yr = re[i + n], yi = im[i + n];
          const br = zr * yr - zi * yi;
          const bi = zr * yi + zi * yr;
          re[i + n] = re[i] - br;
          im[i + n] = im[i] - bi;
          re[i] += br;
          im[i] += bi;
        }
      }
    }
    return [re, im];
  }

  const bins = (function () {
    const edges = [];
    for (let f = 0; f <= 3200; f += 100) edges.push(f);
    edges.push(3500, 3800, 4150, 4600, 5200, 5900, 6700, 7600, 8000);
    const out = [];
    let i = 0;
    for (let j = 0; j < 129; j++) {
      const f = (16000 * j) / 256;
      while (edges[i + 1] < f) i++;
      const a = (f - edges[i]) / (edges[i + 1] - edges[i]);
      const q = 0.998 - Math.min(0.31, 0.3 * Math.pow(f / 3500, 2)) - 0.54 * Math.min(1, Math.pow(f / 4800, 2));
      out.push([i, 1 - a, a, q]);
    }
    return out;
  })();

  function filterFrame(wRe, wIm, prev, curX, nxt, v) {
    const p = prev || curX;
    const nx = nxt || curX;
    const x = new Float64Array(42);
    for (let i = 0; i < 40; i++) x[i + 1] = p[i] * 0.3 + curX[i] * 0.4 + nx[i] * 0.3;
    x[0] = x[1] - 2;
    x[41] = x[40] - 1.6;

    const gRe = new Float64Array(256);
    const zeros = new Float64Array(256);
    for (let j = 0; j < 129; j++) {
      const [bi, lo, hi] = bins[j];
      const val = x[bi] * lo + x[bi + 1] * hi;
      gRe[j] = val;
      if (j > 0 && j < 128) gRe[256 - j] = val;
    }
    const [cepRe] = fft(gRe, zeros);
    const envIn = new Float64Array(256);
    envIn[0] = cepRe[0] / 256;
    for (let j = 1; j < 128; j++) envIn[j] = cepRe[j] / 128;
    envIn[128] = cepRe[128] / 256;
    const [envRe, envIm] = fft(envIn, zeros);

    const swRe = new Float64Array(256);
    const swIm = new Float64Array(256);
    for (let j = 0; j < 256; j++) {
      swRe[j] = win[j] * wRe[j];
      swIm[j] = win[j] * wIm[j];
    }
    const [sigRe, sigIm] = fft(swRe, swIm);

    const bRe = new Float64Array(256);
    const bIm = new Float64Array(256);
    const vp = Math.pow(v, 0.73);
    for (let i = 1; i < 129; i++) {
      const ar = sigRe[i], ai = sigIm[i];
      const ni = 256 - i;
      const br = sigRe[ni], bi = -sigIm[ni];
      const q = bins[i][3] * vp;
      const sq = Math.sqrt(q);
      const sn = Math.sqrt(1 - q);
      // (a+b)*sq - j*(a-b)*sn
      const xr = (ar + br) * sq + (ai - bi) * sn;
      const xi = (ai + bi) * sq - (ar - br) * sn;
      // 2^(envRe + j*envIm) = 2^envRe * (cos(ln2*envIm) + j*sin(ln2*envIm))
      const mag = Math.pow(2, envRe[i]);
      const ang = Math.LN2 * envIm[i];
      const gr = mag * Math.cos(ang);
      const gi = mag * Math.sin(ang);
      const outR = xr * gr - xi * gi;
      const outI = xr * gi + xi * gr;
      bRe[i] = outR;
      bIm[i] = outI;
      if (i < 128) {
        bRe[ni] = outR;
        bIm[ni] = -outI;
      }
    }
    return fft(bRe, bIm)[0];
  }

  function speak(text) {
    let z = 123, phase = 0, step = 1;
    let wRe = new Array(128).fill(0);
    let wIm = new Array(128).fill(0);
    let y = new Float64Array(256);
    const buf = [];
    const samples = [];

    for (const frame of allFrames(text)) {
      const [f, v, x, r] = frame;
      buf.push(frame);
      if (buf.length > 4) buf.shift();

      for (let k = 0; k < 80; k++) {
        z = (z * 48271) % 2147483647;
        wRe.push(0);
        wIm.push((z / 1073741824 - 1) * 1.73205);
        phase += f / 16000;
        if (phase >= step) {
          phase -= step;
          step = 1 + 0.008 * (z / 1073741824 - 1);
          const t = (phase * 16000) / f;
          const amp = Math.sqrt(16000 / f) * (0.9 + (0.2 * z) / 2147483648);
          wRe[wRe.length - 1] += amp * (1 - t);
          wRe[wRe.length - 2] += amp * t;
        }
      }
      if (buf.length < 3) continue;
      const curFrame = buf[buf.length - 3];
      const bv = curFrame[1], bx = curFrame[2], br = curFrame[3];
      if (bx) {
        const cur = filterFrame(wRe, wIm, buf[0][2], bx, buf[buf.length - 2][2], bv);
        const scale = (br * 80) / (256 * 256);
        for (let i = 0; i < 256; i++) {
          y[i] += win[i] * cur[(256 - i) & 255] * scale;
        }
      }
      for (let i = 0; i < 80; i++) {
        let a = y[i] * 1.74;
        a = Math.min(0.995, Math.max(-0.995, a / (1 + 0.18 * a * a)));
        samples.push(Math.trunc(a * 31700));
      }
      const nextY = new Float64Array(256);
      nextY.set(y.subarray(80), 0);
      y = nextY;
      wRe = wRe.slice(80);
      wIm = wIm.slice(80);
    }

    const pcm = new Int16Array(samples.length);
    for (let i = 0; i < samples.length; i++) pcm[i] = samples[i];
    return pcm;
  }

  function makeWav(pcmInt16) {
    const dataBytes = pcmInt16.length * 2;
    const buf = new ArrayBuffer(44 + dataBytes);
    const view = new DataView(buf);
    const writeStr = (off, str) => {
      for (let i = 0; i < str.length; i++) view.setUint8(off + i, str.charCodeAt(i));
    };
    writeStr(0, "RIFF");
    view.setUint32(4, dataBytes + 36, true);
    writeStr(8, "WAVEfmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, 16000, true);
    view.setUint32(28, 32000, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeStr(36, "data");
    view.setUint32(40, dataBytes, true);
    for (let i = 0; i < pcmInt16.length; i++) view.setInt16(44 + i * 2, pcmInt16[i], true);
    return new Uint8Array(buf);
  }

  const api = { P, V, words, read, phones, phrases, unpack, speak, makeWav, A, U, O, H };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.smallTtsId = api;
})(typeof globalThis !== "undefined" ? globalThis : window);
