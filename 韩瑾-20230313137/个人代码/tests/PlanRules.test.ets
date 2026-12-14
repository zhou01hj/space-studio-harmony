import { describe, it, expect } from '@ohos/hypium';
import { uniquePlanName, validatePlanName } from '../../../main/ets/model/PlanValidator';

export default function planRulesTest() {
  describe('PlanRules', function () {
    it('name_length_boundary_2_and_20', 0, function () {
      expect(validatePlanName('宿舍').ok).assertTrue();
      expect(validatePlanName('一二三四五六七八九十一二三四五六七八九十').ok).assertTrue();
      expect(validatePlanName('一二三四五六七八九十一二三四五六七八九十一').ok).assertFalse();
    });

    it('blank_name_rejected', 0, function () {
      expect(validatePlanName('    ').ok).assertFalse();
      expect(validatePlanName(' A ').ok).assertFalse();
    });

    it('duplicate_name_gets_sequence', 0, function () {
      expect(uniquePlanName('宿舍方案', ['宿舍方案'])).assertEqual('宿舍方案 (2)');
      expect(uniquePlanName('宿舍方案', ['宿舍方案', '宿舍方案 (2)'])).assertEqual('宿舍方案 (3)');
    });
  });
}
