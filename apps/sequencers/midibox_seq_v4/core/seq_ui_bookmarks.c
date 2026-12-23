// $Id$
/*
 * Menu page (visible when EXIT button is pressed)
 *
 * ==========================================================================
 *
 *  Copyright (C) 2008 Thorsten Klose (tk@midibox.org)
 *  Licensed for personal non-commercial use only.
 *  All other rights reserved.
 * 
 * ==========================================================================
 */

/////////////////////////////////////////////////////////////////////////////
// Include files
/////////////////////////////////////////////////////////////////////////////

#include <mios32.h>
#include <string.h>
#include <seq_midi_out.h>
#include <seq_bpm.h>
#include "tasks.h"

#include "seq_lcd.h"
#include "seq_ui.h"
#include "seq_file.h"
#include "seq_file_bm.h"
#include "seq_ui_pages.h"
#include "oled_gui2.h"
#include <stdio.h>


/////////////////////////////////////////////////////////////////////////////
// Local variables
/////////////////////////////////////////////////////////////////////////////

static u8 store_state;

/////////////////////////////////////////////////////////////////////////////
// Local prototypes
/////////////////////////////////////////////////////////////////////////////
static void Button_StoreRequest(u32 state);


/////////////////////////////////////////////////////////////////////////////
// Local LED handler function
/////////////////////////////////////////////////////////////////////////////
static s32 LED_Handler(u16 *gp_leds)
{
  if( ui_cursor_flash ) // if flashing flag active: no LED flag set
    return 0;

  *gp_leds = (1 << ui_selected_bookmark);

  return 0; // no error
}


