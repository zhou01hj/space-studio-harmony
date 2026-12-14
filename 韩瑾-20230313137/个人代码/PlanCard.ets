import { SpacePlan } from '../model/Types';
import { getTemplate } from '../model/Catalog';
import { formatTime, LINE, MUTED, ORANGE, SUB_INK } from '../common/Theme';
import { CanvasThumbnail } from './CanvasThumbnail';

@Component
export struct PlanCard {
  @Prop plan: SpacePlan = new SpacePlan('', '', 'dorm', 800, 600, [], 0, 0);
  onOpen: (id: string) => void = () => {};
  onDuplicate: (id: string) => void = () => {};
  onDelete: (id: string) => void = () => {};

  build() {
    Column() {
      Row() {
        CanvasThumbnail({ plan: this.plan, thumbWidth: 104, thumbHeight: 78 })
        Column() {
          Row() {
            Text(this.plan.name)
              .fontSize(15)
              .fontWeight(FontWeight.Bold)
              .fontColor('#0F172A')
              .maxLines(1)
              .textOverflow({ overflow: TextOverflow.Ellipsis })
              .layoutWeight(1)
            Text(getTemplate(this.plan.templateId).name)
              .fontSize(9)
              .fontColor(ORANGE)
              .backgroundColor('#FFF1E6')
              .padding({ left: 6, right: 6, top: 3, bottom: 3 })
              .borderRadius(8)
          }
          .width('100%')
          .margin({ bottom: 5 })

          Text(`${this.plan.objects.length} 件物件 · ${formatTime(this.plan.updatedAt)}`)
            .fontSize(10)
            .fontColor(MUTED)
            .width('100%')
            .margin({ bottom: 8 })

          Row({ space: 8 }) {
            Text('打开')
              .fontSize(11)
              .fontColor('#FFFFFF')
              .backgroundColor('#0F172A')
              .padding({ left: 12, right: 12, top: 6, bottom: 6 })
              .borderRadius(10)
              .onClick(() => {
                this.onOpen(this.plan.id);
              })
            Text('复制')
              .fontSize(11)
              .fontColor(SUB_INK)
              .padding({ left: 8, right: 8, top: 6, bottom: 6 })
              .onClick(() => {
                this.onDuplicate(this.plan.id);
              })
            Text('删除')
              .fontSize(11)
              .fontColor('#B91C1C')
              .padding({ left: 8, right: 8, top: 6, bottom: 6 })
              .onClick(() => {
                this.onDelete(this.plan.id);
              })
          }.width('100%')
        }
        .layoutWeight(1)
        .alignItems(HorizontalAlign.Start)
        .margin({ left: 12 })
      }
      .width('100%')
      .alignItems(VerticalAlign.Top)
    }
    .width('100%')
    .padding(12)
    .backgroundColor('#FFFFFF')
    .borderRadius(18)
    .border({ width: 1, color: LINE })
    .margin({ bottom: 10 })
  }
}
