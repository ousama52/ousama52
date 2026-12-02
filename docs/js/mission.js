import { CORE_Y, PLAYER_Y, WIDTH, MODULES, POWERS, clamp, enemy, overlaps, stepEnemy } from "./entities.js";
import { Particles } from "./particles.js";

const WAVES = [
  ["virus","virus","worm","virus","worm","virus"],
  ["worm","virus","trojan","worm","virus","trojan","worm","virus"],
  ["spyware","worm","virus","spyware","trojan","worm","spyware","virus","trojan"],
  ["ransom","virus","trojan","spyware","worm","ransom","virus","worm","spyware","trojan"],
  ["ransom","trojan","spyware","virus","worm","ransom","trojan","spyware","worm","virus","ransom","spyware"],
  ["rootkit","virus","worm","spyware","trojan","virus"],
];
export const TOTAL_WAVES = WAVES.length;

export class Mission {
  constructor({ announce=()=>{}, sound=()=>{}, reduced=()=>false, random=Math.random } = {}) {
    Object.assign(this,{ announce,sound,reduced,random });
    this.reset();
  }

  reset() {
    this.x=WIDTH/2;
    this.health=100;
    this.score=0;
    this.kills=0;
    this.wave=1;
    this.cursor=0;
    this.next=1;
    this.cooldown=0;
    this.fireDelay=0;
    this.dropIndex=0;
    this.age=0;
    this.enemies=[];
    this.shots=[];
    this.hostile=[];
    this.drops=[];
    this.effects={ firewall:0, scan:0, multi:0, slow:0 };
    this.modules=MODULES.map(name=>({ name,hp:2 }));
    this.particles=new Particles();
  }

  firewall() {
    if (this.cooldown > 0) return;
    this.effects.firewall=Math.max(this.effects.firewall,3.6);
    this.cooldown=11;
    this.announce("Firewall online");
    this.sound(230,.16);
  }

  power(index) {
    const [kind,label,message]=POWERS[index];
    if (kind === "patch") this.health=Math.min(100,this.health+26);
    else if (kind === "restore") {
      const damaged=this.modules.filter(module=>module.hp<2).sort((a,b)=>a.hp-b.hp)[0];
      if (damaged) damaged.hp=2;
      else this.health=Math.min(100,this.health+12);
    } else this.effects[kind]=kind === "firewall" ? 7 : 9;
    this.announce(label+" · "+message);
    this.sound(480,.14);
  }

  damage(x,harm) {
    if (this.effects.firewall > 0) {
      this.score+=15;
      this.particles.burst(x,CORE_Y,8,this.reduced());
      return;
    }
    const module=this.modules[clamp(Math.floor(x/WIDTH*MODULES.length),0,MODULES.length-1)];
    module.hp=Math.max(0,module.hp-(harm>=30 ? 2 : 1));
    this.health=Math.max(0,this.health-harm);
    this.announce(module.name+(module.hp===0 ? " offline" : " damaged"));
    this.sound(100,.15);
    this.particles.burst(x,CORE_Y,18,this.reduced());
  }

  fire() {
    this.fireDelay=.14;
    const angles=this.effects.multi>0 ? [-108,0,108] : [0];
    for (const vx of angles) this.shots.push({ x:this.x, y:PLAYER_Y-25, vx });
    this.sound(325,.045);
  }

  spawn(dt) {
    const sequence=WAVES[this.wave-1];
    this.next-=dt;
    if (this.cursor < sequence.length && this.next<=0) {
      const type=sequence[this.cursor++];
      const x=type==="rootkit" ? WIDTH/2 : 65+this.random()*(WIDTH-130);
      this.enemies.push(enemy(type,x));
      this.next=type==="rootkit" ? 3.4 : Math.max(.51,1.26-this.wave*.10);
      if (type==="rootkit") this.announce("Rootkit detected · three defensive phases");
    }
  }

  hit(shot) {
    const target=this.enemies.find(e=>e.hp>0 && overlaps(shot,e,e.radius+3));
    if (!target) return false;
    target.hp--;
    if (target.hp>0) return true;
    this.kills++;
    this.score+=target.points;
    this.particles.burst(target.x,target.y,18,this.reduced());
    this.sound(180,.08);
    if (target.type==="virus" && target.y<CORE_Y-65) {
      this.enemies.push(enemy("fragment",target.x-19,target.y+6),enemy("fragment",target.x+19,target.y+6));
    }
    if (this.kills%5===0) {
      this.drops.push({ x:target.x,y:Math.min(target.y,PLAYER_Y-48), power:this.dropIndex++%POWERS.length });
    }
    return true;
  }

  step(dt,input) {
    this.age+=dt;
    this.fireDelay-=dt;
    this.cooldown=Math.max(0,this.cooldown-dt);
    for (const type of Object.keys(this.effects)) this.effects[type]=Math.max(0,this.effects[type]-dt);
    const horizontal=Number(input.pressed("right"))-Number(input.pressed("left"));
    const travel=dt*450;
    const delta=input.target===null ? horizontal*travel : clamp(input.target*WIDTH-this.x,-travel,travel);
    this.x=clamp(this.x+delta,27,WIDTH-27);
    if (input.pressed("fire") && this.fireDelay<=0) this.fire();
    this.spawn(dt);
    const slow=this.effects.slow>0 ? .55 : 1;
    for (const e of this.enemies) stepEnemy(e,dt,slow,this.wave,(x,y,vx,vy)=>this.hostile.push({x,y,vx,vy}));
    for (const shot of this.shots) {
      shot.x+=shot.vx*dt;
      shot.y-=610*dt;
    }
    this.shots=this.shots.filter(shot=>shot.y>-14 && !this.hit(shot));
    this.enemies=this.enemies.filter(e=>{
      if (e.hp<=0) return false;
      if (e.y<CORE_Y) return true;
      this.damage(e.x,e.harm);
      return false;
    });
    this.hostile=this.hostile.filter(shot=>{
      shot.x+=shot.vx*dt;
      shot.y+=shot.vy*dt;
      if (shot.x<0 || shot.x>WIDTH) return false;
      const shield=this.effects.firewall>0;
      if (overlaps(shot,{ x:this.x,y:PLAYER_Y },shield ? 42 : 19) || shot.y>=CORE_Y) {
        this.damage(shot.x,shot.y>=CORE_Y ? 7 : 9);
        return false;
      }
      return true;
    });
    this.drops=this.drops.filter(drop=>{
      drop.y+=118*dt;
      if (overlaps(drop,{ x:this.x,y:PLAYER_Y },30)) {
        this.power(drop.power);
        return false;
      }
      return drop.y<CORE_Y+26;
    });
    this.particles.update(dt);
    if (this.health<=0 || this.modules.every(module=>module.hp===0)) return "defeat";
    if (this.cursor>=WAVES[this.wave-1].length && !this.enemies.length) {
      if (this.wave===TOTAL_WAVES) return "victory";
      this.wave++;
      this.cursor=0;
      this.next=1.6;
      this.score+=100;
      this.announce("Wave "+this.wave+" incoming");
    }
    return "running";
  }

}
