const assert=require('assert'),fs=require('fs'),vm=require('vm');
const schema=require('../extension/settings-schema.json');
let timer,hotkey,now=1e6,full=false,mask=0,view,uniforms={},alive=0,opts;
class Actor {
 constructor(o){Object.assign(this,o)}
 add_child(a){this.child=a}
 add_effect(a){}
 set_size(w,h){this.width=w;this.height=h}
 set_position(x,y){this.x=x;this.y=y}
 show(){this.visible=true} hide(){this.visible=false}
 destroy(){alive--}
}
let capture;const rings=new Set();
class Draw extends Actor{
 connect(n,cb){this.paint=cb}
 get_context(){return {arc(){},stroke(){},setLineWidth(){},$dispose(){},setSourceRGBA:(...v)=>this.color=v.slice(0,3)}}
 queue_repaint(){this.paint(this)}
 destroy(){assert(rings.delete(this))}
}
const stage={connect(n,cb){capture=cb;return 1},disconnect(){capture=null},add_child(a){rings.add(a);a.queue_repaint()},insert_child_below(a){alive++;view=a}};
let x=320,hot=[3,3],size=48;
const context={global:{stage,top_window_group:{get_parent:()=>stage},screen_width:1920,screen_height:1080,display:{get_current_monitor:()=>0,get_monitor_in_fullscreen:()=>full},get_pointer:()=>[x,200,mask],logError(e){throw e}},
imports:{ui:{main:{overview:{},expo:{},uiGroup:{get_parent:()=>({})},keybindingManager:{addHotKey(k,s,c){hotkey=c;return true},removeHotKey(){hotkey=null}}},
settings:{ExtensionSettings:class{constructor(o){opts=o}bind(k){opts[k]=schema[k].default}finalize(){opts=null}}}},
gi:{St:{DrawingArea:Draw},Meta:{CursorTracker:{get_for_display:()=>({get_hot:()=>hot,get_sprite:()=>null})}},Gio:{Settings:class{get_int(){return size}get_string(){return "Gargantua-Gravity"}}},Clutter:{EventType:{BUTTON_PRESS:1,BUTTON_RELEASE:2},EVENT_PROPAGATE:false,Actor,Clone:Actor,ShaderType:{},ModifierType:{BUTTON1_MASK:256,BUTTON2_MASK:512,BUTTON3_MASK:1024},ShaderEffect:class{set_shader_source(){return true}set_uniform_value(k,v){uniforms[k]=v.f}queue_repaint(){}}},
Cinnamon:{util_set_hidden_from_pick(){}},GLib:{get_monotonic_time:()=>now,timeout_add(a,b,c){timer=c;return 1},source_remove(){timer=null}},GObject:{Value:class{init(){}set_float(f){this.f=f}}}}}};
vm.runInNewContext(fs.readFileSync('extension/extension.js','utf8'),context);
context.init(require('../extension/metadata.json'));
for(let i=0;i<10;i++){
context.enable();assert(!timer);hotkey();assert(view.visible);assert.equal(view.x+view.child.x,0);
mask=256;now+=16000;x+=100;timer();assert.equal(rings.size,1);assert(uniforms.forceLevel>0);
full=true;now+=16000;timer();assert(!view.visible);full=false;mask=0;opts.eco=true;now+=60000;timer();assert(view.visible);
hotkey();assert(!timer&&!alive);hotkey();context.disable();assert(!alive&&!timer&&!hotkey&&!opts);
}
console.log("10 lifecycle tests passed");
context.enable();hotkey();
const cases=JSON.parse(fs.readFileSync("build/roles.json"));
for (let [n,s,hx,hy] of cases){
 size=s;hot=[hx,hy];now+=50000;timer();
 let corner=['default','progress','pointer'].includes(n);
 assert.equal(view.visible,corner||n==='wait',n);
 if(corner){
 assert(Math.abs(view.x+view.width/2-x+hx-26*s/48)<=.501);
 assert(Math.abs(view.y+view.height/2-200+hy-27*s/48)<=.501);
 assert.equal(view.x+view.child.x,0);
 }
}
opts.quiet=false;now+=50000;timer();assert(view.visible);context.disable();
console.log('verified all roles and sizes');
hot=[3,3];size=48;context.enable();hotkey();
function step(ms){now+=ms*1000;timer()}
function click(b,type=1){assert.strictEqual(capture(stage,{get_button:()=>b,type:()=>type,get_coords:()=>[x,200]}),false)}
click(1);mask=256;step(16);let first=[...rings][0];
assert.equal(first.x+first.width/2,x);assert.equal(first.y+first.height/2,200);
assert.deepEqual(first.color,[1,.72,.14]);
let anchor=first.x;
for(let i=0;i<10;i++){x+=12;step(16);assert.equal(first.x,anchor);assert.equal(rings.size,1)}
step(400);assert.equal(rings.size,0);step(40);assert.equal(rings.size,0);
mask=0;click(1,2);
for(let b of [1,1,2,3]){click(b);click(b,2);step(25)}
assert.equal(rings.size,4);
assert.deepEqual([...rings].map(a=>a.color),[[1,.72,.14],[1,.72,.14],[.1,.92,1],[.78,.44,1]]);
step(530);assert(!rings.size);
mask=1024;step(16);x+=1;click(3);assert.equal(rings.size,1);assert.equal([...rings][0].x+52,x);mask=0;step(16);
opts.pulse=false;step(16);assert(!rings.size);opts.pulse=true;
for(let i=0;i<16;i++){click(1);click(1,2)}
assert.equal(rings.size,12);context.disable();assert(!capture&&!rings.size&&!alive&&!timer);
console.log("click and drag tests passed")
