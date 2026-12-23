local out_dir = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
local layers_spec = {
  {"00_Tavern_BG_Unlit",     "00_tavern_bg_unlit.png"},
  {"01_Mentor_Slot",         "01_mentor_wink.png"},
  {"02_Table_FG_Unlit",      "02_table_fg_unlit.png"},
  {"03_Board_Unlit",         "03_board_unlit.png"},
  {"04_Candle_Unlit",        "04_candle_unlit.png"},
  {"04_Candle_Flame_Emissive","04_candle_flame_1.png"},
  {"05_Mug_Unlit",           "05_mug_unlit.png"},
  {"06_Cards_Props_Unlit",   "06_cards_props_unlit.png"},
}

local spr = Sprite(512, 288, ColorMode.RGB)
for i, spec in ipairs(layers_spec) do
  local layer
  if i == 1 then
    layer = spr.layers[1]
  else
    layer = spr:newLayer()
  end
  layer.name = spec[1]
  local img = Image{ fromFile = out_dir .. "/layers/" .. spec[2] }
  spr:newCel(layer, 1, img, Point(0, 0))
end
spr:saveAs(out_dir .. "/Shot5_Table_512x288.aseprite")
app.exit()
