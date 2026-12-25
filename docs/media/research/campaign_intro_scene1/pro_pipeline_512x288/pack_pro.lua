local base = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/pro_pipeline_512x288"
local shots = {
  {
    out = base .. "/Scene1A_Door_512x288.aseprite",
    dir = base .. "/scene1a_layers/",
    layers = {
      {"00_Door_BG_Unlit",   "00_door_bg_unlit.png"},
      {"01_Poster_Unlit",    "01_poster_unlit.png"},
      {"02_Mentor_Wink",     "02_mentor_wink.png"},
      {"03_Bubble_Trophy",   "03_bubble_trophy.png"},
    }
  },
  {
    out = base .. "/Scene1B_Table_512x288.aseprite",
    dir = base .. "/scene1b_layers/",
    layers = {
      {"00_Tavern_Hall_Unlit",   "00_tavern_hall_unlit.png"},
      {"01_Mentor_Smile",        "01_mentor_full_smile.png"},
      {"01b_Mentor_Wink",        "01_mentor_full_wink_gesture.png"},
      {"01c_Mentor_Nervous",     "01_mentor_full_nervous.png"},
      {"02_Table_FG_Unlit",      "02_table_fg_unlit.png"},
      {"03_Board_Unlit",         "03_board_unlit.png"},
      {"04_Candle_Unlit",        "04_candle_unlit.png"},
      {"05_Mug_Unlit",           "05_mug_unlit.png"},
      {"06_Cards_Props_Unlit",   "06_cards_props_unlit.png"},
    }
  }
}

for _, sh in ipairs(shots) do
  local spr = Sprite(512, 288, ColorMode.RGB)
  for i, spec in ipairs(sh.layers) do
    local layer = (i == 1) and spr.layers[1] or spr:newLayer()
    layer.name = spec[1]
    local img = Image{ fromFile = sh.dir .. spec[2] }
    spr:newCel(layer, 1, img, Point(0, 0))
  end
  spr:saveAs(sh.out)
  spr:close()
end
app.exit()
