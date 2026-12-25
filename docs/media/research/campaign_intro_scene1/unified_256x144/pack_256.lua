local base = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/unified_256x144"
local shots = {
  {
    out = base .. "/Scene1A_Door_256x144.aseprite",
    dir = base .. "/scene1a_layers/",
    layers = {
      {"00_Door_BG_Unlit",  "00_door_bg_256x144.png"},
      {"01_Poster_Unlit",   "01_poster_256x144.png"},
      {"02_Uncle_Wink",     "02_mentor_wink_256x144.png"},
      {"03_Bubble_Trophy",  "03_bubble_trophy_256x144.png"},
    }
  },
  {
    out = base .. "/Scene1B_Table_256x144.aseprite",
    dir = base .. "/scene1b_layers/",
    layers = {
      {"00_Hall_BG_Unlit",   "00_hall_bg_256x144.png"},
      {"01_Uncle_Smile",     "01_mentor_smile_256x144.png"},
      {"01b_Uncle_Wink",     "01_mentor_wink_256x144.png"},
      {"01c_Uncle_Nervous",  "01_mentor_nervous_256x144.png"},
      {"02_Table_FG_Unlit",  "02_table_fg_256x144.png"},
      {"03_Board_Unlit",     "03_board_256x144.png"},
      {"04_Candle_Unlit",    "04_candle_256x144.png"},
      {"05_Mug_Unlit",       "05_mug_256x144.png"},
      {"06_Cards_Unlit",     "06_cards_props_256x144.png"},
    }
  }
}
for _, sh in ipairs(shots) do
  local spr = Sprite(256, 144, ColorMode.RGB)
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
