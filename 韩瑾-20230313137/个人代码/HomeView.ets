import { SpacePlan } from '../model/Types';
import { getTemplate } from '../model/Catalog';
import { CanvasThumbnail } from '../components/CanvasThumbnail';
import {
  CARD_BG,
  INK,
  LINE,
  MUTED,
  ORANGE,
  SUB_INK,
  TEAL
} from '../common/Theme';
import { planSummary } from '../model/PlanModel';

@Component
export struct HomeView {
  @Prop plans: SpacePlan[] = [];
  onOpen: (id: string) => void = () => {};
  onBrowse: () => void = () => {};
  onCreate: () => void = () => {};
  onCreateTemplate: (templateId: string) => void = () => {};

  @Builder
  heroStat(value: string, label: string) {
    Column() {
      Text(value)
        .fontSize(20)
        .fontWeight(FontWeight.Bold)
        .fontColor('#FFFFFF')
      Text(label)
        .fontSize(9)
        .fontColor('#CBD5E1')
        .margin({ top: 3 })
    }
    .alignItems(HorizontalAlign.Start)
    .margin({ right: 24 })
  }

  @Builder
  templateCard(templateId: string, title: string, subtitle: string, color: string) {
    Column() {
      Row() {
        Text(templateId === 'dorm' ? '室' : '展')
          .fontSize(20)
          .fontColor('#FFFFFF')
          .width(42)
          .height(42)
          .textAlign(TextAlign.Center)
          .backgroundColor(color)
          .borderRadius(13)
        Blank()
        Text('＋')
          .fontSize(18)
          .fontColor(SUB_INK)
      }
      .width('100%')
      Text(title)
        .fontSize(14)
        .fontWeight(FontWeight.Bold)
        .fontColor(INK)
        .margin({ top: 12 })
        .width('100%')
      Text(subtitle)
        .fontSize(10)
        .fontColor(MUTED)
        .margin({ top: 3 })
        .width('100%')
        .maxLines(1)
    }
    .width('48%')
    .padding(14)
    .backgroundColor(CARD_BG)
    .borderRadius(18)
    .border({ width: 1, color: LINE })
    .onClick(() => {
      this.onCreateTemplate(templateId);
    })
  }

  @Builder
  recentCard(plan: SpacePlan) {
    Column() {
      CanvasThumbnail({ plan: plan, thumbWidth: 150, thumbHeight: 98 })
      Text(plan.name)
        .fontSize(13)
        .fontWeight(FontWeight.Medium)
        .fontColor(INK)
        .maxLines(1)
        .textOverflow({ overflow: TextOverflow.Ellipsis })
        .margin({ top: 9 })
        .width('100%')
      Text(`${getTemplate(plan.templateId).name} · ${plan.objects.length} 件`)
        .fontSize(10)
        .fontColor(MUTED)
        .margin({ top: 4 })
        .width('100%')
    }
    .width(150)
    .padding(10)
    .backgroundColor(CARD_BG)
    .borderRadius(18)
    .border({ width: 1, color: LINE })
    .margin({ right: 10 })
    .onClick(() => {
      this.onOpen(plan.id);
    })
  }

