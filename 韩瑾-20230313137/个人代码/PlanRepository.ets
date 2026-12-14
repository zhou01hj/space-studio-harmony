import preferences from '@ohos.data.preferences';
import common from '@ohos.app.ability.common';
import hilog from '@ohos.hilog';
import { PlanStore } from './PlanStore';

export class PreferencesPlanStore implements PlanStore {
  private context: common.UIAbilityContext;
  private preference: preferences.Preferences | null = null;
  private memoryFallback: string = '';
  private readonly storeName: string = 'space_studio_store';
  private readonly dataKey: string = 'plans_json';

  constructor(context: common.UIAbilityContext) {
    this.context = context;
  }

  private async getPreference(): Promise<preferences.Preferences | null> {
    if (this.preference !== null) {
      return this.preference;
    }
    try {
      this.preference = await preferences.getPreferences(this.context, this.storeName);
      return this.preference;
    } catch (error) {
      hilog.error(0x0000, 'SpaceStudio', 'preferences unavailable: %{public}s', JSON.stringify(error));
      return null;
    }
  }

  async load(): Promise<string> {
    const preference = await this.getPreference();
    if (preference === null) {
      return this.memoryFallback;
    }
    try {
      const value = await preference.get(this.dataKey, '');
      if (typeof value === 'string') {
        this.memoryFallback = value;
        return value;
      }
      return '';
    } catch (error) {
      hilog.error(0x0000, 'SpaceStudio', 'load plans failed: %{public}s', JSON.stringify(error));
      return this.memoryFallback;
    }
  }

  async save(value: string): Promise<boolean> {
    this.memoryFallback = value;
    const preference = await this.getPreference();
    if (preference === null) {
      return false;
    }
    try {
      await preference.put(this.dataKey, value);
      await preference.flush();
      return true;
    } catch (error) {
      hilog.error(0x0000, 'SpaceStudio', 'save plans failed: %{public}s', JSON.stringify(error));
      return false;
    }
  }
}
