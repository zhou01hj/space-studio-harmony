/**
 * 快照式撤销/重做。保存 JSON 字符串，避免对象引用被后续修改污染。
 */
export class HistoryStack {
  private undoStack: string[] = [];
  private redoStack: string[] = [];
  private limit: number = 30;

  constructor(limit: number) {
    this.limit = limit;
  }

  push(snapshot: string): void {
    this.undoStack.push(snapshot);
    if (this.undoStack.length > this.limit) {
      this.undoStack.shift();
    }
    this.redoStack = [];
  }

  undo(current: string): string | null {
    if (this.undoStack.length === 0) {
      return null;
    }
    const previous = this.undoStack.pop() as string;
    this.redoStack.push(current);
    return previous;
  }

  redo(current: string): string | null {
    if (this.redoStack.length === 0) {
      return null;
    }
    const next = this.redoStack.pop() as string;
    this.undoStack.push(current);
    return next;
  }

  canUndo(): boolean {
    return this.undoStack.length > 0;
  }

  canRedo(): boolean {
    return this.redoStack.length > 0;
  }

  depth(): number {
    return this.undoStack.length;
  }

  clear(): void {
    this.undoStack = [];
    this.redoStack = [];
  }
}
