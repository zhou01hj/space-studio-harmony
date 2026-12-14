import promptAction from '@ohos.promptAction';
import common from '@ohos.app.ability.common';
import { SpaceObject, SpacePlan } from '../model/Types';
import { getTemplate, TEMPLATE_BOOTH, TEMPLATE_DORM } from '../model/Catalog';
import { PlanService } from '../service/PlanService';
import { PreferencesPlanStore } from '../service/PlanRepository';
import { MemoryPlanStore } from '../service/PlanStore';
import { HomeView } from '../view/HomeView';
import { PlansView } from '../view/PlansView';
import { EditorView } from '../view/EditorView';
import {
  APP_BG,
  CARD_BG,
  INK,
  LINE,
  MUTED,
  ORANGE,
  TEAL
} from '../common/Theme';

@Entry
@Component
struct Index {
  @State view: string = 'home';
  @State plans: SpacePlan[] = [];
  @State currentPlan: SpacePlan | null = null;
  @State showCreate: boolean = false;
  @State showDelete: boolean = false;
  @State createName: string = '';
  @State createTemplate: string = TEMPLATE_DORM;
  @State pendingDeleteId: string = '';
  @State pendingDeleteName: string = '';
  @State loading: boolean = true;
  private service: PlanService = new PlanService(new MemoryPlanStore());

  aboutToAppear(): void {
    this.loadData();
  }

  private async loadData(): Promise<void> {
    try {
      const context = getContext(this) as common.UIAbilityContext;
      this.service = new PlanService(new PreferencesPlanStore(context));
      const result = await this.service.bootstrap(Date.now());
      this.plans = result.plans;
    } catch (error) {
      this.plans = [];
    }
    this.loading = false;
  }

  private notify(message: string): void {
    promptAction.showToast({ message: message, duration: 1800 });
  }

  private openPlan(id: string): void {
    for (let i = 0; i < this.plans.length; i++) {
      if (this.plans[i].id === id) {
        this.currentPlan = this.plans[i].clone();
        this.view = 'editor';
        return;
      }
    }
    this.notify('方案不存在，可能已被删除');
  }

  private openCreate(templateId: string): void {
    this.createTemplate = templateId;
    this.createName = templateId === TEMPLATE_BOOTH ? '社团招新展位' : '我的宿舍方案';
    this.showCreate = true;
  }

  private async createPlan(): Promise<void> {
    const result = await this.service.create(this.plans, this.createName,
      this.createTemplate, Date.now());
    if (!result.ok) {
      this.notify(result.message);
      return;
    }
    this.plans = result.plans;
    this.showCreate = false;
    this.notify(result.message);
    if (result.plan !== null) {
      this.currentPlan = result.plan;
      this.view = 'editor';
    }
  }

  private async duplicatePlan(id: string): Promise<void> {
    const result = await this.service.duplicate(this.plans, id, Date.now());
    this.plans = result.plans;
    this.notify(result.message);
  }

  private askDelete(id: string): void {
    for (let i = 0; i < this.plans.length; i++) {
      if (this.plans[i].id === id) {
        this.pendingDeleteId = id;
        this.pendingDeleteName = this.plans[i].name;
        this.showDelete = true;
        return;
      }
    }
  }

  private async confirmDelete(): Promise<void> {
    const result = await this.service.remove(this.plans, this.pendingDeleteId);
    this.plans = result.plans;
    this.showDelete = false;
    this.notify(result.message);
  }

  private async commitEditor(name: string, objects: SpaceObject[], announce: string): Promise<void> {
    if (this.currentPlan === null) {
      return;
    }
    const planId = this.currentPlan.id;
    const next: SpacePlan[] = [];
    let updated: SpacePlan | null = null;
    for (let i = 0; i < this.plans.length; i++) {
      if (this.plans[i].id === planId) {
        const copy = this.plans[i].clone();
        copy.name = name;
        copy.objects = objects;
        copy.updatedAt = Date.now();
        next.push(copy);
        updated = copy;
      } else {
        next.push(this.plans[i]);
      }
    }
    if (updated === null) {
      return;
    }
    this.plans = next;
    this.currentPlan = updated.clone();
    await this.service.persist(next);
  }

  private closeEditor(): void {
    this.currentPlan = null;
    this.view = 'plans';
  }

