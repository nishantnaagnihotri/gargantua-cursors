const {St, Clutter, Cinnamon, GLib, GObject, Meta, Gio} = imports.gi;
const Main = imports.ui.main;
const Settings = imports.ui.settings;
const KEY = 'gargantua-ripples-toggle';
let uuid, instance;

// Only the clipped clone is filtered. The cursor and its click point stay native.
const SOURCE = `
uniform sampler2D tex;
uniform float offsetX, offsetY, core;
uniform float bend, phase, forceLevel, countStars, showRing, palette;
void main() {
    vec2 uv = cogl_tex_coord_in[0].st;
    vec2 p = (uv - 0.5) * 2.0;
    float r = length(p);
    if (r >= 1.0) { cogl_color_out = vec4(0.0); return; }
    float edge = 1.0 - smoothstep(0.62, 1.0, r);
    float lens = bend * edge * (1.0 - smoothstep(0.12, 0.92, r));
    vec2 q = p*(1.0 + lens*(1.0+0.33*forceLevel));
    q += vec2(-p.y,p.x)*lens*0.23;
    float clearTip = smoothstep(0.09,0.28,length(p + vec2(offsetX,offsetY)));
    if (offsetX>0.0) q=mix(p,q,clearTip);
    vec4 scene = texture2D(tex, 0.5 + q*0.5);
    vec3 tint = palette < 0.5 ? vec3(1.0,0.48,0.09) :
                (palette < 1.5 ? vec3(0.73,0.39,1.0) : vec3(0.22,0.82,1.0));
    float glow = showRing*(0.4*exp(-9000.0*pow(abs(r-core),2.0))
                  +0.12*exp(-420.0*pow(abs(r-core),2.0)));
    for (int i=0; i<12; ++i) {
        float j=float(i);
        if (j >= countStars) break;
        float a=j*2.4+phase*(1.0+mod(j,3.0));
        float radius=mix(max(core+0.11,0.30),0.72,fract(j*0.618))+0.035*sin(2.0*a);
        vec2 delta=p-radius*vec2(cos(a),sin(a));
        float dist=dot(delta,delta);
        glow+=0.94*exp(-2700.0*dist)+0.16*exp(-360.0*dist);
    }
    if (offsetX>0.0) glow*=clearTip;
    scene.rgb=mix(scene.rgb,tint,min(1.0,glow*edge));
    cogl_color_out=scene*(1.0-smoothstep(0.94,1.0,r));
}
`;

