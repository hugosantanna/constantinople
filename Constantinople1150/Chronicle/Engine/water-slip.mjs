// Paint the colour, glaze and tool marks together. The three maps share
// the same wheel and brush strokes. No images or fonts are fetched.
const tau=Math.PI*2
const {sin,cos,floor,min,max,abs,sqrt}=Math
const clamp=x=>max(0,min(1,x))
const mix=(a,b,t)=>a+(b-a)*t
function materialCanvas(w,h) {
  const c=new OffscreenCanvas(w,h)
  const ctx=c.getContext('2d',{willReadFrequently:true})
  ctx.lineCap=ctx.lineJoin='round'
  return ctx
}
function random(seed) {
  return ()=>{
    seed=(1664525*seed+1013904223)>>>0
    return (seed>>>8)/16777216
  }
}

// A blue fish, revealed only when the drinking cup is upturned.
// The brush travels from the fork of the tail towards the eye.
function underfoot() {
  const c=materialCanvas(320,320)
  const paint=(str,fill,line,width)=>{
    const p=new Path2D(str)
    if (fill) {c.fillStyle=fill;c.fill(p)}
    if (line) {c.strokeStyle=line;c.lineWidth=width;c.stroke(p)}
  }
  const dark='#283c49',blue='#226288',honey='#b27a38',ivory='#f6dfa2'
  c.fillStyle='#e7ca89'
  c.fillRect(0,0,320,320)
  for(const [r,w,ink] of [[151,10,honey],[140,3,dark],[132,4,blue],[117,2,honey]]) {
    c.beginPath()
    for(let i=0;i<=180;i++) {
      const a=i*tau/180,d=r+1.4*sin(a*4)+.9*sin(a*7+r)
      c.lineTo(160+d*cos(a),160+d*sin(a))
    }
    c.lineWidth=w;c.strokeStyle=ink;c.stroke()
  }
  paint('M132 124 Q159 75 213 88 L198 111 L169 132 M150 177 Q151 204 197 219 L182 183',blue,dark,4.5)
  paint('M113 166 Q82 145 54 151 Q69 180 76 223 Q89 216 109 184 Q157 206 207 181 Q240 166 260 132 Q240 107 198 107 Q147 108 113 166 Z',blue,dark,6)
  paint('M113 166 Q156 124 211 117 M106 181 Q166 202 224 158 M83 199 L100 178 L69 163 M219 112 Q192 139 228 166 M236 143 L255 134',null,ivory,5)
  for(let i=0;i<4;i++) {
    c.save()
    c.translate(132+18*i,159-6*i)
    c.rotate(-.25)
    paint('M10 -10 Q-3 -1 10 9 M5 8 Q-10 13 3 20',null,ivory,3.5)
    c.restore()
  }
  paint('M161 159 Q146 195 123 195 Q142 174 140 165',honey,dark,3)
  for(const [x,y,r,ink] of [[228,129,11,ivory],[230,127,6,dark],[83,119,5,dark],[100,94,7,blue],[128,77,4,honey],[223,197,4,blue],[210,216,6,dark]]) {
    c.fillStyle=ink;c.beginPath();c.arc(x,y,r,0,tau);c.fill()
  }
  paint('M122 232 Q141 221 151 230 T183 226 M146 247 Q170 237 196 242',null,blue,4)
  return c.getImageData(0,0,320,320).data
}

