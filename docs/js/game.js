import { PALETTE as C, POWERS, WIDTH, HEIGHT, CORE_Y, drawPlayer, drawEnemy } from "./entities.js";
import { Mission, TOTAL_WAVES } from "./mission.js";
import { bindInput } from "./input.js";
import { loadProgress, recordProgress } from "./achievements.js";

const ids = ["field","arena","sound","pause","overlay","overline","overlay-title","result","awards","start","return",
  "dial","integrity","integrity-state","wave","kills","score","best","defense","boosts","modules","event","flight-status"];
const ui = Object.fromEntries(ids.map(id=>[id,document.getElementById(id)]));
const ctx = ui.field.getContext("2d");
let storage;
try { storage=window.localStorage; } catch { /* Some embedded contexts disable storage. */ }
let progress=loadProgress(storage);
let status="standby";
let soundEnabled=false;
let audio;
const motion=matchMedia("(prefers-reduced-motion: reduce)");
const mission=new Mission({ announce:message=>{ ui.event.textContent=message; }, sound:beep, reduced:()=>motion.matches });
const input=bindInput({ arena:ui.arena, enabled:()=>status==="running",pause:togglePause,firewall:()=>mission.firewall() });

function beep(hertz,length) {
  if (!soundEnabled || audio?.state!=="running") return;
  const tone=audio.createOscillator();
  const gain=audio.createGain();
  const now=audio.currentTime;
  tone.type="sine";
  tone.frequency.value=hertz;
  gain.gain.setValueAtTime(.035,now);
  gain.gain.exponentialRampToValueAtTime(.001,now+length);
  tone.connect(gain).connect(audio.destination);
  tone.start(now);
  tone.stop(now+length);
}

ui.sound.addEventListener("click", async ()=>{
  try {
    soundEnabled=!soundEnabled;
    if (soundEnabled) {
      audio ??= new AudioContext();
      await audio.resume();
      beep(390,.13);
    }
  } catch { soundEnabled=false; }
  ui.sound.textContent=soundEnabled ? "Sound on" : "Sound off";
  ui.sound.setAttribute("aria-pressed", String(soundEnabled));
});

function setStatus(next) {
  status=next;
  input.clear();
  ui.arena.toggleAttribute("data-running",next==="running");
  ui.overlay.hidden=next==="running";
  ui.pause.disabled=!["running","paused"].includes(next);
  ui.pause.textContent=next==="paused" ? "Resume" : "Pause";
  ui["flight-status"].textContent=next.toUpperCase();
}

function togglePause() {
  if (!["running","paused"].includes(status)) return false;
  if (status==="paused") {
    setStatus("running");
    ui.field.focus({preventScroll:true});
  } else {
    setStatus("paused");
    ui.overline.textContent="FLIGHT CONTROL";
    ui["overlay-title"].textContent="Mission paused";
    ui.result.textContent="Resume when you’re ready.";
    ui.start.textContent="Resume mission";
    ui.start.focus({preventScroll:true});
  }
  return true;
}

function finish(next) {
  setStatus(next);
  const won=next==="victory";
  const saved=recordProgress(storage,progress,mission,won);
  progress=saved.progress;
  ui.overline.textContent=won ? "THREATS NEUTRALIZED" : "SYSTEM BREACH DETECTED";
  ui["overlay-title"].textContent=won ? "The Archive Endures" : "The Archive Has Fallen";
  ui.result.textContent=`Score ${mission.score.toLocaleString()} · Highest wave ${mission.wave} · ${mission.kills} threats neutralized`;
  ui.awards.hidden=!won && !saved.unlocked.length;
  ui.awards.textContent=saved.unlocked.length ? "Unlocked · "+saved.unlocked.join(" · ") : "All previously earned achievements retained.";
  ui.start.textContent="Restart mission";
  ui.return.hidden=false;
  ui["overlay-title"].focus({preventScroll:true});
}

ui.field.tabIndex=-1;
ui.start.addEventListener("click",()=>{
  if (status==="paused") { togglePause(); return; }
  mission.reset();
  ui.return.hidden=true;
  ui.awards.hidden=true;
  ui.event.textContent="Wave 1 incoming";
  setStatus("running");
  ui.field.focus({preventScroll:true});
});
ui.pause.addEventListener("click",togglePause);
document.addEventListener("visibilitychange",()=>{
  if (document.hidden && status==="running") togglePause();
});

const moduleLabels=mission.modules.map(({name})=>{
  const li=document.createElement("li");
  const state=document.createElement("span");
  li.append(name,state);
  ui.modules.append(li);
  return state;
});

