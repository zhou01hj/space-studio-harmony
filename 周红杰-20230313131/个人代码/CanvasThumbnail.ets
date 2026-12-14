import { getTemplate } from '../model/Catalog';
import { SpaceObject, SpacePlan, SpaceTemplate } from '../model/Types';

@Component
export struct CanvasThumbnail {
  @Prop plan: SpacePlan = new SpacePlan('', '', 'dorm', 800, 600, [], 0, 0);
  @Prop thumbWidth: number = 104;
  @Prop thumbHeight: number = 78;
  private settings: RenderingContextSettings = new RenderingContextSettings(true);
  private ctx: CanvasRenderingContext2D = new CanvasRenderingContext2D(this.settings);

  private roundedRect(x: number, y: number, w: number, h: number, r: number): void {
    const radius = Math.min(r, Math.min(w, h) / 2);
    this.ctx.beginPath();
    this.ctx.moveTo(x + radius, y);
    this.ctx.lineTo(x + w - radius, y);
    this.ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    this.ctx.lineTo(x + w, y + h - radius);
    this.ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
    this.ctx.lineTo(x + radius, y + h);
    this.ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
    this.ctx.lineTo(x, y + radius);
    this.ctx.quadraticCurveTo(x, y, x + radius, y);
    this.ctx.closePath();
  }

  private draw(): void {
    const w = this.thumbWidth;
    const h = this.thumbHeight;
    const template: SpaceTemplate = getTemplate(this.plan.templateId);
    const scale = Math.min(w / this.plan.spaceWidth, h / this.plan.spaceHeight);
    const offsetX = (w - this.plan.spaceWidth * scale) / 2;
    const offsetY = (h - this.plan.spaceHeight * scale) / 2;
    this.ctx.clearRect(0, 0, w, h);
    this.ctx.fillStyle = template.floorColor;
    this.roundedRect(0, 0, w, h, 10);
    this.ctx.fill();
    this.ctx.save();
    this.ctx.translate(offsetX, offsetY);
    this.ctx.strokeStyle = 'rgba(15, 23, 42, 0.10)';
    this.ctx.lineWidth = 0.8;
    for (let x = 0; x <= this.plan.spaceWidth; x += 100) {
      this.ctx.beginPath();
      this.ctx.moveTo(x * scale, 0);
      this.ctx.lineTo(x * scale, this.plan.spaceHeight * scale);
      this.ctx.stroke();
    }
    const objects: SpaceObject[] = this.plan.objects;
    for (let i = 0; i < objects.length; i++) {
      const item = objects[i];
      this.ctx.fillStyle = item.color;
      this.roundedRect(item.x * scale, item.y * scale,
        item.width * scale, item.height * scale, 3);
      this.ctx.fill();
    }
    this.ctx.restore();
  }

  build() {
    Canvas(this.ctx)
      .width(this.thumbWidth)
      .height(this.thumbHeight)
      .onReady(() => {
        this.draw();
      })
  }
}