  build() {
    Scroll() {
      Column() {
        Row() {
          Column() {
            Text('SPATIAL LAB')
              .fontSize(9)
              .fontColor(ORANGE)
              .letterSpacing(2)
            Text('空间造物局')
              .fontSize(24)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
              .margin({ top: 2 })
          }
          .alignItems(HorizontalAlign.Start)
          Blank()
          Stack() {
            Text('⌂')
              .fontSize(20)
              .fontColor(INK)
          }
          .width(42)
          .height(42)
          .backgroundColor('#FFFFFF')
          .borderRadius(14)
          .border({ width: 1, color: LINE })
          .onClick(() => {
            this.onBrowse();
          })
        }
        .width('100%')
        .margin({ bottom: 18 })

        Stack({ alignContent: Alignment.TopStart }) {
          Row()
            .width(180)
            .height(180)
            .borderRadius(90)
            .backgroundColor('#14F97316')
            .position({ x: 220, y: -50 })
          Row()
            .width(120)
            .height(120)
            .borderRadius(60)
            .backgroundColor('#1214B8A6')
            .position({ x: -30, y: 160 })
          Column() {
            Text('把 12㎡ 住成 120 分')
              .fontSize(25)
              .fontWeight(FontWeight.Bold)
              .fontColor('#FFFFFF')
              .width('100%')
            Text('拖动、旋转、收纳。每一次摆放都有迹可循，\n每一份方案都能回来继续。')
              .fontSize(11)
              .fontColor('#CBD5E1')
              .lineHeight(18)
              .margin({ top: 8 })
              .width('100%')
            Row({ space: 8 }) {
              Text('开始布置')
                .fontSize(12)
                .fontWeight(FontWeight.Bold)
                .fontColor('#0F172A')
                .backgroundColor('#FFFFFF')
                .padding({ left: 16, right: 16, top: 10, bottom: 10 })
                .borderRadius(12)
                .onClick(() => {
                  this.onCreate();
                })
              Text('查看方案')
                .fontSize(12)
                .fontColor('#FFFFFF')
                .border({ width: 1, color: '#475569' })
                .padding({ left: 16, right: 16, top: 10, bottom: 10 })
                .borderRadius(12)
                .onClick(() => {
                  this.onBrowse();
                })
            }
            .width('100%')
            .margin({ top: 16 })
            Row() {
              this.heroStat(`${this.plans.length}`, '份方案')
              this.heroStat('8', '类物件')
              this.heroStat('2', '套底图')
            }
            .width('100%')
            .margin({ top: 18 })
          }
          .width('100%')
          .padding(20)
        }
        .width('100%')
        .backgroundColor('#0F172A')
        .borderRadius(24)
        .clip(true)
        .margin({ bottom: 24 })

        Row() {
          Text('最近方案')
            .fontSize(16)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
          Blank()
          Text('全部 ›')
            .fontSize(11)
            .fontColor(SUB_INK)
            .onClick(() => {
              this.onBrowse();
            })
        }
        .width('100%')
        .margin({ bottom: 12 })

        if (this.plans.length === 0) {
          Column() {
            Text('还没有方案')
              .fontSize(15)
              .fontWeight(FontWeight.Bold)
              .fontColor(INK)
            Text('从一套底图开始，摆下第一件家具。')
              .fontSize(11)
              .fontColor(MUTED)
              .margin({ top: 5 })
            Text('新建方案')
              .fontSize(12)
              .fontColor('#FFFFFF')
              .backgroundColor(ORANGE)
              .padding({ left: 18, right: 18, top: 9, bottom: 9 })
              .borderRadius(12)
              .margin({ top: 12 })
              .onClick(() => {
                this.onCreate();
              })
          }
          .width('100%')
          .padding(24)
          .backgroundColor(CARD_BG)
          .borderRadius(18)
          .border({ width: 1, color: LINE })
        } else {
          Scroll() {
            Row() {
              ForEach(this.plans.slice(0, 4), (plan: SpacePlan) => {
                this.recentCard(plan)
              }, (plan: SpacePlan) => plan.id)
            }
          }
          .scrollable(ScrollDirection.Horizontal)
          .scrollBar(BarState.Off)
          .width('100%')
        }

        Row() {
          Text('从底图开始')
            .fontSize(16)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
          Blank()
          Text('2 套模板')
            .fontSize(10)
            .fontColor(MUTED)
        }
        .width('100%')
        .margin({ top: 26, bottom: 12 })

        Row() {
          this.templateCard('dorm', '宿舍改造', '6.4 × 5.2m', ORANGE)
          this.templateCard('booth', '社团展位', '6.0 × 6.0m', TEAL)
        }
        .width('100%')
        .justifyContent(FlexAlign.SpaceBetween)

        Column() {
          Row() {
            Text('WHY IT WORKS')
              .fontSize(8)
              .fontColor(ORANGE)
              .letterSpacing(1.5)
            Blank()
            Text('自动保存已开启')
              .fontSize(9)
              .fontColor(TEAL)
          }
          .width('100%')
          Text('改一笔，存一笔')
            .fontSize(17)
            .fontWeight(FontWeight.Bold)
            .fontColor(INK)
            .margin({ top: 6 })
            .width('100%')
          Text('物件移动、缩放、旋转后，草稿会立即写入本地 Preferences；进程被结束后重新打开，仍能回到上一次编辑现场。')
            .fontSize(10)
            .fontColor(SUB_INK)
            .lineHeight(17)
            .margin({ top: 5 })
            .width('100%')
        }
        .width('100%')
        .padding(16)
        .backgroundColor('#FFF7ED')
        .borderRadius(18)
        .margin({ top: 24, bottom: 20 })
      }
      .width('100%')
      .padding({ left: 18, right: 18, top: 14, bottom: 18 })
    }
    .scrollBar(BarState.Off)
    .width('100%')
    .height('100%')
  }
}
