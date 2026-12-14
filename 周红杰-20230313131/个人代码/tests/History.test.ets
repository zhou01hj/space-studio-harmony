import { describe, it, expect } from '@ohos/hypium';
import { HistoryStack } from '../../../main/ets/model/HistoryStack';

export default function historyTest() {
  describe('EditorHistory', function () {
    it('undo_and_redo_restore_snapshot', 0, function () {
      const history = new HistoryStack(30);
      history.push('[{"x":0}]');
      const undo = history.undo('[{"x":50}]');
      expect(undo).assertEqual('[{"x":0}]');
      expect(history.canRedo()).assertTrue();
      expect(history.redo('[{"x":0}]')).assertEqual('[{"x":50}]');
    });

    it('empty_history_returns_null', 0, function () {
      const history = new HistoryStack(30);
      expect(history.undo('[]')).assertNull();
      expect(history.redo('[]')).assertNull();
      expect(history.canUndo()).assertFalse();
    });
  });
}
