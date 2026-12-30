const fs=require('fs'),vm=require('vm'),assert=require('assert')
let html=fs.readFileSync('GT345.html','utf8')
assert(!/https?:|\ssrc=|\shref=|fetch\(|XMLHttpRequest|WebSocket/.test(html))
let pixels
function el(textContent=''){return {textContent,children:[],style:{},classList:{toggle(){}},setAttribute(k,v){this[k]=v},append(x){this.children.push(x)},querySelectorAll(s){return this.children.filter(x=>!x.title)},add(){},click(){if(!this.disabled)this.onclick()}}}
let ids={},stats=Array.from({length:4},()=>el())
for(let [,id] of html.matchAll(/ id=(\w+)/g))ids[id]=el()
ids.formats.children=['1.43','1.90','2.39'].map(el);ids.lens.value=92
ids.view.clientWidth=780;ids.view.getContext=()=>({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:i=>pixels=i.data})
let context={Math,document:{getElementById:id=>ids[id],querySelectorAll:()=>stats,createElement:()=>el()},Option:function(){},window:{},devicePixelRatio:1}
vm.createContext(context)
const run=s=>vm.runInContext(s,context)
run(html.split('<script>')[1].split('</script>')[0])
assert.equal(ids.pos.textContent,'9 排 17 座')
let result=run('seats.flatMap(s=>[1.43,1.90,2.39].map(ar=>{let g=geometry(s,ar),[u,v,d]=g.camera(0,-1.155,7.22);if(Math.abs(u)+Math.abs(v)>1e-8||d<=0||g.camera(-1,-1.155,7.22)[0]<=0)throw Error("axes");return [s[0],s[1],ar,...g.metrics,g.yaw]}))')
fs.writeFileSync('metrics.json',JSON.stringify(result))
let btns=ids.map.children.filter(x=>x.title)
assert.equal(new Set(btns.map(x=>x.style.gridArea)).size,345)
function shot(name){let {width,height}=ids.view;fs.writeFileSync(name+'_'+width+'_'+height+'.rgba',pixels)}
for(let width of [1400,390,320]){
 let inner=width>960?width*.96:width-(width<370?10:20)
 let chart=width>960?(inner-18)/2.43:inner
 assert((chart-18)/41.4>6.5)
 ids.view.clientWidth=Math.floor(inner-2-(width>960?chart+18:0));context.devicePixelRatio=width>960?1:2
 for(let [r,n] of [[9,17],[11,33],[11,19],[6,1],[1,28],[1,1]]){
 btns.find(x=>x.title===r+' 排 '+n+' 座').click()
 assert.equal(ids.pos.textContent,r+' 排 '+n+' 座')
 if(r===9){ids.reset.click();ids.formats.children[0].click()}else ids.fit.click()
 if(width==1400||r==9)shot('w'+width+'r'+r+'s'+n)
 assert(pixels.some((v,i)=>i%4==0&&v===224))
 }
 ids.row.value=9;ids.row.onchange();ids.num.value=17;ids.num.onchange();ids.reset.click()
 let counts=ids.formats.children.map(el=>{el.click();let n=0;for(let i=0;i<pixels.length;i+=4)n+=pixels[i]===224;return n})
 assert(counts[0]>counts[1]&&counts[1]>counts[2]&&counts[2]>0)
 ids.prev.click();assert.equal(ids.pos.textContent,'9 排 18 座')
 console.log(width,counts)
}
