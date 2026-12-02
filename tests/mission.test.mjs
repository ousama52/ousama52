import { test } from "node:test";
import assert from "node:assert/strict";
import { Mission } from "../docs/js/mission.js";
import { CORE_Y, PLAYER_Y, WIDTH, enemy, phase, revealed, stepEnemy } from "../docs/js/entities.js";
import { loadProgress, recordProgress } from "../docs/js/achievements.js";

const idle = { target:null, pressed:()=>false };

test("virus splits on contact and awards score; armored trojan survives the first hit",()=>{
  const m=new Mission();
  m.enemies=[enemy("virus",400,200),enemy("trojan",500,200)];
  assert.equal(m.hit({x:400,y:200}),true);
  assert.equal(m.kills,1);
  assert.equal(m.score,100);
  assert.equal(m.enemies.filter(e=>e.type==="fragment").length,2);
  assert.equal(m.hit({x:500,y:200}),true);
  assert.equal(m.enemies[1].hp,3);
});

test("worms curve, ransomware incurs heavy damage, and scan reveals hidden spyware",()=>{
  const m=new Mission();
  const worm=enemy("worm",400,0);
  stepEnemy(worm,.3,1,1,()=>{});
  assert.notEqual(worm.x,worm.origin);
  const spyware=enemy("spyware",400,200);
  spyware.age=2;
  assert.equal(revealed(spyware,0),false);
  assert.equal(revealed(spyware,1),true);
  m.enemies=[enemy("ransom",53,CORE_Y)];
  m.step(1/120,idle);
  assert.equal(m.health,66);
  assert.equal(m.modules[0].hp,0);
});

test("Rootkit attack phase increases the spread",()=>{
  const boss=enemy("rootkit",400,55);
  for (const [hp,stage,expected] of [[42,1,3],[25,2,5],[10,3,7]]) {
    boss.hp=hp;
    boss.fire=0;
    const projectiles=[];
    stepEnemy(boss,1/120,1,6,(...shot)=>projectiles.push(shot));
    assert.equal(phase(boss),stage);
    assert.equal(projectiles.length,expected);
  }
});

test("power-ups affect the simulation and a shield blocks a breach",()=>{
  const m=new Mission();
  m.firewall();
  m.damage(52,34);
  assert.equal(m.health,100);
  m.effects.firewall=0;
  m.damage(52,34);
  m.power(0);
  assert.equal(m.health,92);
  m.power(1);
  assert.equal(m.effects.firewall,7);
  m.power(2);
  assert.equal(m.effects.scan,9);
  m.power(3);
  m.fire();
  assert.equal(m.shots.length,3);
  m.power(4);
  assert.equal(m.effects.slow,9);
  m.power(5);
  assert.equal(m.modules[0].hp,2);
});

test("an unattended mission reaches defeat",()=>{
  const m=new Mission({random:()=>.5,reduced:()=>true});
  let status="running";
  for(let frame=0;frame<7200 && status==="running";frame++) status=m.step(1/120,idle);
  assert.equal(status,"defeat");
});

test("a firing pilot reaches victory through six waves and persists score and awards",()=>{
  const m=new Mission({random:()=>.5,reduced:()=>true});
  const control={target:.5,pressed:name=>name==="fire"};
  let status="running";
  for(let frame=0;frame<26400 && status==="running";frame++){
    const threat=m.enemies.filter(e=>e.y>0).sort((a,b)=>b.y-a.y)[0];
    const drop=m.drops.find(d=>d.y>417 && d.y<510);
    if(drop) control.target=drop.x/WIDTH;
    else if(threat?.type==="rootkit"){
      const stage=phase(threat);
      const flight=Math.max(0,(PLAYER_Y-25-threat.y)/660);
      control.target=(WIDTH/2+Math.sin((threat.age+flight)*(.65+stage*.23))*(132+stage*30))/WIDTH;
    } else if(threat) control.target=threat.x/WIDTH;
    if(m.hostile.some(s=>s.y>490) || m.enemies.some(e=>e.y>CORE_Y-22)) m.firewall();
    status=m.step(1/120,control);
  }
  assert.equal(status,"victory");
  assert.equal(m.wave,6);
  let data;
  const storage={getItem:()=>data,setItem:(_,value)=>{data=value;}};
  const {unlocked}=recordProgress(storage,loadProgress(storage),m,true);
  assert.ok(unlocked.includes("The Last Firewall"));
  assert.equal(loadProgress(storage).best,m.score);
  assert.deepEqual(loadProgress(storage).achievements,unlocked);
  recordProgress(storage,loadProgress(storage),{score:1,kills:0},false);
  assert.equal(loadProgress(storage).best,m.score);
});
