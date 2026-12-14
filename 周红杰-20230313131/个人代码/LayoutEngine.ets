import { ConflictPair, SpaceObject } from './Types';
import { Bounds, boundsArea, clamp, getObjectBounds, overlapArea, pointInObject } from './Geometry';

export class MoveFeedback {
  objects: SpaceObject[] = [];
  boundaryHit: boolean = false;
  conflictCount: number = 0;

  constructor(objects: SpaceObject[], boundaryHit: boolean, conflictCount: number) {
    this.objects = objects;
    this.boundaryHit = boundaryHit;
    this.conflictCount = conflictCount;
  }
}

export function findConflicts(objects: SpaceObject[]): ConflictPair[] {
  const result: ConflictPair[] = [];
  for (let i = 0; i < objects.length; i++) {
    const a = objects[i];
    const aBounds = getObjectBounds(a);
    const aArea = Math.max(1, boundsArea(aBounds));
    for (let j = i + 1; j < objects.length; j++) {
      const b = objects[j];
      const bBounds = getObjectBounds(b);
      const bArea = Math.max(1, boundsArea(bBounds));
      const area = overlapArea(aBounds, bBounds);
      if (area <= 0) {
        continue;
      }
      const ratio = Math.min(area / aArea, area / bArea);
      if (ratio > 0.02) {
        result.push(new ConflictPair(a.id, b.id, Math.round(ratio * 100)));
      }
    }
  }
  return result;
}

export function conflictIds(objects: SpaceObject[]): string[] {
  const pairs = findConflicts(objects);
  const result: string[] = [];
  for (let i = 0; i < pairs.length; i++) {
    if (result.indexOf(pairs[i].firstId) < 0) {
      result.push(pairs[i].firstId);
    }
    if (result.indexOf(pairs[i].secondId) < 0) {
      result.push(pairs[i].secondId);
    }
  }
  return result;
}

export function hitTest(objects: SpaceObject[], x: number, y: number): SpaceObject | null {
  const ordered = objects.slice();
  ordered.sort((a: SpaceObject, b: SpaceObject) => b.z - a.z);
  for (let i = 0; i < ordered.length; i++) {
    if (pointInObject(ordered[i], x, y)) {
      return ordered[i];
    }
  }
  return null;
}

export function clampObject(obj: SpaceObject, spaceWidth: number, spaceHeight: number): boolean {
  const bounds: Bounds = getObjectBounds(obj);
  let dx = 0;
  let dy = 0;
  if (bounds.left < 0) {
    dx = -bounds.left;
  } else if (bounds.right > spaceWidth) {
    dx = spaceWidth - bounds.right;
  }
  if (bounds.top < 0) {
    dy = -bounds.top;
  } else if (bounds.bottom > spaceHeight) {
    dy = spaceHeight - bounds.bottom;
  }
  if (dx !== 0 || dy !== 0) {
    obj.x += dx;
    obj.y += dy;
    return true;
  }
  return false;
}

export function moveObject(objects: SpaceObject[], id: string, nextX: number, nextY: number,
  spaceWidth: number, spaceHeight: number): MoveFeedback {
  let boundaryHit = false;
  for (let i = 0; i < objects.length; i++) {
    if (objects[i].id === id) {
      objects[i].x = nextX;
      objects[i].y = nextY;
      boundaryHit = clampObject(objects[i], spaceWidth, spaceHeight);
      break;
    }
  }
  return new MoveFeedback(objects.slice(), boundaryHit, findConflicts(objects).length);
}

export function scaleObject(objects: SpaceObject[], id: string, factor: number,
  spaceWidth: number, spaceHeight: number): MoveFeedback {
  for (let i = 0; i < objects.length; i++) {
    if (objects[i].id === id) {
      const obj = objects[i];
      const centerX = obj.x + obj.width / 2;
      const centerY = obj.y + obj.height / 2;
      const width = clamp(obj.width * factor, 20, 300);
      const height = clamp(obj.height * factor, 20, 300);
      obj.width = Math.round(width);
      obj.height = Math.round(height);
      obj.x = centerX - obj.width / 2;
      obj.y = centerY - obj.height / 2;
      const boundaryHit = clampObject(obj, spaceWidth, spaceHeight);
      return new MoveFeedback(objects.slice(), boundaryHit, findConflicts(objects).length);
    }
  }
  return new MoveFeedback(objects.slice(), false, findConflicts(objects).length);
}

export function rotateObject(objects: SpaceObject[], id: string, delta: number,
  spaceWidth: number, spaceHeight: number): MoveFeedback {
  for (let i = 0; i < objects.length; i++) {
    if (objects[i].id === id) {
      const obj = objects[i];
      obj.rotation = (obj.rotation + delta) % 360;
      if (obj.rotation < 0) {
        obj.rotation += 360;
      }
      const boundaryHit = clampObject(obj, spaceWidth, spaceHeight);
      return new MoveFeedback(objects.slice(), boundaryHit, findConflicts(objects).length);
    }
  }
  return new MoveFeedback(objects.slice(), false, findConflicts(objects).length);
}

export function bringForward(objects: SpaceObject[], id: string): SpaceObject[] {
  let maxZ = 0;
  for (let i = 0; i < objects.length; i++) {
    maxZ = Math.max(maxZ, objects[i].z);
  }
  for (let i = 0; i < objects.length; i++) {
    if (objects[i].id === id) {
      if (objects[i].z < maxZ) {
        objects[i].z = maxZ + 1;
      }
      break;
    }
  }
  return objects.slice();
}

export function sendBackward(objects: SpaceObject[], id: string): SpaceObject[] {
  let minZ = 1;
  for (let i = 0; i < objects.length; i++) {
    minZ = Math.min(minZ, objects[i].z);
  }
  for (let i = 0; i < objects.length; i++) {
    if (objects[i].id === id) {
      if (objects[i].z > minZ) {
        objects[i].z = Math.max(1, minZ - 1);
      }
      break;
    }
  }
  return objects.slice();
}
