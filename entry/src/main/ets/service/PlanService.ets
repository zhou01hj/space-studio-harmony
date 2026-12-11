import {
  PlanActionResult,
  SpaceObject,
  SpacePlan,
  SpaceTemplate,
  ValidationResult
} from '../model/Types';
import { getTemplate } from '../model/Catalog';
import {
  createPlan,
  deserializePlans,
  seedPlans,
  serializePlans
} from '../model/PlanModel';
import { normalizeName, uniquePlanName, validatePlanName } from '../model/PlanValidator';
import { PlanStore } from './PlanStore';

export const MAX_PLANS: number = 20;

export class PlanService {
  private store: PlanStore;

  constructor(store: PlanStore) {
    this.store = store;
  }

  async bootstrap(now: number): Promise<PlanActionResult> {
    const raw = await this.store.load();
    const loaded = deserializePlans(raw);
    if (loaded.plans.length > 0) {
      return new PlanActionResult(true, '已恢复本地方案', null, loaded.plans);
    }
    const seeds = seedPlans(now);
    const saved = await this.store.save(serializePlans(seeds));
    const message = saved ? '已创建示例方案' : '已创建示例方案（当前为演示存储）';
    return new PlanActionResult(true, message, null, seeds);
  }

  async persist(plans: SpacePlan[]): Promise<boolean> {
    return this.store.save(serializePlans(plans));
  }

  async create(plans: SpacePlan[], name: string, templateId: string,
    now: number): Promise<PlanActionResult> {
    if (plans.length >= MAX_PLANS) {
      return new PlanActionResult(false, `最多保存 ${MAX_PLANS} 份方案`, null, plans);
    }
    const validation: ValidationResult = validatePlanName(name);
    if (!validation.ok) {
      return new PlanActionResult(false, validation.message, null, plans);
    }
    const names: string[] = [];
    for (let i = 0; i < plans.length; i++) {
      names.push(plans[i].name);
    }
    const finalName = uniquePlanName(normalizeName(name), names);
    const plan = createPlan(finalName, templateId, now);
    const next = plans.slice();
    next.unshift(plan);
    const saved = await this.persist(next);
    const msg = saved ? '方案已创建并保存' : '方案已创建，但本地写入失败';
    return new PlanActionResult(true, msg, plan, next);
  }

  async rename(plans: SpacePlan[], id: string, name: string,
    now: number): Promise<PlanActionResult> {
    const validation = validatePlanName(name);
    if (!validation.ok) {
      return new PlanActionResult(false, validation.message, null, plans);
    }
    const next: SpacePlan[] = [];
    let updated: SpacePlan | null = null;
    for (let i = 0; i < plans.length; i++) {
      if (plans[i].id === id) {
        const copy = plans[i].clone();
        copy.name = normalizeName(name);
        copy.updatedAt = now;
        next.push(copy);
        updated = copy;
      } else {
        next.push(plans[i]);
      }
    }
    if (updated === null) {
      return new PlanActionResult(false, '未找到要重命名的方案', null, plans);
    }
    await this.persist(next);
    return new PlanActionResult(true, '方案名称已更新', updated, next);
  }

  async remove(plans: SpacePlan[], id: string): Promise<PlanActionResult> {
    const next: SpacePlan[] = [];
    let found = false;
    for (let i = 0; i < plans.length; i++) {
      if (plans[i].id === id) {
        found = true;
      } else {
        next.push(plans[i]);
      }
    }
    if (!found) {
      return new PlanActionResult(false, '方案不存在或已被删除', null, plans);
    }
    await this.persist(next);
    return new PlanActionResult(true, '方案已删除', null, next);
  }

  async duplicate(plans: SpacePlan[], id: string, now: number): Promise<PlanActionResult> {
    if (plans.length >= MAX_PLANS) {
      return new PlanActionResult(false, `最多保存 ${MAX_PLANS} 份方案`, null, plans);
    }
    let source: SpacePlan | null = null;
    const names: string[] = [];
    for (let i = 0; i < plans.length; i++) {
      names.push(plans[i].name);
      if (plans[i].id === id) {
        source = plans[i];
      }
    }
    if (source === null) {
      return new PlanActionResult(false, '未找到要复制的方案', null, plans);
    }
    const copy = source.clone();
    copy.id = `plan_${now}_${Math.floor(Math.random() * 10000)}`;
    copy.name = uniquePlanName(`${source.name} 副本`, names);
    copy.createdAt = now;
    copy.updatedAt = now;
    const next = plans.slice();
    next.unshift(copy);
    await this.persist(next);
    return new PlanActionResult(true, '已复制为新方案', copy, next);
  }

  async saveDraft(plans: SpacePlan[], id: string, objects: SpaceObject[],
    now: number): Promise<PlanActionResult> {
    const next: SpacePlan[] = [];
    let updated: SpacePlan | null = null;
    for (let i = 0; i < plans.length; i++) {
      if (plans[i].id === id) {
        const copy = plans[i].clone();
        copy.objects = objects;
        copy.updatedAt = now;
        next.push(copy);
        updated = copy;
      } else {
        next.push(plans[i]);
      }
    }
    if (updated === null) {
      return new PlanActionResult(false, '方案不存在', null, plans);
    }
    await this.persist(next);
    return new PlanActionResult(true, '草稿已自动保存', updated, next);
  }
}

export function templateLabel(templateId: string): string {
  const template: SpaceTemplate = getTemplate(templateId);
  return template.name;
}
