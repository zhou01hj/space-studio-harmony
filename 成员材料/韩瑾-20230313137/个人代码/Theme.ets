export const APP_BG: string = '#F7F4EE';
export const CARD_BG: string = '#FFFFFF';
export const INK: string = '#0F172A';
export const SUB_INK: string = '#64748B';
export const MUTED: string = '#94A3B8';
export const LINE: string = '#E7E1D8';
export const ORANGE: string = '#F97316';
export const TEAL: string = '#14B8A6';
export const RED: string = '#EF4444';
export const FLOOR: string = '#EFE7DA';
export const WALL: string = '#D8C8B2';
export const BLUE: string = '#3B82F6';

export function formatTime(timestamp: number): string {
  const date = new Date(timestamp);
  const month = date.getMonth() + 1;
  const day = date.getDate();
  const hour = date.getHours();
  const minute = date.getMinutes();
  const mm = month < 10 ? `0${month}` : `${month}`;
  const dd = day < 10 ? `0${day}` : `${day}`;
  const hh = hour < 10 ? `0${hour}` : `${hour}`;
  const mi = minute < 10 ? `0${minute}` : `${minute}`;
  return `${mm}-${dd} ${hh}:${mi}`;
}

export function newId(prefix: string): string {
  const stamp = Date.now();
  const random = Math.floor(Math.random() * 10000);
  return `${prefix}_${stamp}_${random}`;
}