  @Builder
  bottomNav() {
    Row() {
      Column() {
        Text('⌂')
          .fontSize(19)
          .fontColor(this.view === 'home' ? INK : MUTED)
        Text('首页')
          .fontSize(8)
          .fontColor(this.view === 'home' ? INK : MUTED)
          .margin({ top: 2 })
      }
      .layoutWeight(1)
      .onClick(() => {
        this.view = 'home';
      })
      Column() {
        Text('▤')
          .fontSize(18)
          .fontColor(this.view === 'plans' ? INK : MUTED)
        Text('方案库')
          .fontSize(8)
          .fontColor(this.view === 'plans' ? INK : MUTED)
          .margin({ top: 2 })
      }
      .layoutWeight(1)
      .onClick(() => {
        this.view = 'plans';
      })
      Column() {
        Text('＋')
          .fontSize(22)
          .fontColor('#FFFFFF')
          .width(46)
          .height(46)
          .textAlign(TextAlign.Center)
          .backgroundColor(ORANGE)
          .borderRadius(16)
          .shadow({ radius: 12, color: '#33F97316', offsetY: 4 })
        Text('新建')
          .fontSize(8)
          .fontColor(MUTED)
          .margin({ top: 2 })
      }
      .layoutWeight(1)
      .onClick(() => {
        this.openCreate(TEMPLATE_DORM);
      })
    }
    .width('100%')
    .height(66)
    .padding({ left: 18, right: 18, top: 8, bottom: 6 })
    .backgroundColor('rgba(247, 244, 238, 0.96)')
    .border({ width: { top: 1 }, color: LINE })
  }

  @Builder
  createDialog() {
    Column() {
      Column() {
        Row() {
          Text('新建空间')
            .fontSize(20)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
          Blank()
          Text('×')
            .fontSize(20)
            .fontColor(MUTED)
            .onClick(() => {
              this.showCreate = false;
            })
        }
        .width('100%')
        Text('先选底图，再为方案起一个能找回的名字。')
          .fontSize(10)
          .fontColor(MUTED)
          .width('100%')
          .margin({ top: 5, bottom: 15 })

        TextInput({ text: this.createName, placeholder: '方案名称' })
          .fontSize(13)
          .height(46)
          .backgroundColor('#F8FAFC')
          .borderRadius(12)
          .onChange((value: string) => {
            this.createName = value;
          })
          .margin({ bottom: 14 })

        Row() {
          Column() {
            Text('室')
              .fontSize(20)
              .fontColor('#FFFFFF')
              .width(38)
              .height(38)
              .textAlign(TextAlign.Center)
              .backgroundColor(ORANGE)
              .borderRadius(12)
            Text('宿舍改造')
              .fontSize(12)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
              .margin({ top: 7 })
            Text('6.4 × 5.2m')
              .fontSize(8)
              .fontColor(MUTED)
          }
          .layoutWeight(1)
          .padding(12)
          .backgroundColor(this.createTemplate === TEMPLATE_DORM ? '#FFF7ED' : '#F8FAFC')
          .border({
            width: this.createTemplate === TEMPLATE_DORM ? 2 : 1,
            color: this.createTemplate === TEMPLATE_DORM ? ORANGE : LINE
          })
          .borderRadius(14)
          .onClick(() => {
            this.createTemplate = TEMPLATE_DORM;
          })
          Column() {
            Text('展')
              .fontSize(20)
              .fontColor('#FFFFFF')
              .width(38)
              .height(38)
              .textAlign(TextAlign.Center)
              .backgroundColor(TEAL)
              .borderRadius(12)
            Text('社团展位')
              .fontSize(12)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
              .margin({ top: 7 })
            Text('6.0 × 6.0m')
              .fontSize(8)
              .fontColor(MUTED)
          }
          .layoutWeight(1)
          .padding(12)
          .margin({ left: 10 })
          .backgroundColor(this.createTemplate === TEMPLATE_BOOTH ? '#F0FDFA' : '#F8FAFC')
          .border({
            width: this.createTemplate === TEMPLATE_BOOTH ? 2 : 1,
            color: this.createTemplate === TEMPLATE_BOOTH ? TEAL : LINE
          })
          .borderRadius(14)
          .onClick(() => {
            this.createTemplate = TEMPLATE_BOOTH;
          })
        }
        .width('100%')
        .margin({ bottom: 16 })

        Text('创建并开始布置')
          .fontSize(13)
          .fontWeight(FontWeight.Bold)
          .fontColor('#FFFFFF')
          .width('100%')
          .height(46)
          .textAlign(TextAlign.Center)
          .backgroundColor(INK)
          .borderRadius(12)
          .onClick(() => {
            this.createPlan();
          })
      }
      .width('88%')
      .padding(20)
      .backgroundColor('#FFFFFF')
      .borderRadius(22)
    }
    .width('100%')
    .height('100%')
    .justifyContent(FlexAlign.Center)
    .backgroundColor('rgba(15, 23, 42, 0.45)')
  }

