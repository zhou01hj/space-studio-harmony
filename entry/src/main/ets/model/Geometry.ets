import { SpaceObject } from './Types';

export class Point {
  x: number = 0;
  y: number = 0;

  constructor(x: number, y: number) {
    this.x = x;
    this.y = y;
  }
}

export class Bounds {
  left: number = 0;
  top: number = 0;
  right: number = 0;
  bottom: number = 0;

  constructor(left: number, top: number, right: number, bottom: number) {
    this.left = left;
    this.top = top;
    this.right = right;
    this.bottom = bottom;
  }
}

export function toRadians(degree: number): number {
  return degree * Math.PI / 180;
}

export function rotatePoint(px: number, py: number, cx: number, cy: number, degree: number): Point {
  if (degree === 0) {
    return new Point(px, py);
  }
  const rad = toRadians(degree);
  const cosValue = Math.cos(rad);
  const sinValue = Math.sin(rad);
  const dx = px - cx;
  const dy = py - cy;
  return new Point(cx + dx * cosValue - dy * sinValue, cy + dx * sinValue + dy * cosValue);
}

export function getObjectBounds(obj: SpaceObject): Bounds {
  const cx = obj.x + obj.width / 2;
  const cy = obj.y + obj.height / 2;
  const halfW = obj.width / 2;
  const halfH = obj.height / 2;
  const corners: Point[] = [
    rotatePoint(cx - halfW, cy - halfH, cx, cy, obj.rotation),
    rotatePoint(cx + halfW, cy - halfH, cx, cy, obj.rotation),
    rotatePoint(cx + halfW, cy + halfH, cx, cy, obj.rotation),
    rotatePoint(cx - halfW, cy + halfH, cx, cy, obj.rotation)
  ];
  let left = corners[0].x;
  let right = corners[0].x;
  let top = corners[0].y;
  let bottom = corners[0].y;
  for (let i = 1; i < corners.length; i++) {
    left = Math.min(left, corners[i].x);
    right = Math.max(right, corners[i].x);
    top = Math.min(top, corners[i].y);
    bottom = Math.max(bottom, corners[i].y);
  }
  return new Bounds(left, top, right, bottom);
}

export function overlapArea(a: Bounds, b: Bounds): number {
  const width = Math.min(a.right, b.right) - Math.max(a.left, b.left);
  const height = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
  if (width <= 0 || height <= 0) {
    return 0;
  }
  return width * height;
}

export function boundsArea(bounds: Bounds): number {
  return Math.max(0, bounds.right - bounds.left) * Math.max(0, bounds.bottom - bounds.top);
}

export function pointInObject(obj: SpaceObject, x: number, y: number): boolean {
  const cx = obj.x + obj.width / 2;
  const cy = obj.y + obj.height / 2;
  const local = rotatePoint(x, y, cx, cy, -obj.rotation);
  return local.x >= obj.x && local.x <= obj.x + obj.width &&
    local.y >= obj.y && local.y <= obj.y + obj.height;
}

export function clamp(value: number, minValue: number, maxValue: number): number {
  if (value < minValue) {
    return minValue;
  }
  if (value > maxValue) {
    return maxValue;
  }
  return value;
}
