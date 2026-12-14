import { SpacePlan } from '../model/Types';
import { getTemplate } from '../model/Catalog';
import { PlanCard } from '../components/PlanCard';
import { Pill } from '../components/Pill';
import {
  CARD_BG,
  INK,
  LINE,
  MUTED,
  ORANGE,
  SUB_INK
} from '../common/Theme';

@Component
export struct PlansView {
  @Prop plans: SpacePlan[] = [];
  @State filter: string = '全部';
  onOpen: (id: string) => void = () => {};
  onDuplicate: (id: string) => void = () => {};
  onDelete: (id: string) => void = () => {};
  onCreate: () => void = () => {};
  onBack: () => void = () => {};

  private filteredPlans(): SpacePlan[] {
    if (this.filter === '全部') {
      return this.plans;
    }
    const result: SpacePlan[] = [];
    for (let i = 0; i < this.plans.length; i++) {
      if (getTemplate(this.plans[i].templateId).name === this.filter) {
        result.push(this.plans[i]);
      }
    }
    return result;
  }

  build() {
    Column() {
      Row() {
        Text('‹')
          .fontSize(26)
          .fontColor(INK)
          .width(40)
          .height(40)
          .textAlign(TextAlign.Center)
          .backgroundColor('#FFFFFF')
          .borderRadius(13)
          .border({ width: 1, color: LINE })
          .onClick(() => {
            this.onBack();
          })
        Column() {
          Text('方案库')
            .fontSize(21)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
          Text(`${this.plans.length} 份本地方案 · 命名保存`)
            .fontSize(10)
            .fontColor(MUTED)
            .margin({ top: 2 })
        }
        .alignItems(HorizontalAlign.Start)
        .margin({ left: 12 })
        Blank()
        Text('＋ 新建')
          .fontSize(12)
          .fontWeight(FontWeight.Bold)
          .fontColor('#FFFFFF')
          .backgroundColor(ORANGE)
          .padding({ left: 14, right: 14, top: 9, bottom: 9 })
          .borderRadius(12)
          .onClick(() => {
            this.onCreate();
          })
      }
      .width('100%')
      .padding({ left: 18, right: 18, top: 14, bottom: 12 })

      Scroll() {
        Row() {
          Pill({
            label: '全部',
            active: this.filter === '全部',
            onTap: () => {
              this.filter = '全部';
            }
          })
          Pill({
            label: '宿舍改造',
            active: this.filter === '宿舍改造',
            color: ORANGE,
            onTap: () => {
              this.filter = '宿舍改造';
            }
          })
          Pill({
            label: '社团展位',
            active: this.filter === '社团展位',
            color: '#14B8A6',
            onTap: () => {
              this.filter = '社团展位';
            }
          })
        }
        .padding({ left: 18, right: 18, bottom: 8 })
      }
      .scrollable(ScrollDirection.Horizontal)
      .scrollBar(BarState.Off)
      .width('100%')

      if (this.filteredPlans().length === 0) {
        Column() {
          Text('这一栏还是空的')
            .fontSize(17)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
          Text('换一个筛选，或者新建一份空间方案。')
            .fontSize(11)
            .fontColor(MUTED)
            .margin({ top: 6 })
          Text('新建方案')
            .fontSize(12)
            .fontColor('#FFFFFF')
            .backgroundColor(ORANGE)
            .padding({ left: 18, right: 18, top: 9, bottom: 9 })
            .borderRadius(12)
            .margin({ top: 14 })
            .onClick(() => {
              this.onCreate();
            })
        }
        .width('100%')
        .layoutWeight(1)
        .justifyContent(FlexAlign.Center)
      } else {
        List({ space: 0 }) {
          ForEach(this.filteredPlans(), (plan: SpacePlan) => {
            ListItem() {
              PlanCard({
                plan: plan,
                onOpen: this.onOpen,
                onDuplicate: this.onDuplicate,
                onDelete: this.onDelete
              })
            }
          }, (plan: SpacePlan) => plan.id)
          ListItem() {
            Column() {
              Text('方案上限 20 份')
                .fontSize(10)
                .fontColor(MUTED)
              Text('所有修改自动保存到 Preferences')
                .fontSize(10)
                .fontColor(MUTED)
                .margin({ top: 4 })
            }
            .width('100%')
            .padding(20)
          }
        }
        .width('100%')
        .layoutWeight(1)
        .padding({ left: 18, right: 18, top: 4 })
        .scrollBar(BarState.Off)
      }

      Row() {
        Column() {
          Text('本地方案')
            .fontSize(9)
            .fontColor(MUTED)
          Text(`${this.plans.length}/20`)
            .fontSize(18)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
        }
        .alignItems(HorizontalAlign.Start)
        Blank()
        Column() {
          Text('存储方式')
            .fontSize(9)
            .fontColor(MUTED)
          Text('Preferences · JSON')
            .fontSize(11)
            .fontWeight(FontWeight.Medium)
            .fontColor(SUB_INK)
            .margin({ top: 3 })
        }
        .alignItems(HorizontalAlign.End)
      }
      .width('100%')
      .padding(14)
      .backgroundColor(CARD_BG)
      .borderRadius(16)
      .border({ width: 1, color: LINE })
      .margin({ left: 18, right: 18, bottom: 12 })
    }
    .width('100%')
    .height('100%')
  }
}