class Lens {
    setup() {
        this.active = false;
        this.timer = 0;
        this.opts = {};
        this.tracker=Meta.CursorTracker.get_for_display(global.display);
        this.desktop=new Gio.Settings({schema_id:'org.cinnamon.desktop.interface'});
        this.settings = new Settings.ExtensionSettings(this.opts, uuid);
        for (const key of ['radius','strength','motion','fullscreen','eco','stars','speed','tint','ring','pulse','quiet'])
            this.settings.bind(key,key);
        this.bound = Main.keybindingManager.addHotKey(KEY,'<Super><Shift>g',()=>this.toggle());
        if (!this.bound) throw new Error('Gargantua: Super+Shift+G is already assigned');
    }
    uniform(name, value) {
        if (this.last[name] === value) return;
        const v = new GObject.Value();
        v.init(GObject.TYPE_FLOAT);
        v.set_float(value);
        this.effect.set_uniform_value(name,v);
        this.last[name]=value;
    }
    toggle() {
        if (this.active) { this.stop(); return; }
        try {
            this.active=true;
            this.last={};
            this.phase=0;
            this.energy=0;
            this.rings=[];
            this.held=[];
            const M=Clutter.ModifierType;
            this.buttons=[M.BUTTON1_MASK,M.BUTTON2_MASK,M.BUTTON3_MASK];
            const initial=global.get_pointer()[2];
            this.buttons.forEach((bit,i)=>{if (initial & bit) this.held[i+1]={};});

            this.time=0;
            this.view=new Clutter.Actor({reactive:false,clip_to_allocation:true,visible:false});
            Cinnamon.util_set_hidden_from_pick(this.view,true);
            // Cinnamon 6.4 binds this background to the stage size. Never clone the stage.
            const background=Main.uiGroup.get_parent();
            const source=background && background!==global.stage ? background : Main.uiGroup;
            this.clone=new Clutter.Clone({source,reactive:false});
            this.clone.set_size(global.screen_width,global.screen_height);
            this.view.add_child(this.clone);
            this.effect=new Clutter.ShaderEffect({shader_type:Clutter.ShaderType.FRAGMENT_SHADER});
            if (!this.effect.set_shader_source(SOURCE)) throw new Error('Cannot initialise the lens shader');
            this.view.add_effect(this.effect);
            // A sibling cannot appear in its own clone.
            if (global.top_window_group.get_parent()===global.stage)
                global.stage.insert_child_below(this.view,global.top_window_group);
            else global.stage.add_child(this.view);
            this.tick();
            this.capture=global.stage.connect('captured-event',(_stage,event)=>{
                try {
                    const type=event.type();
                    if (type===Clutter.EventType.BUTTON_PRESS) {
                        const [x,y]=event.get_coords();
                        this.press(event.get_button(),x,y,GLib.get_monotonic_time()/1e6,true);
                    } else if (type===Clutter.EventType.BUTTON_RELEASE) {
                        const b=event.get_button();
                        if (b>=1 && b<=3) this.held[b]=null;
                    }
                } catch (e) { this.stop(); global.logError(e); }
                return Clutter.EVENT_PROPAGATE;
            });
            this.timer=GLib.timeout_add(GLib.PRIORITY_DEFAULT,16,()=>{
                try { this.tick(); return GLib.SOURCE_CONTINUE; }
                catch (e) { this.timer=0; this.stop(); global.logError(e); return GLib.SOURCE_REMOVE; }
            });
        } catch(e) { this.stop(); global.logError(e); }
    }
    blocked() {
        const m=global.display.get_current_monitor();
        return (this.opts.fullscreen && m>=0 && global.display.get_monitor_in_fullscreen(m)) ||
            Main.overview.visible || Main.expo.visible;
    }
    press(button,x,y,now,fromEvent) {
        if (button<1 || button>3) return;
        const prior=this.held[button];
        if (prior) {
            // An event can arrive just after the poll. Correct the same ring once.
            if (fromEvent && prior.sample && prior.ring && now-prior.ring.start<0.065) {
                prior.ring.x=x; prior.ring.y=y;
                prior.ring.actor.set_position(x-prior.ring.half,y-prior.ring.half);
                prior.sample=false;
            }
            return;
        }
        const state={sample:!fromEvent};
        this.held[button]=state;
        if (!this.opts.pulse || this.blocked() || Main.modalCount>0 ||
            (this.opts.quiet && !this.view.visible)) return;
        const half=Math.round(Math.max(26,Math.min(86,this.opts.radius*0.72)));
        const actor=new St.DrawingArea({reactive:false,width:half*2,height:half*2});
        const rgb=[null,[1,0.72,0.14],[0.1,0.92,1],[0.78,0.44,1]][button];
        const ring={actor,half,x,y,start:now,t:0,button,drag:false};
        state.ring=ring;
        if (this.rings.length>=12) this.drop(this.rings.shift());
        this.rings.push(ring);
        Cinnamon.util_set_hidden_from_pick(actor,true);
        actor.set_position(x-half,y-half);
        actor.connect('repaint',area=>{
            const cr=area.get_context();
            try {
                const t=ring.t, alpha=(1-t)*(1-t*0.35)*(ring.drag ? 0.45 : 1);
                const radius=2+(half-8)*(1-(1-t)*(1-t));
                for (const [width,opacity,color] of [[7,.16,rgb],[3.6,.45,[.04,.03,.08]],[2,1,rgb]]) {
                    cr.arc(half,half,radius,0,2*Math.PI);
                    cr.setSourceRGBA(color[0],color[1],color[2],alpha*opacity);
                    cr.setLineWidth(width);
                    cr.stroke();
                }
            } finally { cr.$dispose(); }
        });
        // A stage sibling stays at the click point even when the lens moves.
        global.stage.add_child(actor);
    }
    drop(ring) {
        const h=this.held[ring.button];
        if (h && h.ring===ring) h.ring=null;
        ring.actor.destroy();
    }
    feedback(x,y,mask,now) {
        for(let i=0;i<3;i++) {
            if (mask & this.buttons[i]) this.press(i+1,x,y,now,false);
            else this.held[i+1]=null;
        }
        const clear=!this.opts.pulse || (this.rings.length && this.blocked());
        for(let j=this.rings.length-1;j>=0;j--) {
            const ring=this.rings[j];
            if (this.held[ring.button]?.ring===ring && Math.hypot(x-ring.x,y-ring.y)>8)
                ring.drag=true;
            ring.t=(now-ring.start)/0.52;
            if (clear || ring.t>=1) {
                this.rings.splice(j,1);
                this.drop(ring);
            } else if (!this.opts.eco || now-this.time>=0.05) ring.actor.queue_repaint();
        }
    }
    tick() {
        const o=this.opts, now=GLib.get_monotonic_time()/1e6;
        const [x,y,mask]=global.get_pointer();
        this.feedback(x,y,mask,now);
        if (o.eco && now-this.time<0.05) return;
        const dt=Math.min(0.1,now-this.time);
        const distance=this.time ? Math.hypot(x-this.x,y-this.y) : 0;
        this.x=x; this.y=y; this.time=now;
        const monitor=global.display.get_current_monitor();
        if ((o.fullscreen && monitor>=0 && global.display.get_monitor_in_fullscreen(monitor)) ||
            Main.overview.visible || Main.expo.visible || Main.modalCount>0) {
            this.view.hide();
            return;
        }
        // Xcursor gives us the actual hotspot, not the name of the cursor.
        // Match the native Orbit geometry and leave unrecognised roles alone.
        const [hx,hy]=this.tracker.get_hot();
        const target=this.desktop.get_int('cursor-size');
        let size=[24,32,40,48,64,96].reduce((a,b)=>Math.abs(target-b)<Math.abs(target-a)?b:a);
        try {
            const sprite=this.tracker.get_sprite();
            if (sprite && typeof sprite.get_width==='function' && sprite.get_width()===sprite.get_height()
                && [24,32,40,48,64,96].includes(sprite.get_width())) size=sprite.get_width();
        } catch(e) { /* Some Muffin builds expose only a hotspot. */ }
        const scale=size/48;
        const match=(a,b)=>Math.abs(hx-a*scale)<=0.501 && Math.abs(hy-b*scale)<=0.501;
        const orbit=this.desktop.get_string('cursor-theme')==='Gargantua-Gravity';
        const corner=orbit && (match(3,3)||match(7,3));
        const busy=orbit && match(24,21);
        if (o.quiet && !corner && !busy) {
            this.view.hide(); this.energy=0; return;
        }
        const dx=corner ? Math.round(26*scale-hx) : 0;
        const dy=corner ? Math.round(27*scale-hy) : 0;
        const r=Math.max(o.radius,Math.ceil(40*scale));
        this.uniform('offsetX',dx/r);
        this.uniform('offsetY',dy/r);
        this.uniform('core',Math.min(0.43,16*scale/r));
        if (this.clone.width!==global.screen_width || this.clone.height!==global.screen_height)
            this.clone.set_size(global.screen_width,global.screen_height);
        this.view.set_size(2*r,2*r);
        this.view.set_position(x+dx-r,y+dy-r);
        this.clone.set_position(r-x-dx,r-y-dy);
        this.energy=o.motion ? Math.min(1,this.energy*Math.exp(-dt*6)+distance/180) : 0;
        this.phase=(this.phase+dt*o.speed*0.009*(1+2*this.energy))%(2*Math.PI);
        this.uniform('bend',o.strength/100);
        this.uniform('phase',o.stars ? this.phase : 0);
        this.uniform('forceLevel',this.energy);
        this.uniform('countStars',o.stars);
        this.uniform('showRing',o.ring ? 1 : 0);
        this.uniform('palette',['amber','violet','ice'].indexOf(o.tint));
        this.view.show();
        this.effect.queue_repaint();
    }
    stop() {
        this.active=false;
        if (this.timer) GLib.source_remove(this.timer);
        this.timer=0;
        if (this.capture) global.stage.disconnect(this.capture);
        this.capture=0;
        if (this.rings) for (const r of this.rings.splice(0)) this.drop(r);
        if (this.view) this.view.destroy();
        this.view=this.clone=this.effect=null;
    }
    destroy() {
        this.stop();
        if (this.bound) Main.keybindingManager.removeHotKey(KEY);
        if (this.settings) this.settings.finalize();
    }
}
function init(meta) { uuid=meta.uuid; }
function enable() {
    instance=new Lens();
    try { instance.setup(); }
    catch (e) { disable(); throw e; }
}
function disable() {
    if (instance) instance.destroy();
    instance=null;
}
