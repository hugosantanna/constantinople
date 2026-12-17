const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../Constantinople.html','utf8').split('<script>')[1].split('</script>')[0];
const elements={},buttons=[],events={};
const links=[...'jklm'].map(key=>({dataset:{key},setAttribute(k,v){this[k]=v}}));
function element(){return {querySelectorAll(){return links},showModal(){this.open=true},close(){this.open=false},style:{},selectedIndex:0,options:[],add(opt){this.options.push(opt)},append(btn){buttons.push(btn)},setAttribute(k,v){this[k]=v},classList:{toggle(k,v){this[k]=v}},scrollIntoView(){},click(){this.onclick()}}}
const document={querySelector(k){return elements[k]??=element()},querySelectorAll(){return buttons},addEventListener(k,v){const prev=events[k];events[k]=e=>{if(prev)prev(e);v(e)}},createElement:element};
vm.runInNewContext(src,{document,location:{hash:"#Narthex"},Option:function(name,i){return {name,i}}});
assert.equal(buttons.length,10);
assert.equal(elements['#view'].src,'Preview/Narthex.png');elements['#jump'].click();assert.equal(elements['#view'].src,'Preview/Procession.png');
for(let j=0;j<10;j++){
 events.keydown({key:String((j+1)%10)});
 assert.equal(buttons[j]['aria-current'],true);
 assert.equal(elements['#index'].textContent,String(j+1).padStart(2,'0')+' / 10');
 assert.equal(elements.figure.classList.map,j===9);
 assert(fs.existsSync(__dirname+'/../'+elements['#view'].src));
}
let sel=elements['#sites'];
assert.equal(sel.options.length,13);
for(let i=0;i<13;i++){sel.selectedIndex=i;sel.onchange();assert(/^translate\([0-9.]+ [0-9.]+\)$/.test(elements['#pin'].transform))}
events.keydown({key:'ArrowRight'});
assert.equal(elements['#view'].src,'Preview/Procession.png');
buttons[6].click();
assert.equal(elements['#view'].src,'Preview/Narthex.png');
console.log('OK. All ten slides, thirteen locator positions and navigation actions tested.');


for(let i=7;i<=9;i++){
  buttons[i-1].click();elements['#compare'].click();
  assert(!elements['#old'].hidden);
  assert(fs.existsSync(__dirname+'/../'+elements['#old'].src));
  elements['#slide'].value=83;elements['#slide'].oninput();
  assert.equal(elements['#old'].style.clipPath,'inset(0 17% 0 0)');
  elements['#compare'].click();assert(elements['#old'].hidden);
}
console.log('OK. Three comparisons.');
const film=elements['#film'],movie=elements.video
film.showModal=()=>film.open=true
film.close=()=>{film.open=false; film.onclose()}
movie.play=()=>{movie.active=true;return Promise.resolve()}
movie.pause=()=>{movie.active=false}
elements['#fountain'].click()
assert(movie.active&&film.open)
elements['#closeFilm'].click()
assert(!movie.active&&!film.open)
console.log("OK. Fountain playback controls.")
elements['#fountain'].click();
for (const name of ['Fountain-Unreal','Fountain-Close','Fountain']) {
 const select=elements['#angle']; select.value=name;select.onchange();
 assert.equal(movie.src,'Preview/'+name+'.mp4');
 assert.equal(movie.src,elements['#openMovie'].href);
 for(const target of [movie.src,movie.poster]) assert(fs.existsSync(__dirname+'/../'+target));
}
elements['#closeFilm'].click();
console.log('OK. Three fountain films and posters.')
elements['#details'].click()
assert(elements['#detail'].open)
for(const [i,name] of ['Canopy','Vault','Tower','Roof'].entries()){
 events.keydown({key:'jklm'[i],preventDefault(){}})
 assert.equal(elements['#detail img'].src,'Preview/Detail-'+name+'.png')
 assert(fs.existsSync(__dirname+'/../'+elements['#detail img'].src))
 assert.equal(links[i]['aria-current'],true)
}
elements['#dismiss'].click()
assert(!elements['#detail'].open)
console.log('OK. Four detail cameras.')
