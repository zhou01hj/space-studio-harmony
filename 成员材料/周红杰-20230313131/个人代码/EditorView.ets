import promptAction from '@ohos.promptAction';
import {
  SpaceObject,
  SpacePlan,
  SpaceTemplate
} from '../model/Types';
import { getObjectType, getObjectTypesByCategory, getTemplate, OBJECT_TYPES } from '../model/Catalog';
import {
  bringForward,
  conflictIds,
  findConflicts,
  hitTest,
  moveObject,
  rotateObject,
  scaleObject,
  sendBackward
} from '../model/LayoutEngine';
import { HistoryStack } from '../model/HistoryStack';
import { createObject } from '../model/PlanModel';
import { validatePlanName } from '../model/PlanValidator';
import { Pill } from '../components/Pill';
import {
  CARD_BG,
  INK,
  LINE,
  MUTED,
  ORANGE,
  RED,
  SUB_INK,
  TEAL
} from '../common/Theme';

@Component
export struct EditorView {
  @Prop plan: SpacePlan = new SpacePlan('', '', 'dorm', 800, 600, [], 0, 0);
  @State objects: SpaceObject[] = [];
  @State selectedId: string = '';
  @State category: string = '全部';
  @State conflictCount: number = 0;
  @State boundaryFlash: boolean = false;
  @State toastMsg: string = '';
  @State showSave: boolean = false;
  @State draftName: string = '';
  @State canUndo: boolean = false;
  @State canRedo: boolean = false;
  @State revision: number = 0;
  @State canvasW: number = 328;
  @State canvasH: number = 246;
  @State dirty: boolean = false;
  onBack: () => void = () => {};
  onCommit: (name: string, objects: SpaceObject[], announce: string) => void = () => {};
  private history: HistoryStack = new HistoryStack(30);
  private template: SpaceTemplate = getTemplate('dorm');
  private settings: RenderingContextSettings = new RenderingContextSettings(true);
  private ctx: CanvasRenderingContext2D = new CanvasRenderingContext2D(this.settings);
  private canvasScale: number = 1;
  private dragOriginX: number = 0;
  private dragOriginY: number = 0;
  private dragMoved: boolean = false;
  private lastTouchX: number = 0;
  private lastTouchY: number = 0;
  private toastTimer: number = -1;
  private canvasReady: boolean = false;

  aboutToAppear(): void {
    this.loadPlan();
  }

  private loadPlan(): void {
    this.template = getTemplate(this.plan.templateId);
    this.objects = this.plan.clone().objects;
    this.draftName = this.plan.name;
    this.selectedId = '';
    this.conflictCount = findConflicts(this.objects).length;
    this.history.clear();
    this.canUndo = false;
    this.canRedo = false;
    this.dirty = false;
    this.canvasH = Math.round(this.canvasW * this.template.height / this.template.width);
    this.canvasScale = this.canvasW / this.template.width;
    this.revision += 1;
    this.postDraw();
  }

  private postDraw(): void {
    setTimeout(() => {
      if (this.canvasReady) {
        this.draw();
      }
    }, 30);
  }

  private toast(message: string): void {
    this.toastMsg = message;
    if (this.toastTimer >= 0) {
      clearTimeout(this.toastTimer);
    }
    this.toastTimer = setTimeout(() => {
      this.toastMsg = '';
    }, 1800);
  }

