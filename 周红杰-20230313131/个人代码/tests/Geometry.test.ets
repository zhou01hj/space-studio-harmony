import { describe, it, expect } from '@ohos/hypium';
import { SpaceObject } from '../../../main/ets/model/Types';
import { getObjectBounds, pointInObject } from '../../../main/ets/model/Geometry';
import { findConflicts, moveObject } from '../../../main/ets/model/LayoutEngine';

function obj(id: string, x: number, y: number, w: number, h: number, rotation: number, z: number): SpaceObject {
  return new SpaceObject(id, 'desk', id, x, y, w, h, rotation, '#3B82F6', z);
}

export default function geometryTest() {
  describe('EditorGeometry', function () {
    it('rotated_bounds_swap_width_height', 0, function () {
      const item = obj('a', 100, 100, 100, 40, 90, 1);
      const bounds = getObjectBounds(item);
      expect(Math.round(bounds.right - bounds.left)).assertEqual(40);
      expect(Math.round(bounds.bottom - bounds.top)).assertEqual(100);
    });

    it('rotated_point_hit_test', 0, function () {
      const item = obj('a', 100, 100, 100, 40, 90, 1);
      expect(pointInObject(item, 150, 150)).assertTrue();
      expect(pointInObject(item, 150, 180)).assertFalse();
    });

    it('overlap_detected_and_edge_touch_ignored', 0, function () {
      const a = obj('a', 0, 0, 100, 100, 0, 1);
      const b = obj('b', 50, 50, 100, 100, 0, 2);
      const c = obj('c', 100, 0, 100, 100, 0, 3);
      expect(findConflicts([a, b]).length).assertEqual(1);
      expect(findConflicts([a, c]).length).assertEqual(0);
    });

    it('boundary_clamp_returns_feedback', 0, function () {
      const item = obj('a', -20, -30, 100, 80, 0, 1);
      const feedback = moveObject([item], 'a', -20, -30, 800, 600);
      expect(feedback.boundaryHit).assertTrue();
      expect(feedback.objects[0].x).assertEqual(0);
      expect(feedback.objects[0].y).assertEqual(0);
    });
  });
}