/////////////////////////////////////////////////////////////////////////////
// Local encoder callback function
// Should return:
//   1 if value has been changed
//   0 if value hasn't been changed
//  -1 if invalid or unsupported encoder
/////////////////////////////////////////////////////////////////////////////
static s32 Encoder_Handler(seq_ui_encoder_t encoder, s32 incrementer)
{
#if 0
  // leads to: comparison is always true due to limited range of data type
  if( (encoder >= SEQ_UI_ENCODER_GP1 && encoder <= SEQ_UI_ENCODER_GP16) ) {
#else
  if( encoder <= SEQ_UI_ENCODER_GP16 ) {
#endif
    ui_selected_bookmark = encoder;
    SEQ_UI_Bookmark_Restore(ui_selected_bookmark);
    return 1;
  }

  // all other encoders
  return -1;
}


/////////////////////////////////////////////////////////////////////////////
// button callback function
// Also used by SEQ_UI_Button_DirectBookmark
// Should return:
//   1 if value has been changed
//   0 if value hasn't been changed
//  -1 if invalid or unsupported button
/////////////////////////////////////////////////////////////////////////////
s32 SEQ_UI_BOOKMARKS_Button_Handler(seq_ui_button_t button, s32 depressed)
{
#if 0
  // leads to: comparison is always true due to limited range of data type
  if( (button >= SEQ_UI_BUTTON_GP1 && button <= SEQ_UI_BUTTON_GP16) ) {
#else
  if( button <= SEQ_UI_BUTTON_GP16 ) {
#endif
    if( depressed ) {
      SEQ_UI_UnInstallDelayedActionCallback(Button_StoreRequest);
      if( store_state == 1 ) { // depressed within 1 second: select bookmark
	SEQ_UI_Bookmark_Restore(ui_selected_bookmark);
      }
      return 0;
    }
    ui_selected_bookmark = button;
    store_state = 1;
    SEQ_UI_InstallDelayedActionCallback(Button_StoreRequest, 500, 0);

    return 1;
  }

#if 0
  // doesn't make much sense here
  switch( button ) {
    case SEQ_UI_BUTTON_Select:
    case SEQ_UI_BUTTON_Right:
    case SEQ_UI_BUTTON_Up:
      return Encoder_Handler(SEQ_UI_ENCODER_Datawheel, 1);

    case SEQ_UI_BUTTON_Left:
    case SEQ_UI_BUTTON_Down:
      return Encoder_Handler(SEQ_UI_ENCODER_Datawheel, -1);
  }
#endif

  return -1; // invalid or unsupported button
}


/////////////////////////////////////////////////////////////////////////////
// Local Display Handler function
// IN: <high_prio>: if set, a high-priority LCD update is requested
/////////////////////////////////////////////////////////////////////////////
static s32 LCD_Handler(u8 high_prio)
{
  if( high_prio )
    return 0; // there are no high-priority updates

  // layout:
  // 00000000001111111111222222222233333333330000000000111111111122222222223333333333
  // 01234567890123456789012345678901234567890123456789012345678901234567890123456789
  // <--------------------------------------><-------------------------------------->
  //             Global Bookmarks                        Session Bookmarks           
  // BM 1 BM 2 BM 3 BM 4 BM 5 BM 6 BM 7 BM 8 BM 9 BM10 BM11 BM12 BM13 BM14 BM15 BM16 

  SEQ_LCD_CursorSet(0, 0);
  SEQ_LCD_PrintString("            Global Bookmarks                        Session Bookmarks           ");

  SEQ_LCD_CursorSet(0, 1);
  int i;
  for(i=0; i<SEQ_UI_BOOKMARKS_NUM; ++i) {
    if( i >= 16 )
      break; // just to ensure...
    seq_ui_bookmark_t *bm = (seq_ui_bookmark_t *)&seq_ui_bookmarks[i];

    if( ui_cursor_flash && (i == ui_selected_bookmark) )
      SEQ_LCD_PrintSpaces(5);
    else
      SEQ_LCD_PrintStringPadded(bm->name, 5);
  }

  return 0; // no error
}


/////////////////////////////////////////////////////////////////////////////
// Octopus: short name of a page for an OLED box (max. 8 characters): the first word of the long name without
// "Track "/"Track Fx: "/"Global Fx: ", with a few exceptions where that is too long or ambiguous
/////////////////////////////////////////////////////////////////////////////
static void page_short_name(u8 page, char *out)
{
  static const char *exc[][2] = {
    {"MENU", "MENU"}, {"MUTE_PORTS", "P. MUTE"}, {"MIDIMON", "MIDI MON"}, {"INSTRUMENT", "INSTR."},
    {"TRANSPOSE", "TRANSP."}, {"DIRECTION", "DIRECT."}, {"DIVIDER", "DIVIDER"}, {"UTIL", "UTILITY"},
    {"BOOKMARKS", "BOOKMARK"}, {"FXSEL", "FX SEL."}, {"STEPSEL", "STEP SEL"}, {"TRGSEL", "TRG SEL."},
    {"PARSEL", "PAR SEL."}, {"INSEL", "INS SEL."}, {"TRACKSEL", "TRK SEL."}, {"BPM_PRESETS", "BPM PRES"},
    {"REMIX", "REMIX"}, {"CVCFG", "CV CONF."}};
  const char *cfg = SEQ_UI_PAGES_CfgNameGet((seq_ui_page_t)page);
  int i, o = 0;
  for(i=0; i<(int)(sizeof(exc)/sizeof(exc[0])); ++i)
    if( !strcmp(cfg, exc[i][0]) ) { strcpy(out, exc[i][1]); return; }
  const char *n = SEQ_UI_PAGES_PageNameGet((seq_ui_page_t)page);
  static const char *pre[3] = {"Track Fx: ", "Global Fx: ", "Track "};
  for(i=0; i<3; ++i)
    if( !strncmp(n, pre[i], strlen(pre[i])) ) { n += strlen(pre[i]); break; }
  while( n[o] && n[o] != ' ' && o < 8 ) { out[o] = n[o]; ++o; }
  out[o] = 0;
}

/////////////////////////////////////////////////////////////////////////////
// Octopus: OLED layout. One box per GP button: bookmark name + the page it jumps to; the last recalled bookmark is
// filled. GP1-8 = global bookmarks (screens 1-2), GP9-16 = session bookmarks (screens 3-4). Tap = go, hold = store.
/////////////////////////////////////////////////////////////////////////////
s32 SEQ_UI_BOOKMARKS_OledGet(og2_page_t *p)
{
  int i;
  OG2_PageInit(p);
  strcpy(p->head[0], "GLOBAL BOOKMARKS");
  strcpy(p->head[1], "TAP = GO  HOLD = STORE");
  strcpy(p->head[2], "SESSION BOOKMARKS");
  snprintf(p->head[3], sizeof(p->head[3]), "SESSION %s", seq_file_session_name);
  for(i=0; i<SEQ_UI_BOOKMARKS_NUM && i<16; ++i) {
    seq_ui_bookmark_t *bm = (seq_ui_bookmark_t *)&seq_ui_bookmarks[i];
    char nm[6];
    int k;
    for(k=0; k<5 && bm->name[k]; ++k) nm[k] = bm->name[k];
    nm[k] = 0;
    while( k > 0 && nm[k-1] == ' ' ) nm[--k] = 0;
    og2_col_t *c = OG2_PageCol(p, i, OG2_C_CHOICE, 1, nm[0] ? nm : "BM");
    if( bm->enable.PAGE )
      page_short_name(bm->page, c->value);
    else
      strcpy(c->value, "-");
    c->on = (i == ui_selected_bookmark);
  }
  return 0;
}


/////////////////////////////////////////////////////////////////////////////
// Initialisation
/////////////////////////////////////////////////////////////////////////////
s32 SEQ_UI_BOOKMARKS_Init(u32 mode)
{
  // install callback routines
  SEQ_UI_InstallButtonCallback(SEQ_UI_BOOKMARKS_Button_Handler);
  SEQ_UI_InstallEncoderCallback(Encoder_Handler);
  SEQ_UI_InstallLEDCallback(LED_Handler);
  SEQ_UI_InstallLCDCallback(LCD_Handler);

  store_state = 0;

  return 0; // no error
}


/////////////////////////////////////////////////////////////////////////////
// help function for delayed store action
/////////////////////////////////////////////////////////////////////////////
static void Button_StoreRequest(u32 state)
{
  if( store_state == 1 ) {
    SEQ_UI_Msg(ui_selected_bookmark >= 8 ? SEQ_UI_MSG_DELAYED_ACTION_R : SEQ_UI_MSG_DELAYED_ACTION, 2001,
	       "Hold Button", "to store Bookmark!");
    SEQ_UI_InstallDelayedActionCallback(Button_StoreRequest, 2000, 0);
    store_state = 2;
  } else {
    store_state = 0;
    // store into selected slot
    SEQ_UI_Bookmark_Store(ui_selected_bookmark);

    SEQ_UI_Msg(ui_selected_bookmark >= 8 ? SEQ_UI_MSG_USER_R : SEQ_UI_MSG_USER, 2000,
	       "Storing", "Bookmark!");      
#if !defined(MIOS32_FAMILY_EMULATION)
    // this yield ensures, that the display will be updated before storing the file
    taskYIELD();
#endif
    // and store file
    MUTEX_SDCARD_TAKE;
    s32 error = SEQ_FILE_BM_Write(seq_file_session_name, (ui_selected_bookmark < 8) ? 1 : 0);
    MUTEX_SDCARD_GIVE;
    if( error < 0 )
      SEQ_UI_SDCardErrMsg(2000, error);
    else {
      // return to bookmarked page
      SEQ_UI_PageSet((seq_ui_page_t)seq_ui_bookmarks[ui_selected_bookmark].page);

      // and print message
      SEQ_UI_Msg(ui_selected_bookmark >= 8 ? SEQ_UI_MSG_USER_R : SEQ_UI_MSG_USER, 2000,
		 "Bookmark", "stored!");      
    }
  }
}