  private roundedRect(x: number, y: number, w: number, h: number, r: number): void {
    const radius = Math.min(r, Math.min(w, h) / 2);
    this.ctx.beginPath();
    this.ctx.moveTo(x + radius, y);
    this.ctx.lineTo(x + w - radius, y);
    this.ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    this.ctx.lineTo(x + w, y + h - radius);
    this.ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h);
    this.ctx.lineTo(x + radius, y + h);
    this.ctx.quadraticCurveTo(x, y + h, x, y + h - radius);
    this.ctx.lineTo(x, y + radius);
    this.ctx.quadraticCurveTo(x, y, x + radius, y);
    this.ctx.closePath();
  }

  private draw(): void {
    if (!this.canvasReady) {
      return;
    }
    const ctx = this.ctx;
    const w = this.canvasW;
    const h = this.canvasH;
    const s = this.canvasScale;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = this.template.floorColor;
    this.roundedRect(0, 0, w, h, 14);
    ctx.fill();

    // 墙体
    ctx.strokeStyle = this.template.wallColor;
    ctx.lineWidth = 7;
    this.roundedRect(3, 3, w - 6, h - 6, 12);
    ctx.stroke();

    // 网格：50cm 细线，100cm 粗线
    ctx.save();
    for (let x = 0; x <= this.template.width; x += 50) {
      ctx.beginPath();
      ctx.strokeStyle = x % 100 === 0 ? 'rgba(100, 116, 139, 0.18)' : 'rgba(100, 116, 139, 0.08)';
      ctx.lineWidth = x % 100 === 0 ? 1 : 0.6;
      ctx.moveTo(x * s, 0);
      ctx.lineTo(x * s, h);
      ctx.stroke();
    }
    for (let y = 0; y <= this.template.height; y += 50) {
      ctx.beginPath();
      ctx.strokeStyle = y % 100 === 0 ? 'rgba(100, 116, 139, 0.18)' : 'rgba(100, 116, 139, 0.08)';
      ctx.lineWidth = y % 100 === 0 ? 1 : 0.6;
      ctx.moveTo(0, y * s);
      ctx.lineTo(w, y * s);
      ctx.stroke();
    }
    ctx.restore();

    const conflicts: string[] = conflictIds(this.objects);
    const ordered = this.objects.slice();
    ordered.sort((a: SpaceObject, b: SpaceObject) => a.z - b.z);
    for (let i = 0; i < ordered.length; i++) {
      const obj = ordered[i];
      const cx = (obj.x + obj.width / 2) * s;
      const cy = (obj.y + obj.height / 2) * s;
      const ow = obj.width * s;
      const oh = obj.height * s;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(obj.rotation * Math.PI / 180);
      ctx.fillStyle = obj.color;
      this.roundedRect(-ow / 2, -oh / 2, ow, oh, Math.min(8, ow / 6));
      ctx.fill();
      ctx.strokeStyle = 'rgba(15, 23, 42, 0.10)';
      ctx.lineWidth = 1;
      ctx.stroke();

      if (conflicts.indexOf(obj.id) >= 0) {
        ctx.strokeStyle = RED;
        ctx.lineWidth = 2.5;
        this.roundedRect(-ow / 2 - 2, -oh / 2 - 2, ow + 4, oh + 4, Math.min(9, ow / 5));
        ctx.stroke();
      }
      if (obj.id === this.selectedId) {
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 3;
        this.roundedRect(-ow / 2 - 2, -oh / 2 - 2, ow + 4, oh + 4, Math.min(9, ow / 5));
        ctx.stroke();
        ctx.strokeStyle = INK;
        ctx.lineWidth = 1.5;
        this.roundedRect(-ow / 2 - 4, -oh / 2 - 4, ow + 8, oh + 8, Math.min(10, ow / 5));
        ctx.stroke();
      }
      if (ow > 34 && oh > 24) {
        ctx.fillStyle = 'rgba(255, 255, 255, 0.94)';
        ctx.font = `bold ${Math.max(10, Math.min(14, ow / 4))}px sans-serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(obj.label, 0, 1);
      }
      ctx.restore();
    }

    if (this.selectedId.length > 0) {
      const selected = this.selectedObject();
      if (selected !== null) {
        ctx.fillStyle = '#FFFFFF';
        ctx.strokeStyle = INK;
        ctx.lineWidth = 1.5;
        const cornersX = [selected.x * s, (selected.x + selected.width) * s];
        const cornersY = [selected.y * s, (selected.y + selected.height) * s];
        for (let i = 0; i < 2; i++) {
          for (let j = 0; j < 2; j++) {
            ctx.beginPath();
            ctx.arc(cornersX[i], cornersY[j], 4, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }
        }
      }
    }

    if (this.objects.length === 0) {
      ctx.fillStyle = 'rgba(100, 116, 139, 0.55)';
      ctx.font = '12px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('从下方物件库添加第一件家具', w / 2, h / 2);
    }
  }

  private selectedObject(): SpaceObject | null {
    for (let i = 0; i < this.objects.length; i++) {
      if (this.objects[i].id === this.selectedId) {
        return this.objects[i];
      }
    }
    return null;
  }

  private snapshot(): string {
    return JSON.stringify(this.objects);
  }

  private pushHistory(): void {
    this.history.push(this.snapshot());
    this.canUndo = this.history.canUndo();
    this.canRedo = this.history.canRedo();
  }

  private refreshAfterChange(): void {
    this.conflictCount = findConflicts(this.objects).length;
    this.dirty = true;
    this.revision += 1;
    this.canUndo = this.history.canUndo();
    this.canRedo = this.history.canRedo();
    this.draw();
  }

  private commit(announce: string): void {
    this.onCommit(this.draftName, this.objects, announce);
  }

  private handleTap(x: number, y: number): void {
    const cmX = x / this.canvasScale;
    const cmY = y / this.canvasScale;
    const hit = hitTest(this.objects, cmX, cmY);
    this.selectedId = hit === null ? '' : hit.id;
    this.revision += 1;
    this.draw();
  }

  private onPanStart(event: GestureEvent): void {
    if (event.fingerList.length > 0) {
      this.lastTouchX = event.fingerList[0].localX;
      this.lastTouchY = event.fingerList[0].localY;
    }
    if (this.selectedId.length === 0) {
      const cmX = this.lastTouchX / this.canvasScale;
      const cmY = this.lastTouchY / this.canvasScale;
      const hit = hitTest(this.objects, cmX, cmY);
      this.selectedId = hit === null ? '' : hit.id;
    }
    const selected = this.selectedObject();
    if (selected === null) {
      return;
    }
    this.pushHistory();
    this.dragOriginX = selected.x;
    this.dragOriginY = selected.y;
    this.dragMoved = false;
  }

  private onPanUpdate(event: GestureEvent): void {
    const selected = this.selectedObject();
    if (selected === null) {
      return;
    }
    const dx = event.offsetX / this.canvasScale;
    const dy = event.offsetY / this.canvasScale;
    if (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5) {
      this.dragMoved = true;
    }
    const nextX = this.dragOriginX + dx;
    const nextY = this.dragOriginY + dy;
    const feedback = moveObject(this.objects, selected.id, nextX, nextY,
      this.template.width, this.template.height);
    this.objects = feedback.objects;
    this.conflictCount = feedback.conflictCount;
    this.boundaryFlash = feedback.boundaryHit;
    this.dirty = true;
    this.revision += 1;
    this.draw();
  }

  private onPanEnd(): void {
    if (this.dragMoved) {
      this.commit('草稿已自动保存');
      if (this.boundaryFlash) {
        this.toast('已贴边：物件被限制在空间边界内');
      } else if (this.conflictCount > 0) {
        this.toast(`检测到 ${this.conflictCount} 处重叠`);
      }
    }
    this.dragMoved = false;
    setTimeout(() => {
      this.boundaryFlash = false;
    }, 900);
  }

  private addObject(typeId: string): void {
    this.pushHistory();
    const type = getObjectType(typeId);
    const offset = (this.objects.length % 4) * 18;
    const x = Math.max(10, this.template.width / 2 - type.width / 2 + offset);
    const y = Math.max(10, this.template.height / 2 - type.height / 2 + offset);
    let maxZ = 1;
    for (let i = 0; i < this.objects.length; i++) {
      maxZ = Math.max(maxZ, this.objects[i].z);
    }
    const item = createObject(type, x, y, maxZ + 1);
    this.objects.push(item);
    this.selectedId = item.id;
    this.refreshAfterChange();
    this.commit(`已添加「${type.name}」`);
    this.toast(`已添加「${type.name}」，拖动即可摆放`);
  }

  private deleteSelected(): void {
    if (this.selectedId.length === 0) {
      return;
    }
    this.pushHistory();
    const next: SpaceObject[] = [];
    for (let i = 0; i < this.objects.length; i++) {
      if (this.objects[i].id !== this.selectedId) {
        next.push(this.objects[i]);
      }
    }
    this.objects = next;
    this.selectedId = '';
    this.refreshAfterChange();
    this.commit('物件已删除');
    this.toast('物件已删除，可撤销');
  }

  private rotateSelected(delta: number): void {
    if (this.selectedId.length === 0) {
      return;
    }
    this.pushHistory();
    const feedback = rotateObject(this.objects, this.selectedId, delta,
      this.template.width, this.template.height);
    this.objects = feedback.objects;
    this.conflictCount = feedback.conflictCount;
    this.refreshAfterChange();
    this.commit('物件角度已调整');
  }

  private scaleSelected(factor: number): void {
    if (this.selectedId.length === 0) {
      return;
    }
    this.pushHistory();
    const feedback = scaleObject(this.objects, this.selectedId, factor,
      this.template.width, this.template.height);
    this.objects = feedback.objects;
    this.conflictCount = feedback.conflictCount;
    this.refreshAfterChange();
    this.commit('物件尺寸已调整');
  }

  private layerSelected(forward: boolean): void {
    if (this.selectedId.length === 0) {
      return;
    }
    this.pushHistory();
    this.objects = forward ? bringForward(this.objects, this.selectedId) :
      sendBackward(this.objects, this.selectedId);
    this.refreshAfterChange();
    this.commit(forward ? '物件已上移一层' : '物件已下移一层');
  }

  private undo(): void {
    if (!this.history.canUndo()) {
      this.toast('没有可撤销的操作');
      return;
    }
    const snapshot = this.history.undo(this.snapshot());
    if (snapshot === null) {
      return;
    }
    this.objects = JSON.parse(snapshot) as SpaceObject[];
    this.selectedId = '';
    this.refreshAfterChange();
    this.commit('已撤销上一步');
    this.toast('已撤销');
  }

  private redo(): void {
    if (!this.history.canRedo()) {
      this.toast('没有可重做的操作');
      return;
    }
    const snapshot = this.history.redo(this.snapshot());
    if (snapshot === null) {
      return;
    }
    this.objects = JSON.parse(snapshot) as SpaceObject[];
    this.selectedId = '';
    this.refreshAfterChange();
    this.commit('已重做上一步');
    this.toast('已重做');
  }

  private checkConflicts(): void {
    const pairs = findConflicts(this.objects);
    this.conflictCount = pairs.length;
    this.draw();
    if (pairs.length === 0) {
      this.toast('检查通过：没有明显重叠');
    } else {
      this.toast(`发现 ${pairs.length} 处重叠，红色描边已标出`);
    }
    this.revision += 1;
  }

  private confirmSave(): void {
    const validation = validatePlanName(this.draftName);
    if (!validation.ok) {
      this.toast(validation.message);
      return;
    }
    this.showSave = false;
    this.commit('方案已命名保存');
    this.dirty = false;
    this.toast('方案已保存到本地');
  }

  @Builder
  iconButton(label: string, enabled: boolean, action: () => void) {
    Text(label)
      .fontSize(17)
      .fontColor(enabled ? INK : '#CBD5E1')
      .width(38)
      .height(36)
      .textAlign(TextAlign.Center)
      .backgroundColor('#FFFFFF')
      .borderRadius(11)
      .border({ width: 1, color: LINE })
      .margin({ right: 8 })
      .onClick(() => {
        if (enabled) {
          action();
        }
      })
  }

  @Builder
  objectChip(typeId: string) {
    Column() {
      Text(getObjectType(typeId).glyph)
        .fontSize(17)
        .fontWeight(FontWeight.Bold)
        .fontColor('#FFFFFF')
        .width(38)
        .height(38)
        .textAlign(TextAlign.Center)
        .backgroundColor(getObjectType(typeId).color)
        .borderRadius(12)
      Text(getObjectType(typeId).name)
        .fontSize(10)
        .fontColor(INK)
        .margin({ top: 5 })
      Text(`${getObjectType(typeId).width}×${getObjectType(typeId).height}`)
        .fontSize(8)
        .fontColor(MUTED)
        .margin({ top: 1 })
    }
    .width(66)
    .padding({ top: 8, bottom: 8 })
    .margin({ right: 8 })
    .backgroundColor('#FFFFFF')
    .borderRadius(14)
    .border({ width: 1, color: LINE })
    .onClick(() => {
      this.addObject(typeId);
    })
  }

  build() {
    Stack({ alignContent: Alignment.Bottom }) {
      Column() {
        // 顶部操作栏
        Row() {
          Text('‹')
            .fontSize(26)
            .fontColor(INK)
            .width(38)
            .height(38)
            .textAlign(TextAlign.Center)
            .backgroundColor('#FFFFFF')
            .borderRadius(12)
            .border({ width: 1, color: LINE })
            .onClick(() => {
              this.onBack();
            })
          Column() {
            Text(this.draftName)
              .fontSize(15)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
              .maxLines(1)
            Row({ space: 4 }) {
              Text(this.dirty ? '编辑中 · 自动保存' : '已保存 · 本地恢复')
                .fontSize(8)
                .fontColor(this.dirty ? ORANGE : TEAL)
              Text('·')
                .fontSize(8)
                .fontColor(MUTED)
              Text(this.template.name)
                .fontSize(8)
                .fontColor(MUTED)
            }
            .margin({ top: 2 })
          }
          .alignItems(HorizontalAlign.Start)
          .layoutWeight(1)
          .margin({ left: 10 })
          Text('保存')
            .fontSize(11)
            .fontWeight(FontWeight.Bold)
            .fontColor('#FFFFFF')
            .backgroundColor(INK)
            .padding({ left: 13, right: 13, top: 9, bottom: 9 })
            .borderRadius(11)
            .onClick(() => {
              this.draftName = this.plan.name;
              this.showSave = true;
            })
        }
        .width('100%')
        .padding({ left: 16, right: 16, top: 10, bottom: 8 })

        Scroll() {
          Column() {
            // 画布
            Stack({ alignContent: Alignment.TopStart }) {
              Canvas(this.ctx)
                .width(this.canvasW)
                .height(this.canvasH)
                .onReady(() => {
                  this.canvasReady = true;
                  this.draw();
                })
                .onTouch((event: TouchEvent) => {
                  if (event.type === TouchType.Down && event.touches.length > 0) {
                    this.lastTouchX = event.touches[0].x;
                    this.lastTouchY = event.touches[0].y;
                    this.handleTap(this.lastTouchX, this.lastTouchY);
                  }
                })
                .onClick((event: ClickEvent) => {
                  this.handleTap(event.x, event.y);
                })
                .gesture(
                  PanGesture({ fingers: 1, distance: 2 })
                    .onActionStart((event: GestureEvent) => {
                      this.onPanStart(event);
                    })
                    .onActionUpdate((event: GestureEvent) => {
                      this.onPanUpdate(event);
                    })
                    .onActionEnd(() => {
                      this.onPanEnd();
                    })
                )
              Row() {
                Text(this.template.name)
                  .fontSize(9)
                  .fontColor(INK)
                  .backgroundColor('#EFFFFFFF')
                  .padding({ left: 8, right: 8, top: 4, bottom: 4 })
                  .borderRadius(8)
                Blank()
                Text(this.conflictCount > 0 ? `${this.conflictCount} 处重叠` : '布局正常')
                  .fontSize(9)
                  .fontColor(this.conflictCount > 0 ? '#FFFFFF' : '#0F766E')
                  .backgroundColor(this.conflictCount > 0 ? RED : '#D1FAE5')
                  .padding({ left: 8, right: 8, top: 4, bottom: 4 })
                  .borderRadius(8)
              }
              .width(this.canvasW)
              .padding(8)
            }
            .width(this.canvasW)
            .height(this.canvasH)
            .borderRadius(16)
            .border({ width: this.boundaryFlash ? 2 : 0, color: RED })
            .clip(true)
            .margin({ top: 2, bottom: 10 })

            // 状态与历史
            Row() {
              this.iconButton('↶', this.canUndo, () => {
                this.undo();
              })
              this.iconButton('↷', this.canRedo, () => {
                this.redo();
              })
              Text('检查冲突')
                .fontSize(10)
                .fontColor(this.conflictCount > 0 ? '#B91C1C' : TEAL)
                .backgroundColor(this.conflictCount > 0 ? '#FEE2E2' : '#CCFBF1')
                .padding({ left: 11, right: 11, top: 8, bottom: 8 })
                .borderRadius(10)
                .onClick(() => {
                  this.checkConflicts();
                })
              Blank()
              Text(`${this.objects.length} 件`)
                .fontSize(9)
                .fontColor(MUTED)
            }
            .width(this.canvasW)
            .margin({ bottom: 10 })

            // 物件库
            Row() {
              Text('物件库')
                .fontSize(13)
                .fontWeight(FontWeight.Bold)
                .fontColor(INK)
              Blank()
              Text('点击添加 · 拖动摆放')
                .fontSize(8)
                .fontColor(MUTED)
            }
            .width(this.canvasW)
            .margin({ bottom: 7 })

            Scroll() {
              Row() {
                ForEach(getObjectTypesByCategory(this.category), (type) => {
                  this.objectChip(type.id)
                }, (type) => type.id)
              }
            }
            .scrollable(ScrollDirection.Horizontal)
            .scrollBar(BarState.Off)
            .width(this.canvasW)
            .margin({ bottom: 8 })

            Row() {
              ForEach(['全部', '家具', '陈列', '装饰'], (item: string) => {
                Pill({
                  label: item,
                  active: this.category === item,
                  color: INK,
                  onTap: () => {
                    this.category = item;
                  }
                })
              }, (item: string) => item)
            }
            .width(this.canvasW)
            .margin({ bottom: 10 })

            // 选中面板
            if (this.selectedObject() !== null) {
              Column() {
                Row() {
                  Text(this.selectedObject()?.label)
                    .fontSize(13)
                    .fontWeight(FontWeight.Bold)
                    .fontColor(INK)
                  Text('已选中')
                    .fontSize(8)
                    .fontColor('#FFFFFF')
                    .backgroundColor(ORANGE)
                    .padding({ left: 6, right: 6, top: 2, bottom: 2 })
                    .borderRadius(6)
                    .margin({ left: 7 })
                  Blank()
                  Text('删除')
                    .fontSize(10)
                    .fontColor('#B91C1C')
                    .onClick(() => {
                      this.deleteSelected();
                    })
                }
                .width('100%')
                .margin({ bottom: 8 })

                Row() {
                  Column() {
                    Text('位置')
                      .fontSize(9)
                      .fontColor(MUTED)
                    Text(`X ${Math.round(this.selectedObject()?.x ?? 0)} · Y ${Math.round(this.selectedObject()?.y ?? 0)}`)
                      .fontSize(10)
                      .fontColor(SUB_INK)
                      .margin({ top: 3 })
                  }
                  .width('55%')
                  .alignItems(HorizontalAlign.Start)
                  Column() {
                    Text('角度')
                      .fontSize(9)
                      .fontColor(MUTED)
                    Text(`${Math.round(this.selectedObject()?.rotation ?? 0)}°`)
                      .fontSize(10)
                      .fontColor(SUB_INK)
                      .margin({ top: 3 })
                  }
                  .width('45%')
                  .alignItems(HorizontalAlign.Start)
                }
                .width('100%')
                .margin({ bottom: 8 })

                Row({ space: 7 }) {
                  Text('旋转 -15°')
                    .fontSize(9)
                    .fontColor(SUB_INK)
                    .backgroundColor('#F1F5F9')
                    .padding({ left: 8, right: 8, top: 7, bottom: 7 })
                    .borderRadius(8)
                    .onClick(() => {
                      this.rotateSelected(-15);
                    })
                  Text('旋转 +15°')
                    .fontSize(9)
                    .fontColor(SUB_INK)
                    .backgroundColor('#F1F5F9')
                    .padding({ left: 8, right: 8, top: 7, bottom: 7 })
                    .borderRadius(8)
                    .onClick(() => {
                      this.rotateSelected(15);
                    })
                  Text('缩小')
                    .fontSize(9)
                    .fontColor(SUB_INK)
                    .backgroundColor('#F1F5F9')
                    .padding({ left: 8, right: 8, top: 7, bottom: 7 })
                    .borderRadius(8)
                    .onClick(() => {
                      this.scaleSelected(0.9);
                    })
                  Text('放大')
                    .fontSize(9)
                    .fontColor(SUB_INK)
                    .backgroundColor('#F1F5F9')
                    .padding({ left: 8, right: 8, top: 7, bottom: 7 })
                    .borderRadius(8)
                    .onClick(() => {
                      this.scaleSelected(1.1);
                    })
                  Blank()
                  Text('↑')
                    .fontSize(11)
                    .fontColor(SUB_INK)
                    .width(28)
                    .height(28)
                    .textAlign(TextAlign.Center)
                    .backgroundColor('#F1F5F9')
                    .borderRadius(8)
                    .onClick(() => {
                      this.layerSelected(true);
                    })
                  Text('↓')
                    .fontSize(11)
                    .fontColor(SUB_INK)
                    .width(28)
                    .height(28)
                    .textAlign(TextAlign.Center)
                    .backgroundColor('#F1F5F9')
                    .borderRadius(8)
                    .onClick(() => {
                      this.layerSelected(false);
                    })
                }
                .width('100%')
              }
              .width(this.canvasW)
              .padding(12)
              .backgroundColor(CARD_BG)
              .borderRadius(16)
              .border({ width: 1, color: LINE })
              .margin({ bottom: 14 })
            } else {
              Row() {
                Text('◉')
                  .fontSize(14)
                  .fontColor(ORANGE)
                Text('轻点画布选中物件，拖动摆放；红色描边表示重叠。')
                  .fontSize(9)
                  .fontColor(SUB_INK)
                  .margin({ left: 6 })
                  .layoutWeight(1)
              }
              .width(this.canvasW)
              .padding(12)
              .backgroundColor('#FFF7ED')
              .borderRadius(14)
              .margin({ bottom: 14 })
            }
          }
          .width('100%')
          .alignItems(HorizontalAlign.Center)
          .justifyContent(FlexAlign.Start)
          .padding({ bottom: 18 })
        }
        .scrollBar(BarState.Off)
        .layoutWeight(1)
        .width('100%')
        .align(Alignment.TopStart)
      }
      .width('100%')
      .height('100%')

      if (this.toastMsg.length > 0) {
        Text(this.toastMsg)
          .fontSize(11)
          .fontColor('#FFFFFF')
          .backgroundColor('rgba(15, 23, 42, 0.92)')
          .padding({ left: 16, right: 16, top: 10, bottom: 10 })
          .borderRadius(12)
          .margin({ bottom: 28 })
      }

      if (this.showSave) {
        Column() {
          Column() {
            Text('保存方案')
              .fontSize(19)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
              .width('100%')
            Text('给这份空间一个可找回的名字')
              .fontSize(10)
              .fontColor(MUTED)
              .margin({ top: 5, bottom: 16 })
              .width('100%')
            TextInput({ text: this.draftName, placeholder: '例如：暖光宿舍 · 第二版' })
              .fontSize(13)
              .height(46)
              .backgroundColor('#F8FAFC')
              .borderRadius(12)
              .onChange((value: string) => {
                this.draftName = value;
              })
            Text('2—20 个字符，重复名称会自动追加序号')
              .fontSize(9)
              .fontColor(MUTED)
              .margin({ top: 6 })
              .width('100%')
            Row({ space: 10 }) {
              Text('取消')
                .fontSize(12)
                .fontColor(SUB_INK)
                .layoutWeight(1)
                .height(42)
                .textAlign(TextAlign.Center)
                .backgroundColor('#F1F5F9')
                .borderRadius(11)
                .onClick(() => {
                  this.showSave = false;
                })
              Text('保存')
                .fontSize(12)
                .fontWeight(FontWeight.Bold)
                .fontColor('#FFFFFF')
                .layoutWeight(1)
                .height(42)
                .textAlign(TextAlign.Center)
                .backgroundColor(ORANGE)
                .borderRadius(11)
                .onClick(() => {
                  this.confirmSave();
                })
            }
            .width('100%')
            .margin({ top: 18 })
          }
          .width('84%')
          .padding(20)
          .backgroundColor('#FFFFFF')
          .borderRadius(20)
        }
        .width('100%')
        .height('100%')
        .justifyContent(FlexAlign.Center)
        .backgroundColor('rgba(15, 23, 42, 0.45)')
      }
    }
    .width('100%')
    .height('100%')
  }
}
