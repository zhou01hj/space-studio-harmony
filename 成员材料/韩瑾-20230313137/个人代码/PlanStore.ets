export interface PlanStore {
  load(): Promise<string>;
  save(value: string): Promise<boolean>;
}

export class MemoryPlanStore implements PlanStore {
  value: string = '';

  async load(): Promise<string> {
    return this.value;
  }

  async save(value: string): Promise<boolean> {
    this.value = value;
    return true;
  }
}
