/**
 * 空间造物局 - 核心数据模型
 * 所有坐标、尺寸均以厘米(cm)为单位，Canvas 绘制时统一缩放。
 */

export class SpaceObject {
  id: string = '';
  typeId: string = '';
  label: string = '';
  x: number = 0;
  y: number = 0;
  width: number = 60;
  height: number = 40;
  rotation: number = 0;
  color: string = '#F97316';
  z: number = 1;

  constructor(id: string, typeId: string, label: string, x: number, y: number,
    width: number, height: number, rotation: number, color: string, z: number) {
    this.id = id;
    this.typeId = typeId;
    this.label = label;
    this.x = x;
    this.y = y;
    this.width = width;
    this.height = height;
    this.rotation = rotation;
    this.color = color;
    this.z = z;
  }

  clone(): SpaceObject {
    return new SpaceObject(this.id, this.typeId, this.label, this.x, this.y,
      this.width, this.height, this.rotation, this.color, this.z);
  }
}

export class SpacePlan {
  id: string = '';
  name: string = '';
  templateId: string = 'dorm';
  spaceWidth: number = 800;
  spaceHeight: number = 600;
  objects: SpaceObject[] = [];
  createdAt: number = 0;
  updatedAt: number = 0;
  version: number = 1;

  constructor(id: string, name: string, templateId: string, spaceWidth: number,
    spaceHeight: number, objects: SpaceObject[], createdAt: number, updatedAt: number) {
    this.id = id;
    this.name = name;
    this.templateId = templateId;
    this.spaceWidth = spaceWidth;
    this.spaceHeight = spaceHeight;
    this.objects = objects;
    this.createdAt = createdAt;
    this.updatedAt = updatedAt;
  }

  clone(): SpacePlan {
    const copy: SpaceObject[] = [];
    for (let i = 0; i < this.objects.length; i++) {
      copy.push(this.objects[i].clone());
    }
    return new SpacePlan(this.id, this.name, this.templateId, this.spaceWidth,
      this.spaceHeight, copy, this.createdAt, this.updatedAt);
  }
}

export class SpaceTemplate {
  id: string = '';
  name: string = '';
  subtitle: string = '';
  width: number = 800;
  height: number = 600;
  floorColor: string = '#EFE7DA';
  wallColor: string = '#D6C7B2';
  accent: string = '#F97316';

  constructor(id: string, name: string, subtitle: string, width: number, height: number,
    floorColor: string, wallColor: string, accent: string) {
    this.id = id;
    this.name = name;
    this.subtitle = subtitle;
    this.width = width;
    this.height = height;
    this.floorColor = floorColor;
    this.wallColor = wallColor;
    this.accent = accent;
  }
}

export class ObjectType {
  id: string = '';
  name: string = '';
  glyph: string = '';
  width: number = 60;
  height: number = 40;
  color: string = '#F97316';
  category: string = '家具';

  constructor(id: string, name: string, glyph: string, width: number, height: number,
    color: string, category: string) {
    this.id = id;
    this.name = name;
    this.glyph = glyph;
    this.width = width;
    this.height = height;
    this.color = color;
    this.category = category;
  }
}

export class ConflictPair {
  firstId: string = '';
  secondId: string = '';
  ratio: number = 0;

  constructor(firstId: string, secondId: string, ratio: number) {
    this.firstId = firstId;
    this.secondId = secondId;
    this.ratio = ratio;
  }
}

export class ValidationResult {
  ok: boolean = false;
  message: string = '';

  constructor(ok: boolean, message: string) {
    this.ok = ok;
    this.message = message;
  }
}

export class PlanActionResult {
  ok: boolean = false;
  message: string = '';
  plan: SpacePlan | null = null;
  plans: SpacePlan[] = [];

  constructor(ok: boolean, message: string, plan: SpacePlan | null, plans: SpacePlan[]) {
    this.ok = ok;
    this.message = message;
    this.plan = plan;
    this.plans = plans;
  }
}

export class LoadResult {
  ok: boolean = false;
  message: string = '';
  plans: SpacePlan[] = [];

  constructor(ok: boolean, message: string, plans: SpacePlan[]) {
    this.ok = ok;
    this.message = message;
    this.plans = plans;
  }
}