function ornament(c,w,h,name,rng) {
  c.save()
  c.scale(w/1024,h/1024)
  const ink='#884725',pale='#f3d898',clay='#a95937',leaf='#62703a',black='#543422'
  const line=(y,colour,width,d=.7)=>{
    c.beginPath()
    for(let x=0;x<=1024;x+=2) c.lineTo(x,y+d*(sin(x*tau/512)+.4*cos(x*tau/128+y)))
    c.lineWidth=width;c.strokeStyle=colour;c.stroke()
  }
  const mark=(d,colour,width,fill)=>{
    const path=new Path2D(d)
    if (fill) { c.fillStyle=fill;c.fill(path) }
    c.strokeStyle=colour;c.lineWidth=width;c.stroke(path)
  }
  const ring=(x,y,r,ink,weight)=>{
    c.strokeStyle=ink;c.lineWidth=weight;c.beginPath();c.arc(x,y,r,0,tau);c.stroke()
  }
  if (name==='jar' || name==='cup') {
    const large=name==='jar'
    const middle=large?347:392
    const height=large?1:1.7
    const count=large?12:8
    c.save()
    c.translate(0,middle);c.scale(1,height)
    for(const s of [-1,1]) {
      line(s*52,ink,2.9)
      line(s*45,pale,2.3)
      line(s*39,black,2.35)
      line(s*33.5,ink,1.6)
    }
    // A running stem. A second, shorter line follows the cutting edge
    // intermittently, as the point of the tool leaves the pale slip.
    for(let i=0;i<count;i++) {
      c.save()
      const span=1024/count,side=i%2?1:-1
      c.translate(span*i,0)
      c.scale(span/86,side)
      const bump=rng()*5-2.5
      c.translate(0,bump)
      mark('M-2 2 Q43 -56 88 2',ink,3.1)
      mark('M1 3 Q45 -49 84 2',pale,2.5)
      mark('M12 13 C27 -11 53 -5 67 13 C59 21 28 29 12 13Z',black,2.15,i%3===1?'#9e632d':leaf)
      mark('M13 13 Q31 6 58 13 M36 10 L28 4 M45 11 L36 19 M51 11 L45 5 M27 11 L23 16',pale,1.85)
      mark('M63 13 C66 24 83 21 79 12 Q77 5 72 10',ink,2.4)
      ring(41,-13,5.8,black,2.2);ring(41,-13,2.9,pale,1.7)
      ring(8,24,2.5,ink,2)
      c.restore()
    }
    c.restore()
    if (large) {
      for(const [y,v,t] of [[456,leaf,5],[463,ink,1.7],[477,pale,2.5],[493,ink,3],[500,pale,4],
        [517,black,3],[522,leaf,4],[554,ink,2],[563,leaf,4],[251,clay,2],[246,pale,1.4],
        [240,ink,1.8],[128,ink,2],[123,pale,2],[111,ink,3]]) line(y,v,t)
      // Faint rope rub on the collar, then a break from the right lug.
      c.save()
      for(const x of [256,768]) {
        c.globalAlpha=.32
        for(let i=0;i<120;i++) {
          c.fillStyle=i%2?pale:ink
          c.fillRect(x+rng()*88-44,444+rng()*9,2+rng()*6,.5+rng())
        }
      }
      c.globalAlpha=1
      const split='M764 458 l-12 -2 -3 -4 -8 -1 -4 -5 -11 2 -6 -3 -8 1 -11 -4 -7 3 -2 -6 -8 -2 2 -4 -6 -2 2 -8 -9 -5 2 -3 -5 -5'
      mark(split,'#72452a',3.1)
      mark(split,'#251e1a',1.15)
      mark('M693 442 L701 436 L698 430 L701 423 M735 448 L736 442 L728 439',black,.8)
      c.restore()
    } else {
      for(const [y,v,t] of [[237,ink,5],[248,pale,2],[473,ink,4],[489,leaf,11],[504,pale,4],[518,ink,6],[526,pale,4],
        [555,leaf,4],[571,ink,6],[591,ink,2.5],[604,leaf,4],[847,ink,4],[868,pale,3],[912,leaf,5]]) line(y,v,t,1.6)
    }
  } else if (name==='pan') {
    for (const y of [423,434,455,476,503,545,575,624,633,741,757]) line(y,y===503?pale:clay,4)
  } else {
    for(let k=0;k<7;k++) {
      c.beginPath()
      const x=40+k*151+rng()*31
      for(let y=0;y<1024;y+=3) c.lineTo(x+5*sin(y*.013+k),y)
      c.strokeStyle=k%2?ink:pale;c.globalAlpha=.34;c.lineWidth=4+rng()*8;c.stroke()
    }
  }
  c.restore()
}

function field(w,h,size,rng) {
  const across=Math.max(2,Math.round(w/size)),down=Math.max(2,Math.round(h/size))
  const rows=Float32Array.from({length:(down+1)*across},()=>rng()-.5)
  const xs=new Uint16Array(w),xw=new Float32Array(w)
  for(let x=0;x<w;x++) {
    const u=x*across/w
    xs[x]=floor(u)
    const f=u-xs[x]
    xw[x]=f*f*(3-2*f)
  }
  return (x,y)=>{
    const i=xs[x],j=(i+1)%across,fy=down*y/h
    const a=floor(fy),base=a*across,next=base+across,b=fy-a
    return mix(mix(rows[base+i],rows[base+j],xw[x]),mix(rows[next+i],rows[next+j],xw[x]),b*b*(3-2*b))
  }
}

