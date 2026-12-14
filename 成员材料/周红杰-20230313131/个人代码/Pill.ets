@Component
export struct Pill {
  @Prop label: string = '';
  @Prop active: boolean = false;
  @Prop color: string = '#F97316';
  onTap: () => void = () => {};

  build() {
    Text(this.label)
      .fontSize(11)
      .fontColor(this.active ? '#FFFFFF' : '#64748B')
      .backgroundColor(this.active ? this.color : '#FFFFFF')
      .border({ width: 1, color: this.active ? this.color : '#E7E1D8' })
      .padding({ left: 12, right: 12, top: 7, bottom: 7 })
      .borderRadius(16)
      .margin({ right: 8 })
      .onClick(() => {
        this.onTap();
      })
  }
}
