export class Particles {
  items = [];

  burst(x, y, count, reduced) {
    if (reduced) return;
    for (let i = 0; i < count && this.items.length < 270; i++) {
      const angle = Math.random() * Math.PI * 2;
      const speed = 25 + Math.random() * 135;
      this.items.push({ x, y, vx:Math.cos(angle)*speed, vy:Math.sin(angle)*speed, life:.65 });
    }
  }

  update(dt) {
    for (const item of this.items) {
      item.x += item.vx * dt;
      item.y += item.vy * dt;
      item.life -= dt;
    }
    this.items = this.items.filter(item => item.life > 0);
  }

  draw(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    for (const item of this.items) {
      ctx.globalAlpha = item.life;
      ctx.fillRect(item.x, item.y, 2, 2);
    }
    ctx.restore();
  }
}