function hud() {
  const hp=mission.health;
  ui.dial.style.setProperty("--health",hp+"%");
  ui.integrity.textContent=hp+"%";
  ui["integrity-state"].textContent=hp>60 ? "STABLE" : hp>25 ? "DEGRADED" : hp>0 ? "CRITICAL" : "OFFLINE";
  ui.wave.textContent=String(mission.wave).padStart(2,"0")+" / "+String(TOTAL_WAVES).padStart(2,"0");
  ui.kills.textContent=mission.kills;
  ui.score.textContent=mission.score.toLocaleString();
  ui.best.textContent=progress.best.toLocaleString();
  ui.defense.textContent=mission.effects.firewall>0 ? "Firewall active · "+Math.ceil(mission.effects.firewall)+"s"
    : mission.cooldown>0 ? "Firewall recharging · "+Math.ceil(mission.cooldown)+"s" : "Firewall ready";
  const active=POWERS.filter(([kind])=>kind!=="firewall" && mission.effects[kind]>0)
    .map(([kind,name])=>name+" · "+Math.ceil(mission.effects[kind])+"s");
  ui.boosts.textContent=active.join(" / ");
  ui.boosts.hidden=!active.length;
  mission.modules.forEach((m,i)=>{ moduleLabels[i].textContent=["OFFLINE","DAMAGED","ONLINE"][m.hp]; });
}

const backdrop=document.createElement("canvas");
backdrop.width=WIDTH;
backdrop.height=HEIGHT;

function drawBackdrop() {
  const bg=backdrop.getContext("2d");
  const iris=bg.createRadialGradient(WIDTH/2,266,15,WIDTH/2,266,440);
  iris.addColorStop(0,C.metal);
  iris.addColorStop(1,C.dark);
  bg.fillStyle=iris;
  bg.fillRect(0,0,WIDTH,HEIGHT);
  bg.strokeStyle=C.grey;
  bg.globalAlpha=.18;
  bg.beginPath();
  for (let x=16;x<WIDTH;x+=32) { bg.moveTo(x,0);bg.lineTo(x,CORE_Y); }
  for (let y=18;y<CORE_Y;y+=32) { bg.moveTo(0,y);bg.lineTo(WIDTH,y); }
  bg.stroke();
  bg.globalAlpha=.45;
  bg.strokeRect(10,10,WIDTH-20,CORE_Y-20);
  for (const r of [76,122,195]) {
    bg.beginPath();bg.ellipse(400,256,r,r*.65,-.18,0,Math.PI*2);bg.stroke();
  }
  bg.fillStyle=C.ice;
  for (let i=0;i<88;i++) bg.fillRect((i*i*139+113)%WIDTH,(i*i*61+i*137)%CORE_Y,i%8===0 ? 2 : 1,1);
  bg.globalAlpha=1;
  bg.font="12px monospace";
  bg.fillStyle=C.grey;
  bg.fillText("MYH-01   /   DEFENSE VECTOR",25,34);
  bg.textAlign="right";
  bg.fillText("SECTOR 01   /   CORE PERIMETER",775,34);
}
drawBackdrop();

function render() {
  ctx.drawImage(backdrop,0,0);
  ctx.fillStyle=C.grey;
  ctx.fillRect(0,CORE_Y,WIDTH,1);
  ctx.textAlign="center";
  ctx.font="15px monospace";
  const width=WIDTH/mission.modules.length;
  mission.modules.forEach((module,i)=>{
    const left=i*width+5;
    ctx.fillStyle=C.metal;
    ctx.fillRect(left,CORE_Y+8,width-10,46);
    ctx.fillStyle=module.hp===2 ? C.ice : C.grey;
    ctx.fillText(module.name.toUpperCase(),left+(width-10)/2,CORE_Y+30);
    if (module.hp>0) ctx.fillRect(left+10,CORE_Y+40,(width-30)*module.hp/2,3);
  });
  for (const entity of mission.enemies) drawEnemy(ctx,entity,mission.effects.scan);
  ctx.fillStyle=C.ice;
  for (const shot of mission.shots) ctx.fillRect(shot.x-1.5,shot.y-11,3,14);
  ctx.strokeStyle=C.ice;
  for (const shot of mission.hostile) ctx.strokeRect(shot.x-3,shot.y-3,6,6);
  for (const drop of mission.drops) {
    ctx.strokeRect(drop.x-10,drop.y-10,20,20);
    ctx.fillText("+",drop.x,drop.y+5);
  }
  mission.particles.draw(ctx,C.ice);
  drawPlayer(ctx,mission.x,mission.effects.firewall>0,motion.matches ? 0 : Math.sin(mission.age*24)*2);
}

const STEP=1/120;
let elapsed=0;
let prev=0;
let hudTime=0;
hud();
ui.start.disabled=false;
function tick(time) {
  const delta=Math.min(.05,(time-(prev || time))/1000);
  prev=time;
  if (status==="running") {
    elapsed+=delta;
    while (elapsed>=STEP && status==="running") {
      const outcome=mission.step(STEP,input);
      if (outcome!=="running") finish(outcome);
      elapsed-=STEP;
    }
  } else elapsed=0;
  if (time-hudTime>=110) { hudTime=time; hud(); }
  render();
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
