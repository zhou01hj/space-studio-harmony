import { getTemplate, OBJECT_TYPES, TEMPLATE_BOOTH, TEMPLATE_DORM } from './Catalog';
import { newId } from '../common/Theme';
import {
  LoadResult,
  ObjectType,
  SpaceObject,
  SpacePlan,
  SpaceTemplate,
  ValidationResult
} from './Types';
import { normalizeName, validatePlanName, validateObjects } from './PlanValidator';

interface ObjectDTO {
  id: string;
  typeId: string;
  label: string;
  x: number;
  y: number;
  width: number;
  height: number;
  rotation: number;
  color: string;
  z: number;
}

interface PlanDTO {
  id: string;
  name: string;
  templateId: string;
  spaceWidth: number;
  spaceHeight: number;
  objects: ObjectDTO[];
  createdAt: number;
  updatedAt: number;
  version: number;
}

function numberOr(value: number, fallback: number): number {
  return typeof value === 'number' && isFinite(value) ? value : fallback;
}

function stringOr(value: string, fallback: string): string {
  return typeof value === 'string' ? value : fallback;
}

export function createPlan(name: string, templateId: string, now: number): SpacePlan {
  const template: SpaceTemplate = getTemplate(templateId);
  const normalized = normalizeName(name);
  return new SpacePlan(newId('plan'), normalized, template.id, template.width,
    template.height, [], now, now);
}

export function createObject(type: ObjectType, x: number, y: number, z: number): SpaceObject {
  return new SpaceObject(newId('obj'), type.id, type.name, x, y, type.width,
    type.height, 0, type.color, z);
}

export function planSummary(plan: SpacePlan): string {
  const template = getTemplate(plan.templateId);
  return `${template.name} · ${plan.objects.length} 件物件 · ${plan.spaceWidth}×${plan.spaceHeight}cm`;
}

export function validatePlan(plan: SpacePlan): ValidationResult {
  const nameResult = validatePlanName(plan.name);
  if (!nameResult.ok) {
    return nameResult;
  }
  if (plan.spaceWidth < 200 || plan.spaceHeight < 200) {
    return new ValidationResult(false, '空间尺寸不合法');
  }
  return validateObjects(plan.objects);
}

export function serializePlans(plans: SpacePlan[]): string {
  return JSON.stringify(plans);
}

export function deserializePlans(raw: string): LoadResult {
  if (raw.trim().length === 0) {
    return new LoadResult(true, '尚无本地方案', []);
  }
  try {
    const parsed = JSON.parse(raw) as PlanDTO[];
    if (!parsed || parsed.length === undefined) {
      return new LoadResult(false, '本地数据格式不正确', []);
    }
    const plans: SpacePlan[] = [];
    for (let i = 0; i < parsed.length; i++) {
      const item = parsed[i];
      if (!item || stringOr(item.id, '').length === 0) {
        continue;
      }
      const objectDtos = item.objects ? item.objects : [];
      const objects: SpaceObject[] = [];
      for (let j = 0; j < objectDtos.length; j++) {
        const o = objectDtos[j];
        objects.push(new SpaceObject(
          stringOr(o.id, `obj_${i}_${j}`),
          stringOr(o.typeId, 'desk'),
          stringOr(o.label, '物件'),
          numberOr(o.x, 0),
          numberOr(o.y, 0),
          numberOr(o.width, 60),
          numberOr(o.height, 40),
          numberOr(o.rotation, 0),
          stringOr(o.color, '#3B82F6'),
          numberOr(o.z, j + 1)
        ));
      }
      const template = getTemplate(stringOr(item.templateId, TEMPLATE_DORM));
      const createdAt = numberOr(item.createdAt, Date.now());
      plans.push(new SpacePlan(
        item.id,
        stringOr(item.name, '未命名方案'),
        template.id,
        numberOr(item.spaceWidth, template.width),
        numberOr(item.spaceHeight, template.height),
        objects,
        createdAt,
        numberOr(item.updatedAt, createdAt)
      ));
    }
    return new LoadResult(true, '已读取本地方案', plans);
  } catch (error) {
    return new LoadResult(false, '本地数据损坏，已使用安全模板', []);
  }
}

export function seedPlans(now: number): SpacePlan[] {
  const plans: SpacePlan[] = [];

  const dorm = createPlan('暖光宿舍 · 初稿', TEMPLATE_DORM, now - 3600000);
  dorm.id = 'seed_dorm_01';
  dorm.objects = [
    new SpaceObject('seed_bed_01', 'bed', '单人床', 35, 40, 190, 90, 0, '#F97316', 1),
    new SpaceObject('seed_desk_01', 'desk', '书桌', 35, 165, 120, 60, 0, '#3B82F6', 2),
    new SpaceObject('seed_chair_01', 'chair', '椅子', 70, 235, 50, 50, 0, '#14B8A6', 3),
    new SpaceObject('seed_ward_01', 'wardrobe', '衣柜', 640, 40, 100, 60, 0, '#8B5CF6', 4),
    new SpaceObject('seed_plant_01', 'plant', '绿植', 710, 520, 40, 40, 0, '#22C55E', 5)
  ];
  dorm.updatedAt = now - 1800000;
  plans.push(dorm);

  const booth = createPlan('社团招新 · 展位 A', TEMPLATE_BOOTH, now - 7200000);
  booth.id = 'seed_booth_01';
  booth.objects = [
    new SpaceObject('seed_booth_01_a', 'booth', '展台', 55, 55, 80, 80, 0, '#F59E0B', 1),
    new SpaceObject('seed_booth_01_b', 'booth', '展台', 245, 55, 80, 80, 0, '#F59E0B', 2),
    new SpaceObject('seed_booth_01_c', 'booth', '展台', 435, 55, 80, 80, 0, '#F59E0B', 3),
    new SpaceObject('seed_booth_01_d', 'sofa', '沙发', 55, 470, 150, 80, 0, '#EC4899', 4),
    new SpaceObject('seed_booth_01_e', 'plant', '绿植', 565, 465, 40, 40, 0, '#22C55E', 5),
    new SpaceObject('seed_booth_01_f', 'lamp', '落地灯', 300, 520, 40, 40, 0, '#EAB308', 6)
  ];
  booth.updatedAt = now - 900000;
  plans.push(booth);

  const corner = createPlan('阳台阅读角', TEMPLATE_DORM, now - 86400000);
  corner.id = 'seed_corner_01';
  corner.objects = [
    new SpaceObject('seed_corner_a', 'sofa', '沙发', 60, 350, 150, 80, 0, '#EC4899', 1),
    new SpaceObject('seed_corner_b', 'desk', '书桌', 520, 60, 120, 60, 90, '#3B82F6', 2),
    new SpaceObject('seed_corner_c', 'chair', '椅子', 610, 130, 50, 50, 0, '#14B8A6', 3),
    new SpaceObject('seed_corner_d', 'plant', '绿植', 690, 500, 40, 40, 0, '#22C55E', 4)
  ];
  corner.updatedAt = now - 43200000;
  plans.push(corner);

  return plans;
}

export function objectTypeFor(typeId: string): ObjectType {
  for (let i = 0; i < OBJECT_TYPES.length; i++) {
    if (OBJECT_TYPES[i].id === typeId) {
      return OBJECT_TYPES[i];
    }
  }
  return OBJECT_TYPES[0];
}
