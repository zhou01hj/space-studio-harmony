import { ObjectType, SpaceTemplate } from './Types';

export const TEMPLATE_DORM: string = 'dorm';
export const TEMPLATE_BOOTH: string = 'booth';

export const SPACE_TEMPLATES: SpaceTemplate[] = [
  new SpaceTemplate(TEMPLATE_DORM, '宿舍改造', '6.4m × 5.2m · 四人间的松弛感', 800, 600,
    '#EFE7DA', '#D8C8B2', '#F97316'),
  new SpaceTemplate(TEMPLATE_BOOTH, '社团展位', '6.0m × 6.0m · 招新与作品陈列', 700, 700,
    '#E7EEE9', '#BFD2C5', '#14B8A6')
];

export const OBJECT_TYPES: ObjectType[] = [
  new ObjectType('bed', '单人床', '床', 190, 90, '#F97316', '家具'),
  new ObjectType('desk', '书桌', '桌', 120, 60, '#3B82F6', '家具'),
  new ObjectType('wardrobe', '衣柜', '柜', 100, 60, '#8B5CF6', '家具'),
  new ObjectType('chair', '椅子', '椅', 50, 50, '#14B8A6', '家具'),
  new ObjectType('sofa', '沙发', '沙', 150, 80, '#EC4899', '家具'),
  new ObjectType('booth', '展台', '展', 80, 80, '#F59E0B', '陈列'),
  new ObjectType('plant', '绿植', '植', 40, 40, '#22C55E', '装饰'),
  new ObjectType('lamp', '落地灯', '灯', 40, 40, '#EAB308', '装饰')
];

export function getTemplate(id: string): SpaceTemplate {
  for (let i = 0; i < SPACE_TEMPLATES.length; i++) {
    if (SPACE_TEMPLATES[i].id === id) {
      return SPACE_TEMPLATES[i];
    }
  }
  return SPACE_TEMPLATES[0];
}

export function getObjectType(id: string): ObjectType {
  for (let i = 0; i < OBJECT_TYPES.length; i++) {
    if (OBJECT_TYPES[i].id === id) {
      return OBJECT_TYPES[i];
    }
  }
  return OBJECT_TYPES[0];
}

export function getObjectTypesByCategory(category: string): ObjectType[] {
  if (category === '全部') {
    return OBJECT_TYPES;
  }
  const result: ObjectType[] = [];
  for (let i = 0; i < OBJECT_TYPES.length; i++) {
    if (OBJECT_TYPES[i].category === category) {
      result.push(OBJECT_TYPES[i]);
    }
  }
  return result;
}

export const CATEGORIES: string[] = ['全部', '家具', '陈列', '装饰'];
