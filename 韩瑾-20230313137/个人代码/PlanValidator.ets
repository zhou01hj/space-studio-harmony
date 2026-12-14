import { SpaceObject, ValidationResult } from './Types';

export function normalizeName(name: string): string {
  return name.trim().replace(/\s+/g, ' ');
}

export function validatePlanName(name: string): ValidationResult {
  const normalized = normalizeName(name);
  if (normalized.length === 0) {
    return new ValidationResult(false, '方案名称不能为空');
  }
  if (normalized.length < 2) {
    return new ValidationResult(false, '方案名称至少需要 2 个字符');
  }
  if (normalized.length > 20) {
    return new ValidationResult(false, '方案名称不能超过 20 个字符');
  }
  if (/[\u0000-\u001f]/.test(normalized)) {
    return new ValidationResult(false, '方案名称包含不可见控制字符');
  }
  return new ValidationResult(true, '');
}

export function validateObjects(objects: SpaceObject[]): ValidationResult {
  if (objects.length === 0) {
    return new ValidationResult(false, '空间里还没有物件');
  }
  for (let i = 0; i < objects.length; i++) {
    const item = objects[i];
    if (item.id.length === 0 || item.typeId.length === 0) {
      return new ValidationResult(false, '存在缺少标识的物件');
    }
    if (item.width <= 0 || item.height <= 0) {
      return new ValidationResult(false, `「${item.label}」的尺寸不合法`);
    }
  }
  return new ValidationResult(true, '');
}

export function uniquePlanName(name: string, existingNames: string[]): string {
  const normalized = normalizeName(name);
  if (existingNames.indexOf(normalized) < 0) {
    return normalized;
  }
  let index = 2;
  while (index < 100) {
    const suffix = ` (${index})`;
    const kept = normalized.substring(0, Math.max(1, 20 - suffix.length));
    const candidate = `${kept}${suffix}`;
    if (existingNames.indexOf(candidate) < 0) {
      return candidate;
    }
    index += 1;
  }
  return normalized;
}
