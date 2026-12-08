def pin_text_popup(self):
    pinned_text_popup = self.pinned_text_popup
    text_popup = self.text_popup
    if pinned_text_popup not in self.ui_updater or pinned_text_popup.text_input != text_popup.text_input:
        if pinned_text_popup.text_input != text_popup.text_input:
            pinned_text_popup.image = text_popup.image.copy()
            pinned_text_popup.text_input = text_popup.text_input
            pinned_text_popup.hoverable_popup_text_rect = text_popup.hoverable_popup_text_rect
        pinned_text_popup.rect = pinned_text_popup.image.get_rect(bottomright=(self.screen_width, self.screen_height))
        self.add_to_ui_updater(pinned_text_popup)
        self.grand.add_to_outer_ui_updater(pinned_text_popup)
        self.remove_from_ui_updater(text_popup)
        self.grand.remove_from_outer_ui_updater(text_popup)
    else:
        self.remove_from_ui_updater(pinned_text_popup)
        self.grand.remove_from_outer_ui_updater(pinned_text_popup)