// Local speckle, ash and iron patches, the change in gloss at a drip,
// rubbed-through clay at the rim, shallow cuts and a hand-wiped foot.
export function fire(name) {
  const jar=name==='jar',cup=name==='cup',pan=name==='pan'
  const strap=!(jar || cup || pan)
  const w=strap?256:jar?1536:cup?768:1024,h=strap?640:jar?1280:cup?768:512
  const rng=random({jar:777,cup:138,pan:83,handle:15}[name])
  const ctx=materialCanvas(w,h)
  ornament(ctx,w,h,name,rng)
  const marks=ctx.getImageData(0,0,w,h).data
  const fish=cup && underfoot()
  const height=new Float32Array(w*h)
  const [base,normal,orm]=Array.from({length:3},()=>new Uint8ClampedArray(w*h*4))
  const tone=field(w,h,88,rng),grain=field(w,h,6,rng),salt=field(w,h,21,rng)
  const run=Float32Array.from({length:w},(_,i)=>{
    const t=i*tau/w
    return (.018*sin(5*t)+.011*sin(8*t)+.006*sin(12*t+1.1)+.005*cos(23*t)
      -.082*max(0,cos(t*17+.6))**38*max(.08,sin(t*5))
      -.045*max(0,cos(t*23-.5))**36*max(.02,cos(t*9-.2)))
  })
  for(let y=0;y<h;y++) {
    const v=y/h
    const ridge=strap?0:1.9*sin(v*1130)+2.1*sin(v*462+cos(v*60))
    for(let x=0;x<w;x++) {
      const k=y*w+x,i=k*4,a=x/w
      const l=tone(x,y),m=salt(x,y),s=grain(x,y),p=rng()-.5
      const edge=v+.0025*s+.002*m+.0017*p
      const bottom=jar?.274:cup?.21:.44
      let glazed=strap?.87:clamp((edge-bottom-run[x])*(cup?112:256))
      const light=jar?clamp((edge-.27)*50)*clamp((.44-edge)*44):cup?clamp((edge-.25)*38):0
      const wear=abs(v-(cup?.537:jar?.509:.52))
      const rim=strap?0:clamp(1-wear*(jar?48:25))
      const chip=clamp((s*1.2+l*.5+p*.25-.29+rim*.37)*7)*rim
      glazed*=1-chip
      const ash=clamp(.25+2.4*l+m+.46*s)
      const wash=strap?.25:pan?.08:light
      const g=mix(.06,pan?.62:jar?.94:.7,glazed)
      const pool=clamp((ash+.2)*glazed*(1-wash))
      let red=mix(170,mix(172,226,wash)-pool*85,g)
      let green=mix(95,mix(111,188,wash)-pool*14,g)
      let blue=mix(61,mix(47,111,wash)-pool*9,g)
      const idx=4*(Math.min(h-1,Math.max(0,y+Math.round(1.1*s+1.05*m))) * w+x)
      let col=marks,mark=idx,alpha=marks[idx+3]/255
      if (cup && v<.115) {
        const t=tau*(a-.5),r=1350*v
        const u=floor(160+r*sin(t)),b=floor(160-r*cos(t))
        col=fish;mark=(b*320+u)*4
        alpha=clamp((.114-v)*160)
        glazed=alpha*.6
      }
      const shade=strap?1:edge<.1?.78:clamp(1-max(0,edge-.53)*(jar?1.35:1.02))
      const pit=p<-.493?22+15*(rng()-.5):0
      const inclusion=p>.496?38*rng():0
      const grit=l*34+m*22+s*25+p*26+ridge+inclusion-pit
      const raised=alpha*(col[mark]/255-.83)
      const value=.88+shade*.12
      base[i]=value*mix(red,col[mark],alpha)+grit
      base[i+1]=value*mix(green,col[mark+1],alpha)+grit*.89
      base[i+2]=value*mix(blue,col[mark+2],alpha)+grit*.81
      base[i+3]=255
      height[k]=p*(.085-.048*glazed)+s*.135+m*.28+l*.56+.024*ridge+raised*.84+.22*glazed-.014*pit
      orm[i]=255*max(.43,shade)+raised*10
      orm[i+1]=201-122*glazed+14*p+27*s+31*m-raised*22
      orm[i+2]=0;orm[i+3]=255
    }
  }
  for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
    const k=y*w+x,i=k*4
    const dx=height[x===0?k+w-1:k-1]-height[x+1===w?k-w+1:k+1]
    const dy=height[y+1===h?k:k+w]-height[y===0?k:k-w]
    const n=127/sqrt(1+dx*dx+dy*dy)
    normal[i]=128+n*dx;normal[i+1]=127-n*dy;normal[i+2]=128+n;normal[i+3]=255
  }
  return {name,w,h,base,normal,orm}
}
