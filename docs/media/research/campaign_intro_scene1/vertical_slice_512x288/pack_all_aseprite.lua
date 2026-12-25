local base = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
local shots = {
  {
    out = base .. "/Shot1_Exterior_512x288.aseprite",
    dir = base .. "/shot1_exterior/layers/",
    layers = {
      {"00_Sky_Forest_BG",  "00_sky_forest_bg.png"},
      {"01_Tavern_Unlit",   "01_tavern_unlit.png"},
      {"02_Sign_Unlit",     "02_sign_unlit.png"},
      {"03_Walkers_Unlit",  "03_walkers_unlit.png"},
      {"04_FG_Fence_Unlit", "04_fg_fence_unlit.png"},
    }
  },
  {
    out = base .. "/Shot2_PosterDoor_512x288.aseprite",
    dir = base .. "/shot2_poster/layers/",
    layers = {
      {"00_Wall_Door_Unlit", "00_wall_door_unlit.png"},
      {"01_Poster_Unlit",    "01_poster_unlit.png"},
      {"02_Characters_Unlit","02_characters_unlit.png"},
      {"03_Bubbles_UI",      "03_bubbles.png"},
      {"04_Torch_Flame",     "04_torch_flame.png"},
    }
  },
  {
    out = base .. "/Shot3_Interior_512x288.aseprite",
    dir = base .. "/shot3_interior/layers/",
    layers = {
      {"00_Hall_BG_Unlit",     "00_hall_bg_unlit.png"},
      {"01_Cellar_Door_Unlit", "01_cellar_door_unlit.png"},
      {"01b_Rune_Emissive",    "01b_rune_emissive.png"},
      {"02_Innkeeper_Unlit",   "02_innkeeper_unlit.png"},
      {"02b_Innkeeper_Eyes",   "02b_innkeeper_eyes.png"},
      {"03_Patrons_Unlit",     "03_patrons_unlit.png"},
      {"04_Entrants_Unlit",    "04_entrants_unlit.png"},
    }
  },
  {
    out = base .. "/Shot4_CellarOmen_512x288.aseprite",
    dir = base .. "/shot4_cellar/layers/",
    layers = {
      {"00_Cellar_Hall_Unlit",  "00_cellar_hall_unlit.png"},
      {"01_Knight_Escort_Unlit","01_knight_escort_unlit.png"},
      {"02_Mentor_Nervous",     "02_mentor_nervous.png"},
      {"02b_Mentor_Grin",       "02b_mentor_grin.png"},
      {"03_Table_Mug_Candle",   "03_table_mug_candle_unlit.png"},
    }
  },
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
