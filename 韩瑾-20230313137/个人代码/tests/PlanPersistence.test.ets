import { describe, it, expect } from '@ohos/hypium';
import { SpaceObject } from '../../../main/ets/model/Types';
import { createPlan, deserializePlans, serializePlans } from '../../../main/ets/model/PlanModel';

export default function planPersistenceTest() {
  describe('PlanPersistence', function () {
    it('serialize_roundtrip_keeps_fields', 0, function () {
      const plan = createPlan('回归方案', 'dorm', 1000);
      plan.objects.push(new SpaceObject('a', 'desk', '书桌', 10, 20, 100, 50, 15, '#3B82F6', 1));
      const result = deserializePlans(serializePlans([plan]));
      expect(result.ok).assertTrue();
      expect(result.plans[0].name).assertEqual('回归方案');
      expect(result.plans[0].objects[0].rotation).assertEqual(15);
    });

    it('malformed_json_is_safe', 0, function () {
      const result = deserializePlans('{broken');
      expect(result.ok).assertFalse();
      expect(result.plans.length).assertEqual(0);
    });

    it('empty_payload_is_valid_empty_list', 0, function () {
      const result = deserializePlans('');
      expect(result.ok).assertTrue();
      expect(result.plans.length).assertEqual(0);
    });
  });
}
