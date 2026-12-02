export const PALETTE = { dark:"#101318", metal:"#242930", grey:"#858F9D", ice:"#E4EBF5" };
export const WIDTH = 800;
export const HEIGHT = 620;
export const CORE_Y = 556;
export const PLAYER_Y = 500;
export const MODULES = ["React","Laravel","Oracle",".NET","AWS","OpenAI"];
export const POWERS = [
  ["patch","Patch update","Restored system integrity"],
  ["firewall","Firewall boost","Extended firewall protection"],
  ["scan","Security scan","Spyware revealed"],
  ["multi","Multithreading","Triple security pulses"],
  ["slow","Quarantine field","Threat movement slowed"],
  ["restore","System restore","Recovered a technology module"],
];
export const TYPES = {
  virus:    { hp:1,  speed:84, radius:14, harm:9,  points:100 },
  fragment: { hp:1,  speed:102,radius:8,  harm:4,  points:35 },
  worm:     { hp:2,  speed:54, radius:15, harm:13, points:160 },
  trojan:   { hp:4,  speed:39, radius:25, harm:21, points:240 },
  spyware:  { hp:2,  speed:65, radius:16, harm:14, points:200 },
  ransom:   { hp:6,  speed:35, radius:28, harm:34, points:300 },
  rootkit:  { hp:42, speed:28, radius:49, harm:48, points:2200 },
};

export function clamp(value, min, max) { return Math.max(min, Math.min(max,value)); }

export function enemy(type, x, y = -50) {
  const spec = TYPES[type];
  return { type,x,y,origin:x,age:0, hp:spec.hp, fire:1.1, ...spec };
}

export function phase(entity) {
  return entity.hp > 28 ? 1 : entity.hp > 13 ? 2 : 3;
}

export function revealed(entity, scan) {
  return entity.type !== "spyware" || scan > 0 || entity.age % 2.8 < 1.35 || entity.y > CORE_Y-78;
}

export function stepEnemy(entity, dt, slow, wave, emit) {
  entity.age += dt;
  if (entity.type === "rootkit") {
    const stage = phase(entity);
    entity.y = Math.min(126 + (stage-1)*43, entity.y + entity.speed*dt*slow);
    entity.x = WIDTH/2 + Math.sin(entity.age*(.65+stage*.23))*(132+stage*30);
    entity.fire -= dt;
    if (entity.y > 38 && entity.fire <= 0) {
      entity.fire = 2.35 - stage*.34;
      for (let i = -stage; i <= stage; i++) emit(entity.x,entity.y+30,i*65,165+stage*18);
    }
    return;
  }
  const boost = 1 + (wave-1)*.055;
  entity.y += entity.speed * boost * dt * slow;
  const amplitude = { virus:25,fragment:20,worm:87,spyware:48,trojan:0,ransom:9 }[entity.type];
  const frequency = { virus:5,fragment:9,worm:2.8,spyware:3,trojan:1,ransom:1.3 }[entity.type];
  entity.x = clamp(entity.origin+Math.sin(entity.age*frequency)*amplitude,24,WIDTH-24);
}

export function overlaps(a, b, radius) {
  return (a.x-b.x)**2 + (a.y-b.y)**2 < radius**2;
}

function trace(ctx, points) {
  ctx.beginPath();
  for (const [index, [x,y]] of points.entries()) {
    if (index === 0) ctx.moveTo(x,y);
    else ctx.lineTo(x,y);
  }
  ctx.closePath();
}

function polygon(ctx, count, radius, inner=radius, rotation=-Math.PI/2) {
  const vertices = [];
  const sides = inner === radius ? count : count*2;
  for (let i=0; i<sides; i++) {
    const angle=rotation+i*Math.PI*2/sides;
    const r= i%2 ? inner : radius;
    vertices.push([Math.cos(angle)*r,Math.sin(angle)*r]);
  }
  trace(ctx,vertices);
  ctx.fill();
  ctx.stroke();
}

export function drawEnemy(ctx, e, scan) {
  ctx.save();
  ctx.translate(e.x,e.y);
  ctx.globalAlpha = revealed(e,scan) ? 1 : .18;
  ctx.strokeStyle = PALETTE.ice;
  ctx.fillStyle = PALETTE.metal;
  ctx.lineWidth = 1.6;
  switch (e.type) {
    case "virus":
    case "fragment":
      polygon(ctx,7,e.radius,e.radius*.65);
      ctx.fillStyle=PALETTE.ice;
      polygon(ctx,4,e.radius*.23);
      break;
    case "worm":
      for (let i=4; i>=0; i--) {
        ctx.save();
        ctx.translate(Math.sin(e.age*2.8-i*.4)*i*5,-i*10);
        polygon(ctx,6,i ? 10-i : 15);
        ctx.restore();
      }
      break;
    case "trojan":
      if (e.hp > 1) polygon(ctx,6,25);
      ctx.fillStyle=PALETTE.grey;
      polygon(ctx,4,13);
      break;
    case "spyware":
      ctx.setLineDash([3,4]);
      polygon(ctx,4,19);
      ctx.setLineDash([]);
      polygon(ctx,4,7);
      break;
    case "ransom":
      polygon(ctx,8,28);
      ctx.fillStyle=PALETTE.dark;
      polygon(ctx,4,21);
      ctx.beginPath();
      for (let i=-12;i<=12;i+=6) { ctx.moveTo(i,-3);ctx.lineTo(i,3); }
      ctx.stroke();
      break;
    case "rootkit":
      for (let i=0;i<4-phase(e);i++) polygon(ctx,8,56-i*10);
      ctx.fillStyle=PALETTE.dark;
      polygon(ctx,4,25);
      ctx.fillStyle=PALETTE.ice;
      polygon(ctx,4,9);
      ctx.fillStyle=PALETTE.grey;
      ctx.fillRect(-50,-64,100,3);
      ctx.fillStyle=PALETTE.ice;
      ctx.fillRect(-50,-64,100*e.hp/TYPES.rootkit.hp,3);
      break;
  }
  ctx.restore();
}

export function drawPlayer(ctx, x, shield, flicker) {
  ctx.save();
  ctx.translate(x,PLAYER_Y);
  ctx.strokeStyle=PALETTE.ice;
  ctx.fillStyle=PALETTE.metal;
  ctx.lineWidth=1.7;
  trace(ctx,[[0,-24],[12,-3],[32,17],[13,12],[0,21],[-13,12],[-32,17],[-12,-3]]);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle=PALETTE.ice;
  polygon(ctx,4,5);
  ctx.beginPath();
  ctx.moveTo(-6,23);ctx.lineTo(0,29+flicker);ctx.lineTo(6,23);
  ctx.stroke();
  if (shield) {
    ctx.strokeStyle=PALETTE.grey;
    ctx.beginPath(); ctx.arc(0,0,39,0,Math.PI*2); ctx.stroke();
    ctx.strokeStyle=PALETTE.ice;
    ctx.beginPath();ctx.arc(0,0,44,Math.PI*1.12,Math.PI*1.88);ctx.stroke();
  }
  ctx.restore();
}