  @Builder
  deleteDialog() {
    Column() {
      Column() {
        Text('删除这份方案？')
          .fontSize(18)
          .fontWeight(FontWeight.Bold)
          .fontColor(INK)
          .width('100%')
        Text(`「${this.pendingDeleteName}」将从本地方案库移除，删除后无法恢复。`)
          .fontSize(10)
          .fontColor(MUTED)
          .lineHeight(17)
          .width('100%')
          .margin({ top: 7, bottom: 16 })
        Row({ space: 10 }) {
          Text('取消')
            .fontSize(12)
            .fontColor(INK)
            .layoutWeight(1)
            .height(42)
            .textAlign(TextAlign.Center)
            .backgroundColor('#F1F5F9')
            .borderRadius(11)
            .onClick(() => {
              this.showDelete = false;
            })
          Text('确认删除')
            .fontSize(12)
            .fontWeight(FontWeight.Bold)
            .fontColor('#FFFFFF')
            .layoutWeight(1)
            .height(42)
            .textAlign(TextAlign.Center)
            .backgroundColor('#DC2626')
            .borderRadius(11)
            .onClick(() => {
              this.confirmDelete();
            })
        }
        .width('100%')
      }
      .width('82%')
      .padding(20)
      .backgroundColor('#FFFFFF')
      .borderRadius(20)
    }
    .width('100%')
    .height('100%')
    .justifyContent(FlexAlign.Center)
    .backgroundColor('rgba(15, 23, 42, 0.45)')
  }

  build() {
    Stack({ alignContent: Alignment.Bottom }) {
      if (this.view === 'editor' && this.currentPlan !== null) {
        EditorView({
          plan: this.currentPlan as SpacePlan,
          onBack: () => {
            this.closeEditor();
          },
          onCommit: (name: string, objects: SpaceObject[], announce: string) => {
            this.commitEditor(name, objects, announce);
          }
        })
      } else {
        Column() {
          if (this.loading) {
            Column() {
              Text('空间造物局')
                .fontSize(22)
                .fontWeight(FontWeight.Bold)
                .fontColor(INK)
              Text('正在恢复本地方案…')
                .fontSize(10)
                .fontColor(MUTED)
                .margin({ top: 6 })
            }
            .width('100%')
            .layoutWeight(1)
            .justifyContent(FlexAlign.Center)
          } else if (this.view === 'home') {
            Column() {
              HomeView({
                plans: this.plans,
                onOpen: (id: string) => {
                  this.openPlan(id);
                },
                onBrowse: () => {
                  this.view = 'plans';
                },
                onCreate: () => {
                  this.openCreate(TEMPLATE_DORM);
                },
                onCreateTemplate: (templateId: string) => {
                  this.openCreate(templateId);
                }
              })
            }
            .layoutWeight(1)
            .width('100%')
          } else {
            Column() {
              PlansView({
                plans: this.plans,
                onOpen: (id: string) => {
                  this.openPlan(id);
                },
                onDuplicate: (id: string) => {
                  this.duplicatePlan(id);
                },
                onDelete: (id: string) => {
                  this.askDelete(id);
                },
                onCreate: () => {
                  this.openCreate(TEMPLATE_DORM);
                },
                onBack: () => {
                  this.view = 'home';
                }
              })
            }
            .layoutWeight(1)
            .width('100%')
          }
          this.bottomNav()
        }
        .width('100%')
        .height('100%')
      }

      if (this.showCreate) {
        this.createDialog()
      }
      if (this.showDelete) {
        this.deleteDialog()
      }
    }
    .width('100%')
    .height('100%')
    .backgroundColor(APP_BG)
  }
}
