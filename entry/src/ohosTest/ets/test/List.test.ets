import geometryTest from './Geometry.test';
import historyTest from './History.test';
import planRulesTest from './PlanRules.test';
import planPersistenceTest from './PlanPersistence.test';

export default function testsuite() {
  geometryTest();
  historyTest();
  planRulesTest();
  planPersistenceTest();
}
